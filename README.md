# fish config

Shared fish configuration for my MacBook Pro, Intel Mac Mini and CachyOS
gaming PC. The repository lives in a standalone project folder (for example
`~/GitHub/fish-config` on macOS, or `~/GitHub/fish-config` / `~/src/fish-config`
on Linux) with repository docs and tooling at the root (`README.md`,
`AGENTS.md`, `TODO.md`, `Makefile`, `scripts/`, `tests/`) and Fish files
isolated under `fish/`, linking only the runtime Fish files into `~/.config/fish`.

## What syncs

- `fish/config.fish`: interactive abbreviations, `fish_greeting` banner, `bat` `MANPAGER`, prompt and terminal integrations (sourced from a host-local loader shim at `~/.config/fish/config.fish`).
- `fish/conf.d/*.fish`: `00-env.fish`, `10-login.fish`, `20-cachyos.fish`, `_pure_init.fish`, and `pure.fish` (linked individually into `~/.config/fish/conf.d/`).
- `fish/functions/*.fish`: shared helpers, including `brewup`, `fish_title`, `php-cs-fixer`, and `sudo` (linked individually into `~/.config/fish/functions/`).
- `fish/fish_plugins`: Fisher plugin manifest (linked into `~/.config/fish/`).
- `fish/tide-colors.fish`: Quoin color overrides, restored at interactive startup (linked into `~/.config/fish/`).
- `fish/tide-theme.fish` and `fish/tide-theme-dump.fish`: saved prompt snapshot and dump script (run from the repository, not linked into `~/.config/fish/`).
- `scripts/link.py` and `Makefile`: idempotent symlink/shim manager (`make link`, `make unlink`, `make link-status`) plus Python lint and test targets.
- `README.md`, `AGENTS.md`, `TODO.md`: repository documentation, agent instructions, and future plans at the project root (not linked into `~/.config/fish/`).
- `.githooks/pre-commit` and `.githooks/pre-push`: fail-closed gitleaks hooks that scan staged changes on commit and outgoing commits on push (configured via `.gitleaks.toml`), backed up by `.github/workflows/gitleaks.yml` and `make scan-secrets`.

Host-local state (`~/.config/fish/conf.d/99-local.fish`, `~/.config/fish/local.fish`,
`~/.config/fish/fish_variables`, and Fisher-installed Tide files) stays in
`~/.config/fish/` outside Git. `conf.d/99-local.fish` runs early (ideal for
environment variables such as `HOMEBREW_CASK_OPTS`), while `local.fish` runs at
the end of `config.fish` (for abbreviations or interactive overrides);
`fish_variables` holds universal variables, plugin state and prompt caches.
Pulling config does not install tools, update plugins or apply the saved theme.

## Set up a new machine

Back up any existing `~/.config/fish` first. Install fish using the machine's
package manager (on a Mac, see [which one](#package-manager)), then clone this
repository to `~/GitHub/fish-config` (or another directory of your choice). On
CachyOS, also install the `fish-tide` package through pacman; it provides Tide
system-wide. From fish on every host:

```fish
cd ~/GitHub/fish-config
git config core.hooksPath .githooks
make link
```

`make link` creates individual symlinks in `~/.config/fish` (respecting
`$FISH_CONFIG_DIR` and `$XDG_CONFIG_HOME` when set), prunes stale symlinks
pointing into this repository, and writes a `# >>> fish-config managed >>>`
loader shim in `~/.config/fish/config.fish`. Useful flags:

- `make link DRY_RUN=1`: preview changes without touching files.
- `make link FORCE=1`: back up conflicting files into `~/.config/fish/.fish-config-backup-*` before replacing.
- `make link FISH_CONFIG_DIR=/path/to/fish`: target a custom directory.
- `make link-status`: check whether all managed links and the loader shim are up to date.
- `make unlink`: remove managed symlinks and strip the managed block from `~/.config/fish/config.fish`.

On the Macs, install Fisher if needed and install the plugins from
`fish/fish_plugins`:

```fish
if not type -q fisher
    curl -fsSL https://raw.githubusercontent.com/jorgebucaran/fisher/main/functions/fisher.fish | source
end
fisher update
```

On CachyOS, skip the Fisher commands above to avoid installing a second Tide
copy that shadows the package. On every host, apply the shared theme and
create local settings in `~/.config/fish` if needed:

```fish
source ~/GitHub/fish-config/fish/tide-theme.fish
# Only copy the template if no local settings file exists yet.
test -e ~/.config/fish/conf.d/99-local.fish; or cp ~/GitHub/fish-config/fish/conf.d/99-local.fish.example ~/.config/fish/conf.d/99-local.fish
```

In VS Code, the "Enable gitleaks Git hooks" task runs the same
`core.hooksPath` setting. Edit `~/.config/fish/conf.d/99-local.fish` for that
machine, then open a new terminal. Install a Nerd Font and select it in the
terminal for Tide's icons. To change the login shell, add the installed fish
executable to `/etc/shells` if needed, then use that same path with `chsh -s`.

## Sync existing machines

Commit intended shared changes before pulling. Use `git pull --ff-only` for
a routine update; if histories diverge, review and merge the changes instead
of resetting either machine. Whenever files in `fish/conf.d/` or `fish/functions/` are
added or removed, run `make link` to add new symlinks and prune stale ones. Then
open a new terminal to load all startup files. The `reload` abbreviation only
reloads `config.fish`.

Run `fisher update` on the Macs when you want to refresh plugins; CachyOS
updates Tide through its package instead. To adopt the shared
prompt snapshot, run `source ~/GitHub/fish-config/fish/tide-theme.fish`, then
`exec fish` in each open shell. After changing the prompt with
`tide configure`, save it with `./fish/tide-theme-dump.fish > fish/tide-theme.fish` from
the repository. The OS icon is detected on the destination host.

## Migrating an existing `~/.config/fish` clone

If a host currently has this repository cloned directly in `~/.config/fish`:

```fish
# 1. Clone the repository into its standalone folder (or move ~/.config/fish/.git).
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

Quoin's five color overrides live separately in `fish/tide-colors.fish`. Interactive
startup reapplies them when Tide is installed, writing only changed values.
A reinstall or `tide configure` can replace colors in the current shell; the
next shell restores them. To restore immediately, run:

```fish
source ~/.config/fish/tide-colors.fish
tide reload
```

The full theme snapshot also loads this overlay, and the dump script leaves
these five colors out of snapshots. Prompt layout, icons and other settings
remain in `fish/tide-theme.fish` and are still applied explicitly.

Use Quoin's matching terminal palette in iTerm2 and Alacritty. The standalone
overlay is generated in the Quoin project as `themes/tide/quoin.fish`. After
changing Quoin's palette, run `make gen` there and copy that artifact to this
repository's `fish/tide-colors.fish`. Commit the refreshed copy with the shared Fish
configuration. Shell startup needs no Quoin checkout or network access.

The `git-reset-*` helpers deliberately discard changes. In particular,
`git-reset-scorched` also deletes ignored local settings, universal variables
and installed plugins. It is not a sync command.

## macOS

### Package manager

Use Homebrew on Apple Silicon Macs and MacPorts on Intel Macs, such as the
Mac Mini. Homebrew moved Intel macOS to its unsupported Tier 3 in September
2026, with no CI and no new prebuilt bottles, and plans to stop running on
Intel Macs entirely from September 2027.

On an Intel Mac, install Xcode's command line tools and the MacPorts package
for that macOS version from macports.org, then install fish and the tools:

```fish
sudo port selfupdate
sudo port install fish gitleaks
```

The MacPorts login shell is `/opt/local/bin/fish`. Update ports with the
`portup` abbreviation and list requested ports with `portinfo`. `macchina` has
no port, so skip it. An existing Intel Homebrew under `/usr/local` can stay
during the move, since MacPorts comes first in PATH; uninstall it once its
tools are replaced. The `bash` abbreviation uses MacPorts bash
(`sudo port install bash`) before Homebrew's. `brewup`, `brewinfo`, the
Homebrew PHP used
by `php-cs-fixer`, ImageMagick's `MAGICK_HOME` and the cask settings below
apply only where Homebrew is installed.

### Paths and tools

Homebrew is detected through PATH or its standard Apple Silicon and Intel
prefixes. MacPorts uses `/opt/local`. Tool paths are available to login and
non-login shells, including VS Code tasks. User tool directories come first,
then MacPorts, then Homebrew when both are present. Missing directories and
optional tools are skipped.

Common optional tools include `eza`, `bat`, `ripgrep`, `fd`, `dust`, `duf`,
`procs`, `bottom`, `sd`, `git-delta`, `jq`, `shellcheck`, `hyperfine`, `tokei`,
`zoxide`, `fzf`, `macchina` and `gitleaks`. Install only what you use through
the host's package manager. `zoxide` supplies `z` and `zi` shortcuts.

### Homebrew casks

Casks are a Homebrew feature, so this applies to Apple Silicon Macs; on an
Intel Mac, install apps from their vendors instead. Casks default to Homebrew's `/Applications`. Only the Mac that needs home
folder installs should enable this in ignored `conf.d/99-local.fish`:

```fish
if test (uname) = Darwin
    set -gx HOMEBREW_CASK_OPTS "--appdir=$HOME/Applications"
end
```

Docker Desktop on that Mac belongs in `/Applications`. Use an explicit
`--appdir=/Applications` when installing its cask and the account's normal
admin approval process. Homebrew records installation directories per cask;
changing the default does not move existing apps. The `sudo` helper invokes
PrivilegesCLI when installed, then runs system sudo.

### Apps

VS Code is detected under both `~/Applications` and `/Applications`.
Because `~/.config/fish/config.fish` is a host-local loader shim, any PATH block
Docker Desktop writes there stays local to that machine and no longer dirties
the repository.

## CachyOS

Follow the new-machine steps after installing fish, the `fish-tide` package
and the desired tools. Skip the Mac-only Fisher commands in those steps.
Check the installed login shell rather than assuming fish is already active.
Homebrew is optional; the config also recognizes Linuxbrew's standard prefix.
macOS architecture settings, Docker Desktop paths and cask preferences are
not enabled by the shared config on Linux.

VS Code integration checks common `/usr/share` and `/usr/lib` locations,
then asks `code` for its integration path if available.

The original device config only sourced the packaged CachyOS preset.
`20-cachyos.fish` selectively incorporates it when that package is present:
long-command notifications (10 seconds, low urgency), optional `~/.fish_profile`
and depot_tools path, and package/system shortcuts. The `bat` `MANPAGER` setup
is shared across all hosts in `config.fish`.
`~/.local/bin` and `~/.cargo/bin` are already handled by `00-env.fish`.
Fastfetch is the `fish_greeting` banner when macchina is unavailable; it prints
once per top-level terminal session (including non-login Linux desktop terminals),
and VS Code, `reload`, nested subshells, and coding-agent sessions skip it.

Shared abbreviations take precedence over the preset's competing aliases.
The preset's literal `!`/`$` key bindings, timestamped history wrapper,
`copy`/`backup` helpers, `apt` aliases and pacman lock-deletion shortcut are
not imported. `cleanup` checks for orphaned packages before invoking pacman.
The original `fish-ONDEVICE` directory remains the backup.

CachyOS supplies Pure and Fisher system-wide on this PC. Tide is installed
system-wide under `/etc/fish`, and the saved shared theme has been applied
to this user's universal variables. Empty `conf.d/_pure_init.fish` and
`conf.d/pure.fish` files mask Pure's vendor `conf.d` hooks so Pure does not
initialize globals or attach prompt event handlers alongside Tide, and
`functions/fish_title.fish` restores Fish's built-in window title function.
The `fish-tide` package builds the same `plttn/tide` v7 fork that the Macs
install through `fish_plugins`, so update it with pacman. Skip `fisher update`
on this PC: Fisher would install a second copy in `~/.config/fish` that
shadows the package, and Tide's install handler would reset the prompt to its
defaults until `tide-theme.fish` is sourced again.
The `fish-tide` 7.2 upgrade renamed the `git`/`jj` prompt items to `vcs`, but
its package install script does not run Fisher's update migration. The shared
config emits Tide's update event once whenever `tide --version` changes,
tracked in the universal `_tide_config_version`; this works on both Tide v6
and v7. The saved theme keeps the v6 `git` name, includes the
v7 `tide_jj_*` colors, and migrates itself when sourced on v7; the dump script
writes `vcs` back as `git`. Open a new terminal or run `exec fish` after an
upgrade or after applying the theme to reload the prompt in each open shell.
The existing Pure universal settings are identical in the two directories;
the original notification preferences are restored locally. Its universal
`fish_user_paths` entry is redundant with the shared portable PATH setup.

## Validation

Run `python3 -m unittest discover -s tests` for isolated Tide color persistence
checks. They require Fish and use a temporary configuration directory without
changing the live universal variables. Parse changed Fish files with
`fish --no-config --no-execute FILE`, run `make scan-secrets` for an on-demand
gitleaks scan of git history and working/staged changes, then run `git diff --check`.

The Python scripts and tests (`scripts/` and `tests/`) are linted with Ruff and type-checked with Pyright, configured in
`ruff.toml` and `pyrightconfig.json`. Install both from the host's package
manager (`brew install ruff pyright`, or `sudo pacman -S ruff pyright` on
CachyOS), then run `make lint-python`. `make format-python` formats `scripts/` and `tests/`
and applies Ruff's safe fixes, and `make test` runs the test suite.
