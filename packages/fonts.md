# Required Fonts (DRAFT)

> **DRAFT** — work in progress; review and adjust as terminal/editor font choices settle.

Shared font inventory across all five accounts, split cleanly from [Brewfile.core](Brewfile.core)
because font installation paths and sources differ by machine.

## Required Font Families

| Font Family                                 | Used By                                                                     | Homebrew (`Brewfile.fonts`)                                                                             | CachyOS (`pacman`)                              | Intel Mac (`mac-mini`)             |
| :------------------------------------------ | :-------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------ | :---------------------------------------------- | :--------------------------------- |
| `MesloLGL Nerd Font`                        | iTerm2 (`mac-studio`), `alacritty.linux.toml`, VS Code integrated terminal  | `font-meslo-lg-nerd-font`                                                                               | `ttf-meslo-nerd`                                | Manual `.ttf` copy from `mbp-home` |
| `MesloLGS NF` _(legacy)_                    | `alacritty.macos.toml`, iTerm2 (`mbp-home` / `mac-mini`), VS Code log files | `font-meslo-for-powerlevel10k` _(Powerlevel10k relic — retire after switching to `MesloLGL Nerd Font`)_ | _(optional / `ttf-meslo-nerd`)_                 | Manual `.ttf` copy from `mbp-home` |
| `Terminess Nerd Font` (`TerminessNF`)       | iTerm2 (`mbp-work`), VS Code terminal fallback                              | `font-terminess-ttf-nerd-font`                                                                          | `ttf-terminus-nerd`                             | Manual `.ttf` copy from `mbp-home` |
| `MonoLisa` (`MonoLisaCode`, `MonoLisaText`) | VS Code editor & plain text (Settings Sync)                                 | _(licensed — manual)_                                                                                   | _(licensed — manual in `~/.local/share/fonts`)_ | _(licensed — manual)_              |

## Per-Host Font Destinations & Workflows

| Profile      | Destination                                 | Install Method & `HOMEBREW_CASK_OPTS`                                                              | Notes                                                                  |
| :----------- | :------------------------------------------ | :------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------- |
| `mbp-home`   | `/Library/Fonts`                            | `Brewfile.fonts` with `--fontdir=/Library/Fonts` in `conf.d/99-local.fish`, plus manual `MonoLisa` | Shares fonts system-wide with `mbp-work`; source for `mac-mini` copies |
| `mbp-work`   | Reads `/Library/Fonts`                      | Do **not** run `Brewfile.fonts` from this account                                                  | Automatically sees system fonts installed by `mbp-home`                |
| `mac-studio` | `~/Library/Fonts`                           | `Brewfile.fonts` (default Homebrew user font dir, no admin needed), plus manual `MonoLisa`         | Works cleanly alongside `--appdir=$HOME/Applications`                  |
| `mac-mini`   | `~/Library/Fonts` (or `/Library/Fonts`)     | Bespoke manual `.ttf`/`.otf` copies from `mbp-home`                                                | Intel macOS is outside Homebrew support                                |
| `cachyos`    | `/usr/share/fonts` + `~/.local/share/fonts` | `pacman` (`ttf-meslo-nerd`, `ttf-terminus-nerd`) + manual `MonoLisa`                               | `~/.fonts.conf` adds `~/.local/share/fonts`                            |

## Draft Commands (Fish)

Check or install open-source Nerd Fonts on `mbp-home` or `mac-studio`:

```fish
brew bundle check --file=packages/Brewfile.fonts
# Review Brewfile.fonts and HOMEBREW_CASK_OPTS before installing:
brew bundle install --file=packages/Brewfile.fonts
```
