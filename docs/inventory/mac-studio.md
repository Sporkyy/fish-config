# Dotfiles Inventory: mac-studio

- **Collected:** 2026-12-15
- **Host / Account Role:** Work Mac Studio (work)
- **OS & Arch:** macOS 27.2.1 (Build 26B131, `arm64`, `Mac13,1`)
- **Shell:** fish 4.9.3 (`/opt/homebrew/bin/fish`)
- **Repo Path:** `~/GitHub/fish-config`
- **Repo Baseline:** `make link-status` (`ok` — all 20 managed targets healthy, including managed
  shim `config.fish`), `core.hooksPath` (`.githooks`), `gitleaks` (`8.30.1`)

## Summary Inventory

| Item / Tool                           | Current Path (`~`-relative)                                                                                                                                                              | Customized?      | Secrets / Work-Specific?                                                                       | Native Include / OS Guards?          | Suggested Disposition        | Notes                                                                                                                                                                                                                                                 |
| :------------------------------------ | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------- | :--------------------------------------------------------------------------------------------- | :----------------------------------- | :--------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fish local overrides                  | `~/.config/fish/conf.d/99-local.fish`                                                                                                                                                    | Yes              | Work/managed-Mac cask path                                                                     | Native Fish                          | Keep local                   | Sets `HOMEBREW_CASK_OPTS="--appdir=$HOME/Applications"` inside `uname = Darwin` guard; no `~/.config/fish/local.fish`                                                                                                                                 |
| Fish extra / generated state          | `~/.config/fish/conf.d/fish_frozen_key_bindings.fish`, `completions/{copilot,pipx}.fish`                                                                                                 | No               | No                                                                                             | Native Fish                          | Skip                         | Generated Fish 4.3+ key-binding cleanup and CLI completions; remaining untracked files in `~/.config/fish/` are Fisher + Tide v7 plugin files                                                                                                         |
| Git                                   | `~/.gitconfig`                                                                                                                                                                           | Yes              | Personal `<personal-email>` (GitHub noreply), `/opt/homebrew/bin/gpg`                          | `[include]` / `[includeIf]` (unused) | Sync templated / OS-specific | Most modern Git config across hosts: configures `delta` (`pager`, `diffFilter`, `navigate`, `side-by-side`), `diff3`, `colorMoved`, `pull.rebase`, `branch.autosetuprebase`, `npm-merge-driver`, `git-lfs`, plus legacy Sourcetree diff/merge entries |
| Global gitignore                      | `~/.gitignore_global`                                                                                                                                                                    | Yes              | No                                                                                             | N/A                                  | Sync shared                  | 98 lines across 10 `# MARK:` sections (including `Icon[[:cntrl:]]` macOS folder-icon rule); supersedes legacy 31-byte `~/.config/git/ignore`                                                                                                          |
| SSH                                   | `~/.ssh/config`                                                                                                                                                                          | Yes              | Yes (host/key definitions)                                                                     | `Include` (unused)                   | Keep local                   | 2 `Host` blocks, 0 `Include` directives, 2 keypairs; uses `AddKeysToAgent`, `IdentitiesOnly`, `IdentityFile`, `UseKeychain`                                                                                                                           |
| iTerm2                                | `~/Library/Preferences/com.googlecode.iterm2.plist`, `~/.config/iterm2/`                                                                                                                 | Yes              | No                                                                                             | `LoadPrefsFromCustomFolder` unset    | Keep local                   | Single `Default` profile with `MesloLGLNF-Regular 16` (`AvenirNext-Regular 12` non-ASCII), 11 custom color presets including `Quoin`, default login shell (`fish`)                                                                                    |
| Alacritty                             | `~/.config/alacritty/alacritty.yml`, `~/.config/alacritty/themes/quoin.toml`                                                                                                             | Partial / Legacy | No                                                                                             | `[general] import` (in TOML)         | Sync templated / OS-specific | `themes/quoin.toml` already present; main config is still legacy YAML `alacritty.yml` rather than `alacritty.toml`                                                                                                                                    |
| WezTerm                               | `~/.wezterm.lua`                                                                                                                                                                         | Yes              | No                                                                                             | Native Lua                           | Sync shared                  | Clean 578-byte Lua config (`Cobalt2`, `font_size = 16.0`, `window_background_opacity = 0.95`)                                                                                                                                                         |
| Kitty & Hyper                         | `~/.config/kitty/kitty.conf`, `~/.hyper.js`, `~/.hyper_plugins/`                                                                                                                         | Legacy / Default | No                                                                                             | N/A                                  | Skip                         | Stock 2022 Kitty template (2,167 lines) and legacy 2020 Hyper config (neither app installed)                                                                                                                                                          |
| GitHub CLI (`gh`)                     | `~/.config/gh/config.yml`                                                                                                                                                                | Minimal          | No (`hosts.yml` excluded)                                                                      | None                                 | Sync shared                  | Schema v1, `git_protocol: https`, `co: pr checkout` alias, `prompt: enabled`                                                                                                                                                                          |
| EditorConfig, Readline & login banner | `~/.editorconfig`, `~/.inputrc`, `~/.hushlogin`                                                                                                                                          | Yes              | No                                                                                             | Cross-OS                             | Sync shared                  | UTF-8 / LF / indent rules (`cfml`/`cfc`, `fish`, `js`, `php`, `py`); readline completion tweaks; empty `~/.hushlogin`                                                                                                                                 |
| Legacy shell & runtime dotfiles       | `~/.zshrc`, `~/.zprofile`, `~/.bashrc`, `~/.bash_profile`, `~/.profile`, `~/.config/starship.toml`, `~/.config/cheat/conf.yml`, `~/.asdfrc`, `~/.gemrc`, `~/.tool-versions`, `~/.yarnrc` | Legacy / Mixed   | No                                                                                             | Native shell                         | Skip                         | Pre-Fish Zsh/Bash files, unused Starship/Cheat configs, and legacy asdf/Ruby/Yarn settings                                                                                                                                                            |
| Local secret & auth files             | `~/.secrets`, `~/.netrc`, `~/.npmrc`, `~/.aws/`, `~/.gnupg/`, `~/.config/context7/credentials.json`, `~/.config/raycast/config.json`                                                     | Yes              | Secret-bearing (not read)                                                                      | None                                 | Keep local                   | Credentials, keys, tokens, and API state kept strictly local outside Git                                                                                                                                                                              |
| VS Code & VS Code Insiders            | `~/Library/Application Support/Code/User/`, `Code - Insiders/User/`                                                                                                                      | Yes              | Contains Homebrew PHP path (`php.validate.executablePath`)                                     | Native platform keys + cloud sync    | Already synced elsewhere     | Active VS Code Settings Sync on both (`Quoin` theme, `catppuccin-mocha` icons, `MonoLisaCode` 16, ~78 extension dirs)                                                                                                                                 |
| Claude Code                           | `~/.claude/{settings.json,rules/,skills/}`, `~/.claude.json`                                                                                                                             | Yes              | `~/.claude.json` holds OAuth/runtime + work/project state                                      | Modular `rules/` & `skills/`         | Sync templated / OS-specific | `settings.json` adds `hooks` & `permissions` (`codex@openai-codex` plugin); `rules/context7.md`; `skills/{context7-mcp,pantheon-dev-summary,synced}`; `~/.claude.json` has 5 MCP servers                                                              |
| Codex CLI                             | `~/.codex/AGENTS.md`, `~/.codex/config.toml`                                                                                                                                             | Yes              | `config.toml` mixes 18 `[projects.*]` blocks + `context7` `http_headers`; `auth.json` separate | None                                 | Sync templated / OS-specific | Portable 34-line `AGENTS.md`; `config.toml` mixes model/feature/memory/MCP preferences with per-project trust entries                                                                                                                                 |
| GitHub Copilot CLI & shared skills    | `~/.copilot/{instructions/,mcp-config.json}`, `~/.agents/skills/`                                                                                                                        | Yes              | Potential tokens in `mcp-config.json`                                                          | Modular `instructions/` & `skills/`  | Sync shared                  | Reusable `context7.instructions.md` and `context7-mcp` skill; `mcp-config.json` defines 7 public MCP servers                                                                                                                                          |
| Antigravity / Gemini                  | `~/.gemini/`, `~/Library/Application Support/Antigravity/`                                                                                                                               | Runtime state    | Account/session state                                                                          | N/A                                  | Skip                         | Local caches, logs, conversation DBs, and credential scope state                                                                                                                                                                                      |
| macOS automation & desktop utilities  | `~/.hammerspoon/init.lua`, `~/.config/karabiner/karabiner.json`, `~/.finicky.js`, Alfred 6, Moom, Rectangle, PopClip, Amethyst, Obsidian                                                 | Yes              | `.finicky.js` browser routing may be work-specific                                             | App-managed                          | Keep local                   | 112-line Hammerspoon `init.lua`, Karabiner default profile (3 complex rules), 24-line Finicky router, plus managed `/Applications` and user `~/Applications` apps                                                                                     |
| Custom scripts & user bins            | `~/.local/bin/terminus`, pipx shims                                                                                                                                                      | Yes              | Work-specific PHP/Terminus wrapper                                                             | N/A                                  | Keep local                   | 614-byte `sh` wrapper running Pantheon's Terminus on PHP 8.5, plus pipx shims (`linkchecker`, `pyinstaller`, `sdp`)                                                                                                                                   |

## Category Details

### 1. Fish Local Overrides & Extra Functions

- `make link-status` reports all 20 repository-managed targets in `~/.config/fish/` as `ok`
  (including the `~/.config/fish/config.fish` loader shim, `conf.d/*`, `functions/*`,
  `tide-colors.fish`, and `fish_plugins`).
- `~/.config/fish/conf.d/99-local.fish` is actively customized: uncomments the `uname = Darwin`
  block setting `HOMEBREW_CASK_OPTS="--appdir=$HOME/Applications"` so casks install into
  `~/Applications` on this managed corporate Mac.
- `~/.config/fish/local.fish` does not exist.
- Extra untracked items in `~/.config/fish/`:
  - `conf.d/fish_frozen_key_bindings.fish` (generated by Fish >= 4.3 migration)
  - `completions/copilot.fish`, `completions/pipx.fish`
  - Fisher + Tide v7 plugin files (`fisher.fish`, `tide.fish`, `_tide_init.fish`, `_tide_*.fish`,
    `fish_prompt.fish`, `fish_mode_prompt.fish`, `tide/`).

### 2. Git & SSH Structure (Sanitized)

- **`~/.gitconfig` (39 lines):**
  - Configures Git LFS (`clean`, `smudge`, `process`, `required = true`), `[user]` (`name` and
    `<personal-email>` in GitHub noreply format), `pull.rebase = true`,
    `branch.autosetuprebase = always`, and `[merge "npm-merge-driver"]`.
  - Sets `core.excludesFile = ~/.gitignore_global`, `core.pager = delta`,
    `interactive.diffFilter = delta --color-only`, `[delta]` (`navigate = true`,
    `side-by-side = true`), `merge.conflictstyle = diff3`, and `diff.colorMoved = default`.
  - Sets `gpg.program = /opt/homebrew/bin/gpg` with `commit.gpgsign = false`, plus legacy macOS
    Sourcetree `difftool`/`mergetool` entries (`opendiff`).
  - Does not yet use `[include]` or `[includeIf]` for work vs. personal identity separation.
- **`~/.gitignore_global` & `~/.config/git/ignore`:**
  - `~/.gitignore_global` (98 lines) matches the 10 `# MARK:` sections seen on the other Macs
    (`Defaults`, `macOS` including `Icon[[:cntrl:]]`, `Linux`, `Node.js / NPM`, `Python`,
    `Stylelint`, `JetBrains IDEs`, `VS Code`, `Claude Code`, `PHP CS Fixer`).
  - `~/.config/git/ignore` is a 31-byte legacy file superseded by `core.excludesFile`.
- **`~/.ssh/`:**
  - Contains `config`, 2 SSH keypairs (one RSA, one Ed25519), `agent/` socket directory, and
    `known_hosts*` (raw key/host files not read).
  - `~/.ssh/config` contains 2 `Host` blocks and 0 `Include` directives, using `AddKeysToAgent`,
    `IdentitiesOnly`, `IdentityFile`, and `UseKeychain`.

### 3. Terminals & Multiplexers

- **iTerm2:** Configured in `~/Library/Preferences/com.googlecode.iterm2.plist`
  (`LoadPrefsFromCustomFolder` unset); single `Default` profile (`MesloLGLNF-Regular 16`,
  `AvenirNext-Regular 12` non-ASCII, default login shell launching `/opt/homebrew/bin/fish`), with
  11 custom color presets including `Quoin`. `~/.config/iterm2/` holds `AppSupport` and `sockets/`.
- **Alacritty (`~/.config/alacritty/`):** Contains `~/.config/alacritty/themes/quoin.toml` alongside
  an older unmigrated YAML `alacritty.yml` rather than `alacritty.toml`.
- **WezTerm (`~/.wezterm.lua`):** Compact 578-byte Lua config (`Cobalt2` color scheme,
  `font_size = 16.0`, `window_background_opacity = 0.95`).
- **Kitty / Hyper / tmux:** `~/.config/kitty/kitty.conf` is a 2022 stock template (2,167 lines,
  Kitty not installed); `~/.hyper.js` and `~/.hyper_plugins/` are legacy 2020 artifacts; no
  `~/.tmux.conf` exists.

### 4. CLI Tool Configs

- **Shared/portable CLI configs present:**
  - `~/.config/gh/config.yml` (schema v1, `git_protocol: https`, `prompt: enabled`,
    `co: pr checkout` alias; `hosts.yml` excluded).
  - `~/.editorconfig` (root config with `utf-8`, `lf`, `insert_final_newline`, 2-space default and
    4-space for `cfml`/`cfc`, `php`, `py`).
  - `~/.inputrc` (`show-all-if-ambiguous on`, `visible-stats on`, `page-completions off`) and
    `~/.hushlogin`.
- **Tools installed without dedicated configs:** `bat`, `ripgrep`, `fd`, `eza`, `fzf`, `zoxide`,
  `bottom`, `fastfetch`, `macchina`, `jj`, `ruff`, `shellcheck`, `shfmt`, `uv`, and `tlrc` have no
  standalone config files in `~` or `~/.config/`.
- **Legacy / inactive CLI configs:** `~/.config/starship.toml` (3.5 KB), `~/.config/cheat/conf.yml`
  (3.6 KB), `~/.asdfrc`, `~/.gemrc`, `~/.tool-versions`, `~/.yarnrc`, and legacy POSIX shell startup
  files (`~/.zshrc`, `~/.zprofile`, `~/.bashrc`, `~/.bash_profile`, `~/.profile`).
- **Local secret/auth files (not read):** `~/.secrets`, `~/.netrc`, `~/.npmrc`, `~/.aws/`,
  `~/.gnupg/`, `~/.config/context7/credentials.json`, and `~/.config/raycast/config.json`.

### 5. Editors, IDEs & Coding Agents

- **VS Code (`~/Library/Application Support/Code/User/`):**
  - **Settings Sync:** Active across `agents`, `extensions`, `globalState`, `keybindings`, `mcp`,
    `profiles`, `settings`, `snippets`, and `tasks`.
  - **`settings.json` (535 lines):** `Quoin` color theme, `catppuccin-mocha` icon theme,
    `MonoLisaCode` (`16`) / `MonoLisaText` / `MesloLGS NF` (`18`) editor fonts,
    `MesloLGL Nerd Font, Terminess Nerd Font, monospace` (`16`) integrated terminal font, and macOS
    terminal profile keys. Contains `/opt/homebrew/...` in `"php.validate.executablePath"` (plus a
    commented-out legacy `/Users/<user>` path note).
  - **`keybindings.json` / `mcp.json`:** 10-line `keybindings.json`; empty `servers` in `mcp.json`.
  - **Extensions (`~/.vscode/extensions/`):** 78 installed public extension directories (covering
    Python/Ruff/Pylance, JS/ESLint/Prettier/Stylelint, PHP/PHPCS/php-cs-fixer, Fish, Swift, Svelte,
    Prisma, OpenSCAD, CFML, GitLens/GitHub PR/Actions, Containers/Remote-SSH, themes including
    `Quoin` and `Catppuccin`, and AI/MCP extensions).
- **VS Code Insiders (`~/Library/Application Support/Code - Insiders/User/`):** Active Settings Sync
  with an 18-line `settings.json` (`MonoLisa, 'Fira Code', monospace`, size `16`, zero hardcoded
  paths).
- **Coding Agents:**
  - **Shared skills (`~/.agents/skills/`):** `context7-mcp`.
  - **Claude Code (`~/.claude/`, `~/.claude.json`):** `settings.json` configures `model`,
    `modelSettings`, `effortLevel`, `agentPushNotifEnabled`, `remoteControlAtStartup`,
    `switchModelsOnFlag`, `tui`, `hooks`, `permissions`, `extraKnownMarketplaces`, and
    `enabledPlugins` (`codex@openai-codex`). Rules/skills include `rules/context7.md` and
    `skills/{context7-mcp,pantheon-dev-summary,synced}`. `~/.claude.json` (74 top-level keys) mixes
    OAuth/runtime state with 5 `mcpServers` (`context7`, `github`, `imagician`, `mcp-image`,
    `<work-cms-host>`).
  - **Codex CLI (`~/.codex/`):** 34-line global `AGENTS.md`; `config.toml` sets `model`,
    `model_reasoning_effort`, `features`, `memories`, `tui`, 18 `[projects.*]` trust blocks, and
    `mcp_servers.context7` (with `http_headers`). `auth.json` stays local.
  - **GitHub Copilot CLI (`~/.copilot/`):** `instructions/context7.instructions.md` and
    `mcp-config.json` defining 7 public MCP servers (`MCP_DOCKER`, `com.figma.mcp/mcp`,
    `console-ninja`, `context7`, `github`, `imagesorcery`, `markitdown`).
  - **Antigravity / Gemini (`~/.gemini/`, `~/Library/Application Support/Antigravity/`):** Local
    runtime state, caches, logs, and conversation DBs.

### 6. Desktop / OS Tweaks & Custom Scripts

- **Automation & desktop config files:**
  - `~/.hammerspoon/init.lua` (112 lines) and `org.hammerspoon.Hammerspoon.plist`
  - `~/.config/karabiner/karabiner.json` (9,968 bytes; `Default profile` with 3 complex modification
    rules)
  - `~/.finicky.js` (24-line browser routing rules with `defaultBrowser` and `handlers`)
  - Desktop utility preferences/app data: **Alfred 6**, **Moom**, **Rectangle**, **Amethyst**,
    **PopClip**, **Obsidian**, **BetterDisplay**, **Stats**.
- **macOS `defaults`:** `com.apple.finder ShowPathbar = 1`, `ShowStatusBar = 1`,
  `com.apple.dock autohide = 1`, `tilesize = 68`.
- **Custom scripts & bins:**
  - `~/.local/bin/terminus` (614-byte POSIX `sh` wrapper running Pantheon's Terminus on PHP 8.5),
    plus pipx shims (`linkchecker`, `pyinstaller`, `sdp`)
  - No `~/bin/`, `~/scripts/`, or `~/.bin/` directories.
- **Managed vs. user app split:** Corporate-managed `/Applications` (56 apps, including
  `Jamf Self Service.app`, `Privileges.app`, Microsoft Office, Xcode, Docker, Slack, 1Password) vs.
  user-local `~/Applications` (59 apps, including Homebrew casks and JetBrains Toolbox).

### 7. Installed Packages (Requested / Leaves)

- **CLI / Dev (`brew leaves`, 79 formulas):**
  - _Shell & prompt:_ `fish`, `oh-my-posh`, `powerlevel10k`, `starship`, `xonsh`,
    `zsh-autosuggestions`, `zsh-syntax-highlighting`
  - _Git / VCS & security:_ `gh`, `git`, `git-absorb`, `git-delta`, `git-filter-repo`, `gitleaks`,
    `jj`, `ssh-audit`
  - _Modern CLI replacements & utilities:_ `bat`, `bottom`, `coreutils`, `cspell`, `duf`, `dust`,
    `eza`, `fastfetch`, `fd`, `grex`, `hyperfine`, `macchina`, `p7zip`, `par2`, `parallel`, `procs`,
    `pv`, `rclone`, `ripgrep`, `rsync`, `sd`, `sevenzip`, `switchaudio-osx`, `tag`, `titlecase`,
    `tlrc`, `tokei`, `tree`, `unar`, `wimlib`, `zip`
  - _Languages, linters & dev:_ `black`, `bun`, `cmake`, `cmake-docs`, `context7-mcp`, `deno`,
    `gws`, `llvm@17`, `pantheon-systems/external/terminus`, `php-code-sniffer`, `php-cs-fixer`,
    `php@8.4`, `phpstan`, `pipenv`, `pipx`, `pyenv`, `python-tk@3.13`, `python@3.14`, `python@3.9`,
    `quickjs`, `ruff`, `rust`, `shellcheck`, `shfmt`, `uv`, `zx`
  - _Media / imaging CLI:_ `chromaprint`, `ghostscript`, `icoutils`, `jxl-oxide`, `pillow`,
    `pngquant`, `vips`
- **Terminals / Editors (casks & apps):** `iterm2`, `wezterm`, `visual-studio-code@insiders`,
  `nextpad++`, `obsidian`, `claude-code`, `codex`, `lm-studio`, plus vendor-installed
  `Visual Studio Code`, `JetBrains Toolbox` (`DataGrip`, `Fleet`, `PhpStorm`, `PyCharm`,
  `WebStorm`), `CotEditor`, `Plain Text Editor`.
- **GUI / Casks / Desktop (186 total casks: 150 `font-*` casks + 36 app casks):**
  - _App casks:_ `1password-cli`, `advanced-renamer`, `ankerwork`, `betterdisplay`, `betterzip`,
    `claude-code`, `codex`, `docker-desktop`, `easyfind`, `firefox`, `github`, `hammerspoon`,
    `iina`, `imageoptim`, `iterm2`, `jetbrains-toolbox`, `keka`, `latest`, `lm-studio`,
    `mochi-diffusion`, `nextpad++`, `obsidian`, `pearcleaner`, `photocraft`, `qlvideo`,
    `quicklook-video`, `rectangle`, `sf-symbols`, `shottr`, `stats`, `transnomino`, `upscayl`,
    `visual-studio-code@insiders`, `vlc`, `waltr-heic-converter`, `wezterm`.
  - _Other notable vendor/managed apps (`/Applications` & `~/Applications`):_ `1Password`,
    `Alfred 6`, `AutoMounter`, `Beyond Compare`, `Brave Browser`, `Docker`, `Draw Things`, `Figma`,
    `Find Any File`, `ForkLift`, `Google Chrome`, `Google Drive`, `Hammerspoon`,
    `Jamf Self Service`, `Microsoft 365` suite, `Moom`, `OneDrive` (`<work-org>`), `Pixelmator Pro`,
    `Photomator`, `PopClip`, `Privileges`, `Slack`, `Tower`, `Transmit`, `Velja`, `Xcode`.

## Architecture Signals (Custom Linker vs. `chezmoi`)

- **Configs differing across hosts without native `include`:**
  - `mac-studio` uses `~/.wezterm.lua` (Lua — supports conditionals), legacy
    `~/.config/alacritty/alacritty.yml` (whereas `mac-mini` uses `alacritty.toml` +
    `themes/quoin.toml`), `~/.config/karabiner/karabiner.json`, `~/.finicky.js`,
    `~/.hammerspoon/init.lua`, `~/.codex/config.toml` (18 project blocks + `context7`
    `http_headers`), and `~/.claude/settings.json` (adds `hooks` and `permissions` here).
  - VS Code `settings.json` includes a Homebrew-specific `"php.validate.executablePath"`, though VS
    Code Settings Sync already handles it across machines.
- **Files modified in place by external apps:**
  - `~/.claude.json` (74 keys, 5 MCP servers, OAuth/session state), `~/.codex/config.toml` (project
    trust blocks + hooks), `com.googlecode.iterm2.plist`, VS Code `settings.json`, and legacy shell
    files.
- **Secret / work-identity separation needs:**
  - `mac-studio` is the first host actively using `~/.config/fish/conf.d/99-local.fish`
    (`HOMEBREW_CASK_OPTS="--appdir=$HOME/Applications"`) for a corporate-managed Mac
    (`Jamf Self Service`, `Privileges`).
  - Multiple local secret-bearing files exist (`~/.secrets`, `~/.netrc`, `~/.npmrc`, `~/.aws/`,
    `~/.gnupg/`, `~/.config/context7/credentials.json`, `~/.config/raycast/config.json`,
    `~/.config/gh/hosts.yml`, `~/.codex/auth.json`, `~/.ssh/` keys), and `1password-cli` is
    installed.
  - `~/.gitconfig` has the cleanest shared baseline (`delta`, `diff3`, `pull.rebase`, `colorMoved`),
    while `/opt/homebrew/bin/gpg` and user identity can be split out with Git `[include]`.
- **Tools already synced elsewhere:**
  - **VS Code** and **VS Code Insiders** (Settings Sync), **1Password**, **Google Drive**,
    **OneDrive** (`<work-org>`), **Dropbox**, and **Claude Code** cloud-synced skills
    (`~/.claude/skills/synced/`).
- **Notable surprises or gaps on this host:**
  - Unlike `mbp-work` and `mac-mini`, `mac-studio` already has **`git-delta`** wired into
    `~/.gitconfig`, **`~/.editorconfig`** and **`~/.inputrc`** present, **`~/.wezterm.lua`**
    configured, and **`macchina`** installed directly via Homebrew (`brew leaves`).
  - Alacritty has `themes/quoin.toml` ready, but still has an old `alacritty.yml` instead of
    `alacritty.toml` (while `mac-mini` uses `alacritty.toml`).
  - `HOMEBREW_CASK_OPTS="--appdir=$HOME/Applications"` is already set cleanly in `99-local.fish`,
    and `Privileges.app` integrates with the shared `sudo` Fish function.
