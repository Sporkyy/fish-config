# Dotfiles Inventory: cachyos

- **Collected:** 2026-12-15
- **Host / Account Role:** CachyOS Gaming PC (personal)
- **OS & Arch:** CachyOS Linux (rolling, kernel 7.3.8-1-cachyos, x86_64), `pacman` / AUR (`paru`)
- **Shell:** fish 4.9.3 (`/bin/fish`)
- **Repo Path:** `~/Documents/GitHub/fish-config`
- **Repo Baseline:** `make link-status` (all 21 targets ok, including loader shim and local WIP
  `conf.d/uv.env.fish`), `core.hooksPath` (`.githooks`), `gitleaks` (package `8.30.1-1.1`;
  `gitleaks --version` prints build placeholder)

## Summary Inventory

| Item / Tool             | Current Path (`~`-relative)                                                                                                                              | Customized? | Secrets / Work-Specific?         | Native Include / OS Guards? | Suggested Disposition        | Notes                                                                            |
| :---------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------- | :------------------------------- | :-------------------------- | :--------------------------- | :------------------------------------------------------------------------------- |
| Fish local overrides    | `~/.config/fish/conf.d/99-local.fish`, `~/.config/fish/local.fish`                                                                                       | No (absent) | No                               | Native Fish                 | Keep local                   | No host-local Fish overrides or untracked functions present                      |
| Git config              | `~/.gitconfig`                                                                                                                                           | Yes         | Personal GitHub noreply identity | `[include]` / `[includeIf]` | Sync templated / OS-specific | LFS filters + `gh` credential helper; missing `delta`/`pull.rebase` used on Macs |
| Git global ignore       | `~/.config/git/ignore`                                                                                                                                   | Yes         | No                               | Automatic XDG path          | Sync shared                  | Clean 22-line desktop/editor/Linux ignore file                                   |
| SSH                     | `~/.ssh/config`                                                                                                                                          | No (absent) | N/A                              | `Include` available         | Keep local                   | `~/.ssh/` directory does not exist on this host                                  |
| Alacritty theme         | `~/.config/alacritty/themes/quoin.toml`                                                                                                                  | Yes         | No                               | TOML `import`               | Sync shared                  | Generated Quoin palette, already imported from `alacritty.toml`                  |
| Alacritty config        | `~/.config/alacritty/alacritty.toml`                                                                                                                     | Yes         | Display/OS preferences           | TOML `import`               | Sync templated / OS-specific | Linux X11 scale, `MesloLGL Nerd Font` 12.0, opacity 0.8, Ctrl+Shift bindings     |
| GitHub CLI              | `~/.config/gh/config.yml`                                                                                                                                | Minimal     | Account `hosts.yml` excluded     | None                        | Sync shared                  | Schema v1, HTTPS, `co: pr checkout`, spinner enabled                             |
| Micro editor            | `~/.config/micro/settings.json`                                                                                                                          | Minimal     | No                               | None                        | Skip                         | CachyOS preset (`catppuccin-macchiato` colorscheme only)                         |
| VS Code                 | `~/.config/Code/User/`                                                                                                                                   | Yes         | Settings Sync + local state      | Settings Sync               | Already synced elsewhere     | Active Settings Sync (updated 2026-12-15); Quoin + MonoLisaCode 16               |
| Agent instructions      | `~/.codex/AGENTS.md`, `~/.gemini/config/GEMINI.md`                                                                                                       | Yes         | Review before sharing            | Modular files               | Sync shared                  | Concise user instruction files (9 and 11 lines)                                  |
| Agent settings & state  | `~/.codex/config.toml`, `~/.claude/settings.json`, `~/.claude.json`, `~/.gemini/settings.json`, `~/.copilot/config.json`                                 | Yes         | Trust lists, auth, local paths   | Varies                      | Keep local                   | Contains project trust maps, plugin state, and telemetry/auth                    |
| Agent skills            | `~/.agents/skills/synced/`, `~/.claude/skills/synced/`                                                                                                   | Yes         | Synced buckets                   | Skill directories           | Keep local                   | Managed by agent sync buckets rather than dotfiles                               |
| KDE Plasma & KWin       | `~/.config/kdeglobals`, `~/.config/kwinrc`, `~/.config/kglobalshortcutsrc`, `~/.config/plasma*`                                                          | Yes         | Machine/display state            | App-specific                | Keep local                   | Frequently rewritten in place by KDE Plasma (Wayland)                            |
| PipeWire & WirePlumber  | `~/.config/pipewire/`, `~/.config/wireplumber/`                                                                                                          | Yes         | Room/hardware audio tuning       | Drop-in `.conf.d/`          | Keep local                   | 7.1 surround upmix + REW-calibrated NVIDIA HDMI desk EQ                          |
| Fontconfig              | `~/.fonts.conf`, `~/.config/fontconfig/fonts.conf`                                                                                                       | Yes         | Linux font rendering             | XML includes                | Keep local                   | `~/.local/share/fonts` dir + synthetic oblique rules                             |
| Gaming & GPU overlays   | `~/MangoHud.conf`, `~/.config/MangoHud/`, `~/.config/vkBasalt/`, `~/.config/lsfg-vk/`, `~/.config/lact/`, `~/.config/openlogi/`, `~/.nvidia-settings-rc` | Yes         | Gaming PC hardware               | App-specific                | Keep local                   | Single-host Linux gaming/GPU/peripheral configuration                            |
| Media-room & AV scripts | `~/.local/bin/`, `~/.config/systemd/user/`, `~/.config/av-switch/`                                                                                       | Yes         | Local API config (`av-switch`)   | Systemd user units          | Keep local                   | Multi-room display/audio switcher, Hue Sync Box, and MAKO scripts                |
| Default Bash & Zsh      | `~/.bashrc`, `~/.bash_profile`, `~/.bash_logout`, `~/.zshrc`                                                                                             | No (stock)  | No                               | Shell sourcing              | Skip                         | Unmodified Arch/CachyOS defaults (`.zshrc` only sources CachyOS preset)          |

## Category Details

### 1. Fish Local Overrides & Extra Functions

- Neither `~/.config/fish/conf.d/99-local.fish`, `~/.config/fish/local.fish`, nor `~/.fish_profile`
  exists on this host.
- Every file under `~/.config/fish/conf.d/` and `~/.config/fish/functions/` is a healthy symlink
  managed by `scripts/link.py`, and `~/.config/fish/config.fish` is the managed loader shim. No
  extra untracked functions or completions exist.
- Local-only files in `~/.config/fish/` are `fish_variables` plus two stale temp files
  (`fish_variables*` from Sep 19); `~/.config/fish-ONDEVICE` remains as the pre-migration backup.
- Tide v7 runs system-wide via the `fish-tide` AUR package under `/etc/fish` (skip `fisher update`
  here).

### 2. Git & SSH Structure (Sanitized)

- `~/.gitconfig` defines a single global personal identity using a GitHub noreply email address, Git
  LFS filters (`clean`/`smudge`/`process`), and credential helpers for `https://github.com` and
  `https://gist.github.com` pointing to `!/usr/bin/gh auth git-credential`.
- Unlike the macOS hosts, `~/.gitconfig` has no `delta` pager, no `pull.rebase`, no `diff3` conflict
  style, no signing config, and no `[include]` / `[includeIf]` directives.
- `~/.config/git/ignore` (22 lines, read automatically by Git via XDG) covers KDE `.directory`,
  editor swap/backup files, `.fuse_hidden*`, `.nfs*`, `.Trash-*`, `.thumbnails/`, and
  `.claude/settings.local.json`.
- `~/.ssh/` does not exist on this host (Git over HTTPS via `gh` is used instead).

### 3. Terminals & Multiplexers

- **Alacritty (`~/.config/alacritty/`):** `alacritty.toml` imports
  `~/.config/alacritty/themes/quoin.toml` (generated from the shared Quoin palette).
  Host/Linux-specific settings include `TERM = "xterm-256color"`, `WINIT_X11_SCALE_FACTOR = "1.0"`,
  window dimensions `100 x 30`, dynamic padding, opacity `0.8`, dark full decorations, title
  `Alacritty (CachyOS)`, `MesloLGL Nerd Font` size `12.0` (vs. `MesloLGS NF` 16 on `mbp-home`),
  underline cursor (`thickness = 0.15`), middle-click paste, and Linux `Ctrl+Shift`
  copy/paste/search keybindings. No explicit shell command is configured (defers to `/bin/fish`).
- **Konsole (`~/.config/konsolerc`):** Stock minimal default (only `ConfigVersion=1` and empty
  `ColorScheme`).
- No Ghostty, Kitty, WezTerm, or `tmux` configs found.

### 4. CLI Tool Configs

- **GitHub CLI (`~/.config/gh/config.yml`):** Schema v1, `git_protocol: https`, `prompt: enabled`,
  `aliases: { co: pr checkout }`, `spinner: enabled` (matches the macOS hosts). Account tokens in
  `hosts.yml` excluded.
- **btop (`~/.config/btop/`):** Only an empty `themes/` directory; no `btop.conf`.
- **mpv (`~/.config/mpv/`):** Empty directory; no custom `mpv.conf`.
- **Go (`~/.config/go/`):** Telemetry state only.
- **Other CLI tools:** No user config files found for `bat`, `ripgrep` (`RIPGREP_CONFIG_PATH` is
  unset), `fd`, `eza`, `fzf`, `zoxide`, `bottom`, `htop`, `fastfetch`, `macchina`, `lazygit`,
  `direnv`, `mise`, `asdf`, `uv`, `ruff`, `starship`, or `yt-dlp`.
- **Other shells:** `~/.bashrc`, `~/.bash_profile`, `~/.bash_logout`, and `~/.zshrc` are stock
  Arch/CachyOS defaults.

### 5. Editors, IDEs & Coding Agents

- **VS Code (`~/.config/Code/User/`):** Active Settings Sync (`sync/` subdirs for `settings`,
  `keybindings`, `extensions`, `snippets`, `tasks`, `mcp`, `profiles`, `prompts`, `agents`; latest
  sync activity 2026-12-15). Uses `Quoin` color theme, `catppuccin-mocha` icons, `MonoLisaCode` 16
  for code, `MonoLisaText` for plain text/markdown/inlay hints, `MesloLGS NF` 18 for logs,
  `MesloLGL Nerd Font, Terminess Nerd Font, monospace` 16 for integrated terminal, and
  `charliermarsh.ruff` for Python formatting. `settings.json` (533 lines) includes synced macOS-only
  settings (e.g. `terminal.external.osxExec: "iTerm.app"`, `terminal.integrated.macOptionIsMeta`,
  `chat.tools.terminal.terminalProfile.osx`). `mcp.json` has an empty `servers` map. Installed
  public extensions include Fish, Ruff, Python/Pylance/debugpy, ESLint, Prettier, GitLens, GitHub
  Actions/PRs, Quoin, Catppuccin, Claude Code, Codex/ChatGPT, Google Antigravity, Context7 MCP,
  OpenSCAD, shfmt, and Makefile Tools.
- **Kate (`~/.config/kate/`, `~/.config/katerc`) & Micro (`~/.config/micro/`):** Stock CachyOS
  KDE/Micro defaults (`catppuccin-macchiato` in Micro). No Neovim, Vim, Cursor, Windsurf, or Zed
  user configs.
- **Codex (`~/.codex/`):** `AGENTS.md` (9 lines), `config.toml` (model, reasoning effort, 7 trusted
  projects, plugins, public MCP server `node_repl`), and `rules/default.rules`. Auth/sqlite/session
  files excluded.
- **Claude (`~/.claude/`, `~/.claude.json`, `~/.claude-server-commander/`):** `settings.json`
  (`model`, `modelSettings`, `pluginConfigs`), `.claude.json` (10 project entries, no configured
  `mcpServers`), synced skills under `~/.claude/skills/synced/`, and Desktop Commander config in
  `~/.claude-server-commander/config.json`. No `~/.CLAUDE.md` or `~/.claude/CLAUDE.md`. Credentials
  excluded.
- **Gemini / Antigravity (`~/.gemini/`):** `settings.json` (`context` key), `config/GEMINI.md` (11
  lines), `config/config.json` (`plugins`, `userSettings`), empty `config/mcp_config.json`.
  OAuth/session files excluded.
- **Copilot (`~/.copilot/`) & Shared Skills (`~/.agents/skills/`):** Copilot runtime/session state
  and synced skill buckets under `~/.agents/skills/synced/`.

### 6. Desktop / OS Tweaks & Custom Scripts

- **Desktop Environment:** KDE Plasma on Wayland (`XDG_CURRENT_DESKTOP=KDE`,
  `XDG_SESSION_TYPE=wayland`), with extensive KDE state in `~/.config/` (`kdeglobals`, `kwinrc`,
  `kwinoutputconfig.json`, `kglobalshortcutsrc`, `plasma-org.kde.plasma.desktop-appletsrc`, GTK
  2/3/4 sync, `xsettingsd`, `mimeapps.list`).
- **Fontconfig:** `~/.fonts.conf` adds `~/.local/share/fonts`; `~/.config/fontconfig/fonts.conf`
  defines synthetic oblique rules.
- **Audio (PipeWire / WirePlumber):**
  `~/.config/pipewire/{pipewire,pipewire-pulse,client}.conf.d/20-upmix.conf` enables passive
  surround upmixing for the media room 7.1 eARC sink;
  `~/.config/wireplumber/wireplumber.conf.d/60-desk-eq.conf` applies REW-calibrated desk HDMI stereo
  EQ.
- **Gaming / GPU / Peripherals:** `~/MangoHud.conf` and `~/.config/MangoHud/MangoHud.conf`,
  `~/.config/vkBasalt/vkBasalt.conf`, `~/.config/lsfg-vk/conf.toml`, `~/.config/lact/ui.yaml`,
  `~/.config/openlogi/config.toml`, `~/.config/hookshot/`, `~/.config/libinput-gestures.conf`,
  `~/.nvidia-settings-rc`. (`/etc/keyd` is empty.)
- **Autostart & Systemd User Units:** Autostart entries for 1Password, Trayscale, Steam, Heroic, and
  Faugus Launcher. Custom systemd user units in `~/.config/systemd/user/` for `av-switch.service`,
  `media-room-watch.service`, `huesync-wake.service`, `protonplus.{service,timer}`, and
  `openlogi-agent.service`.
- **Desktop Entries:** 101 `.desktop` entries in `~/.local/share/applications/` (mostly game
  launchers plus Claude, VS Code, Firefox, REW, MAKO, Hookshot, lsfg-vk-ui, and Video Duplicate
  Finder).
- **Custom Scripts (`~/.local/bin/`):** No `~/bin/` or `~/scripts/`. User scripts in
  `~/.local/bin/`:
  - `av-switch.sh`: re-derives and switches display and audio profiles between desk and media room
    setups.
  - `huesync.py`: controls the media room Hue Sync Box over its local API (paired with private
    config in `~/.config/av-switch/`).
  - `media-room-watch.py`: watches media-room input devices to wake the Hue Sync Box and trigger
    `av-switch.sh`.
  - `mako-diagnostics`, `mako-installer`, `mako-remote-play`, `mako-vrr-lease`: helper scripts for
    the MAKO Renderer gaming setup (alongside compiled `mako-*` and `lsfg-vk-*` binaries).

### 7. Installed Packages (Requested / Leaves)

`pacman -Qqe` reports 283 explicitly installed packages (30 foreign/AUR via `pacman -Qqm`):

- **CLI / Dev:** `git`, `github-cli`, `gitleaks`, `jujutsu`, `fish-tide` (AUR),
  `cachyos-fish-config`, `cachyos-zsh-config`, `ripgrep`, `duf`, `btop`, `glances`, `fastfetch`,
  `rsync`, `pv`, `openssh`, `python`, `python-pip`, `ruff`, `pyright`, `go`, `dotnet-sdk`, `npm`,
  `shellcheck`, `shfmt`, `1password-cli` (AUR), `tailscale`, `syncthing`, `paru`, `base-devel`,
  `btrfs-progs`, `snapper`, `ufw`.
- **Terminals / Editors:** `alacritty`, `konsole`, `visual-studio-code-bin` (AUR), `kate`, `micro`,
  `nano`, `vim`, `meld`.
- **GUI / Casks / Desktop:** KDE Plasma desktop suite (`plasma-desktop`, `dolphin`, `gwenview`,
  `spectacle`, `kwalletmanager`, `kdeconnect`, `plasma-gamemode-git`), `firefox`, `google-chrome`
  (AUR), `1password` (AUR), `claude-desktop`, `chatgpt-desktop`, `trayscale` (AUR), `virtualbox`,
  `vlc`, `haruna`, `jellyfin-desktop` (AUR), `feishin`, `avidemux-qt`, `mkvtoolnix-gui`, `kid3`,
  `czkawka-gui-bin` (AUR), `openlogi-bin` (AUR), `lact`, Nerd/system fonts (`ttf-meslo-nerd`,
  `ttf-terminus-nerd`, `ttf-envycoder-nerd`, `noto-fonts*`).
- **Gaming / Media Suites (summarized):** Steam, Heroic, Bottles, Faugus Launcher, Epic Games
  Launcher, Itch, EmuDeck, RetroArch, Ryujinx, Eden, Clone Hero, ProtonPlus, NVIDIA open drivers +
  Vulkan/HDR/overlay stack (`vkbasalt`, `vk-hdr-layer-kwin6-git`, `dxvk-bin`, `vkd3d-proton-bin`,
  `mako-render`, `xpadneo-dkms`).

## Architecture Signals (Custom Linker vs. `chezmoi`)

- **Configs differing across hosts without native `include`:** Alacritty already splits its shared
  Quoin colors (`themes/quoin.toml`) via native TOML `import`, but `alacritty.toml` diverges
  substantially between macOS and Linux (font name/size `MesloLGL Nerd Font` 12 vs `MesloLGS NF` 16,
  `WINIT_X11_SCALE_FACTOR`, opacity, title, and `Ctrl+Shift` keybindings). Git can share defaults
  (`delta`, `pull.rebase`, `diff3`, global ignore) via `[include]` while keeping OS credential
  helpers (`gh auth git-credential` here vs `osxkeychain` on macOS) and identity local. Almost all
  other customized files on CachyOS (KDE, PipeWire/WirePlumber, MangoHud, LACT, AV scripts) are
  strictly single-host Linux gaming PC configs that should not sync to macOS.
- **Files modified in place by external apps:** KDE Plasma/KWin configs, VS Code `settings.json`,
  coding-agent state/trust files (`.claude.json`, `.codex/config.toml`), and `openlogi`/`lact`
  configs are continuously rewritten in place and must stay out of direct symlink management.
- **Secret / work-identity separation needs:** Personal-only machine (no work split). Sensitive
  files (`~/.config/gh/hosts.yml`, `~/.config/av-switch/`, `~/.config/smbcredentials/`, `~/.gnupg/`,
  1Password, and agent auth tokens) stay cleanly outside tracked dotfiles; no template-time secret
  injection is needed.
- **Tools already synced elsewhere:** VS Code Settings Sync actively handles editor settings,
  keybindings, snippets, and extensions across platforms; coding-agent skills under
  `~/.agents/skills/synced/` and `~/.claude/skills/synced/` already use cloud/bucket sync; 1Password
  syncs credentials.
- **Notable surprises or gaps on this host:**
  - Repo checkout path is `~/Documents/GitHub/fish-config` (unlike `~/GitHub/fish-config` on the
    Macs), confirming dynamic repo-path detection remains important.
  - No `~/.ssh/` directory exists and `~/.gitconfig` is noticeably leaner than the Macs (missing
    `git-delta`, `pull.rebase`, and `diff3` — good candidates for a shared Git baseline).
  - Global Git ignore already lives at the clean XDG path `~/.config/git/ignore` (22 lines) rather
    than `~/.gitignore_global`.
  - No host-local Fish overrides (`99-local.fish` / `local.fish`) are needed on CachyOS, though two
    stale `fish_variables*` temp files and the `fish-ONDEVICE` backup remain in `~/.config/`.
  - Arch/CachyOS packages `gitleaks` (`8.30.1-1.1`) without build version metadata
    (`gitleaks --version` prints `version is set by build process`), which does not affect
    `make scan-secrets` or Git hooks.
