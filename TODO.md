# TODO

Lightweight tracker for planned changes and future improvements.

## Planned

- [x] Plan dotfiles expansion: inventory which configs and tools to include and synchronize across
      macOS (Apple Silicon and Intel) and Linux (CachyOS), plus repository layout/naming and symlink
      strategy.
  - Follow [docs/inventory/INSTRUCTIONS.md](docs/inventory/INSTRUCTIONS.md) on each account
    (sanitized, read-only inspection of `$HOME`):
  - [x] `mbp-home` — MacBook Pro (personal account, Apple Silicon, Homebrew) ->
        `docs/inventory/mbp-home.md`
  - [x] `mbp-work` — MacBook Pro (work account, Apple Silicon, Homebrew) ->
        `docs/inventory/mbp-work.md`
  - [x] `cachyos` — Gaming PC (personal account, CachyOS Linux, `pacman`/AUR) ->
        `docs/inventory/cachyos.md`
  - [x] `mac-mini` — Mac Mini (personal account, Intel macOS, MacPorts) ->
        `docs/inventory/mac-mini.md`
  - [x] `mac-studio` — Work Mac Studio (work account, Apple Silicon macOS, Homebrew) ->
        `docs/inventory/mac-studio.md`
  - [x] Review all five inventories and decide architecture: extend topic folders +
        `scripts/link.py` (keeping repo named `fish-config` until Phase 1 is verified across hosts)
- [x] Roll out Phase 1 across all five accounts:
  - [x] `mbp-home`: linked all topics (`make link FORCE=1`), migrated `~/.config/git/local`, and
        removed `~/.gitconfig` and `~/.gitignore_global`
  - [x] `mbp-work`: linked all topics (`make preflight`, including `home/.hushlogin` and
        `MesloLGL Nerd Font` in `alacritty/alacritty.macos.toml`), migrated `~/.config/git/local`,
        and removed `~/.gitconfig` and `~/.gitignore_global`
  - [x] `mac-studio`: Phase 1 migrated (all active topics linked including `home/.hushlogin`,
        `~/.config/git/local` set, legacy `~/.gitconfig` & `~/.gitignore_global` retired,
        `git-lfs`/`fzf`/`zoxide` installed, `make preflight-check` passing with 0 warnings)
  - [x] `mac-mini`: Phase 1 migrated (all active topics linked via `make link FORCE=1`,
        `~/.config/git/local` set, legacy `~/.gitconfig`, `~/.gitignore_global`, and
        `~/.stCommitMsg` retired, MacPorts `git`/`git-lfs`/`ruff`/`pyright` installed,
        `make preflight-check` passing with 0 warnings)
  - [x] `cachyos`: linked all active topics via `make preflight FORCE=1` (including
        `home/.hushlogin`, `alacritty/alacritty.linux.toml`, and Vim swap patterns in `git/ignore`),
        migrated `~/.config/git/local`, removed legacy `~/.gitconfig`, and verified
        `make preflight-check` passing with 0 warnings
  - [x] Install `git-delta` (and `git-lfs`) on `cachyos` (`sudo pacman -S git-delta git-lfs`)
        (`ruff`/`pyright` installed on `mac-mini`)
- [ ] Phase 2: Canonical `agents/` shared markdown rules, optional macOS `zsh/` fallback (from
      `mac-mini`'s clean prompt-free `~/.zshenv` / `~/.zshrc`), and remaining universal dotfiles
      (`.editorconfig`, `.inputrc`; `.hushlogin` is already synced via `home/`)
- [ ] Phase 3: Finalize curated core CLI package and font lists (DRAFT started in `packages/`:
      `Brewfile.core`, `Brewfile.fonts`, `fonts.md`, `macports.txt`, `cachyos.txt`, `README.md`,
      keeping corporate-safe core separate from unsigned/personal apps) + rename repository from
      `fish-config` to `dotfiles`
- [ ] Remove legacy shell & prompt cruft across all hosts (Powerlevel10k, Starship, Oh My Posh, Zsh
      plugins, and old Zsh/Bash/mksh files — Fish + Tide v7 is permanent; **keep** old shell
      histories such as `~/.zsh_history` and `~/.bash_history` unless that shell is no longer
      installed):
  - [x] MacBook Pro (`mbp-home` + `mbp-work`, shared Homebrew):
    - [x] `mbp-work`: remove `~/.zshrc`, `~/.zprofile`, `~/.bash_profile`, and `~/.profile` (plus
          `~/.hyper.js` and `~/.hyper_plugins/`)
    - [x] `mbp-home`: remove `~/.zshrc`, `~/.zprofile`, `~/.zsh_plugins.sh`, `~/.fzf.zsh`,
          `~/.bashrc`, `~/.bash_profile`, `~/.profile`, `~/.mkshrc`,
          `~/.iterm2_shell_integration.zsh`, `~/.zsh-pre-stock-backup/`, `~/.zcompdump*`,
          `~/.zsh_sessions/`, and `~/.hyper.js`
    - [x] Shared Homebrew: uninstall `powerlevel10k`, `starship`, `zsh-autosuggestions`,
          `zsh-history-substring-search`, `zsh-syntax-highlighting`, and
          `font-meslo-for-powerlevel10k`
  - [x] Mac Studio (`mac-studio`): uninstall `powerlevel10k`, `starship`, `oh-my-posh`, `xonsh`,
        `zsh-autosuggestions`, and `zsh-syntax-highlighting` formulae; remove
        `~/.config/starship.toml`, `~/.zshrc`, `~/.zprofile`, `~/.zprofile.codex-backup-*`,
        `~/.zsh-backup-*`, `~/.zcompdump`, `~/.zcompcache/`, `~/.zsh_sessions/`, `~/.bashrc`,
        `~/.bash_profile`, `~/.profile`, and `~/.mkshrc`
  - [x] Mac Mini (`mac-mini`): removed `~/.p10k.zsh` (95 KB), `~/.zlogin`, 1-byte `~/.bash_profile`,
        and legacy `~/.hyper.js`; **preserved** clean prompt-free `~/.zshenv`, `~/.zshrc`, and
        `~/.zsh_history`, and switched iTerm2 default profile to the linked `Quoin` Dynamic Profile
        (login shell `fish` instead of `/bin/zsh`)
  - [ ] CachyOS (`cachyos`): confirm whether `cachyos-zsh-config` is still wanted (no
        Powerlevel10k/Starship cruft present)
  - [x] Retire `MesloLGS NF` / `font-meslo-for-powerlevel10k`: migrated across all hosts
        (`alacritty/alacritty.macos.toml`, `mbp-home`, VS Code log font, `packages/Brewfile.fonts`,
        `packages/fonts.md`, and `mac-mini` — `MesloLGL Nerd Font` installed, `MesloLGS NF` files
        removed, and both iTerm2 `Default` and `Quoin` profiles verified on `MesloLGLNF-Regular 16`)
- [ ] Winter Cleaning (`mac-studio`): audit and remove remaining legacy iMac-era leftovers once
      dotfiles sync is in place
  - [ ] Legacy terminal configs for uninstalled/superseded apps (`~/.hyper.js`, `~/.hyper_plugins/`,
        2022 `~/.config/kitty/kitty.conf`, legacy YAML `~/.config/alacritty/alacritty.yml`)
  - [x] Legacy shell & prompt cruft: see cross-host shell/prompt cleanup item above
  - [ ] Stale Git/VCS cruft (Sourcetree `difftool`/`mergetool` blocks in `~/.gitconfig`, obsolete
        `~/.config/git/ignore`, `~/.gitflow_export`, `~/.hgignore_global`)
  - [ ] Old dev/app leftovers (`~/.asdfrc`, `~/.tool-versions`, `~/.gemrc`, `~/.yarnrc`,
        `~/.babel.json`, `~/.notable.json`, `~/.phoenix.js`, `~/.v8flags*.json`,
        `~/.config/.rainlendar2/`, `~/.config/filezilla/`, `~/.config/gatsby/`,
        `~/.config/joplin-desktop/`, `~/.pantheonlocaldev/`, `~/.phpls/`, `~/.wallaby/`, old
        `MAMP`/`Nginx`/`Local Sites` folders)
  - [ ] Homebrew & desktop app audit: prune unused formulae (e.g. `python@3.9`, `pipenv`, `pyenv`,
        `xonsh`), trim redundant `font-*` casks (150 installed), and check whether Hammerspoon,
        Karabiner, Finicky, and duplicate window managers/editors in `~/Applications/` are still
        used

## Ideas

<!-- Add exploratory notes and future ideas here -->

## Completed

- [x] Generalize `scripts/link.py` for multi-topic, OS-aware, and app-aware linking and add Phase 1
      topics (`git/`, `gh/`, `alacritty/`, `iterm2/` Dynamic Profile).
- [x] Add defense-in-depth secret scanning with gitleaks (fail-closed pre-commit and pre-push hooks,
      `.gitleaks.toml`, `make scan-secrets`, and GitHub Actions workflow).
