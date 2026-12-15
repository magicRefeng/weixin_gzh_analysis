"""新文章入库：归档原文、分析入库、账本变更与汇总重建。"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .articles import ArticleRecord, record_from_file, scan_archives
from .errors import RepoError
from .ledger import (
    analysis_rel_path,
    apply_claims,
    format_effects,
    ledger_rel_path,
    load_ledger,
    save_ledger,
    scan_analyses,
    validate_claim_payload,
)
from .registries import (
    Topic,
    add_account,
    find_topic,
    load_accounts,
    load_topics,
    make_new_topic,
    normalize_label,
    save_topics,
    suggest_topic_slug,
    validate_topics,
)
from .utils import (
    SHANGHAI,
    SLUG_RE,
    format_dt,
    is_within,
    normalize_timestamp,
    now_shanghai,
    read_text,
    render_markdown,
    sha256_text,
    split_front_matter,
    write_text,
)


@dataclass
class IngestResult:
    raw_rel: str
    raw_status: str
    analysis_rel: str | None = None
    topic: str | None = None
    topic_title: str | None = None
    topic_created: bool = False
    effects: list[dict[str, Any]] = field(default_factory=list)
    cleaned_files: list[str] = field(default_factory=list)

    def describe(self) -> str:
        lines = [f"原文：{self.raw_rel}（{'新归档' if self.raw_status == 'archived' else '已归档，校验通过'}）"]
        if self.analysis_rel:
            lines.append(f"分析：{self.analysis_rel}")
            lines.append(f"专题：{self.topic}（{self.topic_title}）" + ("【新建】" if self.topic_created else ""))
            lines.append(f"账本变化：{format_effects(self.effects)}")
        else:
            lines.append("分析：未提交（该文章在账号索引中标记为“待分析”）")
        if self.cleaned_files:
            lines.append("已清理暂存文件：" + "、".join(self.cleaned_files))
        return "\n".join(lines)


def _cleanup_staged(root: Path, paths: list[Path]) -> list[str]:
    inbox = root / "inbox"
    cleaned: list[str] = []
    for path in paths:
        resolved = path.resolve()
        if not resolved.exists() or not resolved.is_file():
            continue
        if not is_within(resolved, inbox):
            continue
        rel = resolved.relative_to(root.resolve()).as_posix()
        resolved.unlink()
        cleaned.append(rel)
        parent = resolved.parent
        while is_within(parent, inbox) and parent.resolve() != inbox.resolve():
            try:
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent
    return cleaned


def _clean_text_list(value: Any, field_name: str, *, required: bool) -> list[str]:
    if value is None:
        if required:
            raise RepoError(f"分析 front matter 的 {field_name} 不能为空")
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise RepoError(f"分析 front matter 的 {field_name} 必须是字符串列表")
    cleaned = [" ".join(item.split()) for item in value if item.strip()]
    if required and not cleaned:
        raise RepoError(f"分析 front matter 的 {field_name} 至少需要 1 条")
    return cleaned


def _optional_str_list(meta: dict[str, Any], key: str) -> list[str] | None:
    if key not in meta or meta[key] is None:
        return None
    value = meta[key]
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise RepoError(f"分析 front matter 的 {key} 必须是字符串列表")
    return [" ".join(item.split()) for item in value if item.strip()]


def _labels_equal(actual: list[str], expected: list[str]) -> bool:
    return sorted(normalize_label(x) for x in actual) == sorted(normalize_label(x) for x in expected)


def _resolve_topic(
    meta: dict[str, Any],
    topics: list[Topic],
    *,
    created_at: str,
    created_by: str,
) -> tuple[list[Topic], Topic, bool]:
    raw_slug = meta.get("topic")
    if not isinstance(raw_slug, str) or not raw_slug.strip():
        raise RepoError("分析 front matter 缺少 topic（已有专题填 slug；新专题填新的 slug）")
    slug = raw_slug.strip()

    existing = find_topic(topics, slug)
    if existing is None:
        suggestion = suggest_topic_slug(topics, slug)
        if suggestion:
            raise RepoError(
                f"topic={slug!r} 是已有专题 {suggestion} 的标题/别名，不是 slug；请把 topic 改为 {suggestion}"
            )
        if not SLUG_RE.fullmatch(slug):
            raise RepoError(
                f"topic={slug!r} 既不是已有专题，也不是合法的新 slug（仅允许小写字母、数字和单个连字符）"
            )

    def optional_title() -> str | None:
        value = meta.get("topic_title")
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise RepoError("topic_title 必须是非空字符串")
        return " ".join(value.split())

    if existing is not None:
        if existing.status != "active":
            raise RepoError(f"专题 {slug} 当前状态为 {existing.status}，不能接收新分析")
        title = optional_title()
        if title is not None and title != existing.title:
            raise RepoError(
                f"专题 {slug} 的注册标题是“{existing.title}”，与分析中的 topic_title“{title}”不一致；"
                "请使用注册表标题"
            )
        desc = meta.get("topic_description")
        if desc is not None:
            if not isinstance(desc, str) or " ".join(desc.split()) != existing.description:
                raise RepoError(
                    f"专题 {slug} 已在注册表中，topic_description 与注册表不一致；"
                    "修改专题元信息请直接编辑 taxonomy/topics.yaml"
                )
        for key, expected in (("topic_aliases", existing.aliases), ("topic_keywords", existing.keywords)):
            provided = _optional_str_list(meta, key)
            if provided is not None and not _labels_equal(provided, expected):
                raise RepoError(
                    f"专题 {slug} 已在注册表中，{key} 与注册表不一致；"
                    "修改专题元信息请直接编辑 taxonomy/topics.yaml"
                )
        return topics, existing, False

    title = optional_title()
    if title is None:
        raise RepoError(
            f"新专题 {slug} 必须在分析 front matter 中提供 topic_title（简洁的专题展示名）"
        )
    if len(title) > 60:
        raise RepoError("新专题的 topic_title 过长（最多 60 字符）")
    description = meta.get("topic_description")
    if not isinstance(description, str) or len(" ".join(description.split())) < 6:
        raise RepoError(f"新专题 {slug} 必须提供 topic_description（至少 6 个字符，说明专题边界）")
    new_topic = make_new_topic(
        slug=slug,
        title=title,
        description=description,
        aliases=_optional_str_list(meta, "topic_aliases"),
        keywords=_optional_str_list(meta, "topic_keywords"),
        created_at=created_at,
        created_by=created_by,
    )
    candidate_topics = topics + [new_topic]
    validate_topics(candidate_topics)
    return candidate_topics, new_topic, True


def ingest(
    root: Path,
    raw_file: Path,
    analysis_file: Path | None = None,
    *,
    cleanup: bool = False,
    now: datetime | None = None,
) -> IngestResult:
    """入库一篇原文；如提供分析文件，同时写入分析、更新账本并重建汇总。

    所有校验与账本变更先在内存完成，确认无误后才写盘。
    """
    root = root.resolve()
    raw_path = Path(raw_file).expanduser().resolve()
    analysis_path = Path(analysis_file).expanduser().resolve() if analysis_file else None
    current = now or now_shanghai()
    at = format_dt(current)

    accounts = load_accounts(root)
    acct_map = {a.slug: a for a in accounts}
    existing_articles = scan_archives(root, accounts)
    existing_by_url = {r.source_url: r for r in existing_articles}
    existing_by_uid = {r.article_uid: r for r in existing_articles}

    record, _raw_front, _raw_body = record_from_file(raw_path, root, accounts, now=current)

    existing = existing_by_url.get(record.source_url)
    if existing is not None:
        if existing.content_hash != record.content_hash:
            raise RepoError(
                f"同一 source_url 的正文与已归档文章不一致：{existing.rel_path}。"
                "原文归档不可原地修改；若文章确有修订，请保留原归档并走 docs/workflow.md 的修订流程"
            )
        if (
            existing.account != record.account
            or existing.title != record.title
            or existing.published_at != record.published_at
        ):
            raise RepoError(
                f"同一 source_url 的公众号/标题/发布时间与已归档记录不一致：{existing.rel_path}"
            )
        record = existing
        raw_status = "already_archived"
    else:
        account_obj = acct_map[record.account]
        if account_obj.status != "active":
            raise RepoError(
                f"公众号 {record.account} 的状态为 {account_obj.status}，只有 active 账号可以入库新文章"
            )
        same_content = [r for r in existing_articles if r.content_hash == record.content_hash]
        if same_content and not record.repost_of:
            raise RepoError(
                f"正文与已归档文章 {same_content[0].article_uid}（{same_content[0].rel_path}）完全相同；"
                f"如确为转载，请在原文 front matter 增加 repost_of: {same_content[0].article_uid}"
            )
        if record.repost_of:
            if record.repost_of not in existing_by_uid:
                raise RepoError(f"repost_of={record.repost_of} 指向的文章不存在")
            if record.repost_of == record.article_uid:
                raise RepoError("repost_of 不能指向自身")
        if record.article_uid in existing_by_uid:
            raise RepoError(f"article_uid 冲突：{record.article_uid} 已存在，请检查来源链接")
        raw_status = "archived"
        if is_within(raw_path, root / "accounts"):
            raise RepoError(
                f"原文文件位于归档目录内，但其内容未被识别为已归档记录：{record.rel_path}"
            )

    # ---------- 仅归档原文（待分析）----------
    if analysis_path is None:
        if raw_status == "archived":
            dest = root / record.rel_path
            if dest.exists():
                raise RepoError(f"归档目标已存在，拒绝覆盖：{record.rel_path}")
            write_text(dest, render_markdown(record.to_front_matter(), record.body))
            from .rebuild import rebuild  # 延迟导入避免循环依赖

            rebuild(root)
        cleaned = _cleanup_staged(root, [raw_path]) if cleanup else []
        return IngestResult(
            raw_rel=record.rel_path,
            raw_status=raw_status,
            cleaned_files=cleaned,
        )

    # ---------- 带分析入库 ----------
    if not analysis_path.exists():
        raise RepoError(f"未找到分析文件：{analysis_path}")
    analysis_meta, analysis_body = split_front_matter(
        read_text(analysis_path), source=str(analysis_path)
    )
    if analysis_meta.get("schema_version") != 1:
        raise RepoError("分析文件 front matter 的 schema_version 必须为 1")
    if not analysis_body.strip():
        raise RepoError("分析文件正文为空：至少包含文章速览、论证与启示等分析内容")

    summary_raw = analysis_meta.get("summary")
    if not isinstance(summary_raw, str) or len(" ".join(summary_raw.split())) < 8:
        raise RepoError("分析 front matter 的 summary 必须是一句完整的核心判断（至少 8 个字符）")
    summary = " ".join(summary_raw.split())
    key_points = _clean_text_list(analysis_meta.get("key_points"), "key_points", required=True)
    open_questions = _clean_text_list(
        analysis_meta.get("open_questions"), "open_questions", required=False
    )
    analyzer_raw = analysis_meta.get("analyzer") or "未署名"
    if not isinstance(analyzer_raw, str) or not analyzer_raw.strip():
        raise RepoError("analyzer 必须是非空字符串")
    analyzer = " ".join(analyzer_raw.split())
    analyzed_at = (
        normalize_timestamp(analysis_meta.get("analyzed_at"), "analyzed_at", allow_date_only=False)
        if analysis_meta.get("analyzed_at")
        else at
    )

    normalized_claims = validate_claim_payload(analysis_meta.get("claims"), source="分析文件")
    topics = load_topics(root)
    topics_after, topic, topic_created = _resolve_topic(
        analysis_meta,
        topics,
        created_at=current.astimezone(SHANGHAI).strftime("%Y-%m-%d"),
        created_by="auto-ingest",
    )

    existing_analyses = scan_analyses(root)
    for item in existing_analyses:
        if item.meta.get("article_uid") == record.article_uid:
            raise RepoError(
                f"该文章已有分析文件：{item.rel_path}；禁止重复入库分析。"
                "如需修正，请走 docs/workflow.md 的修订流程"
            )

    target_analysis_rel = analysis_rel_path(topic.slug, record)
    if (root / target_analysis_rel).exists():
        raise RepoError(f"分析目标文件已存在，拒绝覆盖：{target_analysis_rel}")

    ledger_path = root / ledger_rel_path(topic.slug)
    if topic_created and ledger_path.exists():
        raise RepoError(
            f"专题 {topic.slug} 尚未登记，但 {ledger_rel_path(topic.slug)} 已存在；"
            "请先在 taxonomy/topics.yaml 与专题目录之间完成人工修复"
        )
    base_ledger = load_ledger(ledger_path, topic.slug)
    new_ledger, effects = apply_claims(
        base_ledger,
        normalized_claims,
        record,
        target_analysis_rel,
        at,
    )

    final_analysis_front: dict[str, Any] = {
        "schema_version": 1,
        "article_uid": record.article_uid,
        "account": record.account,
        "article_title": record.title,
        "published_at": record.published_at,
        "source_url": record.source_url,
        **({"source_kind": record.source_kind} if record.source_kind != "wechat" else {}),
        "article_path": record.rel_path,
        "topic": topic.slug,
        "topic_title": topic.title,
        "analyzed_at": analyzed_at,
        "ingested_at": at,
        "analyzer": analyzer,
        "summary": summary,
        "key_points": key_points,
        "claims": normalized_claims,
        "claim_effects": effects,
        "open_questions": open_questions,
    }
    final_analysis_text = render_markdown(final_analysis_front, analysis_body)
    # 把分析文件的入库时哈希写入账本变更日志，validate 用它保证分析档案不可被静默修改
    new_ledger["changelog"][-1]["analysis_hash"] = f"sha256:{sha256_text(final_analysis_text)}"

    # ---------- 全部校验通过，开始写盘 ----------
    if topic_created:
        save_topics(root, topics_after)
    if raw_status == "archived":
        raw_dest = root / record.rel_path
        if raw_dest.exists():
            raise RepoError(f"归档目标已存在，拒绝覆盖：{record.rel_path}")
        write_text(raw_dest, render_markdown(record.to_front_matter(), record.body))
    analysis_dest = root / target_analysis_rel
    if analysis_dest.exists():
        raise RepoError(f"分析目标文件已存在，拒绝覆盖：{target_analysis_rel}")
    write_text(analysis_dest, final_analysis_text)
    save_ledger(ledger_path, new_ledger)

    from .rebuild import rebuild  # 延迟导入避免循环依赖

    rebuild(root)
    cleaned = _cleanup_staged(root, [p for p in (raw_path, analysis_path) if p is not None]) if cleanup else []
    return IngestResult(
        raw_rel=record.rel_path,
        raw_status=raw_status,
        analysis_rel=target_analysis_rel,
        topic=topic.slug,
        topic_title=topic.title,
        topic_created=topic_created,
        effects=effects,
        cleaned_files=cleaned,
    )


__all__ = [
    "IngestResult",
    "ingest",
    "add_account",
]
