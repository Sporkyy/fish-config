"""Isolated tests for .githooks gitleaks pre-commit and pre-push hooks."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS_DIR = ROOT / ".githooks"
# Empty when gitleaks is missing, which skipUnless treats as false.
GITLEAKS = shutil.which("gitleaks") or ""


def _fake_github_token() -> str:
    # Assembled at runtime so this test file never triggers gitleaks itself.
    parts = ["ghp", "9Kx2mQ7vP4zR", "8Lw5nT1yB6cF", "3Hj0dS9uE4gA"]
    return f"{parts[0]}_{''.join(parts[1:])}"


FAKE_GITHUB_TOKEN = _fake_github_token()


class GitHooksTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="fish-githooks-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.remote = self.root / "remote.git"
        self.repo = self.root / "repo"

        self.env = {
            "HOME": str(self.home),
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
        }

        self.git("init", "--bare", "-b", "main", str(self.remote), cwd=self.root)
        self.git("init", "-b", "main", str(self.repo), cwd=self.root)
        self.git("config", "user.name", "Test User")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", str(HOOKS_DIR))
        self.git("remote", "add", "origin", str(self.remote))

        shutil.copy(ROOT / ".gitleaks.toml", self.repo / ".gitleaks.toml")
        self.git("add", ".gitleaks.toml")
        self.git("commit", "--no-verify", "-m", "Initial commit")
        self.git("push", "--no-verify", "-u", "origin", "main")

    def git(
        self,
        *args: str,
        cwd: Path | None = None,
        env_overrides: dict[str, str] | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        run_env = dict(self.env)
        if env_overrides:
            run_env.update(env_overrides)
        result = subprocess.run(
            ["git", *args],
            cwd=self.repo if cwd is None else cwd,
            env=run_env,
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )
        if check and result.returncode != 0:
            self.fail(
                f"git {' '.join(args)} failed ({result.returncode}):\n"
                f"stdout: {result.stdout}\nstderr: {result.stderr}"
            )
        return result

    def head_sha(self, repo: Path | None = None, ref: str = "HEAD") -> str:
        return self.git("rev-parse", ref, cwd=repo).stdout.strip()

    def test_pre_commit_fails_closed_when_gitleaks_missing(self) -> None:
        before = self.head_sha()
        (self.repo / "note.txt").write_text("clean content\n", encoding="utf-8")
        self.git("add", "note.txt")

        result = self.git(
            "commit",
            "-m",
            "Should be blocked without gitleaks",
            env_overrides={"GITLEAKS_BIN": ""},
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("gitleaks", result.stderr)
        self.assertIn("--no-verify", result.stderr)
        self.assertEqual(self.head_sha(), before)

    def test_pre_push_fails_closed_when_gitleaks_missing(self) -> None:
        remote_before = self.head_sha(repo=self.remote, ref="refs/heads/main")
        (self.repo / "note.txt").write_text("clean content\n", encoding="utf-8")
        self.git("add", "note.txt")
        self.git("commit", "--no-verify", "-m", "Clean commit")

        result = self.git(
            "push",
            "origin",
            "main",
            env_overrides={"GITLEAKS_BIN": ""},
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("gitleaks", result.stderr)
        self.assertIn("--no-verify", result.stderr)
        self.assertEqual(
            self.head_sha(repo=self.remote, ref="refs/heads/main"),
            remote_before,
        )

    @unittest.skipUnless(GITLEAKS, "gitleaks is required")
    def test_pre_commit_allows_clean_staged_change(self) -> None:
        before = self.head_sha()
        (self.repo / "clean.txt").write_text(
            "just a normal dotfile\n", encoding="utf-8"
        )
        self.git("add", "clean.txt")
        self.git("commit", "-m", "Add clean file")
        self.assertNotEqual(self.head_sha(), before)

    @unittest.skipUnless(GITLEAKS, "gitleaks is required")
    def test_pre_commit_blocks_staged_secret_and_redacts_output(self) -> None:
        before = self.head_sha()
        (self.repo / "leak.env").write_text(
            f"GITHUB_TOKEN={FAKE_GITHUB_TOKEN}\n", encoding="utf-8"
        )
        self.git("add", "leak.env")

        result = self.git("commit", "-m", "Attempt to commit secret", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".gitleaks.toml", result.stderr)
        combined = result.stdout + result.stderr
        self.assertNotIn(FAKE_GITHUB_TOKEN, combined)
        self.assertEqual(self.head_sha(), before)

    @unittest.skipUnless(GITLEAKS, "gitleaks is required")
    def test_pre_commit_ignores_unstaged_secret(self) -> None:
        before = self.head_sha()
        (self.repo / "unstaged.env").write_text(
            f"GITHUB_TOKEN={FAKE_GITHUB_TOKEN}\n", encoding="utf-8"
        )
        (self.repo / "clean.txt").write_text("safe change\n", encoding="utf-8")
        self.git("add", "clean.txt")

        self.git("commit", "-m", "Commit only clean staged file")
        self.assertNotEqual(self.head_sha(), before)

    @unittest.skipUnless(GITLEAKS, "gitleaks is required")
    def test_pre_push_blocks_secret_in_outgoing_commit(self) -> None:
        remote_before = self.head_sha(repo=self.remote, ref="refs/heads/main")
        (self.repo / "leak.env").write_text(
            f"GITHUB_TOKEN={FAKE_GITHUB_TOKEN}\n", encoding="utf-8"
        )
        self.git("add", "leak.env")
        self.git("commit", "--no-verify", "-m", "Bypass pre-commit with secret")

        result = self.git("push", "origin", "main", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".gitleaks.toml", result.stderr)
        combined = result.stdout + result.stderr
        self.assertNotIn(FAKE_GITHUB_TOKEN, combined)
        self.assertEqual(
            self.head_sha(repo=self.remote, ref="refs/heads/main"),
            remote_before,
        )

    @unittest.skipUnless(GITLEAKS, "gitleaks is required")
    def test_pre_push_allows_clean_commit_and_branch_deletion(self) -> None:
        self.git("checkout", "-b", "topic")
        (self.repo / "topic.txt").write_text("clean topic change\n", encoding="utf-8")
        self.git("add", "topic.txt")
        self.git("commit", "-m", "Clean topic commit")

        self.git("push", "-u", "origin", "topic")
        self.assertEqual(
            self.head_sha(repo=self.remote, ref="refs/heads/topic"),
            self.head_sha(),
        )

        self.git("push", "origin", "--delete", "topic")
        deleted_check = self.git(
            "rev-parse",
            "--verify",
            "refs/heads/topic",
            cwd=self.remote,
            check=False,
        )
        self.assertNotEqual(deleted_check.returncode, 0)
