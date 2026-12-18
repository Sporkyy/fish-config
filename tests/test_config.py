"""Isolated behavioral tests for Fish configuration and functions.

Run with: python3 -m unittest discover -s tests -v
"""

import os
import platform
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FISH_DIR = ROOT / "fish"
# Empty when Fish is missing, which skipUnless treats as false.
FISH = shutil.which("fish") or ""


@unittest.skipUnless(FISH, "fish is required")
class FishConfigTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="fish-config-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.xdg_config = self.root / "xdg_config"
        self.config = self.xdg_config / "fish"
        self.config.mkdir(parents=True)

        shutil.copy(FISH_DIR / "config.fish", self.config / "config.fish")
        (self.config / "conf.d").mkdir()
        for name in (
            "00-env.fish",
            "10-login.fish",
            "20-cachyos.fish",
            "_pure_init.fish",
            "pure.fish",
            "uv.env.fish",
        ):
            shutil.copy(FISH_DIR / "conf.d" / name, self.config / "conf.d" / name)
        (self.config / "functions").mkdir()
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
            shutil.copy(FISH_DIR / "functions" / name, self.config / "functions" / name)

        self.env = {
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.xdg_config),
            "PATH": "/usr/bin:/bin",
            "COPILOT": "1",
            "TERM": "dumb",
        }

    def run_fish(
        self,
        script,
        *,
        interactive=False,
        login=False,
        no_config=False,
        env=None,
        cwd=None,
        input_text=None,
    ):
        args = [FISH]
        if no_config:
            args.append("--no-config")
        if interactive:
            args.append("--interactive")
        if login:
            args.append("--login")
        return subprocess.run(
            args + ["-c", script],
            check=False,
            env=self.env if env is None else env,
            cwd=cwd,
            input=input_text,
            text=True,
            capture_output=True,
            timeout=20,
        )

    def write_linux_uname(self, bin_dir):
        # On Darwin, 00-env.fish prepends /opt/homebrew/bin and friends when they
        # exist, so a restricted PATH cannot hide host tools (eza, dust, macchina)
        # on a Mac. Report Linux so only the Linux prefixes apply, which keeps
        # tool-detection tests deterministic on every host.
        uname_exe = bin_dir / "uname"
        uname_exe.write_text("#!/bin/sh\necho Linux\n")
        uname_exe.chmod(0o755)

    def test_docker_bin_not_duplicated_and_no_hardcoded_user(self):
        docker_bin = self.home / ".docker" / "bin"
        docker_bin.mkdir(parents=True)

        res = self.run_fish(
            'printf "%s\\n" $PATH; echo "---"; source "$__fish_config_dir/config.fish"; printf "%s\\n" $PATH',
            interactive=True,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        before, after = res.stdout.split("---\n", 1)
        for output in (before, after):
            lines = output.splitlines()
            self.assertNotIn("/Users/todd/.docker/bin", lines)
            if platform.system() == "Darwin":
                self.assertEqual(lines.count(str(docker_bin)), 1)
            else:
                self.assertEqual(lines.count(str(docker_bin)), 0)

    def test_00_env_preserves_leading_venv_and_orders_preferred_without_leading(self):
        venv_bin = self.root / "project" / ".venv" / "bin"
        venv_bin.mkdir(parents=True)
        local_bin = self.home / ".local" / "bin"
        local_bin.mkdir(parents=True)

        # Subshell with activated virtualenv ahead of /usr/bin: keep venv_bin first.
        env_with_venv = dict(self.env, PATH=f"{venv_bin}:/usr/bin:/bin")
        res = self.run_fish('printf "%s\\n" $PATH', env=env_with_venv)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        paths = res.stdout.splitlines()
        self.assertEqual(paths[0], str(venv_bin))
        self.assertLess(paths.index(str(local_bin)), paths.index("/usr/bin"))

        # Direct 00-env.fish check under --login with leading venv_bin (bypassing OS path_helper).
        res_login = self.run_fish(
            'source "$XDG_CONFIG_HOME/fish/conf.d/00-env.fish"; printf "%s\\n" $PATH',
            login=True,
            no_config=True,
            env=env_with_venv,
        )
        self.assertEqual(res_login.returncode, 0, res_login.stdout + res_login.stderr)
        login_paths = res_login.stdout.splitlines()
        self.assertEqual(login_paths[0], str(venv_bin))
        self.assertLess(
            login_paths.index(str(local_bin)), login_paths.index("/usr/bin")
        )

        # Without a leading custom dir, ~/.local/bin precedes /usr/bin.
        res_plain = self.run_fish('printf "%s\\n" $PATH')
        self.assertEqual(res_plain.returncode, 0, res_plain.stdout + res_plain.stderr)
        plain_paths = res_plain.stdout.splitlines()
        self.assertLess(
            plain_paths.index(str(local_bin)), plain_paths.index("/usr/bin")
        )

    def test_00_env_adds_photon_bin_only_when_present(self):
        photon_bin = self.home / ".photon" / "bin"

        res_missing = self.run_fish('printf "%s\\n" $PATH')
        self.assertEqual(
            res_missing.returncode, 0, res_missing.stdout + res_missing.stderr
        )
        self.assertNotIn(str(photon_bin), res_missing.stdout.splitlines())

        photon_bin.mkdir(parents=True)
        env_with_photon = dict(self.env, PATH=f"{photon_bin}:/usr/bin:/bin")
        for env in (self.env, env_with_photon):
            res = self.run_fish('printf "%s\\n" $PATH', env=env)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            paths = res.stdout.splitlines()
            self.assertEqual(paths.count(str(photon_bin)), 1)
            self.assertLess(paths.index(str(photon_bin)), paths.index("/usr/bin"))

    @unittest.skipUnless(
        platform.system() == "Darwin", "macOS-specific VS Code .app bundle path"
    )
    def test_00_env_adds_macos_vscode_bin_to_path(self):
        vscode_bin = (
            self.home
            / "Applications"
            / "Visual Studio Code.app"
            / "Contents"
            / "Resources"
            / "app"
            / "bin"
        )
        vscode_bin.mkdir(parents=True)
        code_exe = vscode_bin / "code"
        code_exe.write_text("#!/bin/sh\nexit 0\n")
        code_exe.chmod(0o755)

        res = self.run_fish('command -s code; printf "%s\\n" $PATH')
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        lines = res.stdout.splitlines()
        self.assertEqual(lines[0], str(code_exe))
        self.assertIn(str(vscode_bin), lines[1:])

    def test_10_login_sets_magick_home_only_when_installed(self):
        fake_brew_prefix = self.root / "homebrew"
        fake_brew_bin = fake_brew_prefix / "bin"
        fake_brew_bin.mkdir(parents=True)
        brew_args_log = self.root / "brew_args.log"
        brew_exe = fake_brew_bin / "brew"
        brew_exe.write_text(
            "#!/bin/sh\n"
            f'printf "%s\\n" "$*" >> "{brew_args_log}"\n'
            f'echo "set -gx HOMEBREW_PREFIX \\"{fake_brew_prefix}\\";"\n'
        )
        brew_exe.chmod(0o755)

        env = dict(self.env, PATH=f"{fake_brew_bin}:/usr/bin:/bin")
        script = 'source "$XDG_CONFIG_HOME/fish/conf.d/10-login.fish"; set -q MAGICK_HOME; echo $status; echo "$MAGICK_HOME"'

        # Without opt/imagemagick: MAGICK_HOME must remain unset.
        res_missing = self.run_fish(script, login=True, no_config=True, env=env)
        self.assertEqual(
            res_missing.returncode, 0, res_missing.stdout + res_missing.stderr
        )
        self.assertEqual(res_missing.stdout.splitlines(), ["1", ""])
        self.assertEqual(brew_args_log.read_text().splitlines(), ["shellenv fish"])

        # With opt/imagemagick present: MAGICK_HOME is exported and bin added.
        magick_bin = fake_brew_prefix / "opt" / "imagemagick" / "bin"
        magick_bin.mkdir(parents=True)
        res_present = self.run_fish(
            script + '; contains -- "$MAGICK_HOME/bin" $PATH; echo $status',
            login=True,
            no_config=True,
            env=env,
        )
        self.assertEqual(
            res_present.returncode, 0, res_present.stdout + res_present.stderr
        )
        self.assertEqual(
            res_present.stdout.splitlines(),
            ["0", str(fake_brew_prefix / "opt" / "imagemagick"), "0"],
        )

    def test_mkcd_validation_spaces_and_leading_dash(self):
        work = self.root / "work"
        work.mkdir()

        for bad_call in ("mkcd", "mkcd ''", "mkcd one two"):
            res = self.run_fish(bad_call, cwd=work)
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            self.assertIn("Usage: mkcd <directory>", res.stderr)

        res_space = self.run_fish('mkcd "dir with spaces" && pwd -P', cwd=work)
        self.assertEqual(res_space.returncode, 0, res_space.stdout + res_space.stderr)
        self.assertEqual(
            res_space.stdout.strip(), str((work / "dir with spaces").resolve())
        )

        res_dash = self.run_fish('mkcd "-dash-dir" && pwd -P', cwd=work)
        self.assertEqual(res_dash.returncode, 0, res_dash.stdout + res_dash.stderr)
        self.assertEqual(res_dash.stdout.strip(), str((work / "-dash-dir").resolve()))

    def test_git_reset_safe_behavior(self):
        if not shutil.which("git"):
            self.skipTest("git is required")

        git_env = dict(
            self.env,
            PATH=os.environ.get("PATH", "/usr/bin:/bin"),
            GIT_AUTHOR_NAME="Test",
            GIT_AUTHOR_EMAIL="test@example.com",
            GIT_COMMITTER_NAME="Test",
            GIT_COMMITTER_EMAIL="test@example.com",
        )
        remote = self.root / "remote.git"
        repo = self.root / "repo"

        subprocess.run(
            ["git", "init", "--bare", "--initial-branch=main", str(remote)],
            check=True,
            env=git_env,
            capture_output=True,
        )
        subprocess.run(
            ["git", "clone", str(remote), str(repo)],
            check=True,
            env=git_env,
            capture_output=True,
        )
        (repo / "file.txt").write_text("v1\n")
        subprocess.run(
            ["git", "-C", str(repo), "add", "file.txt"],
            check=True,
            env=git_env,
            capture_output=True,
        )
        subprocess.run(
            ["git", "-C", str(repo), "commit", "-m", "init"],
            check=True,
            env=git_env,
            capture_output=True,
        )
        subprocess.run(
            ["git", "-C", str(repo), "push", "-u", "origin", "main"],
            check=True,
            env=git_env,
            capture_output=True,
        )

        # 1. Clean tree: no stash created, no misleading `git stash pop` prompt.
        res_clean = self.run_fish("git-reset-safe", env=git_env, cwd=repo)
        self.assertEqual(res_clean.returncode, 0, res_clean.stdout + res_clean.stderr)
        self.assertNotIn("git stash pop", res_clean.stdout)
        stash_list = subprocess.run(
            ["git", "-C", str(repo), "stash", "list"],
            check=True,
            text=True,
            capture_output=True,
        ).stdout
        self.assertEqual(stash_list, "")

        # 2. Failed fetch leaves local tracked/untracked changes untouched (not stashed).
        (repo / "file.txt").write_text("local edit\n")
        (repo / "untracked.txt").write_text("untracked\n")
        subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "remote",
                "set-url",
                "origin",
                str(self.root / "missing.git"),
            ],
            check=True,
            env=git_env,
            capture_output=True,
        )
        res_fail = self.run_fish("git-reset-safe", env=git_env, cwd=repo)
        self.assertNotEqual(res_fail.returncode, 0)
        self.assertEqual((repo / "file.txt").read_text(), "local edit\n")
        self.assertEqual((repo / "untracked.txt").read_text(), "untracked\n")
        stash_list = subprocess.run(
            ["git", "-C", str(repo), "stash", "list"],
            check=True,
            text=True,
            capture_output=True,
        ).stdout
        self.assertEqual(stash_list, "")

        # 3. Valid remote + dirty tree (tracked + untracked): stashes both and resets cleanly.
        subprocess.run(
            ["git", "-C", str(repo), "remote", "set-url", "origin", str(remote)],
            check=True,
            env=git_env,
            capture_output=True,
        )
        res_dirty = self.run_fish("git-reset-safe", env=git_env, cwd=repo)
        self.assertEqual(res_dirty.returncode, 0, res_dirty.stdout + res_dirty.stderr)
        self.assertIn("git stash pop", res_dirty.stdout)
        self.assertEqual((repo / "file.txt").read_text(), "v1\n")
        self.assertFalse((repo / "untracked.txt").exists())
        stash_show = subprocess.run(
            ["git", "-C", str(repo), "stash", "show", "-u", "--name-only"],
            check=True,
            text=True,
            capture_output=True,
        ).stdout
        self.assertIn("file.txt", stash_show)
        self.assertIn("untracked.txt", stash_show)

        # A remote file can overwrite untracked work even if Git status hides it.
        def git(*args):
            return subprocess.run(
                ["git", *args],
                cwd=repo,
                env=git_env,
                check=True,
                text=True,
                capture_output=True,
            ).stdout

        collision = repo / "collision.txt"
        collision.write_text("remote version\n")
        git("add", collision.name)
        git("commit", "-m", "Track collision.txt")
        git("push", "origin", "main")
        git("reset", "--hard", "HEAD^")
        collision.write_text("local untracked work\n")
        git("config", "status.showUntrackedFiles", "no")
        self.assertEqual(git("status", "--porcelain"), "")

        result = self.run_fish("git-reset-safe", env=git_env, cwd=repo)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("git stash pop", result.stdout)
        self.assertEqual(collision.read_text(), "remote version\n")
        self.assertEqual(
            git("show", "stash@{0}^3:collision.txt"), "local untracked work\n"
        )

    def test_git_resets_use_current_remote_default_branch(self):
        if not shutil.which("git"):
            self.skipTest("git is required")

        git_env = dict(
            self.env,
            PATH=os.environ.get("PATH", "/usr/bin:/bin"),
            GIT_AUTHOR_NAME="Test",
            GIT_AUTHOR_EMAIL="test@example.com",
            GIT_COMMITTER_NAME="Test",
            GIT_COMMITTER_EMAIL="test@example.com",
        )

        def git(cwd, *args):
            return subprocess.run(
                ["git", *args],
                cwd=cwd,
                env=git_env,
                check=True,
                text=True,
                capture_output=True,
            ).stdout

        remote = self.root / "remote.git"
        git(self.root, "init", "--bare", "--initial-branch=master", str(remote))
        seed = self.root / "seed"
        git(self.root, "clone", str(remote), str(seed))
        git(seed, "commit", "--allow-empty", "-m", "Master")
        git(seed, "push", "origin", "master")
        master = git(seed, "rev-parse", "HEAD")

        repo = self.root / "repo"
        git(self.root, "init", "--initial-branch=topic", str(repo))
        git(repo, "remote", "add", "-t", "master", "origin", str(remote))
        first = self.run_fish("git-reset-hard", env=git_env, cwd=repo)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), master)

        git(repo, "remote", "set-head", "origin", "master")
        git(seed, "checkout", "-b", "main")
        git(seed, "commit", "--allow-empty", "-m", "Main")
        git(seed, "push", "origin", "main")
        git(remote, "symbolic-ref", "HEAD", "refs/heads/main")
        main = git(seed, "rev-parse", "HEAD")

        for command in (
            "git-reset-hard",
            "git-reset-safe",
            "git-reset-nuclear --yes",
            "git-reset-scorched --yes",
            "git-reset-to-remote",
        ):
            with self.subTest(command=command):
                git(repo, "reset", "--hard", master.strip())
                result = self.run_fish(command, env=git_env, cwd=repo)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(git(repo, "rev-parse", "HEAD"), main)

        explicit = self.run_fish("git-reset-to-remote master", env=git_env, cwd=repo)
        self.assertEqual(explicit.returncode, 0, explicit.stdout + explicit.stderr)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), master)

        git(remote, "symbolic-ref", "HEAD", "refs/heads/missing")
        result = self.run_fish("git-reset-safe", env=git_env, cwd=repo)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot determine the default branch", result.stderr)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), master)

    @unittest.skipUnless(
        Path("/usr/share/cachyos-fish-config/cachyos-config.fish").is_file(),
        "requires the CachyOS preset",
    )
    def test_untar_extracts_named_archives_and_stdin(self):
        (self.root / "payload").write_text("contents\n")
        directories = ("named", "plain-stream", "gzip-stream")
        for directory in directories:
            (self.root / directory).mkdir()

        result = self.run_fish(
            r"""
            tar -cf plain.tar payload; or exit $status
            tar -czf compressed.tar.gz payload; or exit $status
            set -l untar (abbr --show | string match -rg '^abbr -a -- untar (.+)$' | string unescape)
            set -q untar[1]; or exit 1
            eval "$untar compressed.tar.gz -C named"; or exit $status
            cat plain.tar | eval "$untar - -C plain-stream"; or exit $status
            cat compressed.tar.gz | eval "$untar - -C gzip-stream"
            """,
            interactive=True,
            cwd=self.root,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for directory in directories:
            self.assertEqual(
                (self.root / directory / "payload").read_text(), "contents\n"
            )

    def test_abbreviations_path_jqp_and_duh(self):
        # Create fake bin dir with `jq` (and intentionally no `dust`) plus a space-containing PATH entry.
        fake_bin = self.root / "fakebin"
        fake_bin.mkdir()
        jq_exe = fake_bin / "jq"
        jq_exe.write_text("#!/bin/sh\nexit 0\n")
        jq_exe.chmod(0o755)
        self.write_linux_uname(fake_bin)

        spaced_dir = self.root / "Dir With Spaces" / "bin"
        spaced_dir.mkdir(parents=True)

        env = dict(self.env, PATH=f"{fake_bin}:{spaced_dir}:/usr/bin:/bin")
        res = self.run_fish(
            'abbr --show | grep -E " (path|jqp|duh) "; echo "---"; string join \\n -- $PATH',
            interactive=True,
            env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        abbr_out, path_out = res.stdout.split("---\n", 1)
        self.assertIn("abbr -a -- path 'string join \\\\n -- $PATH'", abbr_out)
        self.assertIn("abbr -a --set-cursor='%' -- jqp 'jq -C % | less -R'", abbr_out)
        self.assertIn(
            "abbr -a --set-cursor='%' -- duh 'du -h -d 1 % | sort -h'", abbr_out
        )
        self.assertIn(str(spaced_dir), path_out.splitlines())

    def test_colorterm_guards(self):
        # TERM=dumb -> COLORTERM unset
        res_dumb = self.run_fish(
            "set -q COLORTERM; echo $status",
            interactive=True,
            env=dict(self.env, TERM="dumb"),
        )
        self.assertEqual(res_dumb.returncode, 0, res_dumb.stdout + res_dumb.stderr)
        self.assertEqual(res_dumb.stdout.strip(), "1")

        # TERM_PROGRAM=Apple_Terminal -> COLORTERM unset
        res_apple = self.run_fish(
            "set -q COLORTERM; echo $status",
            interactive=True,
            env=dict(self.env, TERM="xterm-256color", TERM_PROGRAM="Apple_Terminal"),
        )
        self.assertEqual(res_apple.returncode, 0, res_apple.stdout + res_apple.stderr)
        self.assertEqual(res_apple.stdout.strip(), "1")

        # TERM=xterm-256color -> COLORTERM=truecolor
        res_truecolor = self.run_fish(
            'echo "$COLORTERM"',
            interactive=True,
            env=dict(self.env, TERM="xterm-256color", TERM_PROGRAM="iTerm.app"),
        )
        self.assertEqual(
            res_truecolor.returncode, 0, res_truecolor.stdout + res_truecolor.stderr
        )
        self.assertEqual(res_truecolor.stdout.strip(), "truecolor")

    def test_xdg_config_shortcuts_and_no_gh_copilot(self):
        fake_bin = self.root / "fakebin"
        fake_bin.mkdir()
        gh_exe = fake_bin / "gh"
        gh_exe.write_text("#!/bin/sh\nexit 0\n")
        gh_exe.chmod(0o755)

        env = dict(self.env, PATH=f"{fake_bin}:/usr/bin:/bin")
        res = self.run_fish(
            'abbr --show | grep -E " (reload|fishconfig|ghcs|ghce|cps|cpe) "; echo "---"; functions reload-config',
            interactive=True,
            env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        abbr_out, fn_out = res.stdout.split("---\n", 1)
        self.assertIn(
            "abbr -a -- reload 'source \"$__fish_config_dir/config.fish\"'", abbr_out
        )
        self.assertIn(
            "abbr -a -- fishconfig 'code \"$__fish_config_dir/config.fish\"'", abbr_out
        )
        for retired in ("ghcs", "ghce", "cps", "cpe"):
            self.assertNotIn(f" {retired} ", abbr_out)
        self.assertIn('source "$__fish_config_dir/config.fish"', fn_out)

    def test_git_reset_nuclear_and_scorched_confirm_and_master_branch(self):
        if not shutil.which("git"):
            self.skipTest("git is required")

        git_env = dict(
            self.env,
            PATH=os.environ.get("PATH", "/usr/bin:/bin"),
            GIT_AUTHOR_NAME="Test",
            GIT_AUTHOR_EMAIL="test@example.com",
            GIT_COMMITTER_NAME="Test",
            GIT_COMMITTER_EMAIL="test@example.com",
        )
        remote = self.root / "remote_master.git"
        repo = self.root / "repo_master"

        subprocess.run(
            ["git", "init", "--bare", "--initial-branch=master", str(remote)],
            check=True,
            env=git_env,
            capture_output=True,
        )
        subprocess.run(
            ["git", "clone", str(remote), str(repo)],
            check=True,
            env=git_env,
            capture_output=True,
        )
        (repo / ".gitignore").write_text("ignored.txt\n")
        (repo / "file.txt").write_text("v1\n")
        subprocess.run(
            ["git", "-C", str(repo), "add", ".gitignore", "file.txt"],
            check=True,
            env=git_env,
            capture_output=True,
        )
        subprocess.run(
            ["git", "-C", str(repo), "commit", "-m", "init"],
            check=True,
            env=git_env,
            capture_output=True,
        )
        subprocess.run(
            ["git", "-C", str(repo), "push", "-u", "origin", "master"],
            check=True,
            env=git_env,
            capture_output=True,
        )
        subprocess.run(
            ["git", "-C", str(repo), "remote", "set-head", "origin", "master"],
            check=True,
            env=git_env,
            capture_output=True,
        )

        (repo / "file.txt").write_text("dirty\n")
        (repo / "untracked.txt").write_text("untracked\n")
        (repo / "ignored.txt").write_text("ignored\n")

        # Declining confirmation aborts both nuclear and scorched without touching files.
        for cmd in ("git-reset-nuclear", "git-reset-scorched"):
            res_abort = self.run_fish(cmd, env=git_env, cwd=repo, input_text="n\n")
            self.assertNotEqual(res_abort.returncode, 0)
            self.assertIn("Aborted.", res_abort.stdout)
            self.assertEqual((repo / "file.txt").read_text(), "dirty\n")
            self.assertTrue((repo / "untracked.txt").exists())
            self.assertTrue((repo / "ignored.txt").exists())

        # git-reset-nuclear --yes removes tracked changes and untracked files, preserves ignored.
        res_nuclear = self.run_fish("git-reset-nuclear --yes", env=git_env, cwd=repo)
        self.assertEqual(
            res_nuclear.returncode, 0, res_nuclear.stdout + res_nuclear.stderr
        )
        self.assertEqual((repo / "file.txt").read_text(), "v1\n")
        self.assertFalse((repo / "untracked.txt").exists())
        self.assertTrue((repo / "ignored.txt").exists())

        # git-reset-scorched --yes removes ignored files too and resets to origin/master.
        (repo / "file.txt").write_text("dirty2\n")
        res_scorched = self.run_fish("git-reset-scorched --yes", env=git_env, cwd=repo)
        self.assertEqual(
            res_scorched.returncode, 0, res_scorched.stdout + res_scorched.stderr
        )
        self.assertEqual((repo / "file.txt").read_text(), "v1\n")
        self.assertFalse((repo / "ignored.txt").exists())

    def test_php_cs_fixer_prefers_homebrew_prefix_without_invoking_brew(self):
        prefix = self.root / "brew_prefix"
        php_bin = prefix / "opt" / "php@8.5" / "bin" / "php"
        php_bin.parent.mkdir(parents=True)
        php_bin.write_text('#!/bin/sh\necho "ran_php:$*"\n')
        php_bin.chmod(0o755)

        fixer_dir = prefix / "opt" / "php-cs-fixer" / "libexec"
        fixer_dir.mkdir(parents=True)
        phar = fixer_dir / "php-cs-fixer.phar"
        phar.write_text("stub")

        # Put a failing brew stub on PATH to prove php-cs-fixer doesn't spawn brew.
        fake_bin = self.root / "fakebin_brew"
        fake_bin.mkdir()
        brew_stub = fake_bin / "brew"
        brew_stub.write_text(
            "#!/bin/sh\necho 'brew should not be called' >&2\nexit 99\n"
        )
        brew_stub.chmod(0o755)

        env = dict(
            self.env, HOMEBREW_PREFIX=str(prefix), PATH=f"{fake_bin}:/usr/bin:/bin"
        )
        res = self.run_fish("php-cs-fixer fix --dry-run", env=env)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), f"ran_php:{phar} fix --dry-run")

    def test_vendor_pure_masked_and_fish_title_works(self):
        res_nonint = self.run_fish(
            'set -q _pure_fresh_session; echo "fresh=$status"; '
            'set -q VIRTUAL_ENV_DISABLE_PROMPT; echo "venv=$status"'
        )
        self.assertEqual(
            res_nonint.returncode, 0, res_nonint.stdout + res_nonint.stderr
        )
        self.assertEqual(res_nonint.stdout.splitlines(), ["fresh=1", "venv=1"])

        res_int = self.run_fish(
            'functions --handlers-type generic | grep -F "_pure_prompt_new_line"; '
            'echo "handler_grep=$status"; fish_title',
            interactive=True,
        )
        self.assertEqual(res_int.returncode, 0, res_int.stdout + res_int.stderr)
        self.assertEqual(res_int.stderr, "")
        lines = res_int.stdout.splitlines()
        self.assertEqual(lines[0], "handler_grep=1")
        self.assertTrue(len(lines) >= 2 and lines[1].strip() != "")

    def test_00_env_sets_homebrew_and_magick_in_nonlogin_shell(self):
        prefix = self.root / "homebrew"
        brew_bin = prefix / "bin"
        brew_bin.mkdir(parents=True)
        brew_exe = brew_bin / "brew"
        brew_exe.write_text(
            "#!/bin/sh\necho 'brew should not be executed in 00-env' >&2\nexit 99\n"
        )
        brew_exe.chmod(0o755)
        (prefix / "Homebrew").mkdir()
        magick_bin = prefix / "opt" / "imagemagick" / "bin"
        magick_bin.mkdir(parents=True)

        env = dict(self.env, PATH=f"{brew_bin}:/usr/bin:/bin")
        res = self.run_fish(
            'printf "%s\\n" "$HOMEBREW_PREFIX" "$HOMEBREW_CELLAR" "$HOMEBREW_REPOSITORY" "$MAGICK_HOME"; '
            'contains -- "$MAGICK_HOME/bin" $PATH; echo $status',
            env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(
            res.stdout.splitlines(),
            [
                str(prefix),
                str(prefix / "Cellar"),
                str(prefix / "Homebrew"),
                str(prefix / "opt" / "imagemagick"),
                "0",
            ],
        )

    @unittest.skipUnless(
        platform.system() == "Darwin" and Path("/opt/local/share/man").is_dir(),
        "requires macOS MacPorts /opt/local/share/man",
    )
    def test_10_login_preserves_macports_manpath_before_homebrew(self):
        fake_brew_prefix = self.root / "homebrew"
        fake_brew_bin = fake_brew_prefix / "bin"
        fake_brew_bin.mkdir(parents=True)
        (fake_brew_prefix / "share" / "man").mkdir(parents=True)
        brew_exe = fake_brew_bin / "brew"
        brew_exe.write_text(
            "#!/bin/sh\n"
            f'echo "set -gx HOMEBREW_PREFIX \\"{fake_brew_prefix}\\";"\n'
            f'echo "set -q MANPATH[1] || set MANPATH \\"\\"; set -gx MANPATH \\"{fake_brew_prefix}/share/man\\" \\$MANPATH;"\n'
        )
        brew_exe.chmod(0o755)

        env = dict(
            self.env,
            PATH=f"{fake_brew_bin}:/usr/bin:/bin",
            MANPATH="/opt/local/share/man:",
        )
        res = self.run_fish(
            'source "$XDG_CONFIG_HOME/fish/conf.d/10-login.fish"; printf "<%s>\\n" $MANPATH',
            login=True,
            no_config=True,
            env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        entries = res.stdout.splitlines()
        self.assertEqual(entries[0], "</opt/local/share/man>")
        self.assertIn(f"<{fake_brew_prefix}/share/man>", entries[1:])
        self.assertIn("<>", entries)

    def test_fish_greeting_suppresses_default_runs_once_and_skips_reload_or_agents(
        self,
    ):
        # Fresh clone with no macchina/fastfetch and no fish_variables: silent greeting.
        empty_bin = self.root / "empty_bin"
        empty_bin.mkdir()
        self.write_linux_uname(empty_bin)
        clean_env = {
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.xdg_config),
            "PATH": str(empty_bin),
            "TERM": "xterm-256color",
        }
        res_empty = self.run_fish("fish_greeting", interactive=True, env=clean_env)
        self.assertEqual(res_empty.returncode, 0, res_empty.stdout + res_empty.stderr)
        self.assertEqual(res_empty.stdout, "")

        # With fake macchina: prints once, skips reload and child subshells.
        fake_bin = self.root / "banner_bin"
        fake_bin.mkdir()
        macchina = fake_bin / "macchina"
        macchina.write_text("#!/bin/sh\necho BANNER_OK\n")
        macchina.chmod(0o755)
        banner_env = dict(clean_env, PATH=f"{fake_bin}:{empty_bin}")
        res_once = self.run_fish(
            'fish_greeting; source "$__fish_config_dir/config.fish"; fish_greeting; '
            'set -l f (status fish-path); "$f" --interactive -c fish_greeting',
            interactive=True,
            env=banner_env,
        )
        self.assertEqual(res_once.returncode, 0, res_once.stdout + res_once.stderr)
        self.assertEqual(res_once.stdout.splitlines(), ["BANNER_OK"])

        # Agent env vars and VS Code skip the banner, and agent vars get minimal prompt.
        for extra in (
            {"CLAUDECODE": "1"},
            {"ANTIGRAVITY_AGENT": "1"},
            {"CURSOR_AGENT": "true"},
        ):
            agent_env = dict(banner_env, **extra)
            res_agent = self.run_fish(
                'fish_greeting; echo "---"; fish_prompt',
                interactive=True,
                env=agent_env,
            )
            self.assertEqual(
                res_agent.returncode, 0, res_agent.stdout + res_agent.stderr
            )
            greeting_out, prompt_out = res_agent.stdout.split("---\n", 1)
            self.assertEqual(greeting_out, "")
            self.assertTrue(prompt_out.endswith("$ "))

        vscode_env = dict(banner_env, TERM_PROGRAM="vscode")
        res_vscode = self.run_fish("fish_greeting", interactive=True, env=vscode_env)
        self.assertEqual(
            res_vscode.returncode, 0, res_vscode.stdout + res_vscode.stderr
        )
        self.assertNotIn("BANNER_OK", res_vscode.stdout)

    def test_bat_manpager_local_fish_and_fallback_abbreviations(self):
        fake_bin = self.root / "tool_bin"
        fake_bin.mkdir()
        self.write_linux_uname(fake_bin)
        for tool in ("bat", "col", "brew", "docker"):
            exe = fake_bin / tool
            exe.write_text("#!/bin/sh\nexit 0\n")
            exe.chmod(0o755)

        (self.config / "local.fish").write_text('abbr -a custom_local "echo local"\n')
        env = dict(self.env, PATH=str(fake_bin))
        res = self.run_fish(
            'printf "%s\\n" "$MANROFFOPT" "$MANPAGER"; echo "---"; '
            'abbr --show | string match -re " (lt|lta|lsize|brewinfo|dstopall|custom_local) "',
            interactive=True,
            env=env,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        env_out, abbr_out = res.stdout.split("---\n", 1)
        self.assertEqual(
            env_out.splitlines(), ["-c", "sh -c 'col -bx | bat -l man -p'"]
        )
        self.assertIn("abbr -a -- lt ", abbr_out)
        self.assertIn("abbr -a -- lta ", abbr_out)
        self.assertNotIn("ls -R", abbr_out)
        self.assertIn("abbr -a -- lsize 'ls -AlhS", abbr_out)
        self.assertIn("(count $leaves) -gt 0", abbr_out)
        self.assertIn("(count $ids) -gt 0", abbr_out)
        self.assertIn("abbr -a -- custom_local 'echo local'", abbr_out)

    @unittest.skipIf(
        Path("/Applications/Privileges.app/Contents/MacOS/PrivilegesCLI").exists(),
        "real PrivilegesCLI installed on host",
    )
    def test_sudo_elevation_skips_help_noninteractive_and_elevates_commands(self):
        priv_cli = (
            self.home
            / "Applications"
            / "Privileges.app"
            / "Contents"
            / "MacOS"
            / "PrivilegesCLI"
        )
        priv_cli.parent.mkdir(parents=True)
        log_file = self.root / "sudo_calls.log"
        priv_cli.write_text(f'#!/bin/sh\necho "priv:$*" >> "{log_file}"\n')
        priv_cli.chmod(0o755)

        fake_bin = self.root / "sudo_bin"
        fake_bin.mkdir()
        dsedit = fake_bin / "dseditgroup"
        dsedit.write_text("#!/bin/sh\nexit 1\n")
        dsedit.chmod(0o755)
        sudo_stub = fake_bin / "sudo"
        sudo_stub.write_text(f'#!/bin/sh\necho "sudo:$*" >> "{log_file}"\n')
        sudo_stub.chmod(0o755)

        env = dict(self.env, USER="todd", PATH=f"{fake_bin}:/usr/bin:/bin")
        for call in (
            "sudo",
            "sudo -h",
            "sudo --version",
            "sudo -k",
            "sudo -n true",
            "sudo -u root -n true",
        ):
            log_file.write_text("")
            res = self.run_fish(call, env=env)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            calls = log_file.read_text().splitlines()
            self.assertFalse(
                any(c.startswith("priv:") for c in calls),
                f"{call} unexpectedly elevated: {calls}",
            )
            self.assertTrue(
                any(c.startswith("sudo:") for c in calls),
                f"{call} did not invoke sudo: {calls}",
            )

        for call in ("sudo whoami", "sudo -u root tail -n 20 /tmp/x"):
            log_file.write_text("")
            res = self.run_fish(call, env=env)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            calls = log_file.read_text().splitlines()
            self.assertEqual(
                calls[0], "priv:--add", f"{call} did not elevate first: {calls}"
            )
            self.assertTrue(
                calls[1].startswith("sudo:"), f"{call} did not invoke sudo: {calls}"
            )

    def test_uv_env_sources_local_bin_env_when_present(self):
        res_absent = self.run_fish('set -q UV_TEST_HOOK_LOADED; echo "loaded=$status"')
        self.assertEqual(
            res_absent.returncode, 0, res_absent.stdout + res_absent.stderr
        )
        self.assertEqual(res_absent.stdout.splitlines(), ["loaded=1"])

        local_bin = self.home / ".local" / "bin"
        local_bin.mkdir(parents=True)
        (local_bin / "env.fish").write_text("set -gx UV_TEST_HOOK_LOADED 1\n")

        res_present = self.run_fish(
            'set -q UV_TEST_HOOK_LOADED; echo "loaded=$status:$UV_TEST_HOOK_LOADED"'
        )
        self.assertEqual(
            res_present.returncode, 0, res_present.stdout + res_present.stderr
        )
        self.assertEqual(res_present.stdout.splitlines(), ["loaded=0:1"])


if __name__ == "__main__":
    unittest.main()
