# TODO

Lightweight tracker for planned changes and future improvements.

## Planned

- [ ] Plan dotfiles expansion: inventory which configs and tools to include and synchronize across macOS (Apple Silicon and Intel) and Linux (CachyOS), plus repository layout/naming and symlink strategy.
  - Follow [docs/inventory/INSTRUCTIONS.md](docs/inventory/INSTRUCTIONS.md) on each account (sanitized, read-only inspection of `$HOME`):
  - [ ] `mbp-home` — MacBook Pro (personal account, Apple Silicon, Homebrew) -> `docs/inventory/mbp-home.md`
  - [ ] `mbp-work` — MacBook Pro (work account, Apple Silicon, Homebrew) -> `docs/inventory/mbp-work.md`
  - [ ] `cachyos` — Gaming PC (personal account, CachyOS Linux, `pacman`/AUR) -> `docs/inventory/cachyos.md`
  - [ ] `mac-mini-work` — Work Mac Mini (work account, Intel macOS, MacPorts) -> `docs/inventory/mac-mini-work.md`
  - [ ] Review all four inventories and decide architecture: extend topic folders + `scripts/link.py` vs. adopt `chezmoi`

## Ideas

<!-- Add exploratory notes and future ideas here -->

## Completed

- [x] Add defense-in-depth secret scanning with gitleaks (fail-closed pre-commit and pre-push hooks, `.gitleaks.toml`, `make scan-secrets`, and GitHub Actions workflow).
