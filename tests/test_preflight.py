"""Isolated tests for scripts/install-deps.sh, scripts/preflight.sh, and Makefile setup targets."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PreflightTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="fish-preflight-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def build_hermetic_bin(self) -> Path:
        """Create a PATH directory with basic POSIX utilities and no project tools."""
        bin_dir = self.root / "hermetic-bin"
        bin_dir.mkdir()
        for tool in (
            "bash",
            "cat",
            "chmod",
            "cp",
            "dirname",
            "env",
            "grep",
            "head",
            "mkdir",
            "rm",
            "sed",
            "sh",
            "touch",
            "tr",
            "uname",
        ):
            resolved = shutil.which(tool)
            if resolved:
                (bin_dir / tool).symlink_to(resolved)
        return bin_dir

    def write_executable(self, path: Path, content: str) -> None:
        path.write_text(content, encoding="utf-8")
        path.chmod(0o755)

    def test_preflight_rejects_unknown_option(self) -> None:
        for bad_args in (["--bogus"], ["--check", "--force"]):
            res = subprocess.run(
                ["bash", str(ROOT / "scripts" / "preflight.sh"), *bad_args],
                check=False,
                text=True,
                capture_output=True,
                timeout=20,
            )
            self.assertEqual(res.returncode, 2)
            self.assertIn("Usage:", res.stderr)

    def test_install_deps_dry_run_for_each_manager(self) -> None:
        bin_dir = self.build_hermetic_bin()
        for mgr in ("brew", "port", "pacman", "sudo"):
            self.write_executable(bin_dir / mgr, "#!/bin/sh\nexit 0\n")

        cases = [
            (
                "brew",
                "Would run:",
                [
                    "fish",
                    "python@3.14",
                    "gitleaks",
                    "ruff",
                    "pyright",
                    "shellcheck",
                    "node",
                ],
                False,
            ),
            (
                "port",
                "Would run: sudo",
                [
                    "fish",
                    "python314",
                    "gitleaks",
                    "ruff",
                    "shellcheck",
                    "nodejs24",
                    "npm11",
                ],
                True,
            ),
            (
                "pacman",
                "Would run: sudo",
                [
                    "fish",
                    "python",
                    "gitleaks",
                    "ruff",
                    "pyright",
                    "shellcheck",
                    "nodejs",
                    "npm",
                ],
                False,
            ),
        ]
        for manager, expected_prefix, expected_pkgs, expect_manual_pyright in cases:
            env = {
                "HOME": str(self.root),
                "PATH": str(bin_dir),
                "PKG_MANAGER": manager,
            }
            res = subprocess.run(
                ["bash", str(ROOT / "scripts" / "install-deps.sh"), "--dry-run"],
                check=False,
                cwd=ROOT,
                env=env,
                text=True,
                capture_output=True,
                timeout=20,
            )
            self.assertEqual(
                res.returncode, 0, f"{manager}: {res.stdout}\n{res.stderr}"
            )
            self.assertIn(expected_prefix, res.stdout)
            for pkg in expected_pkgs:
                self.assertIn(
                    pkg, res.stdout, f"{manager} missing {pkg} in:\n{res.stdout}"
                )
            if expect_manual_pyright:
                self.assertIn("Install manually: Pyright", res.stdout)

    def test_check_hooks_check_only_vs_heal(self) -> None:
        repo = self.root / "repo"
        repo.mkdir()
        subprocess.run(
            ["git", "init", "-q"],
            cwd=repo,
            check=True,
            timeout=20,
        )

        check_res = subprocess.run(
            [
                "bash",
                "-c",
                'REPO="$1"; source "$2"; HEAL=0; check_hooks; echo "ERRORS=$ERRORS REPAIRS=$REPAIRS"',
                "_",
                str(repo),
                str(ROOT / "scripts" / "preflight.sh"),
            ],
            check=False,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(check_res.returncode, 0, check_res.stdout + check_res.stderr)
        self.assertIn("ERRORS=1 REPAIRS=0", check_res.stdout)
        unset_hooks = subprocess.run(
            ["git", "-C", str(repo), "config", "--get", "core.hooksPath"],
            check=False,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertNotEqual(unset_hooks.returncode, 0)

        heal_res = subprocess.run(
            [
                "bash",
                "-c",
                'REPO="$1"; source "$2"; HEAL=1; check_hooks; echo "ERRORS=$ERRORS REPAIRS=$REPAIRS"',
                "_",
                str(repo),
                str(ROOT / "scripts" / "preflight.sh"),
            ],
            check=False,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(heal_res.returncode, 0, heal_res.stdout + heal_res.stderr)
        self.assertIn("ERRORS=0 REPAIRS=1", heal_res.stdout)
        set_hooks = subprocess.run(
            ["git", "-C", str(repo), "config", "--get", "core.hooksPath"],
            check=True,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(set_hooks.stdout.strip(), ".githooks")

    def test_check_md_tools_detects_missing_and_stale_lock(self) -> None:
        repo = self.root / "md-repo"
        repo.mkdir()
        lockfile = repo / "package-lock.json"
        lockfile.write_text("{}\n", encoding="utf-8")

        def run_md_check() -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [
                    "bash",
                    "-c",
                    'REPO="$1"; source "$2"; md_tools_work',
                    "_",
                    str(repo),
                    str(ROOT / "scripts" / "preflight.sh"),
                ],
                check=False,
                text=True,
                capture_output=True,
                timeout=20,
            )

        self.assertNotEqual(run_md_check().returncode, 0)

        bin_dir = repo / "node_modules" / ".bin"
        bin_dir.mkdir(parents=True)
        for tool in ("prettier", "markdownlint"):
            self.write_executable(bin_dir / tool, "#!/bin/sh\necho 1.0.0\n")
        stamp = repo / "node_modules" / ".package-lock.json"
        stamp.write_text("{}\n", encoding="utf-8")

        now = time.time()
        os.utime(lockfile, (now - 10, now - 10))
        os.utime(stamp, (now, now))
        self.assertEqual(run_md_check().returncode, 0)

        os.utime(lockfile, (now + 10, now + 10))
        self.assertNotEqual(run_md_check().returncode, 0)

    def test_make_help_and_doctor(self) -> None:
        help_res = subprocess.run(
            ["make", "help"],
            cwd=ROOT,
            check=False,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(help_res.returncode, 0, help_res.stdout + help_res.stderr)
        for target in (
            "system-deps",
            "preflight",
            "preflight-check",
            "bootstrap",
            "doctor",
        ):
            self.assertIn(target, help_res.stdout)

        doc_res = subprocess.run(
            ["make", "doctor"],
            cwd=ROOT,
            check=False,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(doc_res.returncode, 0, doc_res.stdout + doc_res.stderr)
        self.assertIn("PATH=", doc_res.stdout)
        self.assertIn("core.hooksPath", doc_res.stdout)

    def test_check_links_force_backs_up_conflicts(self) -> None:
        repo = self.root / "repo"
        repo.mkdir()
        shutil.copytree(ROOT / "scripts", repo / "scripts")
        for topic in ("fish", "git", "gh", "home", "alacritty", "iterm2"):
            shutil.copytree(ROOT / topic, repo / topic)

        home = self.root / "home"
        xdg = home / ".config"
        sys_apps = self.root / "SysApps"
        sys_apps.mkdir()
        (xdg / "gh").mkdir(parents=True)
        (xdg / "gh" / "config.yml").write_text("git_protocol: ssh\n", encoding="utf-8")
        (xdg / "git").mkdir(parents=True)
        (xdg / "git" / "local").write_text("[user]\n\tname = Test\n", encoding="utf-8")

        env = dict(
            os.environ,
            HOME=str(home),
            XDG_CONFIG_HOME=str(xdg),
            DOTFILES_SYSTEM_APPS_DIR=str(sys_apps),
        )
        env.pop("FISH_CONFIG_DIR", None)

        def run_check_links(force_flag: int) -> subprocess.CompletedProcess[str]:
            cmd = (
                f'REPO="$1"; source "$2"; HEAL=1; FORCE={force_flag}; '
                'check_links; echo "ERRORS=$ERRORS REPAIRS=$REPAIRS"'
            )
            return subprocess.run(
                [
                    "bash",
                    "-c",
                    cmd,
                    "_",
                    str(repo),
                    str(ROOT / "scripts" / "preflight.sh"),
                ],
                check=False,
                env=env,
                text=True,
                capture_output=True,
                timeout=20,
            )

        no_force = run_check_links(0)
        self.assertEqual(no_force.returncode, 0, no_force.stdout + no_force.stderr)
        self.assertIn("ERRORS=1 REPAIRS=0", no_force.stdout)
        self.assertIn("make preflight FORCE=1", no_force.stdout)
        self.assertFalse((xdg / "gh" / "config.yml").is_symlink())

        forced = run_check_links(1)
        self.assertEqual(forced.returncode, 0, forced.stdout + forced.stderr)
        self.assertIn("ERRORS=0 REPAIRS=1", forced.stdout)
        self.assertTrue((xdg / "gh" / "config.yml").is_symlink())
        backups = list((xdg / "gh").glob(".fish-config-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(
            (backups[0] / "config.yml").read_text(encoding="utf-8"),
            "git_protocol: ssh\n",
        )


if __name__ == "__main__":
    unittest.main()
