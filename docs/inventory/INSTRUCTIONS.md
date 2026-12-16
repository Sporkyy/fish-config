# Dotfiles Inventory Instructions for Agents

## 1. Purpose & Scope

This repository is expanding from a shared Fish configuration into a cross-platform dotfiles
repository for macOS (Apple Silicon and Intel) and CachyOS Linux.

Before deciding **which configurations to sync** and **which management architecture to adopt**
(extending this repository's topic-folder layout and custom Python linker vs. adopting `chezmoi`),
an agent on each host/account should run a **read-only inspection** and write a standardized,
sanitized report to `docs/inventory/<profile>.md`.

---

## 2. Profile Table

Confirm which profile you are running on before writing the report. On the MacBook Pro (which has
separate personal and work accounts), ask the user to confirm if the active context is ambiguous.

| Profile Slug | Output File                    | Machine & Account Context      | OS / Arch / Package Manager                                      |
| :----------- | :----------------------------- | :----------------------------- | :--------------------------------------------------------------- |
| `mbp-home`   | `docs/inventory/mbp-home.md`   | MacBook Pro — personal account | macOS (`arm64`), Homebrew                                        |
| `mbp-work`   | `docs/inventory/mbp-work.md`   | MacBook Pro — work account     | macOS (`arm64`), Homebrew                                        |
| `cachyos`    | `docs/inventory/cachyos.md`    | Gaming PC — personal account   | CachyOS Linux (`x86_64`), `pacman` / AUR                         |
| `mac-mini`   | `docs/inventory/mac-mini.md`   | Mac Mini — personal account    | macOS (`x86_64` Intel), MacPorts (plus optional legacy Homebrew) |
| `mac-studio` | `docs/inventory/mac-studio.md` | Work Mac Studio — work account | macOS (`arm64`), Homebrew                                        |

---

## 3. Strict Rules (Read-Only & Privacy/Secret Scrubbing)

1. **Read-only inspection of `$HOME`:** Do **not** edit, move, symlink, or delete any files in `~`,
   `~/.config`, `~/Library`, or `/etc`. Your only filesystem edits should be creating/updating
   `docs/inventory/<profile>.md` (and optionally checking off that profile's box in `TODO.md`).
2. **Never read or copy raw secret-bearing files:** Do **not** dump or quote contents from:
   - `~/.ssh/id_*`, `~/.ssh/*.pem`, `~/.ssh/known_hosts`
   - `~/.aws/`, `~/.gnupg/`, `~/.kube/`, `~/.docker/config.json`
   - `~/.netrc`, `~/.npmrc`, `~/.pypirc`, `~/.gem/credentials`, `~/.cargo/credentials*`
   - `~/.config/gh/hosts.yml`, `~/.config/gcloud/`, `.env*`, API token files, browser profiles, or
     Keychain/wallet files
3. **Redact all personal and work identifiers:** This repository is synced to GitHub. Before writing
   `docs/inventory/<profile>.md`, scrub every value:
   - Replace `/Users/<name>` and `/home/<name>` with `~` or `$HOME`
   - Replace account usernames with `<user>`
   - Replace email addresses with `<personal-email>` or `<work-email>`
   - Replace employer, team, client, or org names with `<work-org>`
   - Replace internal hostnames, Bastion/VPN addresses, internal URLs, and IP addresses with
     `<work-host>`
   - Replace proprietary internal tools, repos, or extensions with `<internal-tool>`
4. **Summarize instead of dumping:** Describe structure, non-secret settings, theme/font
   differences, and `include` patterns. Do not paste entire config files.

---

## 4. Step-by-Step Inspection Guide

Run checks in the user's normal environment (using Fish or POSIX `sh` as appropriate; remember Fish
syntax if running interactive commands).

### A. Host & Repository Baseline

- OS and version (`sw_vers` on macOS, `/etc/os-release` on Linux) and architecture (`uname -m`)
- Active `$SHELL` and `fish --version`
- Clone path of this repository (written as `~/...`), plus outputs of:
  - `make link-status`
  - `git config --local core.hooksPath`
  - `gitleaks --version`

### B. Top-Level Dotfiles in `~`

List hidden files and directories directly under `~` (`ls -la ~`), filtering out obvious runtime
noise (`.Trash`, `.DS_Store`, `.CFUserTextEncoding`, `.cache`, `*_history`, `.lesshst`, `.viminfo`,
`.zcompdump*`, `.local/share`, language cache dirs like `.cargo`/`.rustup`/`.npm` unless they
contain user config files such as `.npmrc` or `~/.cargo/config.toml`). Note any config dotfiles
(`.gitconfig`, `.gitignore_global`, `.zshrc`, `.bashrc`, `.profile`, `.tmux.conf`, `.vimrc`,
`.editorconfig`, `.inputrc`, `.hushlogin`, etc.).

### C. XDG Configs (`~/.config/`) & App Config Directories

Inspect `~/.config/` (and on macOS, relevant developer app configs in
`~/Library/Application Support/` such as Code, Cursor, Windsurf, Zed, iTerm2, Ghostty, Raycast,
Rectangle, AeroSpace, Karabiner). Cover each category present:

1. **Fish overrides (not tracked in repo):** Check `~/.config/fish/conf.d/99-local.fish`,
   `~/.config/fish/local.fish`, and any extra untracked files in `~/.config/fish/functions/`,
   `conf.d/`, or `completions/`. Summarize _categories_ of settings (e.g. `HOMEBREW_CASK_OPTS`, work
   PATH additions, personal aliases) without copying secrets or internal names.
2. **Git:** Check `~/.gitconfig`, `~/.config/git/config`, global ignore files, `delta` / diff /
   merge tool setup, commit signing method (`gpg` / `ssh` / 1Password / none), credential helper,
   `includeIf` or `[include]` patterns, and work vs. personal identity split.
3. **SSH:** Check only whether `~/.ssh/config` exists and what **structural** options it uses
   (`Include`, `AddKeysToAgent`, `UseKeychain`, `IdentityAgent`, `ServerAliveInterval`). Never list
   `Host`, `HostName`, `User`, or key filenames/paths beyond generic descriptions.
4. **Terminals & Multiplexers:** Alacritty, iTerm2 (dynamic profiles / plist sync), Ghostty, Kitty,
   WezTerm, `tmux` — note config paths, color theme (e.g. Quoin), font family/size, HiDPI/padding
   differences, and how Fish is launched.
5. **CLI Tools:** `bat`, `ripgrep` (`RIPGREP_CONFIG_PATH` / `~/.ripgreprc`), `fd`, `eza`, `fzf`,
   `zoxide`, `bottom`/`btop`/`htop`, `fastfetch`/`macchina`, `lazygit`, `gh`
   (`~/.config/gh/config.yml` only — never `hosts.yml`), `direnv`, `mise`/`asdf`, `uv`, `ruff`,
   `starship`, etc.
6. **Editors & IDEs:** Neovim/Vim, VS Code, Cursor, Windsurf, Zed — record exact OS-specific config
   paths, whether cloud Settings Sync is active, notable _public_ extensions/plugins, and whether
   settings contain machine/OS-specific paths or font sizes.
7. **AI / Coding Agent Configs:** Check `~/.agents/`, `~/.gemini/`, `~/.claude/`, `~/.codex/`, and
   any configured public MCP servers (server names only; no tokens, headers, or private URLs).
8. **Desktop / Window Management / OS Tweaks:**
   - macOS: Raycast, Alfred, Rectangle, AeroSpace, Karabiner-Elements, Hammerspoon, and any
     documented `defaults write` tweaks.
   - CachyOS Linux: DE/WM configs (KDE Plasma, Hyprland, Waybar, Rofi/Wofi, Sway, Dunst,
     `fontconfig`, X11/Wayland env files, custom `.desktop` entries or systemd user units).
9. **Custom Scripts:** List executable scripts in `~/.local/bin/`, `~/bin/`, or `~/scripts/` with a
   one-line purpose (skipping third-party installed binaries like `uv`, `ruff`, or pipx shims).

### D. Installed Packages Summary

Collect **intentionally installed** packages (skip transitive dependencies), grouped by category
(CLI utilities, dev toolchains, terminals/editors, desktop apps):

- **Apple Silicon macOS:** `brew leaves` and `brew list --cask`
- **Intel macOS:** `port echo requested` (and `brew leaves` if legacy Homebrew under `/usr/local` is
  still present)
- **CachyOS Linux:** `pacman -Qqe` and `pacman -Qqm` (AUR); list CLI/dev/desktop tools clearly and
  summarize gaming/media suites briefly rather than dumping hundreds of game/runtime packages.

### E. Architecture Decision Signals (Custom Linker vs. `chezmoi`)

Explicitly note findings that affect the repo design choice:

1. **Static configs without `include`/OS conditionals** that differ across hosts (e.g. Alacritty
   font size/DPI, VS Code `settings.json` path differences between
   `~/Library/Application Support/Code/User/` and `~/.config/Code/User/`, macOS vs. Linux
   keybindings).
2. **Externally modified files** where apps write into config files in place (e.g. Docker Desktop
   editing `config.fish`, VS Code editing `settings.json`, Plasma writing state into config files).
3. **Secret/credential injection needs:** Whether any config needs a password manager lookup
   (1Password, Bitwarden, Keychain) or encrypted files, or whether untracked local includes + `.env`
   stay sufficient.
4. **Work vs. personal divergence:** Which settings differ between personal and work accounts even
   on the same machine (`mbp-home` vs. `mbp-work`).
5. **Already synced elsewhere:** Tools already handled by VS Code Settings Sync, iCloud Drive,
   Raycast Sync, browser sync, etc.

---

## 5. Standardized Output Template

Write `docs/inventory/<profile>.md` using this exact structure so all five reports can be compared
side by side.

Allowed values for **Suggested Disposition**:

- `Sync shared` — identical across machines (or uses native OS guards/includes cleanly)
- `Sync templated / OS-specific` — should sync, but differs per host/OS/account (strong signal for
  `chezmoi` or OS-scoped targets)
- `Keep local` — machine-specific, temporary, or secret-bearing
- `Already synced elsewhere` — managed by app cloud sync (e.g. VS Code Settings Sync)
- `Skip` — default/generated state not worth managing

```markdown
# Dotfiles Inventory: <profile-slug>

- **Collected:** YYYY-MM-DD
- **Host / Account Role:** <e.g. MacBook Pro (personal) | MacBook Pro (work) | CachyOS Gaming PC (personal) | Mac Mini (personal) | Work Mac Studio (work)>
- **OS & Arch:** <e.g. macOS 15.x (arm64) | CachyOS Linux (x86_64)>
- **Shell:** <e.g. fish 4.x>
- **Repo Path:** `~/GitHub/fish-config`
- **Repo Baseline:** `make link-status` (<ok/issues>), `core.hooksPath` (`<.githooks/unset>`), `gitleaks` (<version/missing>)

## Summary Inventory

| Item / Tool | Current Path (`~`-relative) | Customized? | Secrets / Work-Specific? | Native Include / OS Guards? | Suggested Disposition | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Fish local overrides | `~/.config/fish/conf.d/99-local.fish` | Yes/No | Yes/No | Native Fish | Keep local | <scrubbed summary> |
| Git | `~/.gitconfig` | Yes/No | Work email/org | `[include]` / `[includeIf]` | Sync shared | <notes> |

## Category Details

### 1. Fish Local Overrides & Extra Functions
- ...

### 2. Git & SSH Structure (Sanitized)
- ...

### 3. Terminals & Multiplexers
- ...

### 4. CLI Tool Configs
- ...

### 5. Editors, IDEs & Coding Agents
- ...

### 6. Desktop / OS Tweaks & Custom Scripts
- ...

### 7. Installed Packages (Requested / Leaves)
- **CLI / Dev:** ...
- **Terminals / Editors:** ...
- **GUI / Casks / Desktop:** ...

## Architecture Signals (Custom Linker vs. `chezmoi`)

- **Configs differing across hosts without native `include`:** ...
- **Files modified in place by external apps:** ...
- **Secret / work-identity separation needs:** ...
- **Tools already synced elsewhere:** ...
- **Notable surprises or gaps on this host:** ...
```

---

## 6. Verification & Handoff

Before finishing on that host:

1. Re-read `docs/inventory/<profile>.md` and verify zero real usernames, emails (`@`), internal
   hostnames/domains, org names, or secret tokens remain.
2. From the repository root, run:
   ```sh
   make scan-secrets
   git diff --check
   ```
3. Check off the corresponding `[ ]` item in `TODO.md` when committing (or leave uncommitted if the
   user wants to review first).
4. Remember the repo's Git hooks are fail-closed (`core.hooksPath .githooks`) and require `gitleaks`
   installed locally before committing or pushing.
