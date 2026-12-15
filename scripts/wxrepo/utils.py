"""通用工具：时间、URL、slug、front matter、YAML 读写。"""

from __future__ import annotations

import hashlib
import ipaddress
import os
import posixpath
import re
import unicodedata
from datetime import date, datetime, time
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from zoneinfo import ZoneInfo

import yaml

from .errors import RepoError

SHANGHAI = ZoneInfo("Asia/Shanghai")

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CLAIM_ID_RE = re.compile(r"^C-\d{3,}$")
DATE_ONLY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FENCE = "---"

TRACKING_PARAMS = {
    "scene",
    "subscene",
    "srcid",
    "from",
    "isappinstalled",
    "chksm",
    "mpshare",
    "share_source",
    "share_medium",
    "share_plat",
    "share_session_id",
    "share_tag",
    "timestamp",
    "exportkey",
    "pass_ticket",
    "wx_header",
    "key",
    "uin",
    "rd2werd",
    "sessionid",
    "clicktime",
    "enterid",
    "ascene",
    "devicetype",
    "version",
    "nettype",
    "lang",
    "fontscale",
    "sharer_sharetime",
    "sharer_shareid",
    "poc_token",
    "appmsg_token",
}


def now_shanghai() -> datetime:
    """返回当前时间；测试可通过环境变量 WXREPO_NOW 固定时间。"""
    override = os.environ.get("WXREPO_NOW")
    if override:
        return parse_datetime(override, "WXREPO_NOW", allow_date_only=False)
    return datetime.now(tz=SHANGHAI).replace(microsecond=0)


def format_dt(value: datetime) -> str:
    return value.astimezone(SHANGHAI).isoformat(timespec="seconds")


def now_iso() -> str:
    return format_dt(now_shanghai())


def parse_datetime(value: Any, field: str = "时间", *, allow_date_only: bool = True) -> datetime:
    """解析 ISO 8601 时间并统一到 Asia/Shanghai。

    - 仅日期（YYYY-MM-DD 或 YAML date）→ 当日 00:00:00 +08:00
    - 带时区的 datetime / 字符串 → 转换到 +08:00
    - 无时区的 datetime 字符串 → 报错，避免把发布时间猜错
    """
    if isinstance(value, datetime):
        if value.tzinfo is None:
            raise RepoError(f"{field} 缺少时区偏移，请写成如 2026-12-15T08:30:00+08:00 的形式")
        return value.astimezone(SHANGHAI).replace(microsecond=0)
    if isinstance(value, date):
        return datetime.combine(value, time.min, tzinfo=SHANGHAI)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            raise RepoError(f"{field} 不能为空")
        if allow_date_only and DATE_ONLY_RE.match(text):
            try:
                d = date.fromisoformat(text)
            except ValueError as exc:
                raise RepoError(f"{field} 不是合法日期：{text!r}") from exc
            return datetime.combine(d, time.min, tzinfo=SHANGHAI)
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError as exc:
            raise RepoError(f"{field} 不是合法的 ISO 8601 时间：{text!r}") from exc
        if dt.tzinfo is None:
            raise RepoError(f"{field} 缺少时区偏移，请写成如 2026-12-15T08:30:00+08:00 的形式")
        return dt.astimezone(SHANGHAI).replace(microsecond=0)
    raise RepoError(f"{field} 时间格式不支持：{value!r}")


def normalize_timestamp(value: Any, field: str, *, allow_date_only: bool = True) -> str:
    return format_dt(parse_datetime(value, field, allow_date_only=allow_date_only))


def normalize_body(body: str) -> str:
    """统一正文换行与首尾空白，保证 content_hash 稳定。"""
    text = body.replace("\r\n", "\n").replace("\r", "\n").strip()
    return text + "\n" if text else ""


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def slugify_title(title: str, max_len: int = 48) -> str:
    """把原始标题清洗为可跨平台使用的文件名片段。

    - NFKC 规范化并转小写（中文保持）
    - 非字母数字/汉字字符折叠为连字符
    - 最长 48 个字符，避免路径过长；全标点时回退为 untitled
    """
    text = unicodedata.normalize("NFKC", str(title)).strip().lower()
    text = re.sub(r"[\W_]+", "-", text, flags=re.UNICODE)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    if len(text) > max_len:
        text = text[:max_len].strip("-")
    return text or "untitled"


def normalize_url(url: str) -> str:
    """规范化文章链接：https、去 fragment、去跟踪参数、查询参数排序、去尾斜杠。"""
    if not isinstance(url, str) or not url.strip():
        raise RepoError("source_url 不能为空")
    raw = url.strip()
    parts = urlsplit(raw)
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https"):
        raise RepoError(f"source_url 必须是 http/https 链接：{raw}")
    if not parts.hostname:
        raise RepoError(f"source_url 缺少域名：{raw}")
    if parts.username or parts.password:
        raise RepoError(f"source_url 不应包含认证信息：{raw}")

    host = parts.hostname.lower()
    try:
        port = parts.port
    except ValueError as exc:
        raise RepoError(f"source_url 端口不合法：{raw}") from exc
    netloc = host if port in (None, 80, 443) else f"{host}:{port}"

    path = re.sub(r"/{2,}", "/", parts.path or "/")
    if len(path) > 1:
        path = path.rstrip("/")

    query_pairs = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if k.lower() not in TRACKING_PARAMS
    ]
    query_pairs.sort(key=lambda kv: (kv[0], kv[1]))
    return urlunsplit(("https", netloc, path, urlencode(query_pairs), ""))


SOURCE_KINDS = ("wechat", "official", "mirror")


def normalize_source_kind(raw: Any, source: str = "source_kind") -> str:
    """规范化来源类型；缺省视为 wechat，兼容旧归档。"""
    if raw is None:
        return "wechat"
    if not isinstance(raw, str):
        raise RepoError(f"{source} 必须是字符串")
    kind = raw.strip().lower()
    if not kind:
        return "wechat"
    if kind not in SOURCE_KINDS:
        raise RepoError(
            f"{source} 只能是 {' / '.join(SOURCE_KINDS)}；当前为 {raw!r}"
        )
    return kind


def validate_wechat_url(normalized_url: str) -> None:
    parts = urlsplit(normalized_url)
    if parts.hostname != "mp.weixin.qq.com":
        raise RepoError(
            "source_url 必须是微信公众号文章链接（域名 mp.weixin.qq.com）；"
            f"当前为 {parts.hostname or '空'}；非微信来源请设置 source_kind: official 或 mirror"
        )
    if parts.path != "/s" and not parts.path.startswith("/s/"):
        raise RepoError(f"source_url 不是公众号文章路径（应以 /s 开头）：{normalized_url}")


def validate_source_url(normalized_url: str, source_kind: str = "wechat") -> None:
    """按来源类型校验规范化后的文章链接。"""
    if source_kind == "wechat":
        validate_wechat_url(normalized_url)
        return
    if source_kind not in ("official", "mirror"):
        raise RepoError(f"source_kind 非法：{source_kind!r}")
    parts = urlsplit(normalized_url)
    if parts.scheme != "https":
        raise RepoError(f"非微信来源的 source_url 必须使用 https：{normalized_url}")
    host = (parts.hostname or "").lower()
    if host == "mp.weixin.qq.com":
        raise RepoError(
            "source_kind=official/mirror 时 source_url 不应指向 mp.weixin.qq.com；"
            "微信原文请将 source_kind 设为 wechat"
        )
    if not host or host == "localhost" or host.endswith((".local", ".internal")):
        raise RepoError(f"source_url 域名不合法或指向本地地址：{normalized_url}")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None and (
        ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast
    ):
        raise RepoError(f"source_url 不应指向内网/保留地址：{normalized_url}")
    if not parts.path or parts.path == "/":
        raise RepoError(f"source_url 缺文章路径：{normalized_url}")


def short_hash(normalized_url: str, length: int = 8) -> str:
    return hashlib.sha256(normalized_url.encode("utf-8")).hexdigest()[:length]


def rel_link(from_file: str, to_file: str) -> str:
    """计算两个仓库相对路径之间的 Markdown 相对链接。"""
    return posixpath.relpath(to_file, posixpath.dirname(from_file))


def md_cell(value: Any) -> str:
    """转义 Markdown 表格单元格内容。"""
    text = "" if value is None else str(value)
    text = text.replace("\\", "\\\\").replace("|", "\\|")
    text = re.sub(r"\s*\n\s*", "<br>", text.strip())
    return text or "—"


def load_yaml_text(text: str, source: str) -> Any:
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise RepoError(f"YAML 解析失败（{source}）：{exc}") from exc


def dump_yaml(data: Any) -> str:
    return yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
        width=4096,
    )


def split_front_matter(text: str, source: str = "<memory>") -> tuple[dict[str, Any], str]:
    """拆分 Markdown 的 YAML front matter，返回 (dict, body)。"""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if normalized.startswith("\ufeff"):
        normalized = normalized[1:]
    lines = normalized.split("\n")
    if not lines or lines[0].strip() != FENCE:
        raise RepoError(f"{source} 缺少 YAML front matter（文件必须以 --- 开头）")
    end_index = None
    for index in range(1, len(lines)):
        if lines[index].strip() == FENCE:
            end_index = index
            break
    if end_index is None:
        raise RepoError(f"{source} 的 front matter 未闭合（缺少第二个 ---）")
    yaml_text = "\n".join(lines[1:end_index])
    data = load_yaml_text(yaml_text, source)
    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise RepoError(f"{source} 的 front matter 必须是键值映射")
    body = "\n".join(lines[end_index + 1 :])
    return data, normalize_body(body)


def render_markdown(front_matter: dict[str, Any], body: str) -> str:
    yaml_text = dump_yaml(front_matter).rstrip("\n")
    normalized_body = normalize_body(body)
    if normalized_body:
        return f"{FENCE}\n{yaml_text}\n{FENCE}\n\n{normalized_body}"
    return f"{FENCE}\n{yaml_text}\n{FENCE}\n"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def write_if_changed(path: Path, text: str) -> bool:
    normalized = text.replace("\r\n", "\n")
    if path.exists() and path.read_text(encoding="utf-8") == normalized:
        return False
    write_text(path, normalized)
    return True


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False
