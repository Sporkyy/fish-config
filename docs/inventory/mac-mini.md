# Dotfiles Inventory: mac-mini

- **Collected:** 2026-12-15
- **Host / Account Role:** Mac Mini (personal)
- **OS & Arch:** macOS 15.8.3 (`x86_64` Intel, `Macmini8,1`)
- **Shell:** fish 4.9.3 (`/opt/local/bin/fish`)
- **Repo Path:** `~/GitHub/fish-config`
- **Repo Baseline:** `make link-status` (ok — all 19 managed links and `config.fish` shim up to
  date), `core.hooksPath` (`.githooks`), `gitleaks` (8.30.1 via MacPorts)

## Summary Inventory

| Item / Tool                      | Current Path (`~`-relative)                                                                                                                                          | Customized?    | Secrets / Work-Specific?           | Native Include / OS Guards?             | Suggested Disposition        | Notes                                                                                                                                                                   |
| :------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------- | :--------------------------------- | :-------------------------------------- | :--------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fish local overrides             | `~/.config/fish/conf.d/99-local.fish`                                                                                                                                | No             | No                                 | Native Fish                             | Keep local                   | Unmodified copy of `99-local.fish.example` (all lines commented); no `local.fish` present                                                                               |
| Fish extra / generated state     | `~/.config/fish/conf.d/fish_frozen_key_bindings.fish`, `~/.config/fish/completions/copilot.fish`, `~/.config/fish-ONDEVICE/`, `~/.config/fish/.fish-config-backup-*` | No             | No                                 | Native Fish                             | Skip                         | Generated Fish 4.3+ key-binding cleanup, CLI completions, and migration backup folders; Fisher/Tide files remain managed by Fisher                                      |
| Zsh startup (`ARCHFLAGS` / PATH) | `~/.zshenv`, `~/.zshrc`                                                                                                                                              | Yes            | No                                 | Native shell OS/arch & path guards      | Sync shared                  | Portable `ARCHFLAGS` (`arm64`/`x86_64`) and MacPorts/Homebrew/`~/.local` PATH + `MANPATH` in `.zshenv`; MacPorts completions guard in `.zshrc`                          |
| Legacy Zsh / Bash files          | `~/.zlogin`, `~/.p10k.zsh`, `~/.bash_profile`                                                                                                                        | Minimal/Legacy | No                                 | No                                      | Skip                         | `~/.zlogin` only has commented `# macchina`; `~/.p10k.zsh` is legacy Oh My Zsh/Powerlevel10k config; `~/.bash_profile` is 1-byte empty                                  |
| Git                              | `~/.gitconfig`                                                                                                                                                       | Yes            | Personal name & `<personal-email>` | None (`[include]`/`[includeIf]` unused) | Sync templated / OS-specific | Uses hardcoded `~` paths (`excludesfile`, `commit.template`), macOS Sourcetree `difftool`/`mergetool`, stale `filter.lfs` (`git-lfs` absent), and no `delta` config yet |
| Global gitignore                 | `~/.gitignore_global`                                                                                                                                                | Yes            | No                                 | Cross-OS comments & rules               | Sync shared                  | Maintained rules for macOS (including `Icon[[:cntrl:]]` and `._*`), Linux, Node/npm, Python, Stylelint, JetBrains, VS Code, Claude Code, and PHP CS Fixer               |
| SSH                              | `~/.ssh/config`                                                                                                                                                      | Yes            | Host entries & user names          | None (`Include` unused)                 | Keep local                   | Contains `Match`/`Host`/`HostKeyAlias` entries plus macOS `UseKeychain yes` and `AddKeysToAgent yes`; key files (`id_ed25519*`) and `known_hosts` stay local            |
| Alacritty main config            | `~/.config/alacritty/alacritty.toml`                                                                                                                                 | Yes            | No                                 | `[general] import` for theme            | Sync templated / OS-specific | Sets `MesloLGS NF` at `16.0`, padding `5x5`, `opacity = 0.85`, `blur = true`, and imports Quoin theme                                                                   |
| Alacritty Quoin theme            | `~/.config/alacritty/themes/quoin.toml`                                                                                                                              | Yes            | No                                 | N/A                                     | Sync shared                  | Generated Quoin palette file                                                                                                                                            |
| iTerm2                           | `~/Library/Preferences/com.googlecode.iterm2.plist`, `~/.config/iterm2/`                                                                                             | Yes            | No                                 | `LoadPrefsFromCustomFolder` disabled    | Keep local                   | Default profile uses `MesloLGS-NF-Regular` size `16` and `/bin/zsh`; custom color presets saved in plist; `~/.config/iterm2/` holds sockets/runtime state               |
| Hyper                            | `~/.hyper.js`                                                                                                                                                        | Legacy         | No                                 | No                                      | Skip                         | Legacy 2021 config; Hyper app is not installed                                                                                                                          |
| `btop`                           | `~/.config/btop/btop.conf`                                                                                                                                           | No             | No                                 | No                                      | Skip                         | Auto-generated stock defaults (`color_theme = "Default"`)                                                                                                               |
| GitHub CLI                       | `~/.config/gh/config.yml`                                                                                                                                            | Minimal        | No (`hosts.yml` separate)          | No                                      | Sync shared                  | Sets `git_protocol: https` and `co: pr checkout` alias; `hosts.yml` stays local                                                                                         |
| Shell login banner silencer      | `~/.hushlogin`                                                                                                                                                       | No             | No                                 | Cross-OS                                | Sync shared                  | Empty marker file suppressing login MOTD                                                                                                                                |
| npm user config                  | `~/.npmrc`                                                                                                                                                           | Yes            | Secret-bearing                     | No                                      | Keep local                   | Token/auth file (not read)                                                                                                                                              |
| VS Code                          | `~/Library/Application Support/Code/User/{settings.json,keybindings.json,mcp.json}`                                                                                  | Yes            | No                                 | Partial OS keys in `settings.json`      | Already synced elsewhere     | VS Code Settings Sync enabled across settings, keybindings, extensions, snippets, profiles, prompts, tasks, and mcp                                                     |
| Claude Code                      | `~/.claude/{settings.json,rules/,skills/}`, `~/.claude.json`                                                                                                         | Yes            | Runtime/auth state                 | No                                      | Keep local                   | Preferences (`model`, attribution), `context7` MCP server & rule/skill (`context7.md`, `context7-mcp`), plus local session/history state                                |
| Codex                            | `~/.codex/{AGENTS.md,config.toml}`                                                                                                                                   | Yes            | Inline MCP header + `auth.json`    | No                                      | Keep local                   | `AGENTS.md` contains reusable instructions, while `config.toml` mixes preferences, `[projects.*]` trust entries, bundled plugins, and a Context7 `Authorization` header |
| Shared agent skills              | `~/.agents/skills/`                                                                                                                                                  | Yes            | No                                 | No                                      | Keep local                   | Contains `context7-mcp` and synced skill bucket                                                                                                                         |
| Copilot CLI & Antigravity        | `~/.copilot/`, `~/.gemini/antigravity/`                                                                                                                              | Yes            | Local state                        | No                                      | Keep local                   | Copilot has `context7.instructions.md`; Antigravity holds local state, caches, and logs                                                                                 |
| Context7 CLI credentials         | `~/.config/context7/credentials.json`                                                                                                                                | Yes            | Secret-bearing                     | No                                      | Keep local                   | Credential file (not read)                                                                                                                                              |
| Alfred 6                         | `~/Library/Application Support/Alfred/`                                                                                                                              | Yes            | License `.dat` files               | Sync folder unset                       | Keep local                   | Preferences stored locally in `Alfred.alfredpreferences`; `prefs.json` `syncfolders` is empty                                                                           |
| Moom                             | `~/Library/Preferences/com.manytricks.Moom.plist`                                                                                                                    | Yes            | No                                 | No                                      | Keep local                   | Custom 8x8 grid and window control settings                                                                                                                             |
| MusicBrainz Picard               | `~/.config/MusicBrainz/Picard.ini`                                                                                                                                   | Yes            | No                                 | No                                      | Keep local                   | Media tagger application preferences                                                                                                                                    |

## Category Details

### 1. Fish Local Overrides & Extra Functions

- `~/.config/fish/config.fish` is the managed `# >>> fish-config managed >>>` loader shim pointing
  into `~/GitHub/fish-config/fish/config.fish`. All 19 tracked symlinks (`conf.d/*`, `functions/*`,
  `tide-colors.fish`, `fish_plugins`) report `ok` under `make link-status`.
- `~/.config/fish/conf.d/99-local.fish` exists as an unmodified copy of
  `fish/conf.d/99-local.fish.example` (only comments). `~/.config/fish/local.fish` does not exist.
- Extra untracked items in `~/.config/fish/`:
  - `conf.d/fish_frozen_key_bindings.fish` (generated by Fish >= 4.3 migration to erase universal
    `fish_key_bindings` at startup)
  - Fisher-installed Tide files (`conf.d/_tide_init.fish`, `functions/tide*`, `functions/_tide*`,
    `functions/fish_prompt.fish`, `functions/fish_mode_prompt.fish`, `completions/tide.fish`,
    `completions/fisher.fish`)
  - `completions/copilot.fish`
  - Migration/backup artifacts: `~/.config/fish/.fish-config-backup-20261214-223229/` and
    `~/.config/fish-ONDEVICE/`.
- Fallback POSIX/Zsh files in `~`:
  - `~/.zshenv` sets architecture-aware `ARCHFLAGS` (`-arch arm64` / `-arch x86_64`) and prepends
    existing `/opt/local`, `/opt/homebrew`, `/usr/local`, and `~/.local` `{bin,sbin}` directories to
    `PATH` plus `/opt/local/share/man` to `MANPATH`.
  - `~/.zshrc` adds MacPorts' `site-functions` directory to `fpath` when `port` exists.
  - `~/.zlogin` only contains a commented `# macchina`; `~/.p10k.zsh` is an unused 95 KB
    Powerlevel10k config; `~/.bash_profile` is empty (1 byte).

### 2. Git & SSH Structure (Sanitized)

- **Git (`~/.gitconfig`):**
  - Sets `[user]` (`name` and `<personal-email>`), `[filter "lfs"]` (referencing `git-lfs`, which is
    not currently installed on this host), `[core] excludesfile = ~/.gitignore_global`,
    `[commit] template = ~/.stCommitMsg` (empty 0-byte file), and Sourcetree
    `[difftool "sourcetree"]` / `[mergetool "sourcetree"]` entries (referencing
    `/Applications/Sourcetree.app`, which is not installed).
  - No `[include]`, `[includeIf]`, commit signing (`gpg`/`ssh`), credential helper, or `delta` pager
    configuration is set (even though `git-delta` is installed via MacPorts).
- **Global gitignore (`~/.gitignore_global`):**
  - Thorough, cross-platform ignore list covering macOS (`Icon[[:cntrl:]]`, `._*`, `.DS_Store`,
    Spotlight/Trash, `*.icloud`), Linux (`.fuse_hidden*`, `.directory`, `.Trash-*`, `.nfs*`),
    Node/npm, Python, Stylelint, JetBrains, VS Code, Claude Code (`**/.claude/settings.local.json`),
    and PHP CS Fixer.
- **SSH (`~/.ssh/`):**
  - Contains `config`, `config.bak-2026-11-25`, `id_ed25519` + `id_ed25519.pub`, and `known_hosts` +
    `known_hosts.old`.
  - Structurally, `~/.ssh/config` uses `Match` and `Host` blocks with `HostName`, `HostKeyAlias`,
    and `User` directives, ending with a wildcard `Host` block enabling `UseKeychain yes` and
    `AddKeysToAgent yes`. No `Include` or 1Password `IdentityAgent` directive is configured (and the
    1Password SSH agent socket is not present).

### 3. Terminals & Multiplexers

- **Alacritty (`~/.config/alacritty/`):**
  - `alacritty.toml` sets window padding (`5` x `5`, `dynamic_padding = true`), `opacity = 0.85`,
    `blur = true`, font `MesloLGS NF` (`Regular`, size `16.0`), and imports
    `~/.config/alacritty/themes/quoin.toml`. Launches the user's login shell
    (`/opt/local/bin/fish`).
- **iTerm2:**
  - Configured in `~/Library/Preferences/com.googlecode.iterm2.plist`; `LoadPrefsFromCustomFolder`
    and `PrefsCustomFolder` are unset.
  - Default profile uses `MesloLGS-NF-Regular 16` (Non-ASCII: `Monaco 12`) and spawns `/bin/zsh`
    rather than overriding to Fish; stores 11 custom color presets in the plist (`Cobalt2`,
    `Molokai`, `shades-of-purple`, etc.).
  - `~/.config/iterm2/` contains only runtime sockets and `AppSupport` symlinks/state.
- **WezTerm / Hyper / tmux:**
  - `~/Library/Application Support/wezterm/` contains only `check_update` (no `wezterm.lua` or
    `~/.wezterm.lua`; WezTerm app not installed).
  - `~/.hyper.js` is a leftover 2021 config (Hyper not installed); no `~/.tmux.conf` exists.

### 4. CLI Tool Configs

- **`gh` (`~/.config/gh/config.yml`):** Minimal config (`git_protocol: https`, `prompt: enabled`,
  alias `co: pr checkout`). `hosts.yml` is kept separate and not read.
- **`btop` (`~/.config/btop/btop.conf`):** Stock generated configuration (`color_theme = "Default"`,
  2000 ms update, braille graphs); empty `themes/` directory.
- **Missing / unconfigured CLI tools:** No custom configs exist for `bat`, `ripgrep`, `eza`,
  `zoxide`, `bottom`, `htop`, `fastfetch`, `macchina`, `jujutsu` (`jj`), `direnv`, `uv`, `ruff`, or
  `starship`.
- **1Password CLI / Context7 / npm:** `~/.config/1Password/` contains only `telemetry-enabled`;
  `~/.config/context7/credentials.json` and `~/.npmrc` are local credential files (not read).

### 5. Editors, IDEs & Coding Agents

- **VS Code (`~/Library/Application Support/Code/User/`):**
  - **Settings Sync:** Active (`sync/` contains recent snapshots for `settings`, `keybindings`,
    `extensions`, `globalState`, `mcp`, `profiles`, `prompts`, `snippets`, `tasks`, `agents`).
  - **`settings.json` (533 lines):** Uses `"Quoin"` color theme, `"catppuccin-mocha"` icon theme,
    `"MesloLGS NF"` / `"MonoLisaCode"` / `"MonoLisaText"` font families (`editor.fontSize` 16/18),
    `"MesloLGL Nerd Font, Terminess Nerd Font, monospace"` at size `16` for integrated terminal, and
    shell integration enabled. Includes macOS-specific keys (`terminal.external.osxExec`,
    `chat.tools.terminal.terminalProfile.osx`).
  - **`keybindings.json`:** Two bindings mapping `ctrl+tab` and `ctrl+shift+tab` to next/previous
    editor in group.
  - **`mcp.json`:** Top-level `inputs` and `servers` keys, with `servers` currently empty.
  - **Extensions (`~/.vscode/extensions/`):** 80 installed public extensions, including
    language/linting (`ms-python.python`, `vscode-pylance`, `charliermarsh.ruff`,
    `dbaeumer.vscode-eslint`, `esbenp.prettier-vscode`, `stylelint.vscode-stylelint`,
    `bmalehorn.vscode-fish`, `mkhl.shfmt`, `junstyle.php-cs-fixer`, `swiftlang.swift-vscode`,
    `svelte.svelte-vscode`, `prisma.prisma`), Git/DevOps (`eamodio.gitlens`,
    `github.vscode-pull-request-github`, `github.vscode-github-actions`,
    `ms-azuretools.vscode-containers`, `ms-vscode-remote.remote-ssh-edit`), themes (`quoin`,
    `catppuccin`, `monokai-pro`, `shades-of-purple`, `cobalt2`, `ayu`), and AI/MCP
    (`anthropic.claude-code`, `openai.chatgpt`, `google.google-antigravity`, `upstash.context7-mcp`,
    `vijaynirmal.playwright-mcp-relay`).
- **Coding Agents:**
  - **Claude Code (`~/.claude/` & `~/.claude.json`):** `settings.json` configures `model`,
    `modelSettings`, `attribution`, `agentPushNotifEnabled`, `remoteControlAtStartup`. Rules/skills
    include `context7.md` and `context7-mcp`; `~/.claude.json` configures global `context7` MCP
    server.
  - **Codex (`~/.codex/`):** `AGENTS.md` (2.3 KB: workflow steps and Git commit attribution rules).
    `config.toml` sets `model`, `model_reasoning_effort`, `notify`, bundled OpenAI plugins
    (`browser`, `chrome`, `computer-use`, `documents`, `pdf`, `spreadsheets`, `presentations`,
    `visualize`, etc.), per-machine `[projects.*]` trust levels, and MCP servers `node_repl` and
    `context7` (with an inline `Authorization` header). `auth.json` stays local.
  - **Copilot CLI (`~/.copilot/`):** Contains `instructions/context7.instructions.md` and local
    state.
  - **Shared skills (`~/.agents/skills/`):** Contains `context7-mcp` and `synced/`.
  - **Antigravity (`~/.gemini/antigravity/`):** Stores local state, caches, logs, and
    builtin/runtime directories.

### 6. Desktop / OS Tweaks & Custom Scripts

- **Alfred 6 (`~/Library/Application Support/Alfred/`):** Stores `Alfred.alfredpreferences` locally
  (`prefs.json` has `syncfolders` empty; no cloud sync path configured).
- **Moom (`com.manytricks.Moom`):** Configured with an 8x8 snap grid and custom window controls in
  macOS preferences.
- **MusicBrainz Picard (`~/.config/MusicBrainz/Picard.ini`):** Local media-tagging configuration.
- **macOS `defaults`:** Finder `ShowPathbar` and `ShowStatusBar` are enabled (`1`);
  `com.apple.dock autohide` is `0` (disabled).
- **Custom scripts:** `~/.local/bin/` is empty; `~/bin/` and `~/scripts/` do not exist.
  `~/.cargo/bin/` holds a compiled `macchina` binary. `/usr/local/bin/` contains app CLI symlinks
  (`code`, `code-tunnel`, `betterzip`, `desktop-plus-cli`, `pearcleaner`) and legacy Ruby/Corepack
  shims (`bundle`, `irb`, `corepack`, `pnpm`) rather than Homebrew.

### 7. Installed Packages (Requested / Leaves)

- **CLI / Dev (MacPorts `port echo requested and active`, unless noted):**
  - _Shell & prompt:_ `fish`, `gitleaks`, `fzf`, `zoxide`, `tealdeer`
  - _Git / VCS:_ `gh`, `git-absorb`, `git-delta`, `jujutsu`
  - _Modern CLI replacements & viewers:_ `bat`, `bat-extras`, `eza`, `fd`, `ripgrep`, `sd`, `dust`,
    `duf`, `procs`, `bottom`, `btop`, `htop`, `hyperfine`, `tokei`, `jq`
  - _Linting, formatting & toolchains:_ `shellcheck`, `shfmt`, `uv`, `python39`, `python315`,
    `py314-pip`, `py315-pip`, `npm11`, `vala`
  - _Media, archives & network:_ `7zip`, `unar`, `unrar`, `par2`, `iperf3`, `ffmpeg`, `ffmpeg8`,
    `vips`, `webp`, `pngquant`, `icoutils`, `tesseract`, `yt-dlp`
  - _Other package sources:_ `macchina` (installed via Cargo in `~/.cargo/bin/macchina`),
    `npm-check` (global npm). No Homebrew is installed (`/opt/homebrew`, `/usr/local/Homebrew`,
    `/usr/local/Cellar` are absent). Note that `ruff`, `pyright`, and `git-lfs` are not currently
    installed on this host.
- **Terminals / Editors:**
  - Alacritty, iTerm2 (with `iTermAI`, `iTermBrowserPlugin`), Visual Studio Code, Nextpad++
- **GUI / Casks / Desktop (vendor-installed under `/Applications` and `~/Applications`):**
  - _Utilities, window & system management:_ 1Password (plus Safari extension), Alfred 6, Moom,
    Tailscale, BetterDisplay, Stats, iStat Menus, TG Pro, Macs Fan Control, Turbo Boost Switcher
    Pro, Intel Power Gadget, ForkLift, Path Finder, Find Any File, Shottr, Keka, BetterZip, Carbon
    Copy Cloner, Pearcleaner, OnyX, TinkerTool, Latest, Updatest, Sentinel, AutoMounter, Desktop
    Plus, Quitter, Font Smoothing Adjuster, Disk Diet, Duplicate File Finder, Drobo Dashboard, QNAP
    External RAID Manager
  - _Browsers, AI & cloud:_ Google Chrome, Waterfox, Safari extensions (Dark Reader, Vinegar, Baking
    Soda, Hush, Wipr, Tampermonkey Classic), ChatGPT, Claude, Google Drive (plus Drive web app
    shortcuts)
  - _Media, audio, video & reading:_ VLC, foobar2000, MediaInfo, LosslessCut, Avidemux, MKVToolNix,
    MusicBrainz Picard, Mp3tag, Meta, Name Mangler, xACT, QuickLook Video, SABnzbd, Panels, Simple
    Comic, FBReader, Pixea, plus local media/utility wrappers in `~/Applications`

## Architecture Signals (Custom Linker vs. `chezmoi`)

- **Configs differing across hosts without native `include`:**
  - `~/.gitconfig` currently lacks `[include]` / `[includeIf]` and mixes portable preferences with
    hardcoded `~` paths and macOS-only Sourcetree difftool/mergetool blocks (though Git natively
    supports `[include]` to keep identity/OS sections local).
  - `~/.config/alacritty/alacritty.toml` uses `[general] import` for the shared Quoin theme, while
    font size (`16.0`), window opacity (`0.85`), and blur (`true`) may need per-host display/OS
    overrides.
  - `~/.ssh/config` uses macOS `UseKeychain yes` alongside host definitions, though SSH natively
    supports `Include` for separating shared defaults from host/OS entries.
- **Files modified in place by external apps:**
  - `~/.codex/config.toml` (Codex appends `[projects.*]` trust levels, bundled plugin entries, and
    MCP runtime env vars).
  - `~/.claude.json` and `~/Library/Application Support/Code/User/settings.json` (modified in place
    by Claude Code and VS Code).
  - `~/.config/btop/btop.conf` and macOS preference plists (`com.googlecode.iterm2.plist`,
    `com.manytricks.Moom.plist`).
- **Secret / work-identity separation needs:**
  - This is a personal-only host, so no work/personal identity split is required here, but multiple
    local secret-bearing files exist (`~/.ssh/id_ed25519`, `~/.npmrc`, `~/.config/gh/hosts.yml`,
    `~/.config/context7/credentials.json`, `~/.codex/auth.json`, and an inline `Authorization`
    header inside `~/.codex/config.toml`).
  - 1Password desktop app is installed, though 1Password SSH agent integration is not currently
    enabled on this machine.
- **Tools already synced elsewhere:**
  - **VS Code** via built-in Settings Sync (settings, keybindings, extensions, snippets, profiles,
    prompts, tasks, MCP).
  - **1Password** (cloud vault) and **Google Drive** (cloud files).
  - **Alfred 6** has Powerpack installed, but cloud/folder sync is not currently configured
    (`syncfolders` is empty).
- **Notable surprises or gaps on this host:**
  - `macchina` **is** installed on this Intel Mac Mini via Cargo (`~/.cargo/bin/macchina`), even
    though MacPorts lacks a `macchina` port.
  - `git-delta` and `jujutsu` (`jj`) are installed via MacPorts, but neither has user configuration
    files yet.
  - `~/.gitconfig` still carries legacy `filter.lfs` (`git-lfs` not installed) and Sourcetree
    diff/merge settings (Sourcetree not installed).
  - `ruff` and `pyright` are not installed on this host, so `make lint-python` cannot run here yet.
  - `~/.zshenv` is already written portably with `uname -s`/`uname -m` `ARCHFLAGS` and MacPorts ->
    Homebrew -> `~/.local` `PATH` priority matching `fish/conf.d/00-env.fish`.
  - `~/.config/fish/conf.d/fish_frozen_key_bindings.fish` and migration backup directories
    (`~/.config/fish-ONDEVICE/`, `~/.config/fish/.fish-config-backup-*`) remain locally on disk.
