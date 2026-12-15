# TODO

Lightweight tracker for planned changes and future improvements.

## Planned

- [ ] Plan dotfiles expansion: inventory which configs and tools to include and synchronize across macOS (Apple Silicon and Intel) and Linux (CachyOS), plus repository layout/naming and symlink strategy.
  - Follow [docs/inventory/INSTRUCTIONS.md](docs/inventory/INSTRUCTIONS.md) on each account (sanitized, read-only inspection of `$HOME`):
  - [ ] `mbp-home` — MacBook Pro (personal account, Apple Silicon, Homebrew) -> `docs/inventory/mbp-home.md`
  - [x] `mbp-work` — MacBook Pro (work account, Apple Silicon, Homebrew) -> `docs/inventory/mbp-work.md`
  - [ ] `cachyos` — Gaming PC (personal account, CachyOS Linux, `pacman`/AUR) -> `docs/inventory/cachyos.md`
  - [x] `mac-mini` — Mac Mini (personal account, Intel macOS, MacPorts) -> `docs/inventory/mac-mini.md`
  - [x] `mac-studio` — Work Mac Studio (work account, Apple Silicon macOS, Homebrew) -> `docs/inventory/mac-studio.md`
  - [ ] Review all five inventories and decide architecture: extend topic folders + `scripts/link.py` vs. adopt `chezmoi`
- [ ] Winter Cleaning (`mac-studio`): audit and remove legacy iMac-era leftovers once dotfiles sync is in place
  - [ ] Legacy terminal configs for uninstalled/superseded apps (`~/.hyper.js`, `~/.hyper_plugins/`, 2022 `~/.config/kitty/kitty.conf`, legacy YAML `~/.config/alacritty/alacritty.yml`)
  - [ ] Legacy shell & prompt files/formulas (`~/.zshrc`, `~/.zprofile`, `~/.zprofile.codex-backup-*`, `~/.zsh-backup-*`, `~/.bashrc`, `~/.bash_profile`, `~/.profile`, `~/.mkshrc`, `~/.config/starship.toml`, unused prompt/Zsh Homebrew formulas)
  - [ ] Stale Git/VCS cruft (Sourcetree `difftool`/`mergetool` blocks in `~/.gitconfig`, obsolete `~/.config/git/ignore`, `~/.gitflow_export`, `~/.hgignore_global`)
  - [ ] Old dev/app leftovers (`~/.asdfrc`, `~/.tool-versions`, `~/.gemrc`, `~/.yarnrc`, `~/.babel.json`, `~/.notable.json`, `~/.phoenix.js`, `~/.v8flags*.json`, `~/.config/.rainlendar2/`, `~/.config/filezilla/`, `~/.config/gatsby/`, `~/.config/joplin-desktop/`, `~/.pantheonlocaldev/`, `~/.phpls/`, `~/.wallaby/`, old `MAMP`/`Nginx`/`Local Sites` folders)
  - [ ] Homebrew & desktop app audit: prune unused formulas (e.g. `python@3.9`, `pipenv`, `pyenv`, `xonsh`), trim redundant `font-*` casks (150 installed), and check whether Hammerspoon, Karabiner, Finicky, and duplicate window managers/editors in `~/Applications/` are still used

## Ideas

<!-- Add exploratory notes and future ideas here -->

## Completed

- [x] Add defense-in-depth secret scanning with gitleaks (fail-closed pre-commit and pre-push hooks, `.gitleaks.toml`, `make scan-secrets`, and GitHub Actions workflow).
