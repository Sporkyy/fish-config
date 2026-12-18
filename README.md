# fish config

Shared fish configuration for my 3 Macs (MacBook Pro, Intel Mac Mini, and a third Mac) and 1 CachyOS
gaming PC. The repository lives in a standalone project folder—`~/GitHub/fish-config` on the Macs,
and `~/Documents/GitHub/fish-config` on this CachyOS PC (matching the rest of that host's GitHub
checkouts under `~/Documents/GitHub/`). `scripts/link.py` resolves its own repository path
dynamically, so `make link` works from whichever folder you clone into. Repository docs and tooling
stay at the root (`README.md`, `AGENTS.md`, `TODO.md`, `Makefile`, `scripts/`, `tests/`) while
managed configurations live in topic folders (`fish/`, `git/`, `gh/`, `home/`, `alacritty/`,
`iterm2/`) and are linked selectively into `~`, `~/.config/`, and host app directories.

## What syncs

- `fish/config.fish`: interactive abbreviations, `fish_greeting` banner, `bat` `MANPAGER`, prompt
  and terminal integrations (sourced from a host-local loader shim at `~/.config/fish/config.fish`).
- `fish/conf.d/*.fish`: `00-env.fish`, `10-login.fish`, `20-cachyos.fish`, `_pure_init.fish`,
  `pure.fish`, and `uv.env.fish` (linked individually into `~/.config/fish/conf.d/`).
- `fish/functions/*.fish`: shared helpers, including `brewup`, `fish_title`, `php-cs-fixer`, and
  `sudo` (linked individually into `~/.config/fish/functions/`).
- `fish/fish_plugins`: Fisher plugin manifest (linked into `~/.config/fish/`).
- `fish/tide-colors.fish`: Quoin color overrides, restored at interactive startup (linked into
  `~/.config/fish/`).
- `fish/tide-theme.fish` and `fish/tide-theme-dump.fish`: saved prompt snapshot and dump script (run
  from the repository, not linked into `~/.config/fish/`).
- `git/`: shared XDG Git config (`config` -> `~/.config/git/config`), OS credential defaults
  (`config.macos`/`config.linux` -> `~/.config/git/os.gitconfig`), unified ignore rules (`ignore` ->
  `~/.config/git/ignore`), and host-local template `git/local.example` (for `~/.config/git/local`).
- `gh/`: GitHub CLI config (`config.yml` -> `~/.config/gh/config.yml`; `hosts.yml` stays local).
- `home/`: default home-directory dotfiles (`hushlogin` -> `~/.hushlogin`, silencing login banners
  across macOS terminals).
- `alacritty/`: Quoin palette (`themes/quoin.toml`) and OS-scoped `alacritty.toml`
  (`alacritty.macos.toml`/`alacritty.linux.toml`), linked automatically only when Alacritty is
  installed (`mac-studio` skips it).
- `iterm2/`: iTerm2 Dynamic Profile (`DynamicProfiles/quoin.json` ->
  `~/Library/Application Support/iTerm2/DynamicProfiles/quoin.json` on macOS when `iTerm.app` is
  installed, inheriting fonts from `Default`).
- `scripts/link.py` and `Makefile`: idempotent, OS- and app-aware multi-topic symlink/shim manager
  (`make link`, `make unlink`, `make link-status`) plus Python lint and test targets.
- `README.md`, `AGENTS.md`, `TODO.md`: repository documentation, agent instructions, and future
  plans at the project root (not linked into `~/.config/fish/`).
- `.githooks/pre-commit` and `.githooks/pre-push`: fail-closed gitleaks hooks that scan staged
  changes on commit and outgoing commits on push (configured via `.gitleaks.toml`), backed up by
  `.github/workflows/gitleaks.yml` and `make scan-secrets`.

Host-local state (`~/.config/fish/conf.d/99-local.fish`, `~/.config/fish/local.fish`,
`~/.config/fish/fish_variables`, Fisher-installed Tide files, `~/.config/git/local`,
`~/.config/gh/hosts.yml`, and `~/.config/fish-config-local.toml`) stays outside Git.
`conf.d/99-local.fish` runs early (ideal for environment variables such as `HOMEBREW_CASK_OPTS`),
while `local.fish` runs at the end of `config.fish` (for abbreviations or interactive overrides);
`fish_variables` holds universal variables, plugin state and prompt caches. `~/.config/git/local`
holds per-host Git identity, signing keys, and `safe.directory` entries, while optional
`~/.config/fish-config-local.toml` lets a host opt in/out of optional topics via `enable = [...]` /
`disable = [...]`. Pulling config does not install tools, update plugins or apply the saved theme.

## Set up a new machine

Back up any existing `~/.config/fish` first. Install fish using the machine's package manager (on a
Mac, see [which one](#package-manager)), then clone this repository to `~/GitHub/fish-config` on
macOS or `~/Documents/GitHub/fish-config` on CachyOS (the examples below use `~/GitHub/fish-config`;
substitute `~/Documents/GitHub/fish-config` on CachyOS). On CachyOS, also install the `fish-tide`
package through pacman; it provides Tide system-wide. From fish (or bash/zsh) on a fresh clone, run
one-click preflight—or in VS Code run the **Setup: Preflight** task—to install missing system tools,
configure Git hooks, install pinned Markdown tools, and link dotfiles:

```fish
cd ~/GitHub/fish-config   # or ~/Documents/GitHub/fish-config on CachyOS
make preflight
```

Or run each step manually (`make preflight-check` reports status without making changes, and
`make doctor` shows where every tool resolves):

```fish
cd ~/GitHub/fish-config   # or ~/Documents/GitHub/fish-config on CachyOS
git config core.hooksPath .githooks
make link
```

`make link` creates individual symlinks across active topics (`fish`, `git`, `gh`, `home`, plus
`alacritty` and `iterm2` when those apps are detected on the host), prunes stale symlinks pointing
into this repository, and writes a `# >>> fish-config managed >>>` loader shim in
`~/.config/fish/config.fish`. Useful flags:

- `make link DRY_RUN=1`: preview changes without touching files.
- `make link FORCE=1`: back up conflicting files into `<target>/.fish-config-backup-*` before
  replacing.
- `make link TOPICS=fish,git`: operate on specific topics (also overrides missing-app detection).
- `make link SKIP_TOPICS=alacritty`: skip specific topics on this run (or persist
  `disable = ["alacritty"]` in `~/.config/fish-config-local.toml`).
- `make link FISH_CONFIG_DIR=/path/to/fish`: target a custom Fish directory (Fish topic only unless
  `TOPICS` is also set).
- `make link-status`: check link status for all active and skipped topics.
- `make unlink`: remove managed symlinks and strip the managed block from
  `~/.config/fish/config.fish`.

For Git, copy `git/local.example` to `~/.config/git/local` for your identity and any host-specific
`safe.directory` or signing settings, then migrate away any legacy `~/.gitconfig` and
`~/.gitignore_global` (since `~/.gitconfig` takes precedence over `~/.config/git/config`). On
CachyOS, install `git-delta` via `sudo pacman -S git-delta` for syntax-highlighted diffs
(`git/config` falls back to `less -FRX` automatically when `delta` is absent).

On the Macs, install Fisher if needed and install the plugins from `fish/fish_plugins`:

```fish
if not type -q fisher
    curl -fsSL https://raw.githubusercontent.com/jorgebucaran/fisher/main/functions/fisher.fish | source
end
fisher update
```

On CachyOS, skip the Fisher commands above to avoid installing a second Tide copy that shadows the
package. On every host, apply the shared theme and create local settings in `~/.config/fish` if
needed:

```fish
source ~/GitHub/fish-config/fish/tide-theme.fish
# Only copy the template if no local settings file exists yet.
test -e ~/.config/fish/conf.d/99-local.fish; or cp ~/GitHub/fish-config/fish/conf.d/99-local.fish.example ~/.config/fish/conf.d/99-local.fish
```

In VS Code, **Setup: Preflight**, **Setup: Preflight (Force)** (runs `make preflight FORCE=1` to
back up and replace conflicting targets), or **Setup: Preflight (Check Only)** runs the same checks
from the Command Palette, and **Enable gitleaks Git hooks** sets `core.hooksPath` on its own. Edit
`~/.config/fish/conf.d/99-local.fish` for that machine, then open a new terminal. Install a Nerd
Font and select it in the terminal for Tide's icons. To change the login shell, add the installed
fish executable to `/etc/shells` if needed, then use that same path with `chsh -s`.

## Sync existing machines

Commit intended shared changes before pulling. Use `git pull --ff-only` for a routine update; if
histories diverge, review and merge the changes instead of resetting either machine. Whenever files
in `fish/conf.d/` or `fish/functions/` are added or removed (or to bring a stale machine into sync
with new tools and hooks), run `make preflight` (or `make link`) to add new symlinks, prune stale
ones, and refresh `node_modules/`. Then open a new terminal to load all startup files. The `reload`
abbreviation only reloads `config.fish`.

Run `fisher update` on the Macs when you want to refresh plugins; CachyOS updates Tide through its
package instead. To adopt the shared prompt snapshot, run
`source ~/GitHub/fish-config/fish/tide-theme.fish`, then `exec fish` in each open shell. After
changing the prompt with `tide configure`, save it with
`./fish/tide-theme-dump.fish > fish/tide-theme.fish` from the repository. The OS icon is detected on
the destination host.

## Migrating an existing `~/.config/fish` clone

If a host currently has this repository cloned directly in `~/.config/fish`:

```fish
# 1. Clone the repository into its standalone folder:
#    ~/GitHub/fish-config on macOS, or ~/Documents/GitHub/fish-config on CachyOS.
mkdir -p ~/GitHub
git clone (git -C ~/.config/fish remote get-url origin) ~/GitHub/fish-config
cd ~/GitHub/fish-config
git config core.hooksPath .githooks

# 2. Link runtime files into ~/.config/fish (identical files become symlinks/shim;
#    use FORCE=1 if Docker Desktop or local edits left ~/.config/fish/config.fish modified).
make link

# 3. Verify links, then remove leftover repo metadata from ~/.config/fish while keeping
#    fish_variables, conf.d/99-local.fish, local.fish, and Fisher/Tide files intact.
make link-status
rm -rf ~/.config/fish/.git ~/.config/fish/.githooks ~/.config/fish/.vscode \
    ~/.config/fish/.ruff_cache ~/.config/fish/scripts ~/.config/fish/tests
rm -f ~/.config/fish/.gitignore ~/.config/fish/AGENTS.md ~/.config/fish/Makefile \
    ~/.config/fish/README.md ~/.config/fish/TODO.md ~/.config/fish/pyrightconfig.json \
    ~/.config/fish/ruff.toml ~/.config/fish/tide-theme.fish \
    ~/.config/fish/tide-theme-dump.fish ~/.config/fish/conf.d/99-local.fish.example
```

Quoin's five color overrides live separately in `fish/tide-colors.fish`. Interactive startup
reapplies them when Tide is installed, writing only changed values. A reinstall or `tide configure`
can replace colors in the current shell; the next shell restores them. To restore immediately, run:

```fish
source ~/.config/fish/tide-colors.fish
tide reload
```

The full theme snapshot also loads this overlay, and the dump script leaves these five colors out of
snapshots. Prompt layout, icons and other settings remain in `fish/tide-theme.fish` and are still
applied explicitly.

Use Quoin's matching terminal palette in iTerm2 and Alacritty. The standalone overlay is generated
in the Quoin project as `themes/tide/quoin.fish`. After changing Quoin's palette, run `make gen`
there and copy that artifact to this repository's `fish/tide-colors.fish`. Commit the refreshed copy
with the shared Fish configuration. Shell startup needs no Quoin checkout or network access.

The `git-reset-*` helpers deliberately discard changes. In particular, `git-reset-scorched` also
deletes ignored local settings, universal variables and installed plugins. It is not a sync command.

### Standalone `uv` hook (`fish/conf.d/uv.env.fish`)

Astral's standalone `uv` installer (`curl -LsSf https://astral.sh/uv/install.sh | sh`) writes
`~/.local/bin/env.fish` and drops a `~/.config/fish/conf.d/uv.env.fish` snippet that sources it.
Because `fish/conf.d/00-env.fish` already adds `~/.local/bin` to `PATH` in every shell,
`uv.env.fish` looks redundant today—especially when `uv` is installed via Homebrew, MacPorts, or
`pacman` (none of which create `~/.local/bin/env.fish`).

We keep `fish/conf.d/uv.env.fish` tracked and linked anyway for three reasons:

1. **Future-proofing:** If a future standalone `uv` update puts additional environment variables
   into `~/.local/bin/env.fish`, sourcing it picks them up without manual edits.
2. **Keeping `~/.config/fish/conf.d/` clean:** Tracking and symlinking this filename prevents a
   standalone `uv` install or self-update from writing an unmanaged file into
   `~/.config/fish/conf.d/`.
3. **Zero-cost no-op when unused:** It checks `test -r "$HOME/.local/bin/env.fish"` first, and sorts
   alphabetically after `00-env.fish`, so it does nothing on hosts without standalone `uv`.

## macOS

### Package manager

Use Homebrew on Apple Silicon Macs and MacPorts on Intel Macs, such as the Mac Mini. Homebrew moved
Intel macOS to its unsupported Tier 3 in September 2026, with no CI and no new prebuilt bottles, and
plans to stop running on Intel Macs entirely from September 2027.

On an Intel Mac, install Xcode's command line tools and the MacPorts package for that macOS version
from macports.org, then install fish and the tools:

```fish
sudo port selfupdate
sudo port install fish gitleaks
```

The MacPorts login shell is `/opt/local/bin/fish`. Update ports with the `portup` abbreviation and
list requested ports with `portinfo`. `macchina` has no port, so skip it. An existing Intel Homebrew
under `/usr/local` can stay during the move, since MacPorts comes first in PATH; uninstall it once
its tools are replaced. The `bash` abbreviation uses MacPorts bash (`sudo port install bash`) before
Homebrew's. `brewup`, `brewinfo`, the Homebrew PHP used by `php-cs-fixer`, ImageMagick's
`MAGICK_HOME` and the cask settings below apply only where Homebrew is installed.

### Paths and tools

Homebrew is detected through PATH or its standard Apple Silicon and Intel prefixes. MacPorts uses
`/opt/local`. Tool paths are available to login and non-login shells, including VS Code tasks. User
tool directories come first, then MacPorts, then Homebrew when both are present. Missing directories
and optional tools are skipped.

Common optional tools include `eza`, `bat`, `ripgrep`, `fd`, `dust`, `duf`, `procs`, `bottom`, `sd`,
`git-delta`, `jq`, `shellcheck`, `hyperfine`, `tokei`, `zoxide`, `fzf`, `macchina` and `gitleaks`.
Install only what you use through the host's package manager. `zoxide` supplies `z` and `zi`
shortcuts.

### Homebrew casks

Casks are a Homebrew feature, so this applies to Apple Silicon Macs; on an Intel Mac, install apps
from their vendors instead. Casks default to Homebrew's `/Applications`. Only the Mac that needs
home folder installs should enable this in ignored `conf.d/99-local.fish`:

```fish
if test (uname) = Darwin
    set -gx HOMEBREW_CASK_OPTS "--appdir=$HOME/Applications"
end
```

Docker Desktop on that Mac belongs in `/Applications`. Use an explicit `--appdir=/Applications` when
installing its cask and the account's normal admin approval process. Homebrew records installation
directories per cask; changing the default does not move existing apps. The `sudo` helper invokes
PrivilegesCLI when installed, then runs system sudo.

### Apps

VS Code is detected under both `~/Applications` and `/Applications`. Because
`~/.config/fish/config.fish` is a host-local loader shim, any PATH block Docker Desktop writes there
stays local to that machine and no longer dirties the repository.

## CachyOS

This configuration runs on **3 Macs and only 1 Linux PC (CachyOS)**, so the Linux-specific machinery
is easy to forget when working mostly on macOS. This section documents everything that makes CachyOS
behave differently from the Macs.

### Quick macOS vs. CachyOS differences

| Area                          | Macs (Apple Silicon & Intel)                                                              | CachyOS PC                                                                                                                       |
| ----------------------------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| **Repo checkout path**        | `~/GitHub/fish-config`                                                                    | `~/Documents/GitHub/fish-config`                                                                                                 |
| **Tide install & updates**    | `fisher update` via `fish/fish_plugins`                                                   | `pacman` package `fish-tide` under `/etc/fish` (skip `fisher update`)                                                            |
| **Vendor Pure prompt**        | Not installed (`_pure_init.fish`, `pure.fish`, `fish_title.fish` are harmless no-ops)     | Installed by `cachyos-fish-config` dependency; masked by `fish/conf.d/{_pure_init,pure}.fish` & `fish/functions/fish_title.fish` |
| **Default GUI terminal mode** | Login shell (`status is-login` true)                                                      | Non-login shell in Alacritty/desktop terminals (`status is-login` false)                                                         |
| **Greeting banner**           | `macchina` via `fish_greeting` (once per window)                                          | `macchina` if installed, else `fastfetch` via `fish_greeting` (once per window)                                                  |
| **OS preset & shortcuts**     | Homebrew / MacPorts (`brewup`, `portup`), BSD `ls`, `open .`, `flushdns`                  | `fish/conf.d/20-cachyos.fish` (`done.fish`, `pacman`/`expac` abbrs), GNU `ls`, `xdg-open .`, no `flushdns`                       |
| **Docker & `sudo`**           | Docker Desktop (`~/.docker/bin`), `PrivilegesCLI` in `sudo.fish`                          | System `docker` from `pacman` (no `~/.docker/bin`), plain `command sudo`                                                         |
| **`uv` hook (`uv.env.fish`)** | Sources `~/.local/bin/env.fish` if standalone `uv` was used; no-op with Homebrew/MacPorts | No-op when `uv` comes from `pacman` or is absent; sources `~/.local/bin/env.fish` if standalone `uv` is installed                |

### Setup, repo path, and non-login Linux terminals

- **Clone path:** Clone into `~/Documents/GitHub/fish-config` (where this PC's other GitHub
  repositories live) and run `make link`. `scripts/link.py` resolves its own repository path
  dynamically, so `~/.config/fish/config.fish` gets the
  `~/Documents/GitHub/fish-config/fish/config.fish` source path automatically.
- **Setup steps:** Follow the new-machine steps after installing `fish`, the `fish-tide` package,
  and desired tools. Skip the Mac-only `fisher` commands. Check the installed login shell rather
  than assuming `fish` is already active.
- **Non-login desktop shells:** Unlike macOS terminal apps, Linux GUI terminals such as Alacritty
  spawn **non-login** interactive shells by default. That is why `fish/conf.d/00-env.fish` builds
  `PATH` for every shell (including optional Linuxbrew at `/home/linuxbrew/.linuxbrew`) rather than
  relying on `10-login.fish`, and why `fish_greeting` tracks `__fish_banner_shown` instead of gating
  the banner on `status is-login`. VS Code, `reload`, `exec fish`, nested subshells, and
  coding-agent sessions still skip the banner.
- **Inactive macOS features:** `ARCHFLAGS`, MacPorts `/opt/local`, Docker Desktop `~/.docker/bin`
  and completions, `HOMEBREW_CASK_OPTS`, and `PrivilegesCLI` in `fish/functions/sudo.fish` are all
  skipped on Linux. VS Code shell integration checks `/usr/share/code*` and `/usr/lib/code*`, then
  falls back to `code --locate-shell-integration-path fish`.

### Why Pure masks and `fish_title.fish` exist

CachyOS's `cachyos-fish-config` package hard-depends on `fish-pure-prompt`, which installs files
under `/usr/share/fish/vendor_conf.d/` (`_pure_init.fish`, `pure.fish`) and
`/usr/share/fish/vendor_functions.d/` (`fish_title.fish`, `_pure_prompt_new_line.fish`, etc.). Even
when Tide provides `fish_prompt`, those vendor files would still run on every shell unless masked:

- Without `fish/conf.d/_pure_init.fish` and `fish/conf.d/pure.fish`, Pure initializes ~70 `pure_*`
  globals, exports `VIRTUAL_ENV_DISABLE_PROMPT=1` in non-interactive shells, and attaches
  `_pure_prompt_new_line --on-event fish_prompt` (emitting `\r\033[K` before every prompt, including
  coding-agent sessions).
- Fish lets user `conf.d` files override `vendor_conf.d` files of the same basename, so those two
  comment-only mask files silence Pure completely on CachyOS while doing nothing on macOS.
- Tide does not define `fish_title`, so `/usr/share/fish/vendor_functions.d/fish_title.fish` would
  still be picked up and fail in `prompt_pwd` once
  `$pure_shorten_window_title_current_directory_length` is unset. `fish/functions/fish_title.fish`
  restores Fish's built-in `fish_title` from embedded/data files.

### System-wide Tide (`fish-tide`) and `fisher`

CachyOS supplies `pure` and `fisher` system-wide, and `fish-tide` installs Tide v7 (`plttn/tide`)
system-wide under `/etc/fish` rather than in `~/.config/fish`. Update Tide through `pacman` on this
PC and **skip `fisher update` here**: Fisher would install a second Tide copy in `~/.config/fish`
that shadows `/etc/fish`, and Tide's install handler would reset the prompt to its defaults until
`fish/tide-theme.fish` is sourced again.

Package upgrades also skip Fisher's update migration event (`fish-tide` 7.2 renamed the `git`/`jj`
items to `vcs`). `fish/config.fish` works around this by emitting `_tide_init_update` once whenever
`tide --version` differs from the universal `_tide_config_version` variable (compatible with both
Tide v6 and v7). The saved theme keeps the v6 `git` name, includes `tide_jj_*` colors, and migrates
itself when sourced on v7; `fish/tide-theme-dump.fish` writes `vcs` back as `git`. Open a new
terminal or run `exec fish` after an upgrade or applying the theme to reload the prompt in each open
shell.

### Selective CachyOS preset (`fish/conf.d/20-cachyos.fish`)

The original device config only sourced `/usr/share/cachyos-fish-config/cachyos-config.fish`.
`fish/conf.d/20-cachyos.fish` is guarded on Linux and the presence of that package, selectively
importing only the useful parts:

- **Included:** long-command notifications via `/usr/share/cachyos-fish-config/conf.d/done.fish` (10
  seconds, low urgency; sourced inside `status is-interactive` because upstream `done.fish` runs
  `exit` in non-interactive shells), optional `~/.fish_profile`, optional
  `~/Applications/depot_tools`, and Arch/CachyOS abbreviations (`update`, `mirror`, `grubup`, `hw`,
  `big`, `gitpkg`, orphan-guarded `cleanup`, `jctl`, `rip`, `psmem`, `psmem10`, `tarnow`, and
  `untar` backed by `fish/functions/_cachyos_untar.fish` which uses `bsdtar` when extracting from
  stdin `-`).
- **Moved to shared config:** `bat` `MANPAGER` (`col -bx | bat -l man -p`) now lives in
  `fish/config.fish` for both macOS and Linux; `~/.local/bin` and `~/.cargo/bin` are handled by
  `fish/conf.d/00-env.fish`.
- **Deliberately excluded:** competing `eza`/navigation aliases (which would conflict with shared
  abbreviations), literal `!`/`$` key bindings, timestamped `history` wrapper, `copy`/`backup`
  helpers, `apt` aliases, and `fixpacman` (`rm /var/lib/pacman/db.lck`).
- **Migration notes:** The original `fish-ONDEVICE` directory remains the backup, the Pure universal
  settings matched, notification preferences are restored via `20-cachyos.fish`, and the old
  universal `fish_user_paths` entry is redundant with `00-env.fish`.

## Validation

Run `make preflight` (or `make bootstrap`) once on a clone to ensure tools, hooks, and
`node_modules/` are ready (or `make preflight-check` / `make doctor` to inspect without changing
anything), then run `make check` to run every gate at once (Python, Markdown, shell, and Fish
linters, unit tests, and gitleaks secret scan), followed by `git diff --check`:

- **Tests & secret scan:** `make test` (`python3 -m unittest discover -s tests`) runs isolated Fish,
  Tide, symlink-manager, and Git-hook checks without modifying live user files; `make scan-secrets`
  runs an on-demand gitleaks scan of git history and working/staged diffs.
- **Python (`scripts/` and `tests/`):** Linted and formatted with Ruff and type-checked with Pyright
  (`ruff.toml`, `pyrightconfig.json`). Install both from your package manager
  (`brew install ruff pyright`, `sudo port install ruff pyright`, or `sudo pacman -S ruff pyright`),
  then run `make lint-python` (`make format-python` applies formatting and safe fixes).
- **Markdown (`**/*.md`):** Pinned `prettier` and `markdownlint-cli` in `package.json` /
  `package-lock.json` (`.prettierrc.json`, `.prettierignore`, `.markdownlint.json`), installed into
  `node_modules/` via `make md-tools` (`npm ci`); never use global npm installs, which drift across
  machines. Run `make lint-md` or `make format-md`.
- **Shell & Fish:** `make lint-shell` runs `shellcheck -x` on `.githooks/` and `scripts/*.sh`;
  `make lint-fish` parse-checks tracked Fish files with `fish --no-config --no-execute`.
  (`make lint` and `make format` run the combined linters/formatters.)
