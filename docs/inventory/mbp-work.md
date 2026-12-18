# Dotfiles Inventory: mbp-work

- **Collected:** 2026-12-15
- **Host / Account Role:** MacBook Pro (work)
- **OS & Arch:** macOS 27.3 (Build 26C60, arm64)
- **Shell:** fish 4.9.3 (`/opt/homebrew/bin/fish`)
- **Repo Path:** `~/GitHub/fish-config`
- **Repo Baseline:** `make link-status` (ok — all 20 managed targets healthy, including managed shim
  `config.fish`), `core.hooksPath` (`.githooks`), `gitleaks` (`8.30.1`)

## Summary Inventory

| Item / Tool                | Current Path (`~`-relative)                                                                                                              | Customized?        | Secrets / Work-Specific?                                                                      | Native Include / OS Guards?           | Suggested Disposition        | Notes                                                                                                                                                                                         |
| :------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------- | :----------------- | :-------------------------------------------------------------------------------------------- | :------------------------------------ | :--------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fish local overrides       | `~/.config/fish/conf.d/99-local.fish`                                                                                                    | No                 | No                                                                                            | Native Fish                           | Keep local                   | Unmodified copy of tracked template (all lines commented out); no `~/.config/fish/local.fish`; remaining untracked files in `~/.config/fish/` are Fisher + Tide v7 plugin files               |
| Git                        | `~/.gitconfig`                                                                                                                           | Yes                | Personal `<personal-email>` (GitHub noreply), hardcoded `~` paths, cross-account `[safe]` dir | `[include]` / `[includeIf]`           | Sync templated / OS-specific | Uses Git LFS, hardcoded `$HOME` paths for `excludesfile` and `commit.template`, stale Intel `/usr/local/bin/gpg`, macOS Sourcetree diff/merge tools; no `[include]` / `[includeIf]` split yet |
| Git global ignore          | `~/.gitignore_global`                                                                                                                    | Yes                | No                                                                                            | N/A                                   | Sync shared                  | 98 lines across 10 `# MARK:` sections (including `Icon[[:cntrl:]]` macOS folder-icon rule); supersedes legacy `~/.config/git/ignore`                                                          |
| SSH                        | `~/.ssh/config`                                                                                                                          | Yes                | Yes (host/key definitions)                                                                    | `Include`                             | Keep local                   | 2 `Host` blocks, 0 `Include` directives; uses `AddKeysToAgent yes`, `UseKeychain yes`, `IdentityFile`, `HostKeyAlgorithms`, `PubkeyAcceptedAlgorithms`                                        |
| iTerm2                     | `~/Library/Preferences/com.googlecode.iterm2.plist`, `~/.config/iterm2/`                                                                 | Yes                | No                                                                                            | DynamicProfiles / custom prefs folder | Sync templated / OS-specific | Single `Default` profile with `Quoin` color preset, `TerminessNF 18` (`Monaco 12` non-ASCII), default login shell (`fish`); `LoadPrefsFromCustomFolder` not enabled; `DynamicProfiles/` empty |
| GitHub CLI (`gh`)          | `~/.config/gh/config.yml`                                                                                                                | Minimal            | No (`hosts.yml` excluded)                                                                     | None                                  | Sync shared                  | Schema v1, `git_protocol: https`, `co: pr checkout` alias, `spinner: enabled`                                                                                                                 |
| Legacy POSIX shells        | `~/.zshrc`, `~/.zprofile`, `~/.bash_profile`, `~/.profile`                                                                               | Yes                | Hardcoded `$HOME` paths                                                                       | Native shell                          | Skip                         | Legacy pre-Fish config (Homebrew, `node@16`, Zulu JDK 18, Starship, aliases) plus auto-appended PATH/completion blocks from Docker Desktop, LM Studio, Lando, and `uv`                        |
| VS Code                    | `~/Library/Application Support/Code/User/` (`settings.json`, `keybindings.json`, `mcp.json`)                                             | Yes                | No machine/OS paths in `settings.json`                                                        | Native platform keys + cloud sync     | Already synced elsewhere     | Active VS Code Settings Sync (`2026-12-15`) covering settings, extensions (~75 public), globalState, keybindings, profiles, MCP; `Quoin` theme, `MonoLisaCode` 16                             |
| Claude Code                | `~/.claude/settings.json`, `~/.claude/rules/`, `~/.claude/skills/`, `~/.claude.json`                                                     | Yes                | `~/.claude.json` holds OAuth/account & machine state                                          | Modular `rules/` & `skills/`          | Sync templated / OS-specific | `settings.json` tracks model/effort/plugin (`codex@openai-codex`); `rules/` and `skills/` are portable/modular; `~/.claude.json` mixes `context7` MCP config with app/OAuth state             |
| Codex CLI                  | `~/.codex/config.toml`, `~/.codex/AGENTS.md`                                                                                             | Yes                | Mixed project trust/hook paths in `config.toml`; separate `auth.json`                         | None                                  | Sync templated / OS-specific | Portable 51-line `AGENTS.md`; `config.toml` mixes model/plugin/MCP prefs (`context7`, `node_repl`) with ~27 absolute `[projects."..."]` trust blocks and repo hook states                     |
| GitHub Copilot CLI         | `~/.copilot/instructions/`, `~/.copilot/mcp-config.json`                                                                                 | Yes                | Potential tokens/headers in `mcp-config.json`                                                 | Modular `instructions/`               | Sync shared                  | Reusable `instructions/` (`context7.instructions.md`, `git-commit.instructions.md`); `mcp-config.json` configures public MCP servers                                                          |
| Shared agent skills        | `~/.agents/skills/`                                                                                                                      | Yes                | No                                                                                            | Directory-based                       | Sync shared                  | Contains `context7-mcp` skill                                                                                                                                                                 |
| Antigravity / Gemini       | `~/.gemini/`, `~/Library/Application Support/Antigravity/`                                                                               | Runtime state      | Account/session state                                                                         | N/A                                   | Skip                         | Runtime caches, logs, conversation DBs, and credential scope state; no user-authored global dotfiles                                                                                          |
| Legacy JS / editor files   | `~/.eslintrc.js`, `~/.prettierrc.js`, `~/.hyper.js`, `~/.vim/`, `~/.vscodestyles.css`                                                    | Legacy (2018–2022) | No                                                                                            | N/A                                   | Skip                         | Old global ESLint/Prettier configs, Hyper terminal config, and empty `~/.vim/pack`                                                                                                            |
| macOS desktop & WM apps    | `~/Library/Preferences/` (Raycast, Rectangle, Moom, Swish, Amethyst, BetterTouchTool, AltTab, PopClip, iStat Menus, Alfred, Hammerspoon) | Yes                | Mixed UI/app state                                                                            | App-managed                           | Keep local                   | Raycast (`⌘Space`), Rectangle (`launchOnLogin: false`), and multiple window/utility plists; binary macOS-only state (Alfred/Hammerspoon largely stale; no `~/.hammerspoon`)                   |
| Custom scripts & user bins | `~/.local/bin/`, `~/.bin/`                                                                                                               | Minimal            | No                                                                                            | N/A                                   | Skip                         | `~/.local/bin` holds `uv`/`uvx` binaries + installer `env`/`env.fish`; `~/.bin` holds third-party `scadformat` and legacy 2020 `terminus`; no `~/bin` or `~/scripts`                          |

## Category Details

### 1. Fish Local Overrides & Extra Functions

- `make link-status` reports all 20 repository-managed targets in `~/.config/fish/` as `ok`
  (including the `~/.config/fish/config.fish` loader shim, `conf.d/*`, `functions/*`,
  `tide-colors.fish`, and `fish_plugins`).
- `~/.config/fish/conf.d/99-local.fish` exists, but is an unmodified copy of
  `fish/conf.d/99-local.fish.example` with every block commented out (neither `gdrive` nor
  `HOMEBREW_CASK_OPTS` is active).
- `~/.config/fish/local.fish` does not exist.
- All other non-symlink files under `~/.config/fish/{conf.d,functions,completions}` belong to Fisher
  and the installed Tide v7 prompt (`fisher.fish`, `tide.fish`, `_tide_init.fish`, `_tide_*.fish`,
  `fish_prompt.fish`, `fish_mode_prompt.fish`). No extra user-authored functions or completions
  exist outside the repository.

### 2. Git & SSH Structure (Sanitized)

- **`~/.gitconfig`:**
  - Configures Git LFS filters (`clean`, `smudge`, `process`, `required = true`).
  - Sets a single global `[user]` name (`<user>`) and `<personal-email>` (GitHub noreply format),
    with no `[include]` or `[includeIf]` split for work repositories.
  - Uses hardcoded `$HOME`-expanded paths (`~/<...>` expanded to absolute paths) for
    `core.excludesfile` (`~/.gitignore_global`) and `commit.template` (`~/.stCommitMsg`, which is a
    0-byte file).
  - Configures macOS `sourcetree` `difftool` (`opendiff`) and `mergetool`
    (`/Applications/Sourcetree.app/Contents/Resources/opendiff-w.sh`, `keepBackup = true`).
  - Sets `gpg.program = /usr/local/bin/gpg` (a stale Intel path on an Apple Silicon host; GPG commit
    signing is not enabled globally).
  - Contains a `[safe]` `directory` entry pointing to a repository under `<other-user>`'s home
    directory.
- **`~/.gitignore_global` & `~/.config/git/ignore`:**
  - `~/.gitignore_global` (98 lines) is actively referenced by `core.excludesfile` and organized
    into 10 `# MARK:` sections: `Defaults`, `macOS` (including the `Icon[[:cntrl:]]` bracket
    workaround for Finder custom folder icons), `Linux`, `Node.js / NPM`, `Python`, `Stylelint`,
    `JetBrains IDEs`, `VS Code`, `Claude Code`, and `PHP CS Fixer`.
  - `~/.config/git/ignore` (527 bytes, dated 2017 from GitHub for Mac) is an obsolete default ignore
    file superseded by `core.excludesfile`.
- **`~/.ssh/config`:**
  - Exists alongside keypairs (`id_rsa`, `github_rsa`) and `known_hosts*` (raw key/host files not
    read).
  - Contains 2 `Host` blocks and 0 `Include` directives.
  - Structural options used: `AddKeysToAgent yes`, `UseKeychain yes`, plus `IdentityFile`,
    `HostKeyAlgorithms`, and `PubkeyAcceptedAlgorithms`.

### 3. Terminals & Multiplexers

- **iTerm2:**
  - Primary settings live in `~/Library/Preferences/com.googlecode.iterm2.plist`;
    `~/.config/iterm2/AppSupport` is a symlink to `~/Library/Application Support/iTerm2` (with empty
    `DynamicProfiles/` and `Scripts/`).
  - `LoadPrefsFromCustomFolder` is not configured.
  - Contains 1 profile (`Default`, marked default) using the `Quoin` custom color preset,
    `TerminessNF 18` normal font, `Monaco 12` non-ASCII font, and default login shell
    (`Custom Command: No`, launching `/opt/homebrew/bin/fish`).
- **Other terminals & multiplexers:** No configs found for Alacritty, Ghostty, Kitty, WezTerm, or
  `tmux`. A legacy `~/.hyper.js` (2022) and `~/.hyper_plugins/` remain from prior Hyper usage.

### 4. CLI Tool Configs

- **GitHub CLI (`~/.config/gh/config.yml`):** Minimal schema v1 config (`git_protocol: https`,
  `prompt: enabled`, `prefer_editor_prompt: disabled`, `spinner: enabled`, alias `co: pr checkout`).
  `hosts.yml` exists separately and was not read.
- **Tools installed without dedicated dotfiles:** `bat`, `ripgrep`, `fd`, `eza`, `fzf`, `zoxide`,
  `fastfetch`, `macchina`, `ruff`, `starship`, `git-delta`, `jj`, and `neovim` are installed via
  Homebrew, but none have standalone config files in `~` or `~/.config/` (relying on Fish
  integration/defaults instead).
- **Tool state & minimal dirs:**
  - `~/.config/uv/` contains only `uv-receipt.json` (no `uv.toml`).
  - `~/.cargo/` contains cache and registry state only (no `config.toml`).
  - `~/.config/context7/credentials.json` exists (not read).
  - `~/.config/1Password/` contains only a zero-byte `telemetry-enabled` marker.
  - `~/.lando/` holds local Lando runtime state and a 3-byte `config.yml`.
  - `~/.config/https:/nomacs.org` is a stray directory created by an app/tool.
- **Legacy POSIX shell files (`~/.zshrc`, `~/.zprofile`, `~/.bash_profile`, `~/.profile`):** Retain
  old Zsh/Bash setup (`ARCHFLAGS='-arch arm64'`, `EXE4J_JAVA_HOME`, `/opt/homebrew` + `node@16`
  PATH, `starship init zsh`, simple `ls`/`history` aliases, `/usr/local/opt/icu4c` paths) plus
  auto-appended PATH/completion snippets from Docker Desktop, LM Studio (`lms`), Lando, and `uv`
  (`~/.local/bin/env`).

### 5. Editors, IDEs & Coding Agents

- **VS Code (`~/Library/Application Support/Code/User/`):**
  - **Settings Sync:** Actively enabled and syncing `settings`, `extensions`, `globalState`,
    `profiles`, `mcp`, and `agents/globalState` (latest sync timestamps `2026-12-15`).
  - **`settings.json` (535 lines, 229 keys):** Uses `Quoin` color theme, `catppuccin-mocha` icon
    theme, `MonoLisaCode, monospace` editor font (size `16`),
    `MesloLGL Nerd Font, Terminess Nerd Font, monospace` integrated terminal font (size `16`),
    `git.autofetch: true`, `git.confirmSync: false`. Contains **zero** hardcoded machine/OS-specific
    paths (`/Users/`, `/opt/homebrew`, `/usr/local`, `/Applications/`).
  - **`keybindings.json` / `mcp.json` / `profiles/` / `snippets/`:** 10-line `keybindings.json`,
    empty `servers` in `mcp.json`, empty `snippets/`, only `builtin` in `profiles/`.
  - **Extensions (~75 installed):** Formatters/linters (`charliermarsh.ruff`,
    `dbaeumer.vscode-eslint`, `esbenp.prettier-vscode`, `stylelint.vscode-stylelint`,
    `johnrdorazio.vscode-phpcs`, `junstyle.php-cs-fixer`, `mkhl.shfmt`,
    `davidanson.vscode-markdownlint`, `vaaski.scadformat`), language support (`ms-python.python`,
    `ms-python.vscode-pylance`, `ms-python.debugpy`, `bmalehorn.vscode-fish`,
    `swiftlang.swift-vscode`, `svelte.svelte-vscode`, `prisma.prisma`,
    `leathong.openscad-language-support`, `cfmleditor.cfmleditor`, `ms-vscode.makefile-tools`),
    AI/agents (`anthropic.claude-code`, `openai.chatgpt`, `openai.codex-audio`,
    `google.google-antigravity`, `upstash.context7-mcp`, `vijaynirmal.playwright-mcp-relay`,
    `vizards.deepseek-v4-for-copilot`), Git/containers/diagnostics (`eamodio.gitlens`,
    `github.vscode-pull-request-github`, `github.vscode-github-actions`,
    `ms-azuretools.vscode-containers`, `ms-vscode-remote.remote-containers`,
    `ms-vscode-remote.remote-ssh-edit`, `usernamehw.errorlens`, `editorconfig.editorconfig`,
    `wallabyjs.quokka-vscode`, `wallabyjs.console-ninja`), and themes (`lumpatio.quoin`,
    `catppuccin.catppuccin-vsc`, `teabyii.ayu`, `wesbos.theme-cobalt2`,
    `monokai.theme-monokai-pro-vscode`, `ahmadawais.shades-of-purple`).
  - Also present: `~/.vscode/` (`argv.json`, `extensions/`, `agent-plugins/`) and
    `~/.vscode-shared/` (`sharedStorage/`).
- **Neovim / Vim:** `neovim` is installed via Homebrew, but `~/.config/nvim` and `~/.vimrc` do not
  exist; `~/.vim/pack` is an empty 2020 directory.
- **Coding Agents:**
  - **Shared skills (`~/.agents/skills/`):** Contains `context7-mcp`.
  - **Claude Code (`~/.claude/`, `~/.claude.json`, `~/Library/Application Support/Claude/`):**
    - `~/.claude/settings.json`: configures `model`, `modelSettings`, `effortLevel`,
      `agentPushNotifEnabled`, `remoteControlAtStartup`, `extraKnownMarketplaces`, and
      `enabledPlugins` (`codex@openai-codex`).
    - `~/.claude/rules/`: `context7.md`, `dock-windows-hike-up.md`.
    - `~/.claude/skills/`: `context7-mcp` and `synced/` (cloud-synced skills bucket).
    - `~/.claude.json`: large app-managed JSON mixing `mcpServers` (`context7`) with OAuth account
      info, caches, feature flags, and per-project state.
    - `~/Library/Application Support/Claude/claude_desktop_config.json`: `preferences` key only (no
      MCP servers).
  - **Codex CLI (`~/.codex/`):**
    - `~/.codex/AGENTS.md`: 51-line global instructions covering commit messages, commit
      attribution, and workflow steps.
    - `~/.codex/config.toml`: configures `model`, `model_reasoning_effort`, `[desktop]`,
      `[features]`, `[memories]`, bundled OpenAI marketplaces/plugins (`codex-app-tools`, `browser`,
      `unified-computer-use`, `visualize`, `computer-use`, `documents`, `pdf`, `spreadsheets`,
      `presentations`, `template-creator`, `code-review`), and MCP servers (`node_repl`, `context7`
      with `[mcp_servers.context7.http_headers]`), mixed with ~27 absolute `[projects."..."]` trust
      blocks and repo-specific `[hooks.state]` entries. `auth.json` is kept separate and was not
      read.
  - **GitHub Copilot CLI (`~/.copilot/`):**
    - `~/.copilot/instructions/`: `context7.instructions.md`, `git-commit.instructions.md`.
    - `~/.copilot/mcp-config.json`: defines public `mcpServers` (`context7`,
      `io.github.ChromeDevTools/chrome-devtools-mcp`, `io.github.github/github-mcp-server`,
      `microsoft/playwright-mcp`).
  - **Antigravity / Gemini (`~/.gemini/`, `~/Library/Application Support/Antigravity/`):** Runtime
    state, logs, conversation DBs, and credential scope files only.

### 6. Desktop / OS Tweaks & Custom Scripts

- **macOS Desktop & Window Utilities:**
  - Active/configured preference plists and AppSupport folders exist for **Raycast**
    (`raycastGlobalHotkey: Command-49`), **Rectangle** (`launchOnLogin: False`), **Moom**,
    **Swish**, **Amethyst**, **AltTab**, **BetterTouchTool**, **PopClip**, **iStat Menus**, and
    **Obsidian**.
  - **Alfred** and **Hammerspoon** plists are minimal/inactive (`~/.hammerspoon` does not exist).
- **macOS `defaults` observed:** `NSGlobalDomain KeyRepeat = 6`,
  `NSGlobalDomain InitialKeyRepeat = 25`, `com.apple.finder AppleShowAllFiles = 1`,
  `com.apple.dock tilesize = 54`.
- **Custom Scripts & User Bins:**
  - `~/.local/bin/` contains only third-party `uv` / `uvx` binaries and `uv` installer `env` /
    `env.fish` scripts.
  - `~/.bin/` contains third-party `scadformat` binary and legacy 2020 `terminus` directory.
  - No `~/bin` or `~/scripts` directories exist.
  - `~/Applications/` holds user-local Chrome/Edge web apps, JetBrains Toolbox, and a few small
    personal/utility `.app` bundles.

### 7. Installed Packages (Requested / Leaves)

Note: `/opt/homebrew` is shared machine-wide on this MacBook Pro across both `mbp-home` and
`mbp-work` (no legacy `/usr/local/bin/brew` and no MacPorts are present), so `brew leaves` and
`brew list --cask` reflect packages installed from both accounts.

- **CLI / Dev:**
  - _Core CLI & shell:_ `bat`, `coreutils`, `duf`, `eza`, `fastfetch`, `fd`, `fish`, `fzf`, `gh`,
    `git-delta`, `gitleaks`, `jj`, `macchina`, `ripgrep`, `rsync`, `shellcheck`, `starship`, `tree`,
    `zoxide`, plus legacy Zsh plugins (`powerlevel10k`, `zsh-autosuggestions`,
    `zsh-history-substring-search`, `zsh-syntax-highlighting`).
  - _Languages & build/dev:_ `cmake`, `composer`, `pipx`, `protobuf`, `python@3.12`, `python@3.14`,
    `python-setuptools`, `quickjs`, `ruff`, `rust`, `subversion`.
  - _Media / archive / utility CLI:_ `context7-mcp`, `cuetools`, `f3`, `ffmpeg@8`, `folderify`,
    `html2markdown`, `icoutils`, `iperf3`, `mas`, `mpv`, `par2`, `pillow`, `pngquant`, `rsgain`,
    `rtmpdump`, `sevenzip`, `tag`, `terminal-notifier`, `tesseract`, `unar`, `vips`, `wimlib`, plus
    emulator/game CLI formulae (`crispy-doom`, `ppsspp`). `1password-cli` is installed as a cask.
- **Terminals / Editors:** `iterm2`, `itermai`, `neovim`, `nextpad++`, `bean`, `obsidian`,
  `fsnotes`, `heynote`, `nvalt`, `beyond-compare`, plus VS Code (installed outside Homebrew casks)
  and AI coding tools (`claude`, `claude-code`, `codex`, `chatgpt`, `lm-studio`, `auto-claude`,
  `deepseek-harness`).
- **GUI / Casks / Desktop:**
  - _Fonts:_ ~88 font casks (`font-terminess-ttf-nerd-font`, `font-meslo-for-powerlevel10k`,
    `font-jetbrains-mono-nerd-font`, `font-cascadia-code`, `font-monaspace`,
    `font-iosevka-nerd-font`, `font-sf-mono-*`, `font-victor-mono*`, etc.).
  - _Dev, design & browsers:_ `docker-desktop`, `dbeaver-community`, `db-browser-for-sqlite`,
    `tablepro`, `cocoarestclient`, `openscad@snapshot`, `autodesk-fusion`, `blender`, `gimp@dev`,
    `inkscape`, `macsvg`, `sf-symbols`, `syntax-highlight`, `transmit`, `google-drive`,
    `proton-mail`, `firefox`, `firefox@developer-edition`, `opera`, `orion`, `pale-moon`.
  - _Window management, launchers & system utilities:_ `raycast`, `rectangle`, `rectangle-pro`,
    `moom`, `swish`, `amethyst`, `alt-tab`, `loop`, `tiles`, `bettertouchtool`, `hammerspoon`,
    `espanso`, `popclip`, `istat-menus`, `aldente`, `tg-pro`, `daisydisk`, `drivedx`, `forklift`,
    `commander-one`, `marta`, `nimble-commander`, `path-finder`, `qspace-pro`, `keka`, `shottr`,
    `xnapper`, `soundsource`, `launchcontrol`, `latest`, `pearcleaner`, `pacifist`, `uninstallpkg`,
    `vanilla`, `choosy`, `cardinal-search`, `find-any-file`, `easyfind`, `name-mangler`,
    `a-better-finder-rename`, `advanced-renamer`, `rsyncui`, `synologyassistant`, `wifi-explorer`,
    etc.
  - _Media & gaming suites (shared machine-wide Homebrew):_ media/audio/photo utilities (`iina`,
    `vlc`, `audacity`, `calibre`, `musicbrainz-picard`, `kid3`, `meta`, `yate`, `mkvtoolnix-app`,
    `losslesscut`, `xnviewmp`, `topaz-photo`, `retrobatch`, etc.) and games/emulators (`steam`,
    `gog-galaxy`, `itch`, `minecraft`, `dolphin`, `retroarch-metal@nightly`, `es-de`,
    `ares-emulator`, `xemu`, `gzdoom`, `raze`, `marathon*`, `openra`, `openttd`, `vcmi`, etc.).

## Architecture Signals (Custom Linker vs. `chezmoi`)

- **Configs differing across hosts without native `include`:**
  - `~/.codex/config.toml` has no native `include` and mixes portable model, plugin, and MCP
    settings with ~27 machine-specific `[projects."..."]` trust entries and absolute hook paths.
  - `com.googlecode.iterm2.plist` is a macOS binary plist embedding font sizes (`TerminessNF 18`)
    and the `Quoin` color preset, which are macOS-only and likely vary by display DPI.
  - `~/.claude/settings.json` lacks native `include`, though its contents are compact and mostly
    portable.
  - In contrast, Git (`[include]` / `[includeIf]`), Fish (OS guards + `99-local.fish` /
    `local.fish`), `~/.gitignore_global`, `~/.codex/AGENTS.md`, `~/.claude/rules/`,
    `~/.copilot/instructions/`, and `~/.agents/skills/` are already cleanly portable or natively
    layered.
- **Files modified in place by external apps:**
  - `~/.claude.json` (heavily rewritten by Claude Code with OAuth, feature flags, caches, and
    project entries), `~/.codex/config.toml` (updated in place as projects are trusted and hooks
    run), `com.googlecode.iterm2.plist` (rewritten on preference changes), `~/.zshrc` /
    `~/.zprofile` / `~/.bash_profile` / `~/.profile` (appended to by Docker Desktop, LM Studio,
    Lando, and `uv`), and VS Code `settings.json` (managed by VS Code and Settings Sync). Symlinking
    app-mutated files directly into Git would cause constant noisy diffs.
- **Secret / work-identity separation needs:**
  - Minimal separation is currently configured on `mbp-work`: `~/.gitconfig` uses `<personal-email>`
    (no `[includeIf]` work email override yet) and `~/.config/fish/conf.d/99-local.fish` has no
    active work overrides.
  - Secrets are isolated in dedicated credential/auth files (`~/.ssh/` keys,
    `~/.config/gh/hosts.yml`, `~/.config/context7/credentials.json`, `~/.codex/auth.json`,
    `~/.claude.json` OAuth) and macOS Keychain (`UseKeychain yes`), with `1password-cli` also
    installed. Untracked local includes plus separate auth files remain sufficient unless work Git
    identities or MCP API-key headers in `~/.codex/config.toml` need templated injection.
- **Tools already synced elsewhere:**
  - VS Code (active Settings Sync for settings, extensions, keybindings, profiles, globalState,
    MCP), Claude Code cloud-synced skills (`~/.claude/skills/synced/`), and Google Drive
    (`~/Google Drive`).
- **Notable surprises or gaps on this host:**
  - `mbp-work` and `mbp-home` share `/opt/homebrew`, so `brew leaves` and `brew list --cask` mix
    work/dev tools with personal/gaming casks and ~88 font casks; any synced `Brewfile` will need
    curation rather than a raw dump.
  - `~/.gitconfig` retains stale Intel/macOS entries (`gpg.program = /usr/local/bin/gpg`, Sourcetree
    difftool/mergetool paths, empty `~/.stCommitMsg` template, hardcoded `$HOME` paths, and a
    cross-account `[safe] directory` pointing into `<other-user>`'s home).
  - Installed CLI tools (`git-delta`, `bat`, `ripgrep`, `eza`, `fastfetch`, `starship`, `jj`,
    `neovim`) have no dedicated config files yet (for example, `git-delta` is installed but not
    configured in `~/.gitconfig`).
  - AI coding agent rules and MCP servers (`context7`, commit instructions) are duplicated across
    four separate config trees (`~/.claude`, `~/.codex`, `~/.copilot`, `~/.agents`).
  - `~/.config/fish/conf.d/99-local.fish` is present only as an unedited copy of the template, with
    `HOMEBREW_CASK_OPTS` still commented out despite this being a work account.
