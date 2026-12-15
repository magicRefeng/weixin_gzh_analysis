"""端到端测试：命名、归档、专题新建、账本关系、汇总生成与校验。"""

from __future__ import annotations

import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from wxrepo.articles import scan_archives  # noqa: E402
from wxrepo.errors import RepoError  # noqa: E402
from wxrepo.ingest import add_account, ingest  # noqa: E402
from wxrepo.ledger import load_ledger  # noqa: E402
from wxrepo.rebuild import rebuild  # noqa: E402
from wxrepo.registries import load_accounts, load_topics  # noqa: E402
from wxrepo.utils import (  # noqa: E402
    normalize_url,
    now_shanghai,
    parse_datetime,
    read_text,
    render_markdown,
    short_hash,
    slugify_title,
    split_front_matter,
    write_text,
)
from wxrepo.validate import validate_repo  # noqa: E402


def make_claims(*items: dict[str, Any]) -> list[dict[str, Any]]:
    return list(items)


def claim(
    key: str,
    *,
    relation: str = "new",
    targets: list[str] | None = None,
    kind: str = "conclusion",
    statement: str | None = None,
    evidence: str | None = None,
    confidence: str = "high",
    scope: str = "中大型研发团队",
    note: str = "",
) -> dict[str, Any]:
    statement = statement or f"{key} 对应的独立结论，用于验证账本关系与汇总更新逻辑。"
    evidence = evidence or f"{key} 的原文依据：作者给出了案例描述与对比数据。"
    return {
        "key": key,
        "kind": kind,
        "statement": statement,
        "evidence": evidence,
        "confidence": confidence,
        "scope": scope,
        "relation": relation,
        "targets": targets or [],
        "note": note,
    }


class RepoTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        # 测试使用独立的夹具账号/专题，不依赖生产 accounts.md 与 taxonomy/topics.yaml 的当前内容
        shutil.copy(
            REPO_ROOT / "tests" / "fixtures" / "accounts.md", self.root / "accounts.md"
        )
        (self.root / "taxonomy").mkdir(parents=True)
        shutil.copy(
            REPO_ROOT / "tests" / "fixtures" / "topics.yaml",
            self.root / "taxonomy" / "topics.yaml",
        )
        (self.root / "docs").mkdir()
        write_text(self.root / "docs" / "workflow.md", "# workflow\n")
        self._old_now = os.environ.get("WXREPO_NOW")
        self.set_now("2026-12-20T10:00:00+08:00")
        rebuild(self.root)

    def tearDown(self) -> None:
        if self._old_now is None:
            os.environ.pop("WXREPO_NOW", None)
        else:
            os.environ["WXREPO_NOW"] = self._old_now
        self._tmp.cleanup()

    def set_now(self, value: str) -> None:
        os.environ["WXREPO_NOW"] = value

    # ---------- 测试辅助 ----------
    def write_raw(
        self,
        name: str,
        *,
        account: str = "jiqizhixin",
        title: str,
        url: str,
        published: str = "2026-12-15T09:00:00+08:00",
        body: str | None = None,
        extra: dict[str, Any] | None = None,
    ) -> Path:
        front: dict[str, Any] = {
            "schema_version": 1,
            "account": account,
            "title": title,
            "source_url": url,
            "published_at": published,
            "author": "测试作者",
            "digest": "用于自动化测试的合成文章，不代表真实报道。",
            "collected_at": "2026-12-20T09:00:00+08:00",
            "repost_of": None,
        }
        if extra:
            front.update(extra)
        if body is None:
            body = (
                f"# {title}\n\n"
                "这是一篇仅用于测试流程的合成文章正文。作者描述了团队实践、样本口径与限制条件，"
                "并给出了可用于验证账本关系的数据。正文不包含任何真实公众号内容。\n"
            )
        path = self.root / "inbox" / account / name
        write_text(path, render_markdown(front, body))
        return path

    def write_analysis(
        self,
        raw_path: Path,
        *,
        topic: str,
        claims: list[dict[str, Any]],
        topic_title: str | None = "AI Coding 工程化与度量",
        summary: str | None = None,
        key_points: list[str] | None = None,
        extra: dict[str, Any] | None = None,
        name: str | None = None,
    ) -> Path:
        front: dict[str, Any] = {
            "schema_version": 1,
            "topic": topic,
            "analyzed_at": "2026-12-20T09:30:00+08:00",
            "analyzer": "unit-test",
            "summary": summary or "这是一句用于测试的核心判断，概括文章主张及其适用边界。",
            "key_points": key_points or ["要点一：文章给出了可核验的结论。", "要点二：结论受样本口径限制。"],
            "claims": claims,
            "open_questions": ["样本外是否成立仍需后续文章验证。"],
        }
        if topic_title is not None:
            front["topic_title"] = topic_title
        if extra:
            front.update(extra)
        body = (
            "## 文章速览\n\n合成测试文章，用于验证分析入库、专题汇总与账本关系。\n\n"
            "## 核心观点与论证\n\n作者给出了主张、证据与适用边界。\n\n"
            "## 对团队 / 业务的启示\n\n应先核对口径，再决定是否采纳。\n"
        )
        if name is None:
            name = raw_path.stem + ".analysis.md"
        path = raw_path.parent / name
        write_text(path, render_markdown(front, body))
        return path

    def read_ledger(self, topic: str) -> dict[str, Any]:
        return load_ledger(self.root / "analysis" / "topics" / topic / "claims.yaml", topic)

    def topic_readme(self, topic: str) -> str:
        return read_text(self.root / "analysis" / "topics" / topic / "README.md")

    def assert_valid(self) -> None:
        report = validate_repo(self.root)
        self.assertTrue(report.ok, "校验失败：\n" + "\n".join(report.errors))

    def assert_local_links_resolve(self, markdown_path: Path) -> None:
        text = read_text(markdown_path)
        links = re.findall(r"\]\(([^)]+)\)", text)
        self.assertTrue(links, f"{markdown_path} 应包含链接")
        for link in links:
            if link.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = link.split("#", 1)[0]
            resolved = (markdown_path.parent / target).resolve()
            self.assertTrue(resolved.exists(), f"{markdown_path} 的链接目标不存在：{link}")


class NamingTests(unittest.TestCase):
    def test_slugify_title(self) -> None:
        self.assertEqual(slugify_title("AI Coding 的 ROI 怎么算？"), "ai-coding-的-roi-怎么算")
        self.assertEqual(slugify_title("  Hello   World!  "), "hello-world")
        self.assertEqual(slugify_title("？？？"), "untitled")
        self.assertLessEqual(len(slugify_title("很长" * 80)), 48)
        self.assertFalse(slugify_title("很长" * 80).endswith("-"))
        self.assertNotIn("/", slugify_title('A/B: "C"|D?*E<F>G'))

    def test_normalize_url(self) -> None:
        self.assertEqual(
            normalize_url("http://MP.WEIXIN.qq.com/s/AbC123/?scene=21&chksm=xx&from=timeline#wechat_redirect"),
            "https://mp.weixin.qq.com/s/AbC123",
        )
        self.assertEqual(
            normalize_url("https://mp.weixin.qq.com/s?__biz=MzA&mid=2&idx=1&sn=abc&chksm=zz&scene=1"),
            "https://mp.weixin.qq.com/s?__biz=MzA&idx=1&mid=2&sn=abc",
        )
        self.assertEqual(short_hash("https://mp.weixin.qq.com/s/abc"), short_hash(normalize_url("http://mp.weixin.qq.com/s/abc?scene=1#x")))
        with self.assertRaises(RepoError):
            normalize_url("ftp://mp.weixin.qq.com/s/abc")

    def test_parse_datetime(self) -> None:
        self.assertEqual(parse_datetime("2026-12-15", "x").isoformat(), "2026-12-15T00:00:00+08:00")
        self.assertEqual(
            parse_datetime("2026-12-15T01:00:00Z", "x").isoformat(),
            "2026-12-15T09:00:00+08:00",
        )
        with self.assertRaises(RepoError):
            parse_datetime("2026-12-15T08:00:00", "x")


class ArchiveFlowTests(RepoTestCase):
    def test_archive_only_is_idempotent_and_indexed(self) -> None:
        url = "https://mp.weixin.qq.com/s/test-archive-001?scene=21#wechat_redirect"
        raw = self.write_raw(
            "a.md",
            title="AI Coding 的 ROI 怎么算？",
            url=url,
            published="2026-12-15T09:00:00+08:00",
        )
        result = ingest(self.root, raw)
        self.assertEqual(result.raw_status, "archived")
        short = short_hash(normalize_url(url))
        expected_rel = f"accounts/jiqizhixin/articles/2026-12/2026-12-15-ai-coding-的-roi-怎么算-{short}.md"
        self.assertEqual(result.raw_rel, expected_rel)
        archived = self.root / expected_rel
        self.assertTrue(archived.exists())
        front, body = split_front_matter(read_text(archived))
        self.assertEqual(front["archived_at"], "2026-12-20T10:00:00+08:00")
        self.assertEqual(front["source_url"], normalize_url(url))
        self.assertEqual(front["article_uid"], f"jiqizhixin:2026-12-15:{short}")
        self.assertTrue(front["content_hash"].startswith("sha256:"))
        self.assertIn("合成文章正文", body)
        self.assertEqual(result.raw_status, "archived")

        index = read_text(self.root / "accounts/jiqizhixin/INDEX.md")
        self.assertIn("AI Coding 的 ROI 怎么算？", index)
        self.assertIn("待分析", index)
        self.assertIn("共 1 篇 ｜ 已分析 0 篇 ｜ 待分析 1 篇", index)

        # 重复入库同一原文：幂等，保留原 archived_at
        self.set_now("2026-12-21T11:00:00+08:00")
        again = ingest(self.root, raw)
        self.assertEqual(again.raw_status, "already_archived")
        self.assertEqual(again.raw_rel, expected_rel)
        front2, _ = split_front_matter(read_text(archived))
        self.assertEqual(front2["archived_at"], "2026-12-20T10:00:00+08:00")
        self.assertEqual(len(scan_archives(self.root, load_accounts(self.root))), 1)
        self.assert_valid()
        report = validate_repo(self.root)
        self.assertEqual(report.stats["pending"], 1)
        self.assert_local_links_resolve(self.root / "accounts/jiqizhixin/INDEX.md")

    def test_cleanup_only_removes_inbox_files(self) -> None:
        raw = self.write_raw("a.md", title="清理暂存测试", url="https://mp.weixin.qq.com/s/test-clean-001")
        result = ingest(self.root, raw, cleanup=True)
        self.assertEqual(result.raw_status, "archived")
        self.assertFalse(raw.exists())
        self.assertFalse(raw.parent.exists())
        self.assertTrue((self.root / result.raw_rel).exists())
        # 对归档文件本身再入库，即使带 cleanup 也不会删除归档
        archive = self.root / result.raw_rel
        again = ingest(self.root, archive, cleanup=True)
        self.assertEqual(again.raw_status, "already_archived")
        self.assertTrue(archive.exists())
        self.assert_valid()


class SourceKindFlowTests(RepoTestCase):
    def test_official_and_mirror_sources_are_supported_and_labeled(self) -> None:
        official = self.write_raw(
            "official.md",
            title="官网来源测试文章",
            url="https://tech.meituan.com/2026/12/10/Agent-Ontology-in-meituan.html",
            extra={"source_kind": "official"},
        )
        res = ingest(self.root, official)
        archived = self.root / res.raw_rel
        front, _ = split_front_matter(read_text(archived))
        self.assertEqual(front["source_kind"], "official")
        index = read_text(self.root / "accounts/jiqizhixin/INDEX.md")
        self.assertIn("官网", index)

        analysis = self.write_analysis(
            official,
            topic="ai-coding",
            claims=make_claims(claim("c1")),
        )
        ingest(self.root, official, analysis)
        ledger = self.read_ledger("ai-coding")
        source = ledger["claims"][0]["sources"][0]
        self.assertEqual(source["source_kind"], "official")
        readme = self.topic_readme("ai-coding")
        self.assertIn("官网", readme)

        mirror = self.write_raw(
            "mirror.md",
            title="镜像来源测试文章",
            url="https://www.51cto.com/article/863831.html",
            extra={"source_kind": "mirror"},
        )
        mirror_res = ingest(self.root, mirror)
        mirror_front, _ = split_front_matter(read_text(self.root / mirror_res.raw_rel))
        self.assertEqual(mirror_front["source_kind"], "mirror")
        self.assertIn("镜像", read_text(self.root / "accounts/jiqizhixin/INDEX.md"))
        self.assert_valid()

    def test_unknown_source_kind_and_local_url_rejected(self) -> None:
        bad_kind = self.write_raw(
            "bad-kind.md",
            title="非法来源类型测试",
            url="https://example.com/articles/1.html",
            extra={"source_kind": "mirror2"},
        )
        with self.assertRaises(RepoError):
            ingest(self.root, bad_kind)
        local_url = self.write_raw(
            "local-url.md",
            title="本地地址测试",
            url="https://127.0.0.1/articles/1.html",
            extra={"source_kind": "mirror"},
        )
        with self.assertRaises(RepoError):
            ingest(self.root, local_url)
        self.assert_valid()


class TopicFlowTests(RepoTestCase):
    def test_full_ingest_with_new_topic_and_summary(self) -> None:
        raw = self.write_raw(
            "rag.md",
            title="RAG 评测与可观测性实践",
            url="https://mp.weixin.qq.com/s/test-rag-001",
            published="2026-12-16T08:30:00+08:00",
            account="infoq",
        )
        claims = make_claims(
            claim(
                "c1",
                kind="conclusion",
                statement="RAG 系统上线后最常见的退化来自检索召回率下降，而非生成模型本身。",
                evidence="作者复盘 12 个线上事故，其中 9 个可追溯到索引或召回策略变更。",
                confidence="high",
                scope="已上线运行的 RAG 系统",
            ),
            claim(
                "c2",
                kind="data",
                statement="该团队将检索召回率纳入发布门禁后，线上答案错误率由 18% 降至 7%。",
                evidence="文章给出发布门禁前后各 8 周的线上评测对比数据。",
                confidence="medium",
                scope="单一团队 8 周样本",
            ),
        )
        analysis = self.write_analysis(
            raw,
            topic="rag-evaluation",
            topic_title="RAG 评测与可观测性",
            extra={
                "topic_description": "RAG 系统的离线评测、线上可观测性、发布门禁与事故复盘。",
                "topic_aliases": ["RAG 评测", "RAG 可观测性"],
                "topic_keywords": ["RAG", "召回率", "评测", "发布门禁"],
            },
            summary="RAG 的线上质量治理重点在检索链路，应把召回率纳入发布门禁。",
            claims=claims,
        )
        result = ingest(self.root, raw, analysis, cleanup=True)
        self.assertTrue(result.topic_created)
        self.assertEqual(result.topic, "rag-evaluation")
        self.assertEqual([e["claim_id"] for e in result.effects], ["C-001", "C-002"])
        self.assertEqual(len(result.cleaned_files), 2)
        self.assertFalse(raw.exists())
        self.assertFalse(analysis.exists())

        # 注册表已自动登记
        topics = {t.slug: t for t in load_topics(self.root)}
        self.assertIn("rag-evaluation", topics)
        self.assertEqual(topics["rag-evaluation"].title, "RAG 评测与可观测性")
        self.assertEqual(topics["rag-evaluation"].created_by, "auto-ingest")
        self.assertEqual(topics["rag-evaluation"].created_at, "2026-12-20")
        yaml_text = read_text(self.root / "taxonomy/topics.yaml")
        self.assertIn("rag-evaluation", yaml_text)
        self.assertIn("# 专题注册表", yaml_text)

        # 分析文件位置与 front matter
        self.assertIsNotNone(result.analysis_rel)
        short = short_hash(normalize_url("https://mp.weixin.qq.com/s/test-rag-001"))
        expected_analysis = (
            f"analysis/topics/rag-evaluation/analyses/2026-12/2026-12-16-infoq-rag-评测与可观测性实践-{short}.md"
        )
        self.assertEqual(result.analysis_rel, expected_analysis)
        meta, _ = split_front_matter(read_text(self.root / expected_analysis))
        self.assertEqual(meta["topic"], "rag-evaluation")
        self.assertEqual(meta["topic_title"], "RAG 评测与可观测性")
        self.assertEqual(meta["ingested_at"], "2026-12-20T10:00:00+08:00")
        self.assertEqual(meta["analyzed_at"], "2026-12-20T09:30:00+08:00")
        self.assertEqual(meta["article_uid"], f"infoq:2026-12-16:{short}")
        self.assertEqual(meta["claim_effects"][0]["claim_id"], "C-001")

        ledger = self.read_ledger("rag-evaluation")
        self.assertEqual(ledger["next_claim_number"], 3)
        self.assertEqual(ledger["updated_at"], "2026-12-20T10:00:00+08:00")
        self.assertEqual([c["id"] for c in ledger["claims"]], ["C-001", "C-002"])
        self.assertEqual(ledger["claims"][0]["status"], "active")
        self.assertEqual(len(ledger["changelog"]), 1)

        readme = self.topic_readme("rag-evaluation")
        self.assertIn("# RAG 评测与可观测性 · 专题学习汇总", readme)
        self.assertIn("RAG 系统上线后最常见的退化来自检索召回率下降", readme)
        self.assertIn("线上答案错误率由 18% 降至 7%", readme)
        self.assertIn("RAG 评测与可观测性", readme)
        self.assertIn("[InfoQ 2026-12-16]", readme)
        self.assertIn("新增 C-001", readme)
        self.assertIn("分析文章：1 篇", readme)
        self.assertIn("有效条目：2 条", readme)

        dashboard = read_text(self.root / "analysis/README.md")
        self.assertIn("[RAG 评测与可观测性](topics/rag-evaluation/README.md)", dashboard)
        account_index = read_text(self.root / "accounts/infoq/INDEX.md")
        self.assertIn("已分析 1 篇", account_index)
        self.assertIn("RAG 评测与可观测性", account_index)
        self.assertIn("已分析", account_index)

        self.assert_valid()
        report = validate_repo(self.root)
        self.assertEqual(report.stats["topics"], 4)
        self.assertEqual(report.stats["analyzed"], 1)
        self.assertEqual(report.stats["pending"], 0)
        for path in (
            self.root / "analysis/topics/rag-evaluation/README.md",
            self.root / "analysis/README.md",
            self.root / "accounts/infoq/INDEX.md",
        ):
            self.assert_local_links_resolve(path)

    def test_two_phase_ingest_from_archive_path(self) -> None:
        raw = self.write_raw("two.md", title="两阶段入库测试", url="https://mp.weixin.qq.com/s/test-two-001")
        first = ingest(self.root, raw)
        archived = self.root / first.raw_rel

        # 阶段二：分析人直接读归档原文，分析暂存在 inbox
        inbox_analysis = self.root / "inbox/jiqizhixin/two.analysis.md"
        inbox_analysis.parent.mkdir(parents=True, exist_ok=True)
        written = self.write_analysis(
            inbox_analysis,
            topic="ai-coding",
            name="two.analysis.md",
            claims=make_claims(claim("c1")),
        )
        # write_analysis 以 raw_path.stem 推导默认名；这里显式指定 name，路径即 inbox_analysis
        self.assertEqual(written, inbox_analysis)
        second = ingest(self.root, archived, inbox_analysis, cleanup=True)
        self.assertEqual(second.raw_status, "already_archived")
        self.assertEqual(second.topic, "ai-coding")
        self.assertFalse(inbox_analysis.exists())
        self.assertTrue(archived.exists())  # 归档原文不会被 cleanup 删除
        self.assertTrue((self.root / second.analysis_rel).exists())
        self.assert_valid()

    def test_invalid_inputs_leave_repo_untouched(self) -> None:
        raw_a = self.write_raw("a.md", title="基线文章", url="https://mp.weixin.qq.com/s/test-base-001")
        analysis_a = self.write_analysis(
            raw_a, topic="ai-coding", claims=make_claims(claim("c1"))
        )
        first = ingest(self.root, raw_a, analysis_a)
        ledger_before = read_text(self.root / "analysis/topics/ai-coding/claims.yaml")
        readme_before = self.topic_readme("ai-coding")
        index_before = read_text(self.root / "accounts/jiqizhixin/INDEX.md")

        # 1) 目标编号不存在：不写原文、不写分析、不改账本
        raw_b = self.write_raw("b.md", title="无效目标测试", url="https://mp.weixin.qq.com/s/test-bad-001")
        analysis_b = self.write_analysis(
            raw_b,
            topic="ai-coding",
            claims=make_claims(claim("c1", relation="supports", targets=["C-999"])),
        )
        b_archive = self.root / result_raw_rel(raw_b, self.root)
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, raw_b, analysis_b)
        self.assertIn("C-999", str(ctx.exception))
        self.assertFalse(b_archive.exists())  # 失败时原文也不落盘
        self.assertEqual(len(list((self.root / "analysis/topics/ai-coding/analyses").rglob("*.md"))), 1)
        state = validate_repo(self.root)
        self.assertTrue(state.ok, state.errors)
        raws = scan_archives(self.root, load_accounts(self.root))
        self.assertEqual(len(raws), 1)
        self.assertEqual(raws[0].title, "基线文章")
        self.assertEqual(read_text(self.root / "analysis/topics/ai-coding/claims.yaml"), ledger_before)
        self.assertEqual(self.topic_readme("ai-coding"), readme_before)
        self.assertEqual(read_text(self.root / "accounts/jiqizhixin/INDEX.md"), index_before)

        # 2) 重复分析同一文章
        raw_a2 = self.write_raw("a.md", title="基线文章", url="https://mp.weixin.qq.com/s/test-base-001")
        dup_analysis = self.write_analysis(
            raw_a2, topic="ai-coding", name="dup.analysis.md", claims=make_claims(claim("c1"))
        )
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, raw_a2, dup_analysis)
        self.assertIn("已有分析文件", str(ctx.exception))

        # 3) 已有专题的标题写错
        raw_c = self.write_raw("c.md", title="标题不一致测试", url="https://mp.weixin.qq.com/s/test-bad-002")
        analysis_c = self.write_analysis(
            raw_c, topic="ai-coding", topic_title="错误标题", claims=make_claims(claim("c1"))
        )
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, raw_c, analysis_c)
        self.assertIn("注册标题", str(ctx.exception))

        # 4) 新专题别名与已有专题冲突
        raw_d = self.write_raw("d.md", title="别名冲突测试", url="https://mp.weixin.qq.com/s/test-bad-003")
        analysis_d = self.write_analysis(
            raw_d,
            topic="new-agent-topic",
            topic_title="新 Agent 专题",
            extra={
                "topic_description": "这是一个与已有专题别名冲突的测试专题定义。",
                "topic_aliases": ["智能体"],
            },
            claims=make_claims(claim("c1")),
        )
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, raw_d, analysis_d)
        self.assertIn("冲突", str(ctx.exception))
        self.assertNotIn("new-agent-topic", read_text(self.root / "taxonomy/topics.yaml"))

        # 5) topic 填了别名而非 slug，给出修正建议
        raw_e = self.write_raw("e.md", title="别名当 slug 测试", url="https://mp.weixin.qq.com/s/test-bad-004")
        analysis_e = self.write_analysis(
            raw_e, topic="AI 编程", topic_title=None, claims=make_claims(claim("c1"))
        )
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, raw_e, analysis_e)
        self.assertIn("ai-coding", str(ctx.exception))

        self.assertEqual(first.topic, "ai-coding")
        self.assert_valid()

    def test_add_account_and_ingest_for_new_account(self) -> None:
        account = add_account(
            self.root,
            slug="new-tech",
            name="新锐技术团队",
            wechat_id="newtech_demo",
            focus="云原生与 AI 基础设施",
            cadence="biweekly",
        )
        self.assertEqual(account.slug, "new-tech")
        rebuild(self.root)
        accounts_md = read_text(self.root / "accounts.md")
        self.assertIn("| new-tech | 新锐技术团队 | newtech_demo | active | 云原生与 AI 基础设施 | biweekly | — |", accounts_md)
        self.assertTrue((self.root / "accounts/new-tech/INDEX.md").exists())
        raw = self.write_raw(
            "first.md",
            account="new-tech",
            title="新账号首篇文章",
            url="https://mp.weixin.qq.com/s/test-newacct-001",
        )
        result = ingest(self.root, raw)
        self.assertEqual(result.raw_rel.split("/")[1], "new-tech")
        self.assert_valid()
        with self.assertRaises(RepoError):
            add_account(self.root, slug="new-tech", name="重复 Slug")
        with self.assertRaises(RepoError):
            add_account(self.root, slug="another", name="新锐技术团队")
        # 重名失败后 accounts.md 不应被改写
        self.assertNotIn("another", read_text(self.root / "accounts.md"))

    def test_paused_account_cannot_ingest(self) -> None:
        text = read_text(self.root / "accounts.md").replace(
            "| jiqizhixin | 机器之心 | 待核实 | active |",
            "| jiqizhixin | 机器之心 | 待核实 | paused |",
        )
        write_text(self.root / "accounts.md", text)
        rebuild(self.root)
        raw = self.write_raw("paused.md", title="暂停账号测试", url="https://mp.weixin.qq.com/s/test-paused-001")
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, raw)
        self.assertIn("只有 active", str(ctx.exception))
        self.assert_valid()


class RelationLifecycleTests(RepoTestCase):
    TOPIC = "ai-coding"
    TITLE = "AI Coding 工程化与度量"

    def _article(
        self,
        stem: str,
        *,
        day: str,
        account: str,
        url_id: str,
        claims: list[dict[str, Any]],
        title: str,
        summary: str,
    ):
        raw = self.write_raw(
            f"{stem}.md",
            account=account,
            title=title,
            url=f"https://mp.weixin.qq.com/s/{url_id}",
            published=f"{day}T09:00:00+08:00",
        )
        analysis = self.write_analysis(
            raw,
            topic=self.TOPIC,
            topic_title=self.TITLE,
            claims=claims,
            summary=summary,
        )
        return ingest(self.root, raw, analysis)

    def test_supports_duplicate_supersedes_conflicts_and_resolution(self) -> None:
        a = self._article(
            "a",
            day="2026-12-01",
            account="jiqizhixin",
            url_id="test-life-a",
            title="AI Coding 交付提效试点",
            summary="试点显示 AI Coding 能缩短交付周期，但样本来自需求稳定的中型项目。",
            claims=[
                claim(
                    "c1",
                    statement="AI Coding 在需求清晰的中型项目中可显著缩短交付周期。",
                    evidence="作者对三个试点小组的交付记录进行了对比。",
                    scope="需求清晰的中型项目",
                ),
                claim(
                    "c2",
                    kind="data",
                    statement="某团队试点后平均交付周期由 10 天降至 7 天。",
                    evidence="文章给出试点前后各 6 周的工单周期对比。",
                    confidence="medium",
                    scope="单一团队 6 周样本",
                ),
            ],
        )
        self.assertEqual([e["claim_id"] for e in a.effects], ["C-001", "C-002"])
        ledger = self.read_ledger(self.TOPIC)
        self.assertEqual(ledger["next_claim_number"], 3)

        # B：佐证 C-001，重复 C-002
        self.set_now("2026-12-20T11:00:00+08:00")
        b = self._article(
            "b",
            day="2026-12-05",
            account="qbitai",
            url_id="test-life-b",
            title="另一团队复盘 AI Coding 试点",
            summary="另一团队在相似条件下复现了交付周期缩短，并引用了同一组周期数据。",
            claims=[
                claim(
                    "c1",
                    relation="supports",
                    targets=["C-001"],
                    statement="另一团队在相似条件下也观察到交付周期缩短。",
                    evidence="文章给出第二个团队 8 周的试点对比数据。",
                    scope="需求稳定的中型项目",
                    note="提供了独立团队的佐证。",
                ),
                claim(
                    "c2",
                    relation="duplicate",
                    kind="data",
                    targets=["C-002"],
                    statement="文章再次引用 10 天降至 7 天的同一组数据。",
                    evidence="文中数据与 A 文完全一致，并注明转引自同一份试点报告。",
                    confidence="medium",
                    note="重复数据，不新增条目。",
                ),
            ],
        )
        self.assertEqual(b.effects[0]["claim_id"], None)
        self.assertEqual(b.effects[1]["claim_id"], None)
        ledger = self.read_ledger(self.TOPIC)
        self.assertEqual(ledger["next_claim_number"], 3)
        by_id = {c["id"]: c for c in ledger["claims"]}
        self.assertEqual([s["role"] for s in by_id["C-001"]["sources"]], ["origin", "support"])
        self.assertEqual(by_id["C-001"]["sources"][1]["account"], "qbitai")
        self.assertEqual([s["role"] for s in by_id["C-002"]["sources"]], ["origin", "duplicate"])
        readme = self.topic_readme(self.TOPIC)
        self.assertIn("量子位 2026-12-05·佐证", readme)
        self.assertIn("支持 C-001", readme)
        self.assertIn("重复并入 C-002", readme)
        self.assert_valid()

        # C：替代 C-001，并与 C-002 冲突
        self.set_now("2026-12-20T12:00:00+08:00")
        c = self._article(
            "c",
            day="2026-12-10",
            account="infoq",
            url_id="test-life-c",
            title="需求变更下的 AI Coding 真实收益",
            summary="当需求频繁变更时，AI Coding 的提效会被返工抵消；另一组样本未能复现 30% 的周期缩短。",
            claims=[
                claim(
                    "c1",
                    relation="supersedes",
                    targets=["C-001"],
                    statement="AI Coding 的交付提效只有在需求变更受控时才成立，否则收益会被返工抵消。",
                    evidence="作者对比了需求稳定与高变更两类项目，后者交付周期没有显著改善。",
                    scope="存在频繁需求变更的研发团队",
                    note="补充了适用条件，原“显著缩短”结论过于宽泛，予以替代。",
                ),
                claim(
                    "c2",
                    relation="conflicts",
                    targets=["C-002"],
                    kind="data",
                    statement="另一组 2026 年样本显示平均交付周期仅由 10 天降至 9.2 天，未复现 30% 的提升。",
                    evidence="文章给出 14 个项目的 12 周统计，且口径包含返工时间。",
                    confidence="medium",
                    scope="14 个项目、12 周、含返工时间",
                    note="与 C-002 的 10 天降至 7 天存在口径与结论冲突，需核对是否计入返工时间。",
                ),
            ],
        )
        self.assertEqual([e["claim_id"] for e in c.effects], ["C-003", "C-004"])
        ledger = self.read_ledger(self.TOPIC)
        by_id = {cl["id"]: cl for cl in ledger["claims"]}
        self.assertEqual(by_id["C-001"]["status"], "superseded")
        self.assertEqual(by_id["C-001"]["superseded_by"], "C-003")
        self.assertEqual(by_id["C-001"]["conflicts_with"], [])
        self.assertEqual(by_id["C-003"]["status"], "active")
        self.assertEqual(by_id["C-003"]["supersedes"], ["C-001"])
        self.assertEqual(by_id["C-002"]["status"], "disputed")
        self.assertEqual(by_id["C-004"]["status"], "disputed")
        self.assertEqual(by_id["C-002"]["conflicts_with"], ["C-004"])
        self.assertEqual(by_id["C-004"]["conflicts_with"], ["C-002"])
        self.assertEqual(ledger["next_claim_number"], 5)

        readme = self.topic_readme(self.TOPIC)
        self.assertIn("### CF-01 · C-002 ↔ C-004（未决）", readme)
        self.assertIn("需核对是否计入返工时间", readme)
        self.assertIn("C-001 · 结论：AI Coding 在需求清晰的中型项目中可显著缩短交付周期。", readme)
        self.assertIn("**C-003**（当前有效）：AI Coding 的交付提效只有在需求变更受控时才成立", readme)
        # C-001 被替代后不应再出现在当前有效结论表
        core_section = readme.split("## 1. 核心观点与关键结论", 1)[1].split("## 2.", 1)[0]
        self.assertIn("C-003", core_section)
        self.assertNotIn("C-001", core_section)
        # C-002 处于争议中，不应再出现在有效数据表
        info_section = readme.split("## 2. 重要事实与数据", 1)[1].split("## 3.", 1)[0]
        self.assertNotIn("C-002", info_section)
        self.assertIn("有效条目：1 条 ｜ 已替代：1 条 ｜ 争议：1 组", readme)
        self.assert_valid()

        # D：统一口径的新结论同时替代冲突双方 C-002 与 C-004，并佐证 C-003
        self.set_now("2026-12-20T13:00:00+08:00")
        d = self._article(
            "d",
            day="2026-12-15",
            account="tencenttech",
            url_id="test-life-d",
            title="统一口径后的 AI Coding 净收益",
            summary="统一计入返工时间后，AI Coding 的净交付周期提升约为 20%–30%，早期宣传口径偏高。",
            claims=[
                claim(
                    "c1",
                    relation="supersedes",
                    targets=["C-002", "C-004"],
                    statement="统一计入返工时间后，AI Coding 的净交付周期提升约为 20%–30%，低于早期宣传口径。",
                    evidence="文章汇总三个团队 12 周统一口径的交付数据。",
                    scope="三个团队 12 周、统一计入返工时间",
                    note="用统一口径的新数据替代争议双方，解决 C-002 与 C-004 的分歧。",
                ),
                claim(
                    "c2",
                    relation="supports",
                    targets=["C-003"],
                    statement="文章同样发现需求变更频率高的项目提效明显更弱。",
                    evidence="三个团队中需求变更最频繁的小组净提升不足 10%。",
                    confidence="medium",
                    note="为 C-003 增加跨团队佐证。",
                ),
            ],
        )
        self.assertEqual([e["claim_id"] for e in d.effects], ["C-005", None])
        ledger = self.read_ledger(self.TOPIC)
        by_id = {cl["id"]: cl for cl in ledger["claims"]}
        self.assertEqual(by_id["C-002"]["status"], "superseded")
        self.assertEqual(by_id["C-002"]["superseded_by"], "C-005")
        self.assertEqual(by_id["C-004"]["status"], "superseded")
        self.assertEqual(by_id["C-004"]["superseded_by"], "C-005")
        self.assertEqual(by_id["C-002"]["conflicts_with"], [])
        self.assertEqual(by_id["C-004"]["conflicts_with"], [])
        self.assertEqual(by_id["C-005"]["status"], "active")
        self.assertEqual(by_id["C-005"]["supersedes"], ["C-002", "C-004"])
        self.assertEqual(by_id["C-003"]["status"], "active")
        self.assertEqual(
            [s["role"] for s in by_id["C-003"]["sources"]],
            ["origin", "support"],
        )
        self.assertEqual(ledger["next_claim_number"], 6)
        self.assertEqual(len(ledger["changelog"]), 4)
        self.assertEqual(len(by_id["C-005"]["sources"]), 1)  # d.c2 是 supports C-003，不向 C-005 添加来源

        readme = self.topic_readme(self.TOPIC)
        self.assertIn("当前无未决冲突。", readme)
        self.assertNotIn("CF-01", readme)
        self.assertIn("有效条目：2 条 ｜ 已替代：3 条 ｜ 争议：0 组", readme)
        superseded_section = readme.split("## 4. 已过时 / 被替代", 1)[1].split("## 5.", 1)[0]
        self.assertIn("C-002", superseded_section)
        self.assertIn("C-004", superseded_section)
        self.assertIn("**C-005**（当前有效）：统一计入返工时间后", superseded_section)
        self.assert_valid()
        for path in (
            self.root / "analysis/topics/ai-coding/README.md",
            self.root / "analysis/README.md",
            self.root / "accounts/tencenttech/INDEX.md",
        ):
            self.assert_local_links_resolve(path)

    def test_conflict_reopened_when_counterpart_is_superseded(self) -> None:
        self._article(
            "a",
            day="2026-12-01",
            account="jiqizhixin",
            url_id="test-reopen-a",
            title="冲突恢复测试 A",
            summary="首篇文章提出一个待检验的结论，供后续冲突与恢复测试使用。",
            claims=[claim("c1", statement="结论甲：AI 代码审查可以完全替代人工审查。", evidence="作者基于单一团队三个月的观察。")],
        )
        self._article(
            "b",
            day="2026-12-03",
            account="infoq",
            url_id="test-reopen-b",
            title="冲突恢复测试 B",
            summary="第二篇文章提出相反结论，形成未决冲突。",
            claims=[
                claim(
                    "c1",
                    relation="conflicts",
                    targets=["C-001"],
                    statement="结论乙：AI 代码审查只能作为人工审查的补充，不能完全替代。",
                    evidence="作者统计了引入 AI 审查后漏检的安全缺陷数量。",
                    note="与 C-001 在 AI 审查能否完全替代人工上存在直接冲突。",
                )
            ],
        )
        ledger = self.read_ledger(self.TOPIC)
        self.assertEqual([cl["status"] for cl in ledger["claims"]], ["disputed", "disputed"])

        # 只替代冲突中的 C-002：C-001 应恢复 active 并记录 reopened
        self._article(
            "c",
            day="2026-12-08",
            account="tencenttech",
            url_id="test-reopen-c",
            title="冲突恢复测试 C",
            summary="第三篇文章用更完整的数据替代结论乙，冲突随之解除。",
            claims=[
                claim(
                    "c1",
                    relation="supersedes",
                    targets=["C-002"],
                    statement="结论丙：AI 代码审查适合作为人工审查的前置过滤器，但漏检率仍依赖人工兜底。",
                    evidence="作者给出跨团队六个月的漏检率对比。",
                    note="替代 C-002 的绝对化表述。",
                )
            ],
        )
        ledger = self.read_ledger(self.TOPIC)
        by_id = {cl["id"]: cl for cl in ledger["claims"]}
        self.assertEqual(by_id["C-001"]["status"], "active")
        self.assertEqual(by_id["C-001"]["conflicts_with"], [])
        self.assertEqual(by_id["C-002"]["status"], "superseded")
        self.assertEqual(by_id["C-002"]["conflicts_with"], [])
        self.assertEqual(by_id["C-003"]["status"], "active")
        self.assertTrue(any(h["event"] == "reopened" for h in by_id["C-001"]["history"]))
        readme = self.topic_readme(self.TOPIC)
        self.assertIn("当前无未决冲突。", readme)
        self.assertIn("有效条目：2 条 ｜ 已替代：1 条 ｜ 争议：0 组", readme)
        self.assertIn("C-002", readme.split("## 4. 已过时 / 被替代", 1)[1])
        self.assert_valid()


class DuplicateAndValidationTests(RepoTestCase):
    def test_duplicate_url_changed_body_and_repost_detection(self) -> None:
        shared_body = (
            "# 转载与去重测试\n\n"
            "这是一篇仅用于测试流程的合成文章正文。作者描述了团队实践、样本口径与限制条件，"
            "并给出了可用于验证账本关系的数据。正文不包含任何真实公众号内容。\n"
        )
        a = self.write_raw(
            "a.md",
            title="转载与去重测试",
            url="https://mp.weixin.qq.com/s/test-dup-001",
            body=shared_body,
        )
        ra = ingest(self.root, a)
        self.assertEqual(ra.raw_status, "archived")

        # 同 URL 加上跟踪参数与 http -> 仍识别为已归档
        variant = self.write_raw(
            "a2.md",
            title="转载与去重测试",
            url="http://mp.weixin.qq.com/s/test-dup-001?scene=21&chksm=abc#wechat_redirect",
            body=shared_body,
        )
        r_variant = ingest(self.root, variant)
        self.assertEqual(r_variant.raw_status, "already_archived")
        self.assertEqual(r_variant.raw_rel, ra.raw_rel)

        # 同 URL 正文变化 -> 拒绝
        changed = self.write_raw(
            "a3.md",
            title="转载与去重测试",
            url="https://mp.weixin.qq.com/s/test-dup-001",
            body="这是一篇仅用于测试流程的合成文章正文。被悄悄修改后的正文不应覆盖原文归档，也不应通过校验。",
        )
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, changed)
        self.assertIn("原文归档不可原地修改", str(ctx.exception))

        # 跨账号同正文但未声明 repost_of -> 拒绝，并提示补充 repost_of
        raw_uid = f"jiqizhixin:2026-12-15:{short_hash(normalize_url('https://mp.weixin.qq.com/s/test-dup-001'))}"
        b_no_repost = self.write_raw(
            "b.md",
            account="qbitai",
            title="转载：转载与去重测试",
            url="https://mp.weixin.qq.com/s/test-dup-002",
            published="2026-12-16T09:00:00+08:00",
            body=shared_body,
        )
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, b_no_repost)
        self.assertIn("repost_of", str(ctx.exception))
        self.assertIn(raw_uid, str(ctx.exception))
        self.assertFalse((self.root / "accounts/qbitai/articles").exists())

        # 声明 repost_of 后允许归档
        b = self.write_raw(
            "b.md",
            account="qbitai",
            title="转载：转载与去重测试",
            url="https://mp.weixin.qq.com/s/test-dup-002",
            published="2026-12-16T09:00:00+08:00",
            body=shared_body,
            extra={"repost_of": raw_uid},
        )
        rb = ingest(self.root, b)
        self.assertEqual(rb.raw_status, "archived")
        meta, _ = split_front_matter(read_text(self.root / rb.raw_rel))
        self.assertEqual(meta["repost_of"], raw_uid)
        self.assert_valid()

        # repost_of 指向不存在文章 -> 拒绝
        c = self.write_raw(
            "c.md",
            account="tencenttech",
            title="无效转载引用",
            url="https://mp.weixin.qq.com/s/test-dup-003",
            body="另一段不同的合成正文，用来触发 repost_of 指向不存在的校验逻辑。",
            extra={"repost_of": "jiqizhixin:2026-12-15:deadbeef"},
        )
        with self.assertRaises(RepoError) as ctx:
            ingest(self.root, c)
        self.assertIn("repost_of", str(ctx.exception))

    def test_validate_detects_tampering_and_rebuild_repairs_generated(self) -> None:
        raw = self.write_raw("a.md", title="校验与修复测试", url="https://mp.weixin.qq.com/s/test-valid-001")
        analysis = self.write_analysis(raw, topic="ai-coding", claims=make_claims(claim("c1")))
        result = ingest(self.root, raw, analysis)
        self.assert_valid()

        # 篡改自动生成的专题汇总 -> 校验失败；rebuild 修复
        readme_path = self.root / "analysis/topics/ai-coding/README.md"
        original = read_text(readme_path)
        write_text(readme_path, original + "\n手工追加的过期内容\n")
        report = validate_repo(self.root)
        self.assertFalse(report.ok)
        self.assertTrue(any("不是最新的自动生成结果" in e for e in report.errors))
        rebuild(self.root)
        self.assert_valid()
        self.assertEqual(read_text(readme_path), original)

        # 篡改原文正文但保留 content_hash -> 校验失败
        archived = self.root / result_raw_rel(raw, self.root)
        original_raw = read_text(archived)
        write_text(archived, original_raw.replace("合成文章正文", "被篡改的正文"))
        report = validate_repo(self.root)
        self.assertFalse(report.ok)
        self.assertTrue(any("content_hash" in e for e in report.errors))
        write_text(archived, original_raw)
        self.assert_valid()

        # 篡改已入库分析文件（即使结构仍合法）-> 校验失败：analysis_hash 不匹配
        analysis_path = self.root / result.analysis_rel
        original_analysis = read_text(analysis_path)
        write_text(
            analysis_path,
            original_analysis.replace("合成测试文章，用于验证分析入库", "被篡改的分析正文，用于验证分析入库"),
        )
        report = validate_repo(self.root)
        self.assertFalse(report.ok)
        self.assertTrue(any("分析档案不可静默修改" in e for e in report.errors))
        write_text(analysis_path, original_analysis)
        self.assert_valid()

    def test_ledger_claim_tampering_detected(self) -> None:
        raw = self.write_raw("a.md", title="账本篡改检测", url="https://mp.weixin.qq.com/s/test-valid-003")
        analysis = self.write_analysis(
            raw,
            topic="ai-coding",
            claims=make_claims(
                claim("c1", statement="原始结论：AI Coding 的提效依赖需求稳定性。")
            ),
        )
        ingest(self.root, raw, analysis)
        self.assert_valid()
        ledger_path = self.root / "analysis/topics/ai-coding/claims.yaml"
        text = read_text(ledger_path)
        self.assertIn("原始结论：AI Coding 的提效依赖需求稳定性。", text)
        write_text(ledger_path, text.replace("原始结论：AI Coding 的提效依赖需求稳定性。", "被篡改的结论：提效与需求无关。", 1))
        report = validate_repo(self.root)
        self.assertFalse(report.ok)
        self.assertTrue(any("与原分析" in e for e in report.errors), report.errors)

    def test_validate_detects_misplaced_summary_and_bad_ledger(self) -> None:
        raw = self.write_raw("a.md", title="布局校验测试", url="https://mp.weixin.qq.com/s/test-valid-002")
        analysis = self.write_analysis(raw, topic="ai-coding", claims=make_claims(claim("c1")))
        ingest(self.root, raw, analysis)
        # 旧方案式的同级汇总文件放在 analysis 根目录 -> 校验应报错
        stray = self.root / "analysis/ai-coding.md"
        write_text(stray, "# 放错位置的汇总\n")
        report = validate_repo(self.root)
        self.assertFalse(report.ok)
        self.assertTrue(any("analysis 根目录只允许" in e for e in report.errors))
        stray.unlink()
        self.assert_valid()

        # 篡改账本状态字段 -> 校验失败
        ledger_path = self.root / "analysis/topics/ai-coding/claims.yaml"
        ledger_text = read_text(ledger_path).replace("status: active", "status: superseded", 1)
        write_text(ledger_path, ledger_text)
        report = validate_repo(self.root)
        self.assertFalse(report.ok)
        self.assertTrue(any("status" in e for e in report.errors))
        rebuild(self.root)  # rebuild 不修复账本字段
        self.assertFalse(validate_repo(self.root).ok)


def result_raw_rel(raw: Path, root: Path) -> str:
    """测试辅助：由 inbox 原文推导归档相对路径（仅用于已知 fixture）。"""
    front, body = split_front_matter(read_text(raw))
    accounts = {a.slug: a for a in load_accounts(root)}
    from wxrepo.articles import build_article_record

    record = build_article_record(front, body, accounts, source=str(raw))
    return record.rel_path


if __name__ == "__main__":
    unittest.main()
