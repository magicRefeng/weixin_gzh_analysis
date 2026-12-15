"""公众号与专题注册表的读写与校验。"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

from .errors import RepoError
from .utils import (
    SLUG_RE,
    dump_yaml,
    load_yaml_text,
    normalize_timestamp,
    read_text,
    write_text,
)

ACCOUNTS_START = "<!-- ACCOUNTS:START -->"
ACCOUNTS_END = "<!-- ACCOUNTS:END -->"
ACCOUNT_COLUMNS = ["slug", "公众号", "微信号", "状态", "跟踪重点", "建议频率", "备注"]
ACCOUNT_STATUSES = {"active", "paused", "archived"}
TOPIC_STATUSES = {"active", "archived"}

TOPICS_HEADER = """# 专题注册表：slug 是目录名与账本主键，title 是展示名。
# 新专题可由 ingest 自动登记；自动任务会在提交摘要/任务报告中标注，供人工复核 slug 与边界。
# aliases 用于识别同义说法，避免为同一主题重复建专题；keywords 仅作检索辅助，不作为唯一判据。
# 本文件由脚本与人工共同维护；脚本重写时会保留以上三行注释。
"""


@dataclass
class Account:
    slug: str
    name: str
    wechat_id: str = ""
    status: str = "active"
    focus: str = ""
    cadence: str = ""
    notes: str = ""

    def to_cells(self) -> list[str]:
        return [self.slug, self.name, self.wechat_id, self.status, self.focus, self.cadence, self.notes]


@dataclass
class Topic:
    slug: str
    title: str
    description: str
    aliases: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    status: str = "active"
    created_at: str = ""
    created_by: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "slug": self.slug,
            "title": self.title,
            "description": self.description,
            "aliases": list(self.aliases),
            "keywords": list(self.keywords),
            "status": self.status,
            "created_at": self.created_at,
            "created_by": self.created_by,
        }


def normalize_label(value: str) -> str:
    """用于标题/别名冲突判定的规范化标签（NFKC + 折叠空白 + casefold）。"""
    text = unicodedata.normalize("NFKC", str(value)).strip()
    text = re.sub(r"\s+", " ", text)
    return text.casefold()


def _contains_forbidden(value: str) -> bool:
    return "|" in value or "\n" in value or "\r" in value


# ---------------------------------------------------------------------------
# accounts.md
# ---------------------------------------------------------------------------


def _split_account_row(line: str, source: str) -> list[str]:
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        raise RepoError(f"{source} 的账号表行格式错误：{line!r}")
    inner = stripped[1:-1]
    if "\\|" in inner:
        raise RepoError(f"{source} 的账号表不支持转义竖线：{line!r}")
    cells = [cell.strip() for cell in inner.split("|")]
    if len(cells) != len(ACCOUNT_COLUMNS):
        raise RepoError(
            f"{source} 的账号表应有 {len(ACCOUNT_COLUMNS)} 列，实际 {len(cells)} 列：{line!r}"
        )
    return cells


def _clean_cell(cells: list[str]) -> list[str]:
    return ["" if cell == "—" else cell for cell in cells]


def parse_accounts_text(text: str, source: str = "accounts.md") -> list[Account]:
    start = text.find(ACCOUNTS_START)
    end = text.find(ACCOUNTS_END)
    if start == -1 or end == -1 or end < start:
        raise RepoError(f"{source} 缺少 {ACCOUNTS_START} / {ACCOUNTS_END} 标记")
    block = text[start + len(ACCOUNTS_START) : end]
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    if len(lines) < 2:
        raise RepoError(f"{source} 的账号表缺少表头或分隔行")
    header = _clean_cell(_split_account_row(lines[0], source))
    if header != ACCOUNT_COLUMNS:
        raise RepoError(f"{source} 的账号表表头必须为：{ACCOUNT_COLUMNS}")
    separator = _split_account_row(lines[1], source)
    if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in separator):
        raise RepoError(f"{source} 的账号表第二行必须是 Markdown 表格分隔行")

    accounts: list[Account] = []
    for line in lines[2:]:
        cells = _clean_cell(_split_account_row(line, source))
        accounts.append(
            Account(
                slug=cells[0],
                name=cells[1],
                wechat_id=cells[2],
                status=cells[3],
                focus=cells[4],
                cadence=cells[5],
                notes=cells[6],
            )
        )
    validate_accounts(accounts, source=source)
    return accounts


def validate_accounts(accounts: list[Account], source: str = "accounts.md") -> None:
    seen_slugs: dict[str, str] = {}
    seen_names: dict[str, str] = {}
    for account in accounts:
        where = f"{source} 账号 {account.slug or '<空>'}"
        if not SLUG_RE.fullmatch(account.slug or ""):
            raise RepoError(
                f"{where} 的 slug 不合法（仅允许小写字母、数字和单个连字符，如 tencent-tech）"
            )
        if account.slug in seen_slugs:
            raise RepoError(f"{source} 中 slug 重复：{account.slug}")
        seen_slugs[account.slug] = account.name
        if not account.name.strip():
            raise RepoError(f"{where} 缺少公众号名称")
        if _contains_forbidden(account.name):
            raise RepoError(f"{where} 的名称不能包含竖线或换行")
        label = normalize_label(account.name)
        if label in seen_names:
            raise RepoError(f"{source} 中公众号名称重复：{account.name}")
        seen_names[label] = account.slug
        if account.status not in ACCOUNT_STATUSES:
            raise RepoError(f"{where} 的 status 必须是 {sorted(ACCOUNT_STATUSES)} 之一")
        for field_name in ("wechat_id", "focus", "cadence", "notes"):
            value = getattr(account, field_name)
            if _contains_forbidden(value):
                raise RepoError(f"{where} 的 {field_name} 不能包含竖线或换行")


def load_accounts(root: Path) -> list[Account]:
    path = root / "accounts.md"
    if not path.exists():
        raise RepoError(f"未找到公众号清单：{path}")
    return parse_accounts_text(read_text(path), source="accounts.md")


def _render_accounts_table(accounts: list[Account]) -> str:
    lines = [
        "| " + " | ".join(ACCOUNT_COLUMNS) + " |",
        "| " + " | ".join(["---"] * len(ACCOUNT_COLUMNS)) + " |",
    ]
    for account in accounts:
        cells = [cell if cell else "—" for cell in account.to_cells()]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def save_accounts(root: Path, accounts: list[Account]) -> None:
    validate_accounts(accounts)
    path = root / "accounts.md"
    text = read_text(path)
    start = text.find(ACCOUNTS_START)
    end = text.find(ACCOUNTS_END)
    if start == -1 or end == -1 or end < start:
        raise RepoError(f"accounts.md 缺少 {ACCOUNTS_START} / {ACCOUNTS_END} 标记")
    table = _render_accounts_table(accounts)
    updated = text[: start + len(ACCOUNTS_START)] + "\n" + table + "\n" + text[end:]
    write_text(path, updated)


def add_account(
    root: Path,
    *,
    slug: str,
    name: str,
    wechat_id: str = "待核实",
    status: str = "active",
    focus: str = "",
    cadence: str = "weekly",
    notes: str = "",
) -> Account:
    accounts = load_accounts(root)
    account = Account(
        slug=slug.strip(),
        name=name.strip(),
        wechat_id=wechat_id.strip() or "待核实",
        status=status.strip(),
        focus=focus.strip(),
        cadence=cadence.strip(),
        notes=notes.strip(),
    )
    validate_accounts(accounts + [account], source="accounts.md")
    save_accounts(root, accounts + [account])
    return account


# ---------------------------------------------------------------------------
# taxonomy/topics.yaml
# ---------------------------------------------------------------------------


def _string_list(value: Any, field_name: str, where: str) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        raise RepoError(f"{where} 的 {field_name} 必须是字符串列表")
    result: list[str] = []
    seen: set[str] = set()
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise RepoError(f"{where} 的 {field_name} 含空值或非字符串")
        cleaned = item.strip()
        label = normalize_label(cleaned)
        if label in seen:
            continue
        seen.add(label)
        result.append(cleaned)
    return result


def validate_topics(topics: list[Topic], source: str = "taxonomy/topics.yaml") -> None:
    labels: dict[str, str] = {}
    slugs: set[str] = set()

    def claim_label(label: str, owner: str, what: str) -> None:
        key = normalize_label(label)
        if key in labels and labels[key] != owner:
            raise RepoError(
                f"{source} 中专题 {owner} 的{what}“{label}”与专题 {labels[key]} 冲突；"
                "同一说法只能归属一个专题，请合并专题或调整别名"
            )
        if key in labels and labels[key] == owner:
            return
        labels[key] = owner

    for topic in topics:
        where = f"{source} 专题 {topic.slug or '<空>'}"
        if not SLUG_RE.fullmatch(topic.slug or ""):
            raise RepoError(f"{where} 的 slug 不合法（仅允许小写字母、数字和单个连字符）")
        if topic.slug in slugs:
            raise RepoError(f"{source} 中专题 slug 重复：{topic.slug}")
        slugs.add(topic.slug)
        if not topic.title.strip():
            raise RepoError(f"{where} 缺少 title")
        if not topic.description.strip():
            raise RepoError(f"{where} 缺少 description")
        if topic.status not in TOPIC_STATUSES:
            raise RepoError(f"{where} 的 status 必须是 {sorted(TOPIC_STATUSES)} 之一")
        if _contains_forbidden(topic.title) or _contains_forbidden(topic.description):
            raise RepoError(f"{where} 的 title / description 不能包含竖线或换行")
        if topic.created_at:
            try:
                normalize_timestamp(topic.created_at, f"{where}.created_at", allow_date_only=True)
            except RepoError as exc:
                raise RepoError(str(exc)) from exc
        claim_label(topic.slug, topic.slug, "slug")
        claim_label(topic.title, topic.slug, "title")
        for alias in topic.aliases:
            if _contains_forbidden(alias):
                raise RepoError(f"{where} 的别名不能包含竖线或换行")
            claim_label(alias, topic.slug, "别名")


def load_topics(root: Path) -> list[Topic]:
    path = root / "taxonomy" / "topics.yaml"
    if not path.exists():
        raise RepoError(f"未找到专题注册表：{path}")
    data = load_yaml_text(read_text(path), "taxonomy/topics.yaml")
    if not isinstance(data, dict):
        raise RepoError("taxonomy/topics.yaml 顶层必须是映射")
    if data.get("schema_version") != 1:
        raise RepoError("taxonomy/topics.yaml 的 schema_version 必须为 1")
    raw_topics = data.get("topics")
    if raw_topics is None:
        raw_topics = []
    if not isinstance(raw_topics, list):
        raise RepoError("taxonomy/topics.yaml 的 topics 必须是列表")

    topics: list[Topic] = []
    for index, item in enumerate(raw_topics, start=1):
        where = f"taxonomy/topics.yaml 第 {index} 个专题"
        if not isinstance(item, dict):
            raise RepoError(f"{where} 必须是映射")
        slug = item.get("slug")
        title = item.get("title")
        description = item.get("description")
        for name, value in (("slug", slug), ("title", title), ("description", description)):
            if not isinstance(value, str) or not value.strip():
                raise RepoError(f"{where} 缺少字符串字段 {name}")
        created_at = item.get("created_at") or ""
        if isinstance(created_at, (date, datetime)):
            created_at = normalize_timestamp(created_at, f"{where}.created_at")
        if not isinstance(created_at, str):
            raise RepoError(f"{where} 的 created_at 必须是日期字符串")
        created_by = item.get("created_by") or ""
        if not isinstance(created_by, str):
            raise RepoError(f"{where} 的 created_by 必须是字符串")
        topics.append(
            Topic(
                slug=slug.strip(),
                title=title.strip(),
                description=" ".join(description.split()),
                aliases=_string_list(item.get("aliases"), "aliases", where),
                keywords=_string_list(item.get("keywords"), "keywords", where),
                status=str(item.get("status") or "active"),
                created_at=created_at,
                created_by=created_by,
            )
        )
    validate_topics(topics)
    return topics


def topics_to_dict(topics: list[Topic]) -> dict[str, Any]:
    return {"schema_version": 1, "topics": [topic.to_dict() for topic in topics]}


def save_topics(root: Path, topics: list[Topic]) -> None:
    validate_topics(topics)
    path = root / "taxonomy" / "topics.yaml"
    write_text(path, TOPICS_HEADER + dump_yaml(topics_to_dict(topics)))


def find_topic(topics: list[Topic], slug: str) -> Topic | None:
    for topic in topics:
        if topic.slug == slug:
            return topic
    return None


def suggest_topic_slug(topics: list[Topic], hint: str) -> str | None:
    key = normalize_label(hint)
    for topic in topics:
        candidates = [topic.slug, topic.title, *topic.aliases]
        if any(normalize_label(candidate) == key for candidate in candidates):
            return topic.slug
    return None


def make_new_topic(
    *,
    slug: str,
    title: str,
    description: str,
    aliases: list[str] | None,
    keywords: list[str] | None,
    created_at: str,
    created_by: str,
) -> Topic:
    return Topic(
        slug=slug.strip(),
        title=title.strip(),
        description=" ".join(description.split()),
        aliases=_string_list(aliases, "topic_aliases", f"新专题 {slug}"),
        keywords=_string_list(keywords, "topic_keywords", f"新专题 {slug}"),
        status="active",
        created_at=created_at,
        created_by=created_by,
    )
