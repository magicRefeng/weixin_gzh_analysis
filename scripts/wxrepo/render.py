"""由注册表、账本与分析元数据生成索引和专题汇总 Markdown。"""

from __future__ import annotations

from typing import Any

from .articles import ArticleRecord
from .ledger import (
    CLAIM_KIND_LABELS,
    CONFIDENCE_LABELS,
    AnalysisFile,
    format_effects,
)
from .registries import Account, Topic
from .utils import CLAIM_ID_RE, md_cell, rel_link

AUTO_GEN_NOTE = (
    "<!-- AUTO-GENERATED: 由 scripts/repo.py rebuild 生成，请勿手工编辑；"
    "更新方式见 docs/workflow.md。 -->"
)


def human_dt(value: str | None) -> str:
    if not value:
        return "—"
    return value[:16].replace("T", " ")


def claim_sort_key(claim_id: str) -> tuple[int, str]:
    if CLAIM_ID_RE.fullmatch(claim_id):
        return (int(claim_id.split("-", 1)[1]), claim_id)
    return (10**9, claim_id)


def conflict_pairs(ledger: dict[str, Any]) -> list[tuple[str, str]]:
    claims = {c["id"]: c for c in ledger.get("claims", [])}
    pairs: set[tuple[str, str]] = set()
    for claim in claims.values():
        if claim.get("superseded_by"):
            continue
        for other_id in claim.get("conflicts_with") or []:
            other = claims.get(other_id)
            if other is None or other.get("superseded_by"):
                continue
            if other_id == claim["id"]:
                continue
            a, b = sorted([claim["id"], other_id], key=claim_sort_key)
            pairs.add((a, b))
    return sorted(pairs, key=lambda pair: (claim_sort_key(pair[0]), claim_sort_key(pair[1])))


def ledger_counts(ledger: dict[str, Any]) -> dict[str, int]:
    claims = ledger.get("claims", [])
    return {
        "active": sum(1 for c in claims if c.get("status") == "active" and not c.get("superseded_by") and not c.get("conflicts_with")),
        "disputed": sum(1 for c in claims if not c.get("superseded_by") and c.get("conflicts_with")),
        "superseded": sum(1 for c in claims if c.get("superseded_by")),
        "pairs": len(conflict_pairs(ledger)),
        "total": len(claims),
    }


def _account_name(accounts_by_slug: dict[str, Account], slug: str) -> str:
    account = accounts_by_slug.get(slug)
    return account.name if account else slug


SOURCE_KIND_LABELS = {"wechat": "微信", "official": "官网", "mirror": "镜像"}
SOURCE_KIND_SUFFIXES = {"wechat": "", "official": "（官网）", "mirror": "（镜像）"}


def _source_kind_label(kind: Any) -> str:
    return SOURCE_KIND_LABELS.get(str(kind or "wechat"), str(kind))


def _source_kind_suffix(kind: Any) -> str:
    return SOURCE_KIND_SUFFIXES.get(str(kind or "wechat"), "")


def _claim_sources(claim: dict[str, Any]) -> list[dict[str, Any]]:
    return sorted(
        claim.get("sources", []),
        key=lambda s: (
            s.get("published_at") or "",
            s.get("account") or "",
            s.get("role") or "",
            s.get("article_uid") or "",
        ),
    )


def fmt_sources(
    claim: dict[str, Any],
    from_file: str,
    accounts_by_slug: dict[str, Account],
    *,
    include_duplicates: bool = False,
) -> str:
    parts: list[str] = []
    for source in _claim_sources(claim):
        role = source.get("role")
        if role == "duplicate" and not include_duplicates:
            continue
        name = _account_name(accounts_by_slug, source["account"])
        date = (source.get("published_at") or "")[:10]
        tag = "·佐证" if role == "support" else ("·重复" if role == "duplicate" else "")
        suffix = _source_kind_suffix(source.get("source_kind"))
        link = rel_link(from_file, source["article"])
        parts.append(f"[{name} {date}{tag}{suffix}]({link})")
    return "<br>".join(parts) if parts else "—"


def _history_note(claim: dict[str, Any], event: str, related_claim: str) -> tuple[str, dict[str, Any] | None]:
    for entry in reversed(claim.get("history", [])):
        if (
            entry.get("event") == event
            and entry.get("related_claim") == related_claim
        ):
            return entry.get("note") or "", entry
    return "", None


def _analysis_link(
    analysis_rel: str,
    from_file: str,
    analyses_by_rel: dict[str, AnalysisFile],
    accounts_by_slug: dict[str, Account],
) -> str:
    analysis = analyses_by_rel.get(analysis_rel)
    if analysis is None:
        return "分析文件"
    meta = analysis.meta
    account = _account_name(accounts_by_slug, meta.get("account", ""))
    date = (meta.get("published_at") or "")[:10]
    return f"[{account} {date} 分析]({rel_link(from_file, analysis_rel)})"


def _render_claim_table(
    claims: list[dict[str, Any]],
    *,
    name_column: str,
    from_file: str,
    accounts_by_slug: dict[str, Account],
) -> list[str]:
    lines = [
        f"| ID | 类型 | {name_column} | 置信度 | 适用范围 | 来源 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for claim in claims:
        scope = claim.get("scope") or "未限定"
        lines.append(
            "| {id} | {kind} | {statement} | {confidence} | {scope} | {sources} |".format(
                id=claim["id"],
                kind=CLAIM_KIND_LABELS.get(claim["kind"], claim["kind"]),
                statement=md_cell(claim["statement"]),
                confidence=CONFIDENCE_LABELS.get(claim["confidence"], claim["confidence"]),
                scope=md_cell(scope),
                sources=fmt_sources(claim, from_file, accounts_by_slug),
            )
        )
    return lines


def render_topic_readme(
    topic: Topic,
    ledger: dict[str, Any],
    analyses: list[AnalysisFile],
    accounts_by_slug: dict[str, Account],
) -> str:
    from_file = f"analysis/topics/{topic.slug}/README.md"
    analyses_sorted = sorted(
        analyses,
        key=lambda a: (a.meta.get("published_at") or "", a.meta.get("article_uid") or ""),
        reverse=True,
    )
    analyses_by_rel = {a.rel_path: a for a in analyses}
    accounts = {a.meta.get("account") for a in analyses if a.meta.get("account")}
    counts = ledger_counts(ledger)
    claims = ledger.get("claims", [])
    claims_by_id = {c["id"]: c for c in claims}

    updated_text = human_dt(ledger.get("updated_at")) if ledger.get("updated_at") else "尚未入库分析"
    lines: list[str] = [
        AUTO_GEN_NOTE,
        f"# {topic.title} · 专题学习汇总",
        "",
        f"> 最后更新：{updated_text} ｜ 分析文章：{len(analyses_sorted)} 篇 ｜ 来源公众号：{len(accounts)} 个 "
        f"｜ 有效条目：{counts['active']} 条 ｜ 已替代：{counts['superseded']} 条 ｜ 争议：{counts['pairs']} 组",
        ">",
        f"> 专题说明：{topic.description}",
    ]
    if topic.keywords:
        lines.append(f"> 检索关键词：{'、'.join(topic.keywords)}")
    lines.append("")

    # 1. 核心观点与关键结论
    core = sorted(
        [c for c in claims if c.get("status") == "active" and c["kind"] in ("viewpoint", "conclusion", "practice")],
        key=lambda c: claim_sort_key(c["id"]),
    )
    info = sorted(
        [c for c in claims if c.get("status") == "active" and c["kind"] in ("fact", "data")],
        key=lambda c: claim_sort_key(c["id"]),
    )
    lines += ["## 1. 核心观点与关键结论", ""]
    if core:
        lines.append("> 仅展示当前有效（active）的观点、结论与实践；置信度与适用范围用于判断可迁移性。")
        lines.append("")
        lines += _render_claim_table(
            core, name_column="结论 / 观点", from_file=from_file, accounts_by_slug=accounts_by_slug
        )
    else:
        lines.append("暂无有效观点或结论。向 `inbox/` 提交第一篇分析并运行 `ingest` 后自动生成。")
    lines.append("")

    # 2. 重要事实与数据
    lines += ["## 2. 重要事实与数据", ""]
    if info:
        lines += _render_claim_table(
            info, name_column="事实 / 数据", from_file=from_file, accounts_by_slug=accounts_by_slug
        )
    else:
        lines.append("暂无有效事实或数据。")
    lines.append("")

    # 3. 争议与冲突
    pairs = conflict_pairs(ledger)
    lines += ["## 3. 争议与冲突（未决）", ""]
    if not pairs:
        lines.append("当前无未决冲突。")
        lines.append("")
    else:
        lines.append("> 存在冲突的条目不计入“有效条目”，需由后续文章替代或人工复核裁决；不要直接删除冲突一方。")
        lines.append("")
        for index, (a_id, b_id) in enumerate(pairs, start=1):
            a = claims_by_id[a_id]
            b = claims_by_id[b_id]
            lines.append(f"### CF-{index:02d} · {a_id} ↔ {b_id}（未决）")
            for claim in (a, b):
                lines.append(
                    f"- **{claim['id']}｜{CLAIM_KIND_LABELS.get(claim['kind'], claim['kind'])}"
                    f"｜置信度：{CONFIDENCE_LABELS.get(claim['confidence'], claim['confidence'])}**："
                    f"{claim['statement']}"
                )
                lines.append(
                    f"  - 来源：{fmt_sources(claim, from_file, accounts_by_slug)}"
                )
            note, _entry = _history_note(a, "disputed", b_id)
            if not note:
                note, _entry = _history_note(b, "disputed", a_id)
            lines.append(f"- **分歧点**：{note or '两篇文章结论不一致，尚未定论，待后续证据裁决。'}")
            lines.append("")

    # 4. 已过时 / 被替代
    superseded = sorted(
        [c for c in claims if c.get("superseded_by")],
        key=lambda c: claim_sort_key(c["id"]),
    )
    lines += ["## 4. 已过时 / 被替代", ""]
    if not superseded:
        lines.append("暂无被替代或判定过时的结论。")
        lines.append("")
    else:
        lines.append("> 这些结论不再计入当前判断，仅保留用于追溯；新结论若后来也被替代，这里显示最终结论链。")
        lines.append("")
        lines.append("| 原结论 | 替代为 | 原来源 | 依据与时间 |")
        lines.append("| --- | --- | --- | --- |")
        for claim in superseded:
            chain: list[str] = []
            current_id: str | None = claim["id"]
            guard = 0
            while current_id and guard < 50:
                guard += 1
                chain.append(current_id)
                nxt = claims_by_id.get(current_id, {}).get("superseded_by")
                if not nxt or nxt in chain:
                    break
                current_id = nxt
            final_claim = claims_by_id.get(chain[-1])
            if final_claim and final_claim.get("superseded_by"):
                final_label = "未终结"
            elif final_claim and final_claim.get("conflicts_with"):
                final_label = "争议中"
            else:
                final_label = "当前有效"
            replacement = " → ".join(chain[1:]) if len(chain) > 1 else str(claim.get("superseded_by"))
            replacement_text = (
                f"**{replacement}**（{final_label}）：{final_claim['statement'] if final_claim else ''}"
            )
            note, entry = _history_note(claim, "superseded", claim["superseded_by"])
            if entry is not None:
                link = _analysis_link(entry["analysis"], from_file, analyses_by_rel, accounts_by_slug)
                basis = f"{link}（{human_dt(entry.get('at'))}）" + (f"：{note}" if note else "")
            else:
                basis = "—"
            lines.append(
                "| {old} | {new} | {sources} | {basis} |".format(
                    old=md_cell(f"{claim['id']} · {CLAIM_KIND_LABELS.get(claim['kind'], claim['kind'])}：{claim['statement']}"),
                    new=md_cell(replacement_text),
                    sources=fmt_sources(claim, from_file, accounts_by_slug),
                    basis=md_cell(basis),
                )
            )
        lines.append("")

    # 5. 专题文章分析清单
    lines += ["## 5. 专题文章分析清单", ""]
    if not analyses_sorted:
        lines.append("暂无分析文章。")
        lines.append("")
    else:
        lines.append("| 发布日期 | 公众号 | 来源 | 文章 | 分析文件 | 本次账本变化 |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for analysis in analyses_sorted:
            meta = analysis.meta
            raw_rel = meta.get("article_path") or ""
            raw_link = rel_link(from_file, raw_rel) if raw_rel else ""
            title = meta.get("article_title") or raw_rel
            acct = _account_name(accounts_by_slug, meta.get("account", ""))
            src_label = _source_kind_label(meta.get("source_kind"))
            effects = format_effects(meta.get("claim_effects") or [])
            lines.append(
                "| {date} | {account} | {src} | [{title}]({raw_link}) | [{analysis_label}]({analysis_link}) | {effects} |".format(
                    date=(meta.get("published_at") or "")[:10],
                    account=md_cell(acct),
                    src=md_cell(src_label),
                    title=md_cell(title),
                    raw_link=raw_link,
                    analysis_label=md_cell(f"分析 · {meta.get('analyzer') or '未署名'}"),
                    analysis_link=rel_link(from_file, analysis.rel_path),
                    effects=md_cell(effects),
                )
            )
        lines.append("")

    # 6. 维护记录
    changelog = list(reversed(ledger.get("changelog", [])))[:12]
    lines += ["## 6. 维护记录（最近 12 次）", ""]
    if not changelog:
        lines.append("暂无维护记录。")
        lines.append("")
    else:
        lines.append("> 完整账本与全部变更记录见 [`claims.yaml`](claims.yaml)。")
        lines.append("")
        lines.append("| 入库时间 | 文章 | 变化 |")
        lines.append("| --- | --- | --- |")
        for entry in changelog:
            article_rel = entry.get("article") or ""
            analysis_rel = entry.get("analysis") or ""
            title = entry.get("title") or article_rel
            article_label = md_cell(title)
            if article_rel:
                article_cell = f"[{article_label}]({rel_link(from_file, article_rel)})"
            else:
                article_cell = article_label
            if analysis_rel:
                article_cell += f"（[分析]({rel_link(from_file, analysis_rel)})）"
            lines.append(
                f"| {human_dt(entry.get('at'))} | {article_cell} | {md_cell(format_effects(entry.get('effects') or []))} |"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_analysis_dashboard(
    topics: list[Topic],
    ledgers: dict[str, dict[str, Any]],
    analyses: list[AnalysisFile],
) -> str:
    lines = [
        AUTO_GEN_NOTE,
        "# 专题分析总览",
        "",
        "> 本页是跨专题的学习入口：先看专题汇总中的当前结论，再沿来源链接回到原文与分析。",
        "",
    ]
    updated_values = [
        ledger.get("updated_at") for ledger in ledgers.values() if ledger.get("updated_at")
    ]
    lines.append(f"> 最后更新：{human_dt(max(updated_values)) if updated_values else '尚未入库分析'}")
    lines.append("")

    lines += ["## 专题导航", ""]
    if not topics:
        lines.append("暂无专题。请先在 `taxonomy/topics.yaml` 中登记专题。")
        lines.append("")
    else:
        lines.append("| 专题 | 定位 | 分析文章 | 有效条目 | 争议组 | 已替代 | 最近更新 |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for topic in topics:
            ledger = ledgers.get(topic.slug) or {"claims": [], "changelog": [], "updated_at": None}
            counts = ledger_counts(ledger)
            topic_analyses = [a for a in analyses if a.topic == topic.slug]
            lines.append(
                f"| [{md_cell(topic.title)}](topics/{topic.slug}/README.md) | {md_cell(topic.description)} "
                f"| {len(topic_analyses)} | {counts['active']} | {counts['pairs']} | {counts['superseded']} "
                f"| {human_dt(ledger.get('updated_at'))} |"
            )
        lines.append("")

    lines += [
        "## 使用说明",
        "",
        "- **找结论**：进入对应专题的 `README.md`，查看核心观点、关键结论、事实数据与已替代结论。",
        "- **看证据**：专题汇总中的来源链接直达 `accounts/<slug>/articles/` 的原文归档；每篇文章的分析文件位于 `analysis/topics/<topic>/analyses/YYYY-MM/`。",
        "- **按公众号浏览**：进入 `accounts/<slug>/INDEX.md`，查看该账号全部文章及其专题归属。",
        "- **机器读取**：每个专题的 `claims.yaml` 是结论账本，保存完整证据、来源、替代链、冲突关系与变更日志。",
        "- **贡献内容**：按 [`docs/workflow.md`](../docs/workflow.md) 将新文章放入 `inbox/` 并运行 `python scripts/repo.py ingest`。",
        "",
    ]
    return "\n".join(lines).rstrip() + "\n"


def render_account_index(
    account: Account,
    articles: list[ArticleRecord],
    analyses_by_uid: dict[str, AnalysisFile],
    topics_by_slug: dict[str, Topic],
) -> str:
    from_file = f"accounts/{account.slug}/INDEX.md"
    articles_sorted = sorted(
        articles,
        key=lambda r: (r.published_at, r.title, r.article_uid),
        reverse=True,
    )
    analyzed = sum(1 for r in articles_sorted if r.article_uid in analyses_by_uid)
    pending = len(articles_sorted) - analyzed

    lines = [
        AUTO_GEN_NOTE,
        f"# {account.name} · 文章归档索引",
        "",
        f"- **公众号**：{account.name}（`{account.slug}`）",
        f"- **微信号**：{account.wechat_id or '待核实'}",
        f"- **跟踪状态**：`{account.status}` ｜ **建议频率**：{account.cadence or '—'}",
        f"- **跟踪重点**：{account.focus or '—'}",
        f"- **归档统计**：共 {len(articles_sorted)} 篇 ｜ 已分析 {analyzed} 篇 ｜ 待分析 {pending} 篇",
    ]
    if account.notes:
        lines.append(f"- **备注**：{account.notes}")
    lines += ["", "## 文章列表", ""]

    if not articles_sorted:
        lines.append("暂无归档文章。将原文放入 `inbox/<account-slug>/` 并运行 ingest 后自动生成。")
        lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    lines += [
        "| 发布日期 | 文章来源 | 文章标题 | 专题与分析 | 状态 | 入库时间 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for record in articles_sorted:
        raw_link = rel_link(from_file, record.rel_path)
        analysis = analyses_by_uid.get(record.article_uid)
        if analysis is not None:
            topic = topics_by_slug.get(analysis.topic)
            topic_title = topic.title if topic else analysis.topic
            topic_link = rel_link(from_file, f"analysis/topics/{analysis.topic}/README.md")
            analysis_link = rel_link(from_file, analysis.rel_path)
            topic_cell = f"[{md_cell(topic_title)}]({topic_link})<br>[分析文件]({analysis_link})"
            status = "已分析"
        else:
            topic_cell = "—"
            status = "待分析"
        lines.append(
            f"| {record.published_date} | {_source_kind_label(record.source_kind)} | [{md_cell(record.title)}]({raw_link}) | {topic_cell} | {status} | {human_dt(record.archived_at)} |"
        )
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"
