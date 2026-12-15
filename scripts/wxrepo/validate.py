"""仓库一致性校验：命名、front matter、专题账本、汇总新鲜度与交叉引用。"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .articles import ArticleRecord, build_article_record
from .errors import RepoError
from .ledger import (
    CLAIM_KINDS,
    CONFIDENCES,
    LEDGER_SCHEMA_VERSION,
    RELATIONS,
    AnalysisFile,
    analysis_rel_path,
    empty_ledger,
    ledger_rel_path,
    load_ledger,
    recompute_status,
    validate_claim_payload,
)
from .rebuild import RepoState, expected_generated_files
from .registries import Account, Topic, load_accounts, load_topics
from .utils import normalize_timestamp, read_text, sha256_text, split_front_matter

RAW_REL_RE = re.compile(r"^accounts/([^/]+)/articles/(\d{4}-\d{2})/([^/]+\.md)$")
ANALYSIS_REL_RE = re.compile(r"^analysis/topics/([^/]+)/analyses/(\d{4}-\d{2})/([^/]+\.md)$")
CLAIM_ANY_RE = re.compile(r"^C-\d{3,}$")
EVENT_TYPES = {"created", "supported", "duplicate", "disputed", "superseded", "reopened"}
SOURCE_ROLES = {"origin", "support", "duplicate"}


@dataclass
class ValidationReport:
    errors: list[str] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors


def _is_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _check_meta_str(meta: dict[str, Any], key: str, rel: str, errors: list[str]) -> str | None:
    value = meta.get(key)
    if not _is_str(value):
        errors.append(f"{rel}: 缺少字符串字段 {key}")
        return None
    return value.strip()


def _list_account_files(root: Path, accounts_by_slug: dict[str, Account], errors: list[str]) -> None:
    base = root / "accounts"
    if not base.exists():
        return
    for entry in sorted(base.iterdir()):
        if not entry.is_dir():
            if entry.name not in (".gitkeep", ".DS_Store"):
                errors.append(f"accounts/ 下存在非目录项：{entry.relative_to(root).as_posix()}")
            continue
        if entry.name not in accounts_by_slug:
            errors.append(f"accounts/{entry.name}/ 未在 accounts.md 登记")
            continue
        for path in sorted(entry.rglob("*")):
            if not path.is_file() or path.name == ".DS_Store":
                continue
            rel = path.relative_to(root).as_posix()
            if rel == f"accounts/{entry.name}/INDEX.md":
                continue
            if not RAW_REL_RE.fullmatch(rel):
                errors.append(
                    f"{rel}: 不符合账号归档布局（仅允许 accounts/<slug>/INDEX.md 与 "
                    "accounts/<slug>/articles/YYYY-MM/<文件名>.md）"
                )


def _scan_raw_for_validation(
    root: Path,
    accounts_by_slug: dict[str, Account],
    errors: list[str],
) -> dict[str, ArticleRecord]:
    raw_by_rel: dict[str, ArticleRecord] = {}
    base = root / "accounts"
    if not base.exists():
        return raw_by_rel
    for entry in sorted(base.iterdir()):
        if not entry.is_dir() or entry.name not in accounts_by_slug:
            continue
        for path in sorted(entry.glob("articles/*/*.md")):
            rel = path.relative_to(root).as_posix()
            if not RAW_REL_RE.fullmatch(rel):
                continue
            try:
                front, body = split_front_matter(read_text(path), source=rel)
                record = build_article_record(
                    front,
                    body,
                    accounts_by_slug,
                    archived_at=front.get("archived_at"),
                    source=rel,
                )
            except RepoError as exc:
                errors.append(str(exc))
                continue

            if record.rel_path != rel:
                errors.append(
                    f"{rel}: 路径/文件名不符合规则，规范路径应为 {record.rel_path} "
                    "（发布日期 + 清洗后标题 + 8 位 hash；年月取自发布时间 Asia/Shanghai）"
                )
            expected_fm = record.to_front_matter()
            for key, expected_value in expected_fm.items():
                if front.get(key) != expected_value:
                    if key == "archived_at" and not front.get(key):
                        errors.append(f"{rel}: 缺少 archived_at")
                    elif key == "content_hash":
                        errors.append(f"{rel}: content_hash 与正文不一致（正文被改动或哈希字段错误）")
                    elif key == "collected_at" and not front.get(key):
                        errors.append(f"{rel}: 缺少 collected_at")
                    else:
                        errors.append(
                            f"{rel}: front matter 字段 {key}={front.get(key)!r} 与推导值 {expected_value!r} 不一致"
                        )
            raw_by_rel[rel] = record

    # 重复 URL / UID / repost_of 检查
    by_url: dict[str, str] = {}
    by_uid: dict[str, str] = {}
    for rel, record in raw_by_rel.items():
        if record.source_url in by_url:
            errors.append(f"source_url 重复：{rel} 与 {by_url[record.source_url]}")
        else:
            by_url[record.source_url] = rel
        if record.article_uid in by_uid:
            errors.append(f"article_uid 重复：{rel} 与 {by_uid[record.article_uid]}")
        else:
            by_uid[record.article_uid] = rel
    for rel, record in raw_by_rel.items():
        if record.repost_of:
            if record.repost_of == record.article_uid:
                errors.append(f"{rel}: repost_of 不能指向自身")
            elif record.repost_of not in by_uid:
                errors.append(f"{rel}: repost_of={record.repost_of} 指向的文章不存在")
    return raw_by_rel


def _check_analysis_effects_shape(
    meta: dict[str, Any],
    claims_by_key: dict[str, dict[str, Any]],
    rel: str,
    errors: list[str],
) -> list[dict[str, Any]] | None:
    effects = meta.get("claim_effects")
    if not isinstance(effects, list) or not effects:
        errors.append(f"{rel}: 缺少 claim_effects 列表")
        return None
    ok = True
    seen_keys: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for index, effect in enumerate(effects, start=1):
        where = f"{rel}: claim_effects[{index}]"
        if not isinstance(effect, dict):
            errors.append(f"{where} 必须是映射")
            ok = False
            continue
        if set(effect) != {"key", "relation", "claim_id", "targets"}:
            errors.append(f"{where} 字段必须且只能包含 key / relation / claim_id / targets")
            ok = False
            continue
        key = effect["key"]
        relation = effect["relation"]
        claim_id = effect["claim_id"]
        targets = effect["targets"]
        if key not in claims_by_key:
            errors.append(f"{where}: key={key!r} 不在 claims 中")
            ok = False
            continue
        if key in seen_keys:
            errors.append(f"{where}: key={key!r} 重复")
            ok = False
        seen_keys.add(key)
        payload = claims_by_key[key]
        if relation != payload["relation"]:
            errors.append(f"{where}: relation 与 claims[{key}] 不一致")
            ok = False
        if relation not in RELATIONS:
            errors.append(f"{where}: relation 非法")
            ok = False
            continue
        if not isinstance(targets, list) or targets != payload["targets"]:
            errors.append(f"{where}: targets 与 claims[{key}] 不一致")
            ok = False
        if relation in ("new", "supersedes", "conflicts"):
            if not isinstance(claim_id, str) or not CLAIM_ANY_RE.fullmatch(claim_id):
                errors.append(f"{where}: relation={relation} 时 claim_id 必须是 C-xxx")
                ok = False
        else:
            if claim_id is not None:
                errors.append(f"{where}: relation={relation} 时 claim_id 必须为 null")
                ok = False
        normalized.append(effect)
    missing = set(claims_by_key) - seen_keys
    if missing:
        errors.append(f"{rel}: claims 中的 {sorted(missing)} 缺少对应的 claim_effects")
        ok = False
    return normalized if ok else None


def _scan_analyses_for_validation(
    root: Path,
    topics_by_slug: dict[str, Topic],
    raw_by_rel: dict[str, ArticleRecord],
    errors: list[str],
) -> dict[str, AnalysisFile]:
    """校验分析目录结构、路径与 front matter 基本字段，返回 rel -> AnalysisFile。"""
    analyses_by_rel: dict[str, AnalysisFile] = {}
    analysis_root = root / "analysis"
    if not analysis_root.exists():
        return analyses_by_rel

    # analysis 根目录只允许 README.md 与 topics/
    for entry in sorted(analysis_root.iterdir()):
        if entry.name == ".DS_Store":
            continue
        if entry.name == "README.md":
            continue
        if entry.name == "topics" and entry.is_dir():
            continue
        errors.append(
            f"{entry.relative_to(root).as_posix()}: analysis 根目录只允许 README.md 与 topics/，"
            "专题汇总请放在 analysis/topics/<topic>/README.md"
        )

    topics_dir = analysis_root / "topics"
    if not topics_dir.exists():
        return analyses_by_rel

    raw_by_uid = {r.article_uid: r for r in raw_by_rel.values()}
    seen_article_uid: dict[str, str] = {}

    for topic_dir in sorted(p for p in topics_dir.iterdir() if p.is_dir()):
        topic_slug = topic_dir.name
        if topic_slug not in topics_by_slug:
            errors.append(f"analysis/topics/{topic_slug}/ 未在 taxonomy/topics.yaml 登记")
        else:
            for path in sorted(topic_dir.rglob("*")):
                if not path.is_file() or path.name == ".DS_Store":
                    continue
                rel = path.relative_to(root).as_posix()
                if rel in (f"analysis/topics/{topic_slug}/README.md", ledger_rel_path(topic_slug)):
                    continue
                if ANALYSIS_REL_RE.fullmatch(rel):
                    continue
                errors.append(
                    f"{rel}: 不符合专题目录布局（仅允许 README.md、claims.yaml、"
                    "analyses/YYYY-MM/<分析文件名>.md）"
                )

        for path in sorted((topic_dir / "analyses").glob("*/*.md")):
            rel = path.relative_to(root).as_posix()
            if not ANALYSIS_REL_RE.fullmatch(rel):
                continue
            try:
                meta, body = split_front_matter(read_text(path), source=rel)
            except RepoError as exc:
                errors.append(str(exc))
                continue

            before = len(errors)
            if meta.get("schema_version") != 1:
                errors.append(f"{rel}: schema_version 必须为 1")
            if not body.strip():
                errors.append(f"{rel}: 分析正文为空")
            _check_meta_str(meta, "article_uid", rel, errors)
            _check_meta_str(meta, "account", rel, errors)
            _check_meta_str(meta, "article_title", rel, errors)
            _check_meta_str(meta, "published_at", rel, errors)
            _check_meta_str(meta, "source_url", rel, errors)
            _check_meta_str(meta, "article_path", rel, errors)
            _check_meta_str(meta, "topic", rel, errors)
            _check_meta_str(meta, "topic_title", rel, errors)
            _check_meta_str(meta, "analyzed_at", rel, errors)
            _check_meta_str(meta, "ingested_at", rel, errors)
            _check_meta_str(meta, "analyzer", rel, errors)
            _check_meta_str(meta, "summary", rel, errors)
            for time_key in ("published_at", "analyzed_at", "ingested_at"):
                if _is_str(meta.get(time_key)):
                    try:
                        normalize_timestamp(meta[time_key], f"{rel}: {time_key}", allow_date_only=False)
                    except RepoError as exc:
                        errors.append(str(exc))
            kp = meta.get("key_points")
            if not isinstance(kp, list) or not kp or not all(_is_str(x) for x in kp):
                errors.append(f"{rel}: key_points 必须是非空字符串列表")
            oq = meta.get("open_questions")
            if oq is None:
                oq = []
            if not isinstance(oq, list) or not all(isinstance(x, str) for x in oq):
                errors.append(f"{rel}: open_questions 必须是字符串列表")

            claims: list[dict[str, Any]] | None = None
            claims_by_key: dict[str, dict[str, Any]] = {}
            try:
                claims = validate_claim_payload(meta.get("claims"), source=rel)
                claims_by_key = {c["key"]: c for c in claims}
            except RepoError as exc:
                errors.append(str(exc))

            if claims is not None:
                _check_analysis_effects_shape(meta, claims_by_key, rel, errors)

            record = raw_by_uid.get(meta.get("article_uid"))
            if record is None:
                errors.append(f"{rel}: article_uid={meta.get('article_uid')!r} 找不到对应的原文归档")
            else:
                if meta.get("account") != record.account:
                    errors.append(f"{rel}: account 与原文不一致")
                if meta.get("article_title") != record.title:
                    errors.append(f"{rel}: article_title 与原文标题不一致")
                if meta.get("source_url") != record.source_url:
                    errors.append(f"{rel}: source_url 与原文不一致")
                if record.source_kind != "wechat":
                    if meta.get("source_kind") != record.source_kind:
                        errors.append(f"{rel}: source_kind 应为 {record.source_kind}")
                elif meta.get("source_kind") not in (None, "", "wechat"):
                    errors.append(f"{rel}: 微信来源不应设置 source_kind={meta.get('source_kind')!r}")
                if meta.get("published_at") != record.published_at:
                    errors.append(f"{rel}: published_at 与原文不一致")
                if meta.get("article_path") != record.rel_path:
                    errors.append(f"{rel}: article_path 应为 {record.rel_path}")
                expected_rel = analysis_rel_path(topic_slug, record)
                if rel != expected_rel:
                    errors.append(f"{rel}: 分析路径/文件名不符合规则，规范路径应为 {expected_rel}")
                # topic_title 是入库时点的快照；注册表后续调整展示标题不应使历史分析失效

            if meta.get("topic") != topic_slug:
                errors.append(f"{rel}: front matter topic={meta.get('topic')!r} 与所在专题目录不一致")

            uid = meta.get("article_uid")
            if isinstance(uid, str):
                if uid in seen_article_uid:
                    errors.append(f"同一文章存在多个分析：{seen_article_uid[uid]} 与 {rel}")
                else:
                    seen_article_uid[uid] = rel

            if len(errors) == before:
                analyses_by_rel[rel] = AnalysisFile(rel_path=rel, topic=topic_slug, meta=meta)
    return analyses_by_rel


def _validate_ledger(
    topic: Topic,
    ledger: dict[str, Any],
    raw_by_uid: dict[str, ArticleRecord],
    analyses_by_rel: dict[str, AnalysisFile],
    analysis_hashes: dict[str, str],
    errors: list[str],
) -> bool:
    before = len(errors)
    rel = ledger_rel_path(topic.slug)
    where = rel
    if ledger.get("schema_version") != LEDGER_SCHEMA_VERSION:
        errors.append(f"{where}: schema_version 必须为 {LEDGER_SCHEMA_VERSION}")
    if ledger.get("topic") != topic.slug:
        errors.append(f"{where}: topic 字段应为 {topic.slug}")
    next_no = ledger.get("next_claim_number")
    if not isinstance(next_no, int) or next_no < 1:
        errors.append(f"{where}: next_claim_number 必须是正整数")
        next_no = 1
    updated = ledger.get("updated_at")
    if updated is not None:
        try:
            normalize_timestamp(updated, f"{where}: updated_at", allow_date_only=False)
        except RepoError as exc:
            errors.append(str(exc))

    claims = ledger.get("claims")
    changelog = ledger.get("changelog")
    if not isinstance(claims, list):
        errors.append(f"{where}: claims 必须是列表")
        return False
    if not isinstance(changelog, list):
        errors.append(f"{where}: changelog 必须是列表")
        return False

    topic_analyses = {r: a for r, a in analyses_by_rel.items() if a.topic == topic.slug}
    claims_by_id: dict[str, dict[str, Any]] = {}
    max_claim_no = 0
    for index, claim in enumerate(claims, start=1):
        cwhere = f"{where}: claims[{index}]"
        if not isinstance(claim, dict):
            errors.append(f"{cwhere} 必须是映射")
            continue
        cid = claim.get("id")
        if not isinstance(cid, str) or not CLAIM_ANY_RE.fullmatch(cid):
            errors.append(f"{cwhere}: id 不合法：{cid!r}")
            continue
        cwhere = f"{where}: {cid}"
        if cid in claims_by_id:
            errors.append(f"{where}: 结论编号重复 {cid}")
            continue
        claims_by_id[cid] = claim
        max_claim_no = max(max_claim_no, int(cid.split("-")[1]))
        if claim.get("kind") not in CLAIM_KINDS:
            errors.append(f"{cwhere}: kind 不合法")
        if claim.get("confidence") not in CONFIDENCES:
            errors.append(f"{cwhere}: confidence 不合法")
        if not _is_str(claim.get("statement")):
            errors.append(f"{cwhere}: statement 不能为空")
        if not _is_str(claim.get("evidence")):
            errors.append(f"{cwhere}: evidence 不能为空")
        if not isinstance(claim.get("scope"), str):
            errors.append(f"{cwhere}: scope 必须是字符串")
        expected_status = recompute_status(claim)
        if claim.get("status") != expected_status:
            errors.append(f"{cwhere}: status={claim.get('status')!r} 与推导状态 {expected_status!r} 不一致（请运行 ingest 修复，不要手改账本）")

        sources = claim.get("sources")
        if not isinstance(sources, list) or not sources:
            errors.append(f"{cwhere}: sources 必须是非空列表")
        else:
            origins = 0
            for source in sources:
                if not isinstance(source, dict):
                    errors.append(f"{cwhere}: source 必须是映射")
                    continue
                role = source.get("role")
                if role not in SOURCE_ROLES:
                    errors.append(f"{cwhere}: source.role 非法：{role!r}")
                if role == "origin":
                    origins += 1
                src_uid = source.get("article_uid")
                record = raw_by_uid.get(src_uid)
                if record is None:
                    errors.append(f"{cwhere}: source.article_uid={src_uid!r} 找不到原文")
                else:
                    if source.get("article") != record.rel_path:
                        errors.append(f"{cwhere}: source.article 应为 {record.rel_path}")
                    if source.get("account") != record.account:
                        errors.append(f"{cwhere}: source.account 与原文不一致")
                    if source.get("published_at") != record.published_at:
                        errors.append(f"{cwhere}: source.published_at 与原文不一致")
                    if record.source_kind != "wechat":
                        if source.get("source_kind") != record.source_kind:
                            errors.append(f"{cwhere}: source.source_kind 应为 {record.source_kind}")
                    elif source.get("source_kind") not in (None, "", "wechat"):
                        errors.append(f"{cwhere}: 微信来源不应设置 source.source_kind={source.get('source_kind')!r}")
                src_analysis_rel = source.get("analysis")
                src_analysis = topic_analyses.get(src_analysis_rel)
                if src_analysis is None:
                    errors.append(f"{cwhere}: source.analysis={src_analysis_rel!r} 不是本专题的有效分析文件")
                elif src_analysis.meta.get("article_uid") != src_uid:
                    errors.append(f"{cwhere}: source.analysis 与 source.article_uid 不对应")
                try:
                    normalize_timestamp(source.get("added_at"), f"{cwhere}: source.added_at", allow_date_only=False)
                except RepoError as exc:
                    errors.append(str(exc))
            if origins != 1:
                errors.append(f"{cwhere}: 必须恰好有 1 条 origin 来源，当前 {origins} 条")

        for list_key in ("supersedes", "conflicts_with"):
            value = claim.get(list_key)
            if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
                errors.append(f"{cwhere}: {list_key} 必须是编号列表")
        superseded_by = claim.get("superseded_by")
        if superseded_by is not None and not isinstance(superseded_by, str):
            errors.append(f"{cwhere}: superseded_by 必须是编号或 null")

        history = claim.get("history")
        if not isinstance(history, list) or not history:
            errors.append(f"{cwhere}: history 必须是非空列表")
        else:
            for hindex, entry in enumerate(history, start=1):
                hwhere = f"{cwhere}: history[{hindex}]"
                if not isinstance(entry, dict):
                    errors.append(f"{hwhere} 必须是映射")
                    continue
                if entry.get("event") not in EVENT_TYPES:
                    errors.append(f"{hwhere}: event 非法：{entry.get('event')!r}")
                try:
                    normalize_timestamp(entry.get("at"), f"{hwhere}.at", allow_date_only=False)
                except RepoError as exc:
                    errors.append(str(exc))
                h_analysis = entry.get("analysis")
                if h_analysis not in topic_analyses:
                    errors.append(f"{hwhere}: analysis={h_analysis!r} 不是本专题的有效分析文件")
                if not isinstance(entry.get("note", ""), str):
                    errors.append(f"{hwhere}: note 必须是字符串")

    if max_claim_no >= next_no:
        errors.append(f"{where}: next_claim_number={next_no} 必须大于已用最大编号 C-{max_claim_no:03d}")

    # 引用关系检查
    for cid, claim in claims_by_id.items():
        cwhere = f"{where}: {cid}"
        supersedes = claim.get("supersedes") or []
        superseded_by = claim.get("superseded_by")
        for old_id in supersedes:
            old = claims_by_id.get(old_id)
            if old is None:
                errors.append(f"{cwhere}: supersedes 引用了不存在的 {old_id}")
            elif old.get("superseded_by") != cid:
                errors.append(f"{cwhere}: supersedes 中的 {old_id} 未标记 superseded_by={cid}")
        if superseded_by is not None:
            new_claim = claims_by_id.get(superseded_by)
            if new_claim is None:
                errors.append(f"{cwhere}: superseded_by 引用了不存在的 {superseded_by}")
            elif cid not in (new_claim.get("supersedes") or []):
                errors.append(f"{cwhere}: superseded_by={superseded_by}，但对方 supersedes 未包含 {cid}")
        for other_id in claim.get("conflicts_with") or []:
            if other_id == cid:
                errors.append(f"{cwhere}: conflicts_with 不能指向自身")
                continue
            other = claims_by_id.get(other_id)
            if other is None:
                errors.append(f"{cwhere}: conflicts_with 引用了不存在的 {other_id}")
                continue
            if other.get("superseded_by"):
                errors.append(f"{cwhere}: conflicts_with 中的 {other_id} 已被替代，冲突关系应已清理")
            if cid not in (other.get("conflicts_with") or []):
                errors.append(f"{cwhere}: 与 {other_id} 的冲突关系不对称")

    # changelog 与专题内分析一一对应
    seen_analysis: dict[str, int] = {}
    for index, entry in enumerate(changelog, start=1):
        lwhere = f"{where}: changelog[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{lwhere} 必须是映射")
            continue
        analysis_rel = entry.get("analysis")
        if analysis_rel not in topic_analyses:
            errors.append(f"{lwhere}: analysis={analysis_rel!r} 不是本专题的有效分析文件")
        else:
            seen_analysis[analysis_rel] = seen_analysis.get(analysis_rel, 0) + 1
            if entry.get("effects") != topic_analyses[analysis_rel].meta.get("claim_effects"):
                errors.append(f"{lwhere}: effects 与分析文件 claim_effects 不一致")
            if entry.get("article_uid") != topic_analyses[analysis_rel].meta.get("article_uid"):
                errors.append(f"{lwhere}: article_uid 与分析文件不一致")
            expected_hash = analysis_hashes.get(analysis_rel)
            if not entry.get("analysis_hash"):
                errors.append(f"{lwhere}: 缺少 analysis_hash（分析文件入库时哈希）")
            elif expected_hash and entry.get("analysis_hash") != expected_hash:
                errors.append(
                    f"{lwhere}: {analysis_rel} 的内容哈希与入库时不一致（分析档案不可静默修改）"
                )
        try:
            normalize_timestamp(entry.get("at"), f"{lwhere}.at", allow_date_only=False)
        except RepoError as exc:
            errors.append(str(exc))
    for rel_analysis in topic_analyses:
        count = seen_analysis.get(rel_analysis, 0)
        if count != 1:
            errors.append(f"{where}: 分析 {rel_analysis} 在 changelog 中出现 {count} 次（应为 1 次）")

    # 分析 effects 与账本覆盖关系
    for rel_analysis, analysis in sorted(topic_analyses.items()):
        effects = analysis.meta.get("claim_effects") or []
        if not isinstance(effects, list):
            continue
        try:
            payload_claims = validate_claim_payload(analysis.meta.get("claims"), source=rel_analysis)
        except RepoError as exc:
            errors.append(str(exc))
            continue
        payload_by_key = {c["key"]: c for c in payload_claims}
        for effect in effects:
            if not isinstance(effect, dict):
                continue
            relation = effect.get("relation")
            cid = effect.get("claim_id")
            targets = effect.get("targets") or []
            effect_key = effect.get("key")
            payload = payload_by_key.get(effect_key)
            if relation in ("new", "supersedes", "conflicts"):
                claim = claims_by_id.get(cid)
                if claim is None:
                    errors.append(f"{rel_analysis}: claim_effects 引用的 {cid} 不在账本中")
                    continue
                if not any(
                    s.get("analysis") == rel_analysis and s.get("role") == "origin"
                    for s in claim.get("sources", [])
                ):
                    errors.append(f"{rel_analysis}: {cid} 的来源中缺少本次分析（origin）")
                if payload is not None:
                    expected_scope = payload["scope"] or "未限定"
                    for field_name, expected_value in (
                        ("kind", payload["kind"]),
                        ("statement", payload["statement"]),
                        ("evidence", payload["evidence"]),
                        ("confidence", payload["confidence"]),
                        ("scope", expected_scope),
                    ):
                        if claim.get(field_name) != expected_value:
                            errors.append(
                                f"{rel_analysis}: 账本 {cid}.{field_name} 与原分析 claims[{effect_key}] 不一致"
                            )
                if relation == "supersedes":
                    if set(claim.get("supersedes") or []) != set(targets):
                        errors.append(f"{rel_analysis}: {cid}.supersedes 与 claim_effects 不一致")
                    for target_id in targets:
                        if claims_by_id.get(target_id, {}).get("superseded_by") != cid:
                            errors.append(f"{rel_analysis}: {target_id} 未被 {cid} 正确替代")
            elif relation in ("supports", "duplicate"):
                expected_role = "support" if relation == "supports" else "duplicate"
                for target_id in targets:
                    target = claims_by_id.get(target_id)
                    if target is None:
                        errors.append(f"{rel_analysis}: claim_effects 引用的 {target_id} 不在账本中")
                        continue
                    if not any(
                        s.get("analysis") == rel_analysis and s.get("role") == expected_role
                        for s in target.get("sources", [])
                    ):
                        errors.append(
                            f"{rel_analysis}: {target_id} 的来源中缺少本次分析（{expected_role}）"
                        )

    return len(errors) == before


def validate_repo(root: Path) -> ValidationReport:
    root = Path(root).resolve()
    report = ValidationReport()

    try:
        accounts = load_accounts(root)
    except RepoError as exc:
        report.errors.append(str(exc))
        return report
    accounts_by_slug = {a.slug: a for a in accounts}

    try:
        topics = load_topics(root)
    except RepoError as exc:
        report.errors.append(str(exc))
        return report
    topics_by_slug = {t.slug: t for t in topics}

    _list_account_files(root, accounts_by_slug, report.errors)
    raw_by_rel = _scan_raw_for_validation(root, accounts_by_slug, report.errors)
    raw_by_uid = {r.article_uid: r for r in raw_by_rel.values()}

    analyses_by_rel = _scan_analyses_for_validation(
        root, topics_by_slug, raw_by_rel, report.errors
    )
    analysis_hashes = {
        rel: f"sha256:{sha256_text(read_text(root / rel))}" for rel in analyses_by_rel
    }

    # 账本校验
    ledgers: dict[str, dict[str, Any]] = {}
    for topic in topics:
        ledger_path = root / ledger_rel_path(topic.slug)
        if not ledger_path.exists():
            ledgers[topic.slug] = empty_ledger(topic.slug)
            report.errors.append(
                f"{ledger_rel_path(topic.slug)}: 缺少账本文件（运行 python scripts/repo.py rebuild 可生成空账本）"
            )
            continue
        try:
            ledger = load_ledger(ledger_path, topic.slug)
        except RepoError as exc:
            report.errors.append(str(exc))
            continue
        _validate_ledger(topic, ledger, raw_by_uid, analyses_by_rel, analysis_hashes, report.errors)
        ledgers[topic.slug] = ledger

    # 汇总/索引新鲜度：仅在结构无误时检查，避免错误状态级联
    if not report.errors:
        state = RepoState(
            accounts=accounts,
            topics=topics,
            articles=list(raw_by_rel.values()),
            analyses=list(analyses_by_rel.values()),
            ledgers=ledgers,
        )
        expected = expected_generated_files(root, state)
        for rel, content in sorted(expected.items()):
            path = root / rel
            if not path.exists():
                report.errors.append(f"{rel}: 缺少自动生成文件（运行 python scripts/repo.py rebuild）")
                continue
            if read_text(path) != content:
                report.errors.append(
                    f"{rel}: 内容不是最新的自动生成结果（请运行 python scripts/repo.py rebuild，不要手改生成文件）"
                )

    analyzed_uids = {
        a.meta.get("article_uid") for a in analyses_by_rel.values() if a.meta.get("article_uid")
    }
    total_claims = sum(len(ledger.get("claims", [])) for ledger in ledgers.values())
    report.stats = {
        "accounts": len(accounts),
        "topics": len(topics),
        "articles": len(raw_by_rel),
        "analyzed": len(analyzed_uids),
        "pending": max(0, len(raw_by_rel) - len(analyzed_uids)),
        "analyses": len(analyses_by_rel),
        "claims": total_claims,
    }
    return report
