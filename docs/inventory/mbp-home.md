# Dotfiles Inventory: mbp-home

- **Collected:** 2026-12-15
- **Host / Account Role:** MacBook Pro (personal)
- **OS & Arch:** macOS 27.3 (build 26C60, arm64), Homebrew
- **Shell:** Fish 4.9.3 (`/opt/homebrew/bin/fish`)
- **Repo Path:** `~/GitHub/fish-config`
- **Repo Baseline:** `make link-status` (all 20 targets healthy, including the loader shim),
  `core.hooksPath` (`.githooks`), `gitleaks` (8.30.1)

## Summary Inventory

| Item / Tool               | Current Path (`~`-relative)                                                  | Customized? | Secrets / Work-Specific?              | Native Include / OS Guards? | Suggested Disposition        | Notes                                            |
| :------------------------ | :--------------------------------------------------------------------------- | :---------- | :------------------------------------ | :-------------------------- | :--------------------------- | :----------------------------------------------- |
| Fish overrides            | `~/.config/fish/conf.d/99-local.fish`                                        | Yes         | Personal paths                        | Fish guards                 | Keep local                   | Drive and cask font directory                    |
| Git preferences           | `~/.gitconfig`                                                               | Yes         | Identity and trusted paths            | Git includes                | Sync templated / OS-specific | Extract Delta and pull preferences first         |
| Git ignore                | `~/.gitignore_global`                                                        | Yes         | No apparent credentials               | No                          | Sync shared                  | Compare contents across accounts before adoption |
| SSH                       | `~/.ssh/config`                                                              | Yes         | Yes                                   | Include available           | Keep local                   | Per-host agent and key choices                   |
| Alacritty colors          | `~/.config/alacritty/themes/quoin.toml`                                      | Yes         | No apparent credentials               | TOML import                 | Sync shared                  | Separate palette already imported                |
| Alacritty window          | `~/.config/alacritty/alacritty.toml`                                         | Yes         | Display preferences                   | TOML import                 | Sync templated / OS-specific | Font and padding can stay in a local wrapper     |
| iTerm2                    | `~/Library/Preferences/com.googlecode.iterm2.plist`                          | Yes         | Mixed app state                       | Dynamic profiles            | Keep local                   | Same palette as work, different font             |
| GitHub CLI                | `~/.config/gh/config.yml`                                                    | Minimal     | Account data excluded                 | None used                   | Sync shared                  | Limit scope to reviewed preferences              |
| Media tools               | `~/.config/mpv/mpv.conf`, `~/.config/yt-dlp/config`                          | Yes         | Browser access and device preferences | Separate files              | Keep local                   | Review playback settings independently           |
| VS Code                   | `~/Library/Application Support/Code/User/`                                   | Yes         | Local Git path                        | Settings Sync               | Already synced elsewhere     | Successful sync on collection date               |
| Code Insiders             | `~/Library/Application Support/Code - Insiders/User/`                        | Yes         | Unknown                               | Settings Sync               | Skip                         | Last observed sync in 2022                       |
| Agent instructions        | `~/.codex/AGENTS.md`, `~/.claude/rules/`, `~/.copilot/instructions/`         | Yes         | Review before sharing                 | Modular files               | Sync shared                  | Select common rules individually                 |
| Agent settings            | `~/.codex/config.toml`, `~/.claude/settings.json`, `~/.gemini/settings.json` | Yes         | Permissions and trust                 | Varies                      | Keep local                   | Avoid copying project approvals                  |
| Skills                    | `~/.agents/skills/`, `~/.claude/skills/`                                     | Yes         | Mixed provenance                      | Skill directories           | Keep local                   | Check ownership before managing duplicates       |
| Legacy shells and editors | `~/.zshrc`, `~/.bash_profile`, `~/.vim/`, `~/.hyper.js`                      | Mixed       | Local paths                           | Shell sourcing              | Skip                         | Installer fragments and older tools              |
| Desktop utilities         | `~/Library/Preferences/`, `~/Library/Application Support/Alfred/`            | Mixed       | App state                             | App-specific                | Keep local                   | No verified cloud sync for these settings        |
| User commands             | `~/.local/bin/`                                                              | Minimal     | Machine paths                         | No                          | Skip                         | Installed tools and a Lunar launcher             |

## Category Details

### 1. Fish Local Overrides & Extra Functions

- Unlike the work account's commented template, the personal Darwin block exports `gdrive` and sets
  `HOMEBREW_CASK_OPTS` with `--fontdir`. It does not change the app directory. No
  `~/.config/fish/local.fish`.
- Outside managed targets, the functions and startup files are Fisher and Tide files plus the local
  override. Completions include Fisher, Tide and an additional `completions/copilot.fish`. No extra
  personal functions found.

### 2. Git & SSH Structure (Sanitized)

- One global Git identity using a GitHub noreply address, as on the work account. No Git includes,
  conditional identity split or XDG Git config. No explicit global signing configuration. Effective
  credential helper is `osxkeychain`.
- Delta pager and interactive diff filter, rebase on pull, diff3 conflicts, Git LFS and Sourcetree
  diff/merge definitions. Keep three safe-directory entries local. Absolute paths point to the
  98-line ignore file and an empty `~/.stCommitMsg`. Equal ignore line counts across accounts do not
  establish identical contents.
- SSH has four host blocks and two match blocks. It uses AddKeysToAgent, UseKeychain, IdentityAgent,
  IdentitiesOnly, an explicit identity, host aliases and a crypto warning preference. No Include or
  ServerAliveInterval directives.

### 3. Terminals & Multiplexers

- Alacritty imports Quoin, uses MesloLGS NF Regular 16, dynamic 5 × 5 padding and 0.85 opacity. No
  explicit shell or DPI override found.
- All 23 stored Quoin preset entries match the single iTerm2 profile. MesloLGS NF 15 here differs
  from TerminessNF 18 at work. Both use Monaco 12 for non-ASCII. Local spacing is 1.0 on both axes.
  No custom command, enabled custom preferences folder or dynamic profile files. Both terminals
  defer to the account shell.
- iTerm2 shell integration files exist for Fish and Zsh. No standard Ghostty, Kitty, WezTerm or tmux
  config found.

### 4. CLI Tool Configs

- GitHub CLI schema v1 uses HTTPS, the PR checkout shortcut and spinner, matching work. Exclude
  account files.
- mpv customizes scaling, HDR, audio, subtitles and resume behavior. yt-dlp requests browser
  cookies. Keep that preference private. PuDB has `~/.config/pudb/pudb.cfg`. The uv directory
  contains an installer receipt.
- No standalone config found at standard locations for bat, ripgrep, fd, eza, fzf beyond
  `~/.fzf.zsh`, zoxide, bottom, btop, htop, fastfetch, macchina, lazygit, direnv, mise, asdf, Ruff
  or Starship. RIPGREP_CONFIG_PATH was unset in the inspection shell.
- Other shell files include `~/.bashrc`, `~/.profile`, `~/.zprofile`, `~/.zsh_plugins.sh` and
  `~/.mkshrc`. Homebrew, Docker and LM Studio entries appear across startup files. Other candidates
  for separate review include `~/.gemrc`, `~/.hgignore_global`, `~/.gitflow_export`, `~/.eslintrc`
  and `~/.prettierrc.js`. Credential stores, histories and runtime data excluded.

### 5. Editors, IDEs & Coding Agents

- Stable Code has settings, keybindings, tasks and MCP files. Sync logs show completion on
  2026-12-15. Quoin and MonoLisaCode 16 match work. Log files use MesloLGS NF 18 and plain text uses
  MonoLisaText. Terminal size is 16. Git uses `/usr/bin/git`. A home path appears in a comment.
  Public extensions include Fish, Ruff, ESLint, Prettier, Python, Pylance, Swift and Quoin. The user
  MCP server map is empty.
- Insiders uses Copilot Theme and MonoLisa 16. No standard Cursor, Windsurf, Zed, Neovim or Vim
  startup config found. Vim's pack directory is empty.
- Codex has 26 project trust sections. Public MCP names include `computer-use`, `context7`,
  `node_repl`, `photon` and `support-fins`. Keep server parameters, account state and approvals out
  of Git.
- Claude settings cover permissions, models, updates and remote control. Review `~/.CLAUDE.md`,
  `~/.claude/CLAUDE.md`, `~/.gemini/AGENTS.md` and `~/.github/copilot-instructions.md` individually.
  Gemini has context settings. Claude and Copilot have Context7 rules. Both skills roots contain
  Context7, six Photon directories and a synced subtree. Matching names alone do not prove
  synchronization.

### 6. Desktop / OS Tweaks & Custom Scripts

- Alfred has a local preferences bundle and an empty sync-folder preference. Raycast, Rectangle,
  Rectangle Pro, Moom, Swish, AltTab, Amethyst, BetterTouchTool, PopClip, Karabiner and Hammerspoon
  have preference or support files. Presence alone does not establish active use. No standard
  Karabiner, AeroSpace or Hammerspoon source config, or defaults commands in the inspected shell
  startup files. Review `~/.finicky.js` separately for private routing rules.
- `~/.local/bin/lunar` launches the installed Lunar app's command-line interface. Remaining entries
  are installed binaries, environment helpers and pipx or uv links. No `~/bin` or `~/scripts`
  directory.

### 7. Installed Packages (Requested / Leaves)

- **CLI / Dev:** Homebrew reported 59 leaves. Shell and utilities include Fish, coreutils, bat, duf,
  eza, f3, fastfetch, fd, fzf, iperf3, macchina, mas, par2, Powerlevel10k, ripgrep, rsync, sevenzip,
  Starship, tag, terminal-notifier, tree, unar, wimlib, zoxide and three Zsh plugins
  (autosuggestions, history substring search and syntax highlighting).
- **Development:** CMake, Context7 MCP, gh, git-delta, gitleaks, jj, Terminus, pipx, protobuf,
  python-setuptools, Python 3.12 and 3.14, QuickJS, Ruff, Rust, ShellCheck and Subversion.
- **Media and games:** crispy-doom, cuetools, FFmpeg 8, folderify, html2markdown, icoutils, mpv,
  Pillow, pngquant, PPSSPP, rsgain, rtmpdump, Tesseract and vips.
- **Terminals / Editors:** Neovim is a leaf. iTerm2 and itermai are casks. Alacritty and VS Code
  have settings but did not appear in either list.
- **GUI / Casks / Desktop:** 275 casks including 102 fonts. Examples include 1Password CLI, Docker
  Desktop, Beyond Compare, DBeaver, Claude Code, Codex, ChatGPT, Raycast, Rectangle, PopClip,
  Hammerspoon, Google Drive, Blender, Fusion, OpenSCAD snapshot, IINA, VLC, calibre, Steam and
  emulators. Treat the shared Homebrew installation as machine evidence, not a personal install
  manifest.

## Architecture Signals (Custom Linker vs. `chezmoi`)

- **Configs differing across hosts without native `include`:** iTerm2 font choices differ even on
  the same hardware. Code has a macOS Git path and uses a different settings directory on Linux.
  Alacritty already separates its colors. Start with individual links for reviewed shared files and
  Git includes for account differences. These examples alone do not require templating.
- **Files modified in place by external apps:** Preserve the Fish loader for Docker edits. Leave
  Code settings, agent trust records, installer-managed shell fragments and desktop plists under
  their existing owners.
- **Secret / work-identity separation needs:** Local Git identity and trusted paths, SSH agent
  configuration, Keychain and private browser access can remain outside the shared files. No new
  secret injection requirement identified for the proposed shared subset.
- **Tools already synced elsewhere:** Stable Code sync confirmed. Insiders, Raycast, cloud storage
  coverage and skill replication remain unverified.
- **Notable surprises or gaps on this host:** The personal cask override targets fonts. The work
  account has no active override. Compare Git ignore contents and skill ownership before assigning
  either to the linker.
