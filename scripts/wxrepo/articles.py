"""文章原文记录的构造、校验与扫描。"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from .errors import RepoError
from .registries import Account
from .utils import (
    format_dt,
    normalize_body,
    normalize_timestamp,
    normalize_source_kind,
    normalize_url,
    now_shanghai,
    parse_datetime,
    read_text,
    sha256_text,
    short_hash,
    slugify_title,
    split_front_matter,
    validate_source_url,
)

UID_RE = re.compile(r"^[a-z0-9-]+:\d{4}-\d{2}-\d{2}:[0-9a-f]{8}$")
CONTENT_HASH_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


@dataclass
class ArticleRecord:
    rel_path: str
    filename: str
    article_uid: str
    account: str
    title: str
    source_url: str
    source_kind: str
    published_at: str
    published_date: str
    month: str
    collected_at: str
    archived_at: str
    author: str
    digest: str
    content_hash: str
    short_hash: str
    title_slug: str
    repost_of: str | None
    body: str

    def to_front_matter(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "article_uid": self.article_uid,
            "account": self.account,
            "title": self.title,
            "source_url": self.source_url,
            **({"source_kind": self.source_kind} if self.source_kind != "wechat" else {}),
            "published_at": self.published_at,
            "collected_at": self.collected_at,
            "archived_at": self.archived_at,
            "author": self.author,
            "digest": self.digest,
            "content_hash": self.content_hash,
            "short_hash": self.short_hash,
            "repost_of": self.repost_of,
        }


def build_article_record(
    front: dict[str, Any],
    body: str,
    accounts: dict[str, Account] | list[Account],
    *,
    now: datetime | None = None,
    archived_at: Any = None,
    source: str = "<raw>",
) -> ArticleRecord:
    """由 front matter 与正文推导规范字段与归档路径；不写盘。"""
    acct_map = accounts if isinstance(accounts, dict) else {a.slug: a for a in accounts}
    if front.get("schema_version") != 1:
        raise RepoError(f"{source}: schema_version 必须为 1")

    account = front.get("account")
    if not isinstance(account, str) or not account.strip():
        raise RepoError(f"{source}: 缺少 account")
    account = account.strip()
    if account not in acct_map:
        raise RepoError(
            f"{source}: 公众号 {account!r} 不在 accounts.md 中；请先运行 add-account 登记"
        )

    title = front.get("title")
    if not isinstance(title, str) or not title.strip():
        raise RepoError(f"{source}: 缺少 title")
    title = title.strip()
    if "\n" in title or "\r" in title:
        raise RepoError(f"{source}: title 不能换行")
    if len(title) > 200:
        raise RepoError(f"{source}: title 过长（最多 200 字符）")

    source_url_raw = front.get("source_url")
    if not isinstance(source_url_raw, str) or not source_url_raw.strip():
        raise RepoError(f"{source}: 缺少 source_url")
    source_url = normalize_url(source_url_raw)
    source_kind = normalize_source_kind(front.get("source_kind"), f"{source}: source_kind")
    validate_source_url(source_url, source_kind)

    if not front.get("published_at"):
        raise RepoError(f"{source}: 缺少 published_at")
    pub_dt = parse_datetime(front.get("published_at"), f"{source}: published_at", allow_date_only=True)
    pub_iso = format_dt(pub_dt)
    pub_date = pub_dt.strftime("%Y-%m-%d")
    month = pub_dt.strftime("%Y-%m")

    current = now or now_shanghai()
    archived_dt = (
        parse_datetime(archived_at, f"{source}: archived_at", allow_date_only=False)
        if archived_at
        else current
    )
    archived_iso = format_dt(archived_dt)
    collected_raw = front.get("collected_at")
    collected_iso = (
        normalize_timestamp(collected_raw, f"{source}: collected_at", allow_date_only=False)
        if collected_raw
        else archived_iso
    )

    author = front.get("author") or ""
    digest = front.get("digest") or ""
    if not isinstance(author, str) or not isinstance(digest, str):
        raise RepoError(f"{source}: author / digest 必须是字符串")

    repost_raw = front.get("repost_of")
    if repost_raw in (None, ""):
        repost_of = None
    elif isinstance(repost_raw, str) and UID_RE.fullmatch(repost_raw.strip()):
        repost_of = repost_raw.strip()
    else:
        raise RepoError(
            f"{source}: repost_of 必须为空或形如 <account>:<YYYY-MM-DD>:<8位hash> 的 article_uid"
        )

    normalized_body = normalize_body(body)
    if not normalized_body.strip():
        raise RepoError(f"{source}: 原文正文为空")

    digest_hex = sha256_text(normalized_body)
    content_hash = f"sha256:{digest_hex}"
    short = short_hash(source_url)
    uid = f"{account}:{pub_date}:{short}"
    title_slug = slugify_title(title)
    filename = f"{pub_date}-{title_slug}-{short}.md"
    rel_path = f"accounts/{account}/articles/{month}/{filename}"

    return ArticleRecord(
        rel_path=rel_path,
        filename=filename,
        article_uid=uid,
        account=account,
        title=title,
        source_url=source_url,
        source_kind=source_kind,
        published_at=pub_iso,
        published_date=pub_date,
        month=month,
        collected_at=collected_iso,
        archived_at=archived_iso,
        author=author.strip(),
        digest=digest.strip(),
        content_hash=content_hash,
        short_hash=short,
        title_slug=title_slug,
        repost_of=repost_of,
        body=normalized_body,
    )


def record_from_file(
    path: Path,
    root: Path,
    accounts: dict[str, Account] | list[Account],
    *,
    now: datetime | None = None,
) -> tuple[ArticleRecord, dict[str, Any], str]:
    """读取原始文件（inbox 或归档文件），返回 (record, 原始 front matter, 原始正文)。"""
    rel_for_error = str(path)
    if not path.exists():
        raise RepoError(f"未找到原文文件：{path}")
    front, body = split_front_matter(read_text(path), source=rel_for_error)
    record = build_article_record(
        front,
        body,
        accounts,
        now=now,
        archived_at=front.get("archived_at"),
        source=rel_for_error,
    )
    return record, front, body


def scan_archives(root: Path, accounts: dict[str, Account] | list[Account]) -> list[ArticleRecord]:
    """扫描 accounts/*/articles/*/*.md 并要求路径与元数据严格一致；出错即抛异常。"""
    acct_map = accounts if isinstance(accounts, dict) else {a.slug: a for a in accounts}
    records: list[ArticleRecord] = []
    base = root / "accounts"
    if not base.exists():
        return records
    for path in sorted(base.glob("*/articles/*/*.md")):
        rel = path.relative_to(root).as_posix()
        front, body = split_front_matter(read_text(path), source=rel)
        record = build_article_record(
            front,
            body,
            acct_map,
            archived_at=front.get("archived_at"),
            source=rel,
        )
        if record.rel_path != rel:
            raise RepoError(
                f"{rel}: 归档路径不符合命名规则，规范路径应为 {record.rel_path}；"
                "原文归档不可原地改名，请按 docs/workflow.md 的修订流程处理"
            )
        records.append(record)

    seen_urls: dict[str, str] = {}
    seen_uids: dict[str, str] = {}
    for record in records:
        if record.source_url in seen_urls:
            raise RepoError(
                f"source_url 重复：{record.rel_path} 与 {seen_urls[record.source_url]} 指向同一篇文章"
            )
        seen_urls[record.source_url] = record.rel_path
        if record.article_uid in seen_uids:
            raise RepoError(
                f"article_uid 重复：{record.rel_path} 与 {seen_uids[record.article_uid]}"
            )
        seen_uids[record.article_uid] = record.rel_path
    for record in records:
        if record.repost_of:
            if record.repost_of == record.article_uid:
                raise RepoError(f"{record.rel_path}: repost_of 不能指向自身")
            if record.repost_of not in seen_uids:
                raise RepoError(
                    f"{record.rel_path}: repost_of={record.repost_of} 指向的文章不存在"
                )
    return records
