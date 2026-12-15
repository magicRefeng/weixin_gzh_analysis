"""专题结论账本：结论文本、证据来源、替代/冲突关系与变更日志。"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .articles import ArticleRecord
from .errors import RepoError
from .utils import (
    CLAIM_ID_RE,
    SLUG_RE,
    dump_yaml,
    load_yaml_text,
    normalize_timestamp,
    read_text,
    split_front_matter,
    write_text,
)

LEDGER_SCHEMA_VERSION = 1
LEDGER_HEADER = "# 机器可读账本：由 scripts/repo.py ingest 维护，请勿手工编辑；汇总 README 由本文件生成。\n"

CLAIM_KINDS = ["viewpoint", "conclusion", "fact", "data", "practice"]
CLAIM_KIND_LABELS = {
    "viewpoint": "观点",
    "conclusion": "结论",
    "fact": "事实",
    "data": "数据",
    "practice": "实践",
}
CONFIDENCES = ["high", "medium", "low"]
CONFIDENCE_LABELS = {"high": "高", "medium": "中", "low": "低"}
RELATIONS = ["new", "supports", "duplicate", "supersedes", "conflicts"]

CLAIM_KEY_RE = re.compile(r"^[a-z][a-z0-9_-]{0,19}$")
ALLOWED_CLAIM_FIELDS = {
    "key",
    "kind",
    "statement",
    "evidence",
    "confidence",
    "scope",
    "relation",
    "targets",
    "note",
}


@dataclass
class AnalysisFile:
    rel_path: str
    topic: str
    meta: dict[str, Any]


def empty_ledger(topic_slug: str) -> dict[str, Any]:
    return {
        "schema_version": LEDGER_SCHEMA_VERSION,
        "topic": topic_slug,
        "next_claim_number": 1,
        "updated_at": None,
        "claims": [],
        "changelog": [],
    }


def ledger_rel_path(topic_slug: str) -> str:
    return f"analysis/topics/{topic_slug}/claims.yaml"


def analysis_rel_path(topic_slug: str, record: ArticleRecord) -> str:
    filename = (
        f"{record.published_date}-{record.account}-{record.title_slug}-{record.short_hash}.md"
    )
    return f"analysis/topics/{topic_slug}/analyses/{record.month}/{filename}"


def load_ledger(path: Path, topic_slug: str | None = None) -> dict[str, Any]:
    """读取账本；文件不存在时返回空账本。只做基本结构检查，深度校验见 validate.py。"""
    if not path.exists():
        if topic_slug is None:
            raise RepoError(f"账本文件不存在：{path}")
        return empty_ledger(topic_slug)
    data = load_yaml_text(read_text(path), path.as_posix())
    if not isinstance(data, dict):
        raise RepoError(f"{path}: 账本顶层必须是映射")
    if data.get("schema_version") != LEDGER_SCHEMA_VERSION:
        raise RepoError(f"{path}: schema_version 必须为 {LEDGER_SCHEMA_VERSION}")
    if not isinstance(data.get("topic"), str) or not SLUG_RE.fullmatch(data["topic"]):
        raise RepoError(f"{path}: topic 不合法")
    if topic_slug is not None and data["topic"] != topic_slug:
        raise RepoError(f"{path}: 账本 topic={data['topic']} 与目录专题 {topic_slug} 不一致")
    if not isinstance(data.get("next_claim_number"), int) or data["next_claim_number"] < 1:
        raise RepoError(f"{path}: next_claim_number 必须是正整数")
    if data.get("claims") is None:
        data["claims"] = []
    if data.get("changelog") is None:
        data["changelog"] = []
    if not isinstance(data["claims"], list) or not isinstance(data["changelog"], list):
        raise RepoError(f"{path}: claims / changelog 必须是列表")
    data.setdefault("updated_at", None)
    return data


def save_ledger(path: Path, ledger: dict[str, Any]) -> None:
    write_text(path, LEDGER_HEADER + dump_yaml(ledger))


def scan_analyses(root: Path) -> list[AnalysisFile]:
    """扫描 analysis/topics/*/analyses/*/*.md，返回 front matter；格式错误时抛出异常。"""
    results: list[AnalysisFile] = []
    base = root / "analysis" / "topics"
    if not base.exists():
        return results
    for path in sorted(base.glob("*/analyses/*/*.md")):
        rel = path.relative_to(root).as_posix()
        parts = rel.split("/")
        topic = parts[2] if len(parts) > 2 else ""
        meta, _body = split_front_matter(read_text(path), source=rel)
        results.append(AnalysisFile(rel_path=rel, topic=topic, meta=meta))
    return results


# ---------------------------------------------------------------------------
# claims 输入校验
# ---------------------------------------------------------------------------


def validate_claim_payload(claims: Any, *, source: str = "analysis") -> list[dict[str, Any]]:
    if not isinstance(claims, list) or not claims:
        raise RepoError(f"{source}: claims 必须是非空列表（至少 1 条结构化结论）")
    normalized: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    for index, raw in enumerate(claims, start=1):
        where = f"{source}: claims[{index}]"
        if not isinstance(raw, dict):
            raise RepoError(f"{where} 必须是映射")
        extra = set(raw) - ALLOWED_CLAIM_FIELDS
        if extra:
            raise RepoError(f"{where} 含未知字段：{sorted(extra)}")
        key = raw.get("key")
        if not isinstance(key, str) or not CLAIM_KEY_RE.fullmatch(key):
            raise RepoError(
                f"{where}.key 不合法（小写字母开头，仅小写字母/数字/下划线/连字符，最长 20 字符）"
            )
        where = f"{source}: claims[{key}]"
        if key in seen_keys:
            raise RepoError(f"{where} 的 key 重复")
        seen_keys.add(key)

        kind = raw.get("kind")
        if kind not in CLAIM_KINDS:
            raise RepoError(f"{where}.kind 必须是 {CLAIM_KINDS} 之一")
        confidence = raw.get("confidence")
        if confidence not in CONFIDENCES:
            raise RepoError(f"{where}.confidence 必须是 {CONFIDENCES} 之一")
        relation = raw.get("relation")
        if relation not in RELATIONS:
            raise RepoError(f"{where}.relation 必须是 {RELATIONS} 之一")

        statement = raw.get("statement")
        evidence = raw.get("evidence")
        if not isinstance(statement, str) or len(statement.strip()) < 6:
            raise RepoError(f"{where}.statement 必须是一句完整的结论（至少 6 个字符）")
        if not isinstance(evidence, str) or len(evidence.strip()) < 4:
            raise RepoError(f"{where}.evidence 必须写明原文依据（至少 4 个字符）")
        if any(ch in statement for ch in ("\n", "\r")) or any(ch in evidence for ch in ("\n", "\r")):
            s_clean = " ".join(statement.split())
            e_clean = " ".join(evidence.split())
        else:
            s_clean = statement.strip()
            e_clean = evidence.strip()

        scope_raw = raw.get("scope")
        note_raw = raw.get("note")
        if scope_raw is None:
            scope = ""
        elif isinstance(scope_raw, str):
            scope = " ".join(scope_raw.split())
        else:
            raise RepoError(f"{where}.scope 必须是字符串")
        if note_raw is None:
            note = ""
        elif isinstance(note_raw, str):
            note = " ".join(note_raw.split())
        else:
            raise RepoError(f"{where}.note 必须是字符串")

        targets_raw = raw.get("targets")
        if targets_raw is None:
            targets_raw = []
        if not isinstance(targets_raw, list) or not all(
            isinstance(item, str) for item in targets_raw
        ):
            raise RepoError(f"{where}.targets 必须是 C-xxx 编号列表")
        targets: list[str] = []
        for item in targets_raw:
            target = item.strip()
            if not CLAIM_ID_RE.fullmatch(target):
                raise RepoError(f"{where}.targets 含非法编号 {item!r}（应形如 C-001）")
            if target in targets:
                raise RepoError(f"{where}.targets 中 {target} 重复")
            targets.append(target)
        if relation == "new" and targets:
            raise RepoError(f"{where}: relation=new 时 targets 必须为空")
        if relation != "new" and not targets:
            raise RepoError(f"{where}: relation={relation} 时必须提供至少 1 个 targets")

        normalized.append(
            {
                "key": key,
                "kind": kind,
                "statement": s_clean,
                "evidence": e_clean,
                "confidence": confidence,
                "scope": scope,
                "relation": relation,
                "targets": targets,
                "note": note,
            }
        )
    return normalized


# ---------------------------------------------------------------------------
# 账本变更
# ---------------------------------------------------------------------------


def recompute_status(claim: dict[str, Any]) -> str:
    if claim.get("superseded_by"):
        return "superseded"
    if claim.get("conflicts_with"):
        return "disputed"
    return "active"


def _recompute_all(ledger: dict[str, Any]) -> None:
    for claim in ledger["claims"]:
        claim["status"] = recompute_status(claim)


def _make_claim(cid: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": cid,
        "kind": payload["kind"],
        "statement": payload["statement"],
        "evidence": payload["evidence"],
        "confidence": payload["confidence"],
        "scope": payload["scope"] or "未限定",
        "status": "active",
        "sources": [],
        "supersedes": [],
        "superseded_by": None,
        "conflicts_with": [],
        "history": [],
    }


def _source_entry(record: ArticleRecord, analysis_rel: str, role: str, at: str) -> dict[str, Any]:
    return {
        "account": record.account,
        "article_uid": record.article_uid,
        "article": record.rel_path,
        "analysis": analysis_rel,
        "published_at": record.published_at,
        "role": role,
        "added_at": at,
        **({"source_kind": record.source_kind} if record.source_kind != "wechat" else {}),
    }


def _add_source(claim: dict[str, Any], entry: dict[str, Any]) -> bool:
    for existing in claim["sources"]:
        if (
            existing.get("article_uid") == entry["article_uid"]
            and existing.get("role") == entry["role"]
        ):
            return False
    claim["sources"].append(entry)
    return True


def _add_history(
    claim: dict[str, Any],
    *,
    at: str,
    event: str,
    analysis: str,
    note: str = "",
    related_claim: str | None = None,
) -> None:
    entry: dict[str, Any] = {
        "at": at,
        "event": event,
        "analysis": analysis,
        "note": note,
    }
    if related_claim is not None:
        entry["related_claim"] = related_claim
    claim["history"].append(entry)


def _next_claim_id(ledger: dict[str, Any]) -> str:
    cid = f"C-{ledger['next_claim_number']:03d}"
    ledger["next_claim_number"] += 1
    return cid


def apply_claims(
    ledger: dict[str, Any],
    raw_claims: Any,
    record: ArticleRecord,
    analysis_rel: str,
    at: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """在账本副本上应用一条分析的结论，返回 (新账本, claim_effects)。

    关系语义：
      new        新增独立结论
      supports   为已有结论补充证据（不新建结论 ID）
      duplicate  与已有结论重复（合并来源，不新建 ID）
      supersedes 用新结论替代旧结论（旧结论转 superseded）
      conflicts  与已有结论冲突未决（新建结论并标记双方 disputed）
    """
    claims_in = validate_claim_payload(raw_claims)
    new_ledger = copy.deepcopy(ledger)
    claims_list: list[dict[str, Any]] = new_ledger["claims"]
    by_id: dict[str, dict[str, Any]] = {c["id"]: c for c in claims_list}
    effects: list[dict[str, Any]] = []

    def existing_targets(cid_list: list[str], where: str, *, allow_disputed: bool = True) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        for target_id in cid_list:
            target = by_id.get(target_id)
            if target is None:
                raise RepoError(f"{where}: targets 中的 {target_id} 不存在于当前专题账本")
            if target.get("superseded_by"):
                raise RepoError(
                    f"{where}: targets 中的 {target_id} 已被 {target['superseded_by']} 替代，"
                    "请引用当前有效编号"
                )
            if not allow_disputed and target.get("conflicts_with"):
                raise RepoError(f"{where}: {target_id} 正处于争议中，不能直接作为该关系目标")
            result.append(target)
        return result

    for payload in claims_in:
        key = payload["key"]
        relation = payload["relation"]
        where = f"claims[{key}] ({relation})"
        targets = payload["targets"]
        note = payload["note"]

        if relation == "new":
            cid = _next_claim_id(new_ledger)
            claim = _make_claim(cid, payload)
            _add_source(claim, _source_entry(record, analysis_rel, "origin", at))
            _add_history(claim, at=at, event="created", analysis=analysis_rel, note=note)
            claims_list.append(claim)
            by_id[cid] = claim
            effects.append({"key": key, "relation": relation, "claim_id": cid, "targets": []})

        elif relation in ("supports", "duplicate"):
            target_claims = existing_targets(targets, where)
            role = "support" if relation == "supports" else "duplicate"
            event = "supported" if relation == "supports" else "duplicate"
            entry = _source_entry(record, analysis_rel, role, at)
            for target in target_claims:
                added = _add_source(target, entry)
                if added:
                    _add_history(
                        target,
                        at=at,
                        event=event,
                        analysis=analysis_rel,
                        note=note,
                    )
            effects.append({"key": key, "relation": relation, "claim_id": None, "targets": list(targets)})

        elif relation == "conflicts":
            target_claims = existing_targets(targets, where)
            cid = _next_claim_id(new_ledger)
            claim = _make_claim(cid, payload)
            _add_source(claim, _source_entry(record, analysis_rel, "origin", at))
            _add_history(claim, at=at, event="created", analysis=analysis_rel, note=note)
            claims_list.append(claim)
            by_id[cid] = claim
            for target in target_claims:
                if cid not in claim["conflicts_with"]:
                    claim["conflicts_with"].append(target["id"])
                if cid not in target["conflicts_with"]:
                    target["conflicts_with"].append(cid)
                _add_history(
                    claim,
                    at=at,
                    event="disputed",
                    analysis=analysis_rel,
                    note=note,
                    related_claim=target["id"],
                )
                _add_history(
                    target,
                    at=at,
                    event="disputed",
                    analysis=analysis_rel,
                    note=note,
                    related_claim=cid,
                )
            effects.append({"key": key, "relation": relation, "claim_id": cid, "targets": list(targets)})

        elif relation == "supersedes":
            target_claims = existing_targets(targets, where)
            cid = _next_claim_id(new_ledger)
            claim = _make_claim(cid, payload)
            claim["supersedes"] = list(targets)
            _add_source(claim, _source_entry(record, analysis_rel, "origin", at))
            _add_history(claim, at=at, event="created", analysis=analysis_rel, note=note)
            claims_list.append(claim)
            by_id[cid] = claim

            target_ids = {t["id"] for t in target_claims}
            affected: set[str] = set()
            for target in target_claims:
                target["superseded_by"] = cid
            for target in target_claims:
                for other_id in list(target.get("conflicts_with", [])):
                    if other_id == target["id"]:
                        continue
                    other = by_id.get(other_id)
                    if other is not None:
                        other["conflicts_with"] = [
                            x for x in other["conflicts_with"] if x != target["id"]
                        ]
                        affected.add(other_id)
                target["conflicts_with"] = []
                _add_history(
                    target,
                    at=at,
                    event="superseded",
                    analysis=analysis_rel,
                    note=note,
                    related_claim=cid,
                )
            for other_id in sorted(affected):
                if other_id in target_ids:
                    continue
                other = by_id.get(other_id)
                if (
                    other is not None
                    and not other.get("superseded_by")
                    and not other.get("conflicts_with")
                ):
                    _add_history(
                        other,
                        at=at,
                        event="reopened",
                        analysis=analysis_rel,
                        note=f"冲突对方已被 {cid} 替代，恢复为有效结论",
                        related_claim=cid,
                    )
            effects.append({"key": key, "relation": relation, "claim_id": cid, "targets": list(targets)})

        else:  # pragma: no cover - validate_claim_payload 已拦截
            raise RepoError(f"未知 relation：{relation}")

    _recompute_all(new_ledger)
    new_ledger["updated_at"] = at
    new_ledger["changelog"].append(
        {
            "at": at,
            "article_uid": record.article_uid,
            "account": record.account,
            "title": record.title,
            "article": record.rel_path,
            "analysis": analysis_rel,
            "effects": effects,
            **({"source_kind": record.source_kind} if record.source_kind != "wechat" else {}),
        }
    )
    return new_ledger, effects


def format_effect(effect: dict[str, Any]) -> str:
    relation = effect.get("relation")
    cid = effect.get("claim_id")
    targets = "、".join(effect.get("targets") or [])
    if relation == "new":
        return f"新增 {cid}"
    if relation == "supports":
        return f"支持 {targets}"
    if relation == "duplicate":
        return f"重复并入 {targets}"
    if relation == "supersedes":
        return f"替代 {targets} → {cid}"
    if relation == "conflicts":
        return f"与 {targets} 冲突，新结论记为 {cid}"
    return str(relation)


def format_effects(effects: list[dict[str, Any]]) -> str:
    return "；".join(format_effect(effect) for effect in effects) if effects else "—"


def parse_timestamp_or_none(value: Any, field_name: str) -> str | None:
    if value in (None, ""):
        return None
    return normalize_timestamp(value, field_name, allow_date_only=False)
