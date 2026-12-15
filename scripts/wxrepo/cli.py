"""repo.py 命令行入口：ingest / rebuild / validate / add-account / topics。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .errors import RepoError
from .ingest import add_account, ingest
from .ledger import ledger_rel_path, load_ledger
from .rebuild import rebuild
from .registries import load_topics
from .validate import validate_repo

DEFAULT_ROOT = Path(__file__).resolve().parents[2]


def _root(args: argparse.Namespace) -> Path:
    root = Path(args.root).expanduser().resolve() if args.root else DEFAULT_ROOT
    return root


def cmd_validate(args: argparse.Namespace) -> int:
    root = _root(args)
    report = validate_repo(root)
    stats = report.stats
    if report.ok:
        print(
            "校验通过："
            f"{stats.get('accounts', 0)} 个公众号 · {stats.get('topics', 0)} 个专题 · "
            f"{stats.get('articles', 0)} 篇原文（已分析 {stats.get('analyzed', 0)}，"
            f"待分析 {stats.get('pending', 0)}）· {stats.get('claims', 0)} 条账本结论"
        )
        return 0
    print(f"校验失败（{len(report.errors)} 项）：", file=sys.stderr)
    for index, error in enumerate(report.errors, start=1):
        print(f"  {index}. {error}", file=sys.stderr)
    if stats:
        print(
            f"当前统计：{stats.get('accounts', 0)} 个公众号 · {stats.get('topics', 0)} 个专题 · "
            f"{stats.get('articles', 0)} 篇原文 · {stats.get('claims', 0)} 条账本结论",
            file=sys.stderr,
        )
    return 1


def cmd_rebuild(args: argparse.Namespace) -> int:
    root = _root(args)
    changed = rebuild(root)
    if changed:
        print(f"已重建 {len(changed)} 个文件：")
        for rel in changed:
            print(f"  - {rel}")
    else:
        print("所有自动生成文件已是最新，无需改动。")
    return 0


def cmd_ingest(args: argparse.Namespace) -> int:
    root = _root(args)
    result = ingest(
        root,
        Path(args.raw_file),
        Path(args.analysis) if args.analysis else None,
        cleanup=args.cleanup,
    )
    print(result.describe())
    print("下一步：运行 python scripts/repo.py validate 并提交 PR。")
    return 0


def cmd_add_account(args: argparse.Namespace) -> int:
    root = _root(args)
    account = add_account(
        root,
        slug=args.slug,
        name=args.name,
        wechat_id=args.wechat_id,
        status=args.status,
        focus=args.focus,
        cadence=args.cadence,
        notes=args.notes,
    )
    changed = rebuild(root)
    print(f"已登记公众号：{account.name}（{account.slug}），目录 accounts/{account.slug}/")
    if changed:
        print(f"已重建 {len(changed)} 个文件。")
    return 0


def cmd_topics(args: argparse.Namespace) -> int:
    root = _root(args)
    topics = load_topics(root)
    if not topics:
        print("尚未登记专题。")
        return 0
    for topic in topics:
        ledger = load_ledger(root / ledger_rel_path(topic.slug), topic.slug)
        active = sum(1 for c in ledger.get("claims", []) if c.get("status") == "active")
        print(f"{topic.slug}\t{topic.title}\t{active} 条有效结论\t{len(ledger.get('changelog', []))} 次入库")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo.py",
        description="技术公众号文章归档与专题学习库：入库、重建汇总与校验。",
    )
    parser.add_argument("--root", default=None, help="仓库根目录（默认：本脚本所在仓库）")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="校验命名、账本、交叉引用与生成文件新鲜度")
    p_validate.set_defaults(func=cmd_validate)

    p_rebuild = sub.add_parser("rebuild", help="重建账号索引、专题汇总与总览")
    p_rebuild.set_defaults(func=cmd_rebuild)

    p_ingest = sub.add_parser("ingest", help="入库原文；带 --analysis 时同时入库分析并更新汇总")
    p_ingest.add_argument("raw_file", help="原文 Markdown（inbox 暂存文件，或已归档原文路径）")
    p_ingest.add_argument("--analysis", "-a", default=None, help="分析 Markdown 文件")
    p_ingest.add_argument(
        "--cleanup",
        action="store_true",
        help="成功后删除位于 inbox/ 内的暂存文件（仅删除 inbox 下的文件）",
    )
    p_ingest.set_defaults(func=cmd_ingest)

    p_add = sub.add_parser("add-account", help="在 accounts.md 登记新公众号并创建归档目录")
    p_add.add_argument("--slug", required=True)
    p_add.add_argument("--name", required=True)
    p_add.add_argument("--wechat-id", default="待核实")
    p_add.add_argument("--status", default="active", choices=["active", "paused", "archived"])
    p_add.add_argument("--focus", default="")
    p_add.add_argument("--cadence", default="weekly")
    p_add.add_argument("--notes", default="")
    p_add.set_defaults(func=cmd_add_account)

    p_topics = sub.add_parser("topics", help="列出专题及账本概况")
    p_topics.set_defaults(func=cmd_topics)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except RepoError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
