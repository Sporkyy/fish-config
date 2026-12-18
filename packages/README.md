# Minimal Shared Tools (DRAFT)

> **DRAFT** — work in progress; review, trim, or split before relying on these manifests for
> automated installs.

Curated cross-platform toolset wired into [fish/config.fish](../fish/config.fish),
[git/config](../git/config), [gh/config.yml](../gh/config.yml), and repo development/hooks, mapped
across your three package managers.

## Tiers

1. **Core (required):** Shell, prompt, Git, secret scanner, and Python 3 for `scripts/link.py` and
   tests.
2. **Wired CLI:** Tools directly referenced by shared Fish abbreviations, Git config (`delta`,
   `git-lfs`), and `gh`.
3. **Repo dev & optional CLI:** Linters/type-checkers (`ruff`, `pyright`, `shellcheck`, `shfmt`),
   `uv`, `jj`, and modern `bash` on macOS.
4. **Apps (corporate-safe vs. personal/unsigned):** `Brewfile.core` stays safe for IT-managed work
   Macs (`mac-studio`). Unsigned or personal-only apps (such as `alacritty` and Desktop+) stay out
   of corporate-safe manifests (`mbp-work` is self-managed and uses Alacritty). Required fonts live
   separately in [fonts.md](fonts.md) and [Brewfile.fonts](Brewfile.fonts).

## Cross-Host Matrix

| Tool                             | Homebrew (Apple Silicon)                     | MacPorts (Intel Mac)                         | `pacman` / `paru` (CachyOS)                  | Notes                                     |
| :------------------------------- | :------------------------------------------- | :------------------------------------------- | :------------------------------------------- | :---------------------------------------- |
| Fish shell                       | `fish`                                       | `fish`                                       | `fish`                                       | Required                                  |
| Tide v7 prompt                   | _(Fisher `fish_plugins`)_                    | _(Fisher `fish_plugins`)_                    | `fish-tide` _(AUR)_                          | CachyOS uses system package               |
| Git                              | `git`                                        | `git`                                        | `git`                                        | Required                                  |
| Secret scanner                   | `gitleaks`                                   | `gitleaks`                                   | `gitleaks`                                   | Required by `.githooks/`                  |
| Python 3                         | `python@3.14`                                | `python314`                                  | `python`                                     | Required for `scripts/link.py`            |
| GitHub CLI                       | `gh`                                         | `gh`                                         | `github-cli`                                 | Wired into `gh/` & Linux Git creds        |
| Syntax-highlighted diffs         | `git-delta`                                  | `git-delta`                                  | `git-delta`                                  | Wired into `git/config`                   |
| Git LFS                          | `git-lfs`                                    | `git-lfs`                                    | `git-lfs`                                    | Wired into `git/config`                   |
| Fixup commits                    | `git-absorb`                                 | `git-absorb`                                 | `git-absorb`                                 | `gabs` / `gabsr` abbrs                    |
| Modern `ls` / `cat`              | `eza`, `bat`                                 | `eza`, `bat`                                 | `eza`, `bat`                                 | `ls`/`cat`/`MANPAGER`                     |
| Search & navigation              | `ripgrep`, `fd`, `fzf`, `zoxide`             | `ripgrep`, `fd`, `fzf`, `zoxide`             | `ripgrep`, `fd`, `fzf`, `zoxide`             | `rg`, `fdf`, `fzf`, `z`/`zi`              |
| Disk, process & text             | `dust`, `duf`, `procs`, `bottom`, `sd`, `jq` | `dust`, `duf`, `procs`, `bottom`, `sd`, `jq` | `dust`, `duf`, `procs`, `bottom`, `sd`, `jq` | Wired into Fish abbrs                     |
| Simplified man pages             | `tlrc`                                       | `tealdeer`                                   | `tealdeer`                                   | `help` abbr (`tldr`)                      |
| Greeting banner                  | `macchina` _(or `fastfetch`)_                | `fastfetch` _(or Cargo `macchina`)_          | `fastfetch`                                  | Used by `fish_greeting`                   |
| Repo lint & shell tools          | `ruff`, `pyright`, `shellcheck`, `shfmt`     | `ruff`, `pyright`, `shellcheck`, `shfmt`     | `ruff`, `pyright`, `shellcheck`, `shfmt`     | `make lint-python`, hook checks           |
| Extra dev CLI                    | `uv`, `jj`, `hyperfine`, `tokei`             | `uv`, `jujutsu`, `hyperfine`, `tokei`        | `uv`, `jujutsu`, `hyperfine`, `tokei`        | `bench`, `loc`, Python tools              |
| Modern Bash                      | `bash`                                       | `bash`                                       | _(system `bash`)_                            | `bash` abbr on macOS                      |
| Terminal (work-safe vs personal) | `iterm2` _(cask)_                            | _(vendor iTerm2/Alacritty)_                  | `alacritty`                                  | Unsigned apps stay out of `Brewfile.core` |

## Brew Path & Install Location Notes

- **Fish & `scripts/link.py`:** Both `fish/conf.d/00-env.fish`, `fish/config.fish` (VS Code
  locator), and `scripts/link.py` probe **both** `~/Applications` and `/Applications`, so setting
  `--appdir=$HOME/Applications` on `mac-studio` works without breaking links or app detection.
- **`HOMEBREW_CASK_OPTS` & `Brewfile.core`:** Homebrew passes `HOMEBREW_CASK_OPTS` through to
  `brew bundle`:
  - `mac-studio` (`--appdir=$HOME/Applications` in `99-local.fish`) installs `Brewfile.core` casks
    into `~/Applications`.
  - `docker-desktop` is intentionally omitted from `Brewfile.core` because it requires
    `/Applications` even on `mac-studio`
    (`brew install --cask --appdir=/Applications docker-desktop`).
- **Fonts live separately ([fonts.md](fonts.md) / [Brewfile.fonts](Brewfile.fonts)):**
  - `mbp-home` sets `--fontdir=/Library/Fonts` so fonts are shared with `mbp-work` (do not run
    `Brewfile.fonts` from `mbp-work`).
  - `mac-studio` installs into `~/Library/Fonts` without admin; `mac-mini` receives manual font
    copies from `mbp-home`.

## Known Host Gaps (from Inventories)

- **`cachyos`:** Missing `git-delta` (`sudo pacman -S git-delta`); confirm `git-lfs` / `eza` / `bat`
  / `fd` / `fzf` / `zoxide` if desired.
- **`mac-mini`:** Phase 1 complete — `git`, `git-lfs`, `ruff`, and `pyright` are installed via
  MacPorts (`make check` and `make preflight-check` pass with 0 warnings); `macchina` runs via Cargo
  (only optional `fastfetch` from `macports.txt` is omitted).
- **`mac-studio`:** `git-lfs`, `fzf`, and `zoxide` are installed;
  `brew bundle check --file=packages/Brewfile.core` now only flags `jq` (using macOS `/usr/bin/jq`)
  and `pyright` (using npm-installed `/opt/homebrew/bin/pyright`).

## Draft Usage (Fish)

### Apple Silicon macOS (Homebrew)

```fish
brew bundle check --file=packages/Brewfile.core
brew bundle check --file=packages/Brewfile.fonts
# To install missing items (review both files and HOMEBREW_CASK_OPTS first):
brew bundle install --file=packages/Brewfile.core
```

### Intel macOS (`mac-mini`, MacPorts)

```fish
set ports (string match -rv '^\s*(#|$)' < packages/macports.txt)
sudo port install $ports
```

### CachyOS Linux (`pacman` + `paru`)

```fish
set pkgs (string match -rv '^\s*(#|$)' < packages/cachyos.txt)
sudo pacman -S --needed $pkgs
paru -S --needed fish-tide 1password-cli
```
