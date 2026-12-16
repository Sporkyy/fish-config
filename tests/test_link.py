"""Isolated tests for scripts/link.py symlink and shim management."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FISH = shutil.which("fish") or ""


class LinkManagerTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="fish-link-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repo = self.root / "repo"
        self.target = self.root / "xdg" / "fish"
        self.copy_tracked_repo(self.repo)

    def copy_tracked_repo(self, dest_repo: Path) -> None:
        dest_repo.mkdir(parents=True)
        for name in (
            "Makefile",
            "README.md",
            "AGENTS.md",
            "TODO.md",
            "pyrightconfig.json",
            "ruff.toml",
        ):
            if (ROOT / name).exists():
                shutil.copy(ROOT / name, dest_repo / name)

        src_fish = ROOT / "fish"
        dest_fish = dest_repo / "fish"
        dest_fish.mkdir()
        for name in (
            "config.fish",
            "fish_plugins",
            "tide-colors.fish",
            "tide-theme-dump.fish",
            "tide-theme.fish",
        ):
            if (src_fish / name).exists():
                shutil.copy(src_fish / name, dest_fish / name)

        (dest_fish / "conf.d").mkdir()
        for name in (
            "00-env.fish",
            "10-login.fish",
            "20-cachyos.fish",
            "_pure_init.fish",
            "pure.fish",
            "uv.env.fish",
        ):
            shutil.copy(src_fish / "conf.d" / name, dest_fish / "conf.d" / name)
        if (src_fish / "conf.d" / "99-local.fish.example").exists():
            shutil.copy(
                src_fish / "conf.d" / "99-local.fish.example",
                dest_fish / "conf.d" / "99-local.fish.example",
            )

        (dest_fish / "functions").mkdir()
        for name in (
            "_cachyos_untar.fish",
            "_git_reset_fetch_target.fish",
            "brewup.fish",
            "fish_title.fish",
            "git-reset-hard.fish",
            "git-reset-nuclear.fish",
            "git-reset-safe.fish",
            "git-reset-scorched.fish",
            "git-reset-to-remote.fish",
            "mkcd.fish",
            "php-cs-fixer.fish",
            "sudo.fish",
        ):
            shutil.copy(src_fish / "functions" / name, dest_fish / "functions" / name)

        shutil.copytree(ROOT / "scripts", dest_repo / "scripts")

    def run_link(
        self,
        *args: str,
        repo: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        active_repo = self.repo if repo is None else repo
        run_env = dict(os.environ) if env is None else dict(env)
        run_env.pop("FISH_CONFIG_DIR", None)
        return subprocess.run(
            [sys.executable, str(active_repo / "scripts" / "link.py"), *args],
            check=False,
            env=run_env,
            text=True,
            capture_output=True,
            timeout=20,
        )

    def test_link_status_and_idempotency(self):
        status_before = self.run_link("status", "--target", str(self.target))
        self.assertEqual(status_before.returncode, 1)

        res_link = self.run_link("link", "--target", str(self.target))
        self.assertEqual(res_link.returncode, 0, res_link.stdout + res_link.stderr)

        cfg = self.target / "config.fish"
        self.assertTrue(cfg.is_file() and not cfg.is_symlink())
        self.assertIn("# >>> fish-config managed >>>", cfg.read_text())
        self.assertIn(
            str((self.repo / "fish" / "config.fish").resolve()), cfg.read_text()
        )

        for rel in (
            Path("conf.d/00-env.fish"),
            Path("conf.d/uv.env.fish"),
            Path("functions/mkcd.fish"),
            Path("tide-colors.fish"),
            Path("fish_plugins"),
        ):
            dest = self.target / rel
            self.assertTrue(dest.is_symlink(), f"{rel} should be a symlink")
            self.assertEqual(dest.resolve(), (self.repo / "fish" / rel).resolve())

        for excluded in (
            "Makefile",
            "README.md",
            "AGENTS.md",
            "TODO.md",
            "fish",
            "scripts",
            "ruff.toml",
            "pyrightconfig.json",
            "tide-theme.fish",
            "tide-theme-dump.fish",
            "conf.d/99-local.fish.example",
        ):
            self.assertFalse((self.target / excluded).exists())

        status_after = self.run_link("status", "--target", str(self.target))
        self.assertEqual(
            status_after.returncode, 0, status_after.stdout + status_after.stderr
        )

        res_again = self.run_link("link", "--target", str(self.target))
        self.assertEqual(res_again.returncode, 0, res_again.stdout + res_again.stderr)
        self.assertEqual(res_again.stdout.strip(), "")

    def test_migration_replaces_identical_files_and_preserves_local_state(self):
        (self.target / "conf.d").mkdir(parents=True)
        (self.target / "functions").mkdir(parents=True)
        shutil.copy(self.repo / "fish" / "config.fish", self.target / "config.fish")
        shutil.copy(
            self.repo / "fish" / "conf.d" / "00-env.fish",
            self.target / "conf.d" / "00-env.fish",
        )

        # Host-local files and Fisher/Tide files must remain untouched.
        local_files = {
            self.target / "fish_variables": "SETUVAR foo:bar\n",
            self.target / "conf.d" / "99-local.fish": "set -gx LOCAL_TEST 1\n",
            self.target / "local.fish": "abbr -a localonly echo\n",
            self.target / "conf.d" / "_tide_init.fish": "# tide\n",
            self.target / "functions" / "fisher.fish": "function fisher; end\n",
        }
        for path, content in local_files.items():
            path.write_text(content)

        res = self.run_link("link", "--target", str(self.target))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        self.assertFalse((self.target / "config.fish").is_symlink())
        self.assertIn(
            "# >>> fish-config managed >>>", (self.target / "config.fish").read_text()
        )
        self.assertTrue((self.target / "conf.d" / "00-env.fish").is_symlink())
        for path, content in local_files.items():
            self.assertFalse(path.is_symlink())
            self.assertEqual(path.read_text(), content)

    def test_conflicts_fail_safely_and_force_backs_up(self):
        (self.target / "conf.d").mkdir(parents=True)
        (self.target / "config.fish").write_text("# user modified config\n")
        (self.target / "conf.d" / "00-env.fish").write_text("# user modified env\n")

        res_fail = self.run_link("link", "--target", str(self.target))
        self.assertEqual(res_fail.returncode, 1)
        self.assertIn("conflict:", res_fail.stderr)
        # No partial mutation happened when conflict check failed.
        self.assertEqual(
            (self.target / "config.fish").read_text(), "# user modified config\n"
        )
        self.assertEqual(
            (self.target / "conf.d" / "00-env.fish").read_text(),
            "# user modified env\n",
        )
        self.assertFalse((self.target / "tide-colors.fish").exists())

        res_force = self.run_link("link", "--force", "--target", str(self.target))
        self.assertEqual(res_force.returncode, 0, res_force.stdout + res_force.stderr)
        backups = list(self.target.glob(".fish-config-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(
            (backups[0] / "config.fish").read_text(), "# user modified config\n"
        )
        self.assertEqual(
            (backups[0] / "conf.d" / "00-env.fish").read_text(),
            "# user modified env\n",
        )
        self.assertTrue((self.target / "conf.d" / "00-env.fish").is_symlink())
        self.assertIn(
            "# >>> fish-config managed >>>", (self.target / "config.fish").read_text()
        )

    def test_config_shim_preserves_unmanaged_lines_across_relink_and_unlink(self):
        self.assertEqual(
            self.run_link("link", "--target", str(self.target)).returncode, 0
        )
        cfg = self.target / "config.fish"
        docker_block = (
            "# The following lines were added by Docker Desktop to add commands to your PATH.\n"
            'export PATH="$PATH:/Users/todd/.docker/bin"\n'
            "# End of Docker Desktop section.\n"
        )
        cfg.write_text(cfg.read_text() + "\n" + docker_block)

        # Re-link preserves unmanaged lines while status remains ok.
        self.assertEqual(
            self.run_link("link", "--target", str(self.target)).returncode, 0
        )
        self.assertIn(docker_block, cfg.read_text())
        self.assertEqual(
            self.run_link("status", "--target", str(self.target)).returncode, 0
        )

        # Unlink removes only the managed block and keeps Docker Desktop lines.
        self.assertEqual(
            self.run_link("unlink", "--target", str(self.target)).returncode, 0
        )
        self.assertTrue(cfg.exists())
        self.assertEqual(cfg.read_text(), docker_block)

    def test_prunes_stale_repo_symlinks_only(self):
        (self.target / "conf.d").mkdir(parents=True)
        stale_repo_link = self.target / "conf.d" / "removed-old.fish"
        stale_repo_link.symlink_to(
            (self.repo / "fish" / "conf.d" / "removed-old.fish").resolve()
        )

        # Pre-reorg symlink pointing to repo root should update seamlessly without --force.
        legacy_env_link = self.target / "conf.d" / "00-env.fish"
        legacy_env_link.symlink_to((self.repo / "conf.d" / "00-env.fish").resolve())

        external_file = self.root / "external.fish"
        external_file.write_text("# third party\n")
        external_link = self.target / "conf.d" / "external.fish"
        external_link.symlink_to(external_file)

        res = self.run_link("link", "--target", str(self.target))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(stale_repo_link.is_symlink())
        self.assertTrue(legacy_env_link.is_symlink())
        self.assertEqual(
            legacy_env_link.resolve(),
            (self.repo / "fish" / "conf.d" / "00-env.fish").resolve(),
        )
        self.assertTrue(external_link.is_symlink())
        self.assertEqual(external_link.resolve(), external_file.resolve())

    def test_unlink_restores_clean_local_dir(self):
        self.assertEqual(
            self.run_link("link", "--target", str(self.target)).returncode, 0
        )
        (self.target / "fish_variables").write_text("SETUVAR test:1\n")
        (self.target / "conf.d" / "99-local.fish").write_text("set -gx KEEP 1\n")

        res = self.run_link("unlink", "--target", str(self.target))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse((self.target / "config.fish").exists())
        self.assertFalse((self.target / "conf.d" / "00-env.fish").exists())
        self.assertFalse((self.target / "functions" / "mkcd.fish").exists())
        self.assertEqual(
            (self.target / "fish_variables").read_text(), "SETUVAR test:1\n"
        )
        self.assertEqual(
            (self.target / "conf.d" / "99-local.fish").read_text(),
            "set -gx KEEP 1\n",
        )

    def test_refuses_self_target(self):
        for bad_target in (self.repo, self.repo / "fish"):
            res_link = self.run_link("link", "--target", str(bad_target))
            self.assertEqual(res_link.returncode, 1)
            self.assertIn("matches repository", res_link.stderr)

            res_unlink = self.run_link("unlink", "--target", str(bad_target))
            self.assertEqual(res_unlink.returncode, 1)
            self.assertIn("matches repository", res_unlink.stderr)

            res_status = self.run_link("status", "--target", str(bad_target))
            self.assertEqual(res_status.returncode, 1)
            self.assertIn("unmigrated", res_status.stdout)

    @unittest.skipUnless(FISH, "fish is required")
    def test_custom_clone_path_with_spaces_and_live_fish_execution(self):
        custom_repo = self.root / "my projects" / "it's fish-config"
        self.copy_tracked_repo(custom_repo)

        home = self.root / "custom_home"
        local_bin = home / ".local" / "bin"
        local_bin.mkdir(parents=True)
        xdg = self.root / "custom_xdg"
        target = xdg / "fish"

        res_link = self.run_link("link", "--target", str(target), repo=custom_repo)
        self.assertEqual(res_link.returncode, 0, res_link.stdout + res_link.stderr)

        # Add local.fish and a minimal Tide stub to verify startup end-to-end.
        (target / "local.fish").write_text("set -g LINKED_LOCAL_RAN yes\n")
        (target / "functions" / "tide.fish").write_text(
            "function tide\n"
            "    if contains -- --version $argv\n"
            "        echo 'tide, version 7.2.0'\n"
            "    end\n"
            "end\n"
        )

        env = {
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(xdg),
            "PATH": "/usr/bin:/bin",
            "COPILOT": "1",
            "TERM": "dumb",
        }
        fish_res = subprocess.run(
            [
                FISH,
                "--interactive",
                "-c",
                (
                    'contains -- "$HOME/.local/bin" $PATH; echo "local_bin=$status"; '
                    'functions -q mkcd; echo "mkcd=$status"; '
                    'echo "local_fish=$LINKED_LOCAL_RAN"; '
                    'echo "tide_pwd=$tide_pwd_bg_color"; '
                    'abbr --show | grep " fishconfig "'
                ),
            ],
            check=False,
            env=env,
            text=True,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(fish_res.returncode, 0, fish_res.stdout + fish_res.stderr)
        self.assertIn("local_bin=0", fish_res.stdout)
        self.assertIn("mkcd=0", fish_res.stdout)
        self.assertIn("local_fish=yes", fish_res.stdout)
        self.assertIn("tide_pwd=263f73", fish_res.stdout)
        expected_cfg = str((custom_repo / "fish" / "config.fish").resolve()).replace(
            "'", "\\'"
        )
        self.assertIn(expected_cfg, fish_res.stdout)


if __name__ == "__main__":
    unittest.main()
