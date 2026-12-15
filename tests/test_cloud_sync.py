"""云端任务同步门禁测试：快进、脏工作区、分支错误、detached HEAD、未推送提交。"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SYNC_SCRIPT = REPO_ROOT / "scripts" / "cloud_sync.sh"


@unittest.skipUnless(shutil.which("git") and shutil.which("bash"), "需要 git 与 bash")
class CloudSyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.remote = self.root / "remote.git"
        self.git(self.root, "init", "--bare", "-b", "main", str(self.remote))
        self.seed = self.root / "seed"
        self.git(self.root, "clone", str(self.remote), str(self.seed))
        self._configure_identity(self.seed)
        (self.seed / "README.md").write_text("v1\n", encoding="utf-8")
        self.git(self.seed, "add", "README.md")
        self.git(self.seed, "commit", "-m", "init")
        self.git(self.seed, "push", "-u", "origin", "main")

        self.worker = self.root / "worker"
        self.git(self.root, "clone", str(self.remote), str(self.worker))
        self._configure_identity(self.worker)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    @staticmethod
    def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            text=True,
            capture_output=True,
        )
        if result.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} 失败：\n{result.stdout}\n{result.stderr}")
        return result

    def _configure_identity(self, repo: Path) -> None:
        self.git(repo, "config", "user.name", "Test User")
        self.git(repo, "config", "user.email", "test@example.com")

    def sync(self, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["WXREPO_REMOTE"] = "origin"
        env["WXREPO_BRANCH"] = "main"
        return subprocess.run(
            ["bash", str(SYNC_SCRIPT)],
            cwd=cwd or self.worker,
            text=True,
            capture_output=True,
            env=env,
        )

    def head(self, repo: Path) -> str:
        return self.git(repo, "rev-parse", "HEAD").stdout.strip()

    def test_fast_forwards_stale_checkout_and_is_idempotent(self) -> None:
        (self.seed / "second.txt").write_text("new on main\n", encoding="utf-8")
        self.git(self.seed, "add", "second.txt")
        self.git(self.seed, "commit", "-m", "second")
        self.git(self.seed, "push", "origin", "main")
        remote_head = self.head(self.seed)
        self.assertNotEqual(self.head(self.worker), remote_head)

        result = self.sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"cloud_sync: 已同步 origin/main @ {remote_head}", result.stdout)
        self.assertEqual(self.head(self.worker), remote_head)
        self.assertTrue((self.worker / "second.txt").exists())

        # 已是最新时重复执行仍成功
        again = self.sync()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn(remote_head, again.stdout)
        self.assertEqual(self.head(self.worker), remote_head)

    def test_refuses_dirty_worktree_without_overwriting(self) -> None:
        before = self.head(self.worker)
        dirty = self.worker / "README.md"
        dirty.write_text("local uncommitted work\n", encoding="utf-8")
        (self.seed / "remote-change.txt").write_text("remote\n", encoding="utf-8")
        self.git(self.seed, "add", "remote-change.txt")
        self.git(self.seed, "commit", "-m", "remote")
        self.git(self.seed, "push", "origin", "main")

        result = self.sync()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("未提交改动", result.stderr)
        self.assertEqual(dirty.read_text(encoding="utf-8"), "local uncommitted work\n")
        self.assertEqual(self.head(self.worker), before)
        self.assertFalse((self.worker / "remote-change.txt").exists())

    def test_refuses_non_main_branch(self) -> None:
        self.git(self.worker, "switch", "-c", "feature")
        result = self.sync()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("当前分支为 feature", result.stderr)
        self.assertIn("必须从 main", result.stderr)

    def test_detached_head_checks_out_main_and_syncs(self) -> None:
        (self.seed / "third.txt").write_text("third\n", encoding="utf-8")
        self.git(self.seed, "add", "third.txt")
        self.git(self.seed, "commit", "-m", "third")
        self.git(self.seed, "push", "origin", "main")
        remote_head = self.head(self.seed)

        self.git(self.worker, "switch", "--detach", "HEAD")
        result = self.sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        branch = self.git(self.worker, "symbolic-ref", "--short", "HEAD").stdout.strip()
        self.assertEqual(branch, "main")
        self.assertEqual(self.head(self.worker), remote_head)

    def test_refuses_unpushed_local_commit(self) -> None:
        (self.worker / "local.txt").write_text("ahead\n", encoding="utf-8")
        self.git(self.worker, "add", "local.txt")
        self.git(self.worker, "commit", "-m", "local ahead")
        ahead = self.head(self.worker)

        result = self.sync()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HEAD(", result.stderr)
        self.assertIn("不一致", result.stderr)
        self.assertEqual(self.head(self.worker), ahead)


if __name__ == "__main__":
    unittest.main()
