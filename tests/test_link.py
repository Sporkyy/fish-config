"""Isolated tests for scripts/link.py multi-topic symlink and shim management."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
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

        for topic in ("git", "gh", "home", "alacritty", "iterm2"):
            shutil.copytree(ROOT / topic, dest_repo / topic)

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


class MultiTopicLinkTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="fish-topics-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.xdg_config = self.home / ".config"
        self.system_apps = self.root / "SystemApplications"
        self.system_apps.mkdir()
        self.user_apps = self.home / "Applications"
        self.user_apps.mkdir()
        self.empty_bin = self.root / "empty-bin"
        self.empty_bin.mkdir()
        self.repo = self.root / "repo"
        LinkManagerTest.copy_tracked_repo(self, self.repo)  # type: ignore[arg-type]

    def run_link(
        self,
        *args: str,
        os_name: str = "darwin",
        path_env: str | None = None,
        extra_env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        run_env = dict(os.environ)
        run_env.pop("FISH_CONFIG_DIR", None)
        run_env.pop("XDG_CONFIG_HOME", None)
        run_env.pop("DOTFILES_SYSTEM_APPS_DIR", None)
        run_env["HOME"] = str(self.home)
        run_env["PATH"] = str(self.empty_bin) if path_env is None else path_env
        if extra_env:
            run_env.update(extra_env)
        return subprocess.run(
            [
                sys.executable,
                str(self.repo / "scripts" / "link.py"),
                *args,
                "--home",
                str(self.home),
                "--xdg-config",
                str(self.xdg_config),
                "--os",
                os_name,
                "--system-apps",
                str(self.system_apps),
            ],
            check=False,
            env=run_env,
            text=True,
            capture_output=True,
            timeout=20,
        )

    def test_multi_topic_darwin_app_detection_and_idempotency(self) -> None:
        # Install iTerm.app only (not Alacritty.app), mirroring mac-studio.
        (self.user_apps / "iTerm.app").mkdir()

        res = self.run_link("link", os_name="darwin")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        # Core topics linked.
        self.assertTrue((self.xdg_config / "fish" / "config.fish").is_file())
        self.assertTrue((self.xdg_config / "git" / "config").is_symlink())
        self.assertEqual(
            (self.xdg_config / "git" / "os.gitconfig").resolve(),
            (self.repo / "git" / "config.macos").resolve(),
        )
        self.assertEqual(
            (self.xdg_config / "git" / "ignore").resolve(),
            (self.repo / "git" / "ignore").resolve(),
        )
        self.assertFalse((self.xdg_config / "git" / "local.example").exists())
        self.assertEqual(
            (self.xdg_config / "gh" / "config.yml").resolve(),
            (self.repo / "gh" / "config.yml").resolve(),
        )
        self.assertTrue((self.home / ".hushlogin").is_symlink())
        self.assertEqual(
            (self.home / ".hushlogin").resolve(),
            (self.repo / "home" / "hushlogin").resolve(),
        )

        # Alacritty skipped and directory not created; iTerm2 Dynamic Profile linked.
        self.assertFalse((self.xdg_config / "alacritty").exists())
        iterm_dest = (
            self.home
            / "Library"
            / "Application Support"
            / "iTerm2"
            / "DynamicProfiles"
            / "quoin.json"
        )
        self.assertTrue(iterm_dest.is_symlink())
        self.assertEqual(
            iterm_dest.resolve(),
            (self.repo / "iterm2" / "DynamicProfiles" / "quoin.json").resolve(),
        )

        # Idempotent re-run prints nothing.
        res_again = self.run_link("link", os_name="darwin")
        self.assertEqual(res_again.returncode, 0, res_again.stdout + res_again.stderr)
        self.assertEqual(res_again.stdout.strip(), "")

        # Status exits 0 and reports alacritty as skipped.
        status_res = self.run_link("status", os_name="darwin")
        self.assertEqual(
            status_res.returncode, 0, status_res.stdout + status_res.stderr
        )
        self.assertIn("[alacritty] skipped (not installed)", status_res.stdout)

    def test_linux_selects_linux_variants_and_skips_iterm2(self) -> None:
        # Put a fake alacritty executable on PATH.
        fake_bin = self.root / "bin"
        fake_bin.mkdir()
        alacritty_bin = fake_bin / "alacritty"
        alacritty_bin.write_text("#!/bin/sh\nexit 0\n")
        alacritty_bin.chmod(0o755)

        res = self.run_link(
            "link", os_name="linux", path_env=f"{fake_bin}:/usr/bin:/bin"
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        self.assertEqual(
            (self.xdg_config / "git" / "os.gitconfig").resolve(),
            (self.repo / "git" / "config.linux").resolve(),
        )
        self.assertEqual(
            (self.xdg_config / "alacritty" / "alacritty.toml").resolve(),
            (self.repo / "alacritty" / "alacritty.linux.toml").resolve(),
        )
        self.assertEqual(
            (self.xdg_config / "alacritty" / "themes" / "quoin.toml").resolve(),
            (self.repo / "alacritty" / "themes" / "quoin.toml").resolve(),
        )
        self.assertEqual(
            (self.home / ".hushlogin").resolve(),
            (self.repo / "home" / "hushlogin").resolve(),
        )
        self.assertFalse((self.home / "Library").exists())

        status_res = self.run_link(
            "status", os_name="linux", path_env=f"{fake_bin}:/usr/bin:/bin"
        )
        self.assertEqual(
            status_res.returncode, 0, status_res.stdout + status_res.stderr
        )
        self.assertIn("[iterm2] skipped (darwin only)", status_res.stdout)

    def test_home_topic_replaces_empty_hushlogin_and_scopes_unlink(self) -> None:
        (self.home / ".hushlogin").write_bytes(b"")
        stale_home_link = self.home / ".old-home-link"
        stale_home_link.symlink_to((self.repo / "home" / "removed").resolve())
        other_topic_link = self.home / ".other-topic-link"
        other_topic_link.symlink_to((self.repo / "git" / "config").resolve())

        res_link = self.run_link("link", "--topics", "home", os_name="darwin")
        self.assertEqual(res_link.returncode, 0, res_link.stdout + res_link.stderr)
        self.assertTrue((self.home / ".hushlogin").is_symlink())
        self.assertEqual(
            (self.home / ".hushlogin").resolve(),
            (self.repo / "home" / "hushlogin").resolve(),
        )
        self.assertFalse(stale_home_link.is_symlink())
        self.assertTrue(other_topic_link.is_symlink())

        res_status = self.run_link("status", "--topics", "home", os_name="darwin")
        self.assertEqual(
            res_status.returncode, 0, res_status.stdout + res_status.stderr
        )

        res_unlink = self.run_link("unlink", "--topics", "home", os_name="darwin")
        self.assertEqual(
            res_unlink.returncode, 0, res_unlink.stdout + res_unlink.stderr
        )
        self.assertFalse((self.home / ".hushlogin").exists())
        self.assertTrue(other_topic_link.is_symlink())

    def test_local_overrides_explicit_topics_and_unknown_topic(self) -> None:
        (self.user_apps / "Alacritty.app").mkdir()
        self.xdg_config.mkdir(parents=True)
        (self.xdg_config / "fish-config-local.toml").write_text(
            'disable = ["alacritty"]\n'
        )

        # Local override disables alacritty even when Alacritty.app exists.
        res = self.run_link("link", os_name="darwin")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse((self.xdg_config / "alacritty").exists())

        # Explicit --topics overrides missing-app and local disable.
        res_explicit = self.run_link("link", "--topics", "alacritty", os_name="darwin")
        self.assertEqual(
            res_explicit.returncode, 0, res_explicit.stdout + res_explicit.stderr
        )
        self.assertEqual(
            (self.xdg_config / "alacritty" / "alacritty.toml").resolve(),
            (self.repo / "alacritty" / "alacritty.macos.toml").resolve(),
        )

        # Unknown topic fails clearly.
        bad = self.run_link("status", "--topics", "nonexistent")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("unknown topic", bad.stderr)

    def test_atomic_conflict_preflight_and_force_and_unlink(self) -> None:
        (self.xdg_config / "gh").mkdir(parents=True)
        (self.xdg_config / "gh" / "config.yml").write_text("git_protocol: ssh\n")

        # Conflict in gh must abort without mutating fish or git.
        res_fail = self.run_link("link", "--topics", "fish,git,gh", os_name="darwin")
        self.assertEqual(res_fail.returncode, 1)
        self.assertIn("conflict:", res_fail.stderr)
        self.assertFalse((self.xdg_config / "fish").exists())
        self.assertFalse((self.xdg_config / "git").exists())

        # --force backs up conflict and links everything.
        res_force = self.run_link(
            "link", "--force", "--topics", "fish,git,gh", os_name="darwin"
        )
        self.assertEqual(res_force.returncode, 0, res_force.stdout + res_force.stderr)
        backups = list((self.xdg_config / "gh").glob(".fish-config-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0] / "config.yml").read_text(), "git_protocol: ssh\n")

        # Host-local untracked files survive unlink.
        (self.xdg_config / "git" / "local").write_text("[user]\n\tname = Test\n")
        (self.xdg_config / "gh" / "hosts.yml").write_text("github.com:\n")
        (self.xdg_config / "fish" / "fish_variables").write_text("SETUVAR x:1\n")

        res_unlink = self.run_link(
            "unlink", "--topics", "fish,git,gh", os_name="darwin"
        )
        self.assertEqual(
            res_unlink.returncode, 0, res_unlink.stdout + res_unlink.stderr
        )
        self.assertFalse((self.xdg_config / "git" / "config").exists())
        self.assertFalse((self.xdg_config / "gh" / "config.yml").exists())
        self.assertTrue((self.xdg_config / "git" / "local").is_file())
        self.assertTrue((self.xdg_config / "gh" / "hosts.yml").is_file())
        self.assertTrue((self.xdg_config / "fish" / "fish_variables").is_file())

    def test_gitconfig_shadowing_note_and_dry_run(self) -> None:
        dry = self.run_link("link", "--dry-run", "--topics", "git", os_name="darwin")
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("[git] link config", dry.stdout)
        self.assertFalse((self.xdg_config / "git").exists())

        self.assertEqual(
            self.run_link("link", "--topics", "git", os_name="darwin").returncode, 0
        )
        (self.home / ".gitconfig").write_text("[user]\n\tname = Legacy\n")
        status_res = self.run_link("status", "--topics", "git", os_name="darwin")
        self.assertEqual(
            status_res.returncode, 0, status_res.stdout + status_res.stderr
        )
        self.assertIn("~/.gitconfig exists and overrides", status_res.stdout)

    def test_terminal_and_git_configs_are_valid(self) -> None:
        # Parse Alacritty TOML files.
        for path in (
            ROOT / "alacritty" / "themes" / "quoin.toml",
            ROOT / "alacritty" / "alacritty.macos.toml",
            ROOT / "alacritty" / "alacritty.linux.toml",
        ):
            parsed = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertIsInstance(parsed, dict)

        # Parse iTerm2 Dynamic Profile JSON.
        iterm_data = json.loads(
            (ROOT / "iterm2" / "DynamicProfiles" / "quoin.json").read_text(
                encoding="utf-8"
            )
        )
        profiles = iterm_data["Profiles"]
        self.assertEqual(len(profiles), 1)
        prof = profiles[0]
        self.assertEqual(prof["Name"], "Quoin")
        self.assertTrue(prof["Guid"])
        self.assertEqual(prof["Dynamic Profile Parent Name"], "Default")
        self.assertEqual(prof["Custom Command"], "No")
        for idx in range(16):
            self.assertIn(f"Ansi {idx} Color", prof)
        for key in (
            "Background Color",
            "Bold Color",
            "Cursor Color",
            "Cursor Text Color",
            "Foreground Color",
            "Selected Text Color",
            "Selection Color",
        ):
            self.assertIn(key, prof)

        # Verify Git reads linked XDG config + ignore + local include and falls back without delta.
        self.assertEqual(
            self.run_link("link", "--topics", "git", os_name="linux").returncode, 0
        )
        (self.xdg_config / "git" / "local").write_text(
            "[user]\n\tname = Test User\n\temail = test@example.com\n"
        )
        sample_repo = self.root / "sample-git"
        sample_repo.mkdir()
        git_env = {
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.xdg_config),
            "GIT_CONFIG_SYSTEM": os.devnull,
            "PATH": "/usr/bin:/bin",
        }

        def run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
            proc = subprocess.run(
                ["git", *args],
                cwd=sample_repo,
                env=git_env,
                text=True,
                capture_output=True,
                timeout=20,
                check=False,
            )
            if check and proc.returncode != 0:
                self.fail(
                    f"git {' '.join(args)} failed ({proc.returncode}): {proc.stdout}\n{proc.stderr}"
                )
            return proc

        run_git("init", "-b", "main")
        (sample_repo / "README.md").write_text("hi\n")
        run_git("add", "README.md")
        run_git("commit", "-m", "Init")

        self.assertEqual(
            run_git("config", "--get", "user.name").stdout.strip(), "Test User"
        )
        self.assertEqual(
            run_git("config", "--get", "user.email").stdout.strip(), "test@example.com"
        )
        self.assertTrue(
            run_git("config", "--get", "core.pager")
            .stdout.strip()
            .endswith("less -FRX'")
        )
        self.assertTrue(
            run_git("config", "--get", "interactive.diffFilter")
            .stdout.strip()
            .endswith("cat'")
        )
        self.assertEqual(
            run_git("config", "--get", "pull.rebase").stdout.strip(), "true"
        )
        self.assertEqual(
            run_git("config", "--get", "credential.https://github.com.helper")
            .stdout.splitlines()[-1]
            .strip(),
            "!/usr/bin/gh auth git-credential",
        )
        for ignored in (
            ".DS_Store",
            ".thumbnails/foo.png",
            "a/.claude/settings.local.json",
        ):
            chk = run_git("check-ignore", ignored, check=False)
            self.assertEqual(chk.returncode, 0, f"{ignored} should be ignored")
        # Pager fallback must actually execute cleanly even when delta is absent from PATH.
        paginated = run_git("--paginate", "log", "-n", "1", "--stat")
        self.assertIn("Init", paginated.stdout)


if __name__ == "__main__":
    unittest.main()
