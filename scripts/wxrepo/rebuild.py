"""扫描仓库状态并重建所有自动生成的索引与专题汇总。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .articles import ArticleRecord, scan_archives
from .errors import RepoError
from .ledger import (
    AnalysisFile,
    ledger_rel_path,
    load_ledger,
    save_ledger,
    scan_analyses,
)
from .registries import Account, Topic, load_accounts, load_topics
from .render import (
    render_account_index,
    render_analysis_dashboard,
    render_topic_readme,
)
from .utils import write_if_changed


@dataclass
class RepoState:
    accounts: list[Account]
    topics: list[Topic]
    articles: list[ArticleRecord]
    analyses: list[AnalysisFile]
    ledgers: dict[str, dict[str, Any]]

    @property
    def accounts_by_slug(self) -> dict[str, Account]:
        return {a.slug: a for a in self.accounts}

    @property
    def topics_by_slug(self) -> dict[str, Topic]:
        return {t.slug: t for t in self.topics}

    @property
    def analyses_by_uid(self) -> dict[str, AnalysisFile]:
        return {a.meta["article_uid"]: a for a in self.analyses}


def load_state(root: Path) -> RepoState:
    """严格读取当前仓库状态；结构不一致时抛出 RepoError。"""
    root = Path(root).resolve()
    accounts = load_accounts(root)
    topics = load_topics(root)
    articles = scan_archives(root, accounts)
    analyses = scan_analyses(root)
    topics_by_slug = {t.slug: t for t in topics}

    seen_uid: dict[str, str] = {}
    for analysis in analyses:
        if analysis.topic not in topics_by_slug:
            raise RepoError(
                f"{analysis.rel_path}: 所在专题目录 {analysis.topic} 未在 taxonomy/topics.yaml 登记"
            )
        if analysis.meta.get("topic") != analysis.topic:
            raise RepoError(
                f"{analysis.rel_path}: front matter topic={analysis.meta.get('topic')!r} "
                f"与所在专题目录 {analysis.topic} 不一致"
            )
        uid = analysis.meta.get("article_uid")
        if uid in seen_uid:
            raise RepoError(
                f"同一文章存在多个分析文件：{seen_uid[uid]} 与 {analysis.rel_path}"
            )
        if isinstance(uid, str):
            seen_uid[uid] = analysis.rel_path

    ledgers = {
        topic.slug: load_ledger(root / ledger_rel_path(topic.slug), topic.slug)
        for topic in topics
    }
    return RepoState(
        accounts=accounts,
        topics=topics,
        articles=articles,
        analyses=analyses,
        ledgers=ledgers,
    )


def expected_generated_files(root: Path, state: RepoState) -> dict[str, str]:
    """计算所有自动生成文件的期望内容：仓库相对路径 -> 文本。"""
    accounts_by_slug = state.accounts_by_slug
    topics_by_slug = state.topics_by_slug
    analyses_by_uid = state.analyses_by_uid
    expected: dict[str, str] = {}

    for account in state.accounts:
        account_articles = [r for r in state.articles if r.account == account.slug]
        expected[f"accounts/{account.slug}/INDEX.md"] = render_account_index(
            account, account_articles, analyses_by_uid, topics_by_slug
        )

    for topic in state.topics:
        topic_analyses = [a for a in state.analyses if a.topic == topic.slug]
        expected[f"analysis/topics/{topic.slug}/README.md"] = render_topic_readme(
            topic,
            state.ledgers.get(topic.slug, {"claims": [], "changelog": [], "updated_at": None}),
            topic_analyses,
            accounts_by_slug,
        )

    expected["analysis/README.md"] = render_analysis_dashboard(
        state.topics, state.ledgers, state.analyses
    )
    return expected


def rebuild(root: Path) -> list[str]:
    """重建账号索引、专题汇总和总览；返回发生变化的仓库相对路径列表。"""
    root = Path(root).resolve()
    state = load_state(root)
    changed: list[str] = []

    for topic in state.topics:
        ledger_path = root / ledger_rel_path(topic.slug)
        if not ledger_path.exists():
            save_ledger(ledger_path, state.ledgers[topic.slug])
            changed.append(ledger_rel_path(topic.slug))

    expected = expected_generated_files(root, state)
    for rel, content in expected.items():
        if write_if_changed(root / rel, content):
            changed.append(rel)
    return sorted(changed)
