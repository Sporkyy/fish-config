# Project context

This repository holds the user's shared Fish and core dotfiles configuration—cloned to
`~/GitHub/fish-config` on the Macs and `~/Documents/GitHub/fish-config` on this CachyOS Linux PC—and
links runtime files from topic folders (`fish/`, `git/`, `gh/`, `home/`, `alacritty/`, `iterm2/`)
into `~`, `~/.config/`, and host app directories via `make link`. It is shared between macOS (Intel
Silicon) and CachyOS Linux. Apple Silicon Macs use Homebrew; Intel Macs such as the Mac Mini use
MacPorts under `/opt/local`, because Homebrew has deprecated Intel macOS. Changes can affect the
next shell startup. Read [README.md](README.md) for setup and host-specific details.

## File map

- `README.md`, `AGENTS.md`, `TODO.md`: repository documentation, agent instructions, and future task
  tracker at the project root.
- `docs/inventory/`: agent instructions (`INSTRUCTIONS.md`) and per-host sanitized inventory reports
  for planning the dotfiles expansion.
- `fish/config.fish`: interactive abbreviations, `fish_greeting` banner, `bat` `MANPAGER`, Tide
  compatibility, terminal integrations, zoxide and fzf.
- `fish/conf.d/00-env.fish`: environment, non-login Homebrew/ImageMagick fallback, and portable tool
  paths for all shells.
- `fish/conf.d/10-login.fish`: login-only Homebrew `shellenv` and permissions.
- `fish/conf.d/20-cachyos.fish`: selected CachyOS integrations and shortcuts.
- `fish/conf.d/_pure_init.fish` and `fish/conf.d/pure.fish`: empty masks disabling vendor Pure hooks
  on CachyOS.
- `fish/conf.d/uv.env.fish`: optional uv standalone-installer hook (`~/.local/bin/env.fish`).
- `fish/functions/`: autoloaded Fish helpers, one function per matching filename (including
  `fish_title.fish` to override vendor Pure's title helper on CachyOS).
- `fish/fish_plugins`: Fisher plugin manifest; currently Fisher and the `plttn/tide` v7 fork.
- `fish/tide-theme.fish`: shared snapshot of durable Tide settings.
- `fish/tide-colors.fish`: generated Quoin color overrides, reapplied at interactive startup.
- `fish/tide-theme-dump.fish`: regenerates that snapshot from this host's settings.
- `.githooks/pre-commit`, `.githooks/pre-push`, `.githooks/_gitleaks.sh`: fail-closed gitleaks hooks
  for staged changes and outgoing commits.
- `.gitleaks.toml`, `.github/workflows/gitleaks.yml`: gitleaks rule/allowlist config and CI
  secret-scanning workflow.
- `git/`: shared XDG Git config (`config`), OS credential defaults (`config.macos`/`config.linux`),
  global ignore (`ignore`), and host-local template (`local.example` for `~/.config/git/local`).
- `gh/`: shared GitHub CLI config (`config.yml`, leaving `hosts.yml` local).
- `home/`: default home-directory dotfiles (`hushlogin` -> `~/.hushlogin`).
- `alacritty/`: Quoin theme (`themes/quoin.toml`) and OS-scoped configs
  (`alacritty.macos.toml`/`alacritty.linux.toml`), linked only where Alacritty is installed.
- `iterm2/`: Quoin Dynamic Profile (`DynamicProfiles/quoin.json`), linked on macOS where `iTerm.app`
  is installed.
- `packages/`: **DRAFT** curated core package and font lists (`README.md`, `fonts.md`,
  `Brewfile.core`, `Brewfile.fonts`, `macports.txt`, `cachyos.txt`) for Homebrew, MacPorts, and
  CachyOS.
- `scripts/link.py`: manages OS- and app-aware symlinks across topics and the
  `~/.config/fish/config.fish` loader shim across macOS and Linux.
- `scripts/preflight.sh`, `scripts/install-deps.sh`, `scripts/lib/install-deps.sh`: cross-OS
  (`brew`, `port`, `pacman`) preflight check/repair, system-package installer, and shared helper
  library (kept identical to sibling repos).
- `tests/`: isolated Python tests (standard library only) for the Fish setup, `scripts/link.py`, and
  `scripts/preflight.sh`.
- `Makefile`, `ruff.toml`, `pyrightconfig.json`, `.editorconfig`: symlink targets (`link`, `unlink`,
  `link-status`), unified `check`/`lint`/`format` gates, Python lint/format/type config, and editor
  formatting defaults.
- `package.json`, `package-lock.json`, `.markdownlint.json`, `.prettierrc.json`, `.prettierignore`,
  `.vscode/`: pinned Markdown toolchain (`prettier` + `markdownlint-cli` via `make md-tools`, never
  global installs) and VS Code workspace recommendations/tasks.

## Change guidelines

- Keep changes portable. Guard OS-specific code, optional commands and paths; use `$HOME` instead of
  hardcoded user directories.
- Do not assume Homebrew on macOS. Guard `brew` usage, and document or support the MacPorts
  equivalent for Intel Macs.
- Keep interactive work inside `status is-interactive` and login-only work inside `status is-login`.
  Noninteractive shells should remain quiet and fast.
- Prefer abbreviations for command shortcuts, following the existing style.
- Keep machine-specific environment settings in `~/.config/fish/conf.d/99-local.fish` (tracked
  template: `fish/conf.d/99-local.fish.example`) and late interactive or abbreviation overrides in
  `~/.config/fish/local.fish` (sourced at the end of `fish/config.fish`).
- `fish_variables` and its temporary files contain local universal variables, plugin state and
  prompt caches. Do not commit them or edit them by hand.
- Fisher-managed plugin files live in `~/.config/fish` (ignored if still in an unmigrated clone).
  Modify shared configuration rather than vendoring or editing installed plugins or files under
  `/etc/fish`.
- Preserve existing uncommitted work and keep fixes scoped to the request. The `git-reset-*` helpers
  discard work; do not use them for routine sync.

## CachyOS specifics (1 Linux host vs. 3 Macs)

- Repo checkout lives at `~/Documents/GitHub/fish-config` on this CachyOS PC (`scripts/link.py`
  detects its path dynamically).
- `cachyos-fish-config` depends on `fish-pure-prompt` under `/usr/share/fish/vendor_*`. Preserve
  `fish/conf.d/_pure_init.fish`, `fish/conf.d/pure.fish`, and `fish/functions/fish_title.fish` so
  Pure never injects globals, prompt hooks, or broken titles alongside Tide.
- Linux GUI terminals (like Alacritty) start non-login shells by default, so env setup belongs in
  `fish/conf.d/00-env.fish` and the one-time banner lives in `fish_greeting` (guarded by
  `__fish_banner_shown`), not `status is-login`.
- `done.fish` in `fish/conf.d/20-cachyos.fish` must stay inside `status is-interactive` because
  upstream `done.fish` calls `exit` in non-interactive shells.

## Tide compatibility

All hosts run Tide v7 from the `plttn/tide` fork: Macs through Fisher, and this CachyOS host through
the system `fish-tide` package under `/etc/fish`. Do not run `fisher update` on CachyOS; it would
install a second Tide copy that shadows the package and resets the theme to Tide's defaults. Tide v7
renamed the `git`/`jj` prompt items to `vcs`. Package upgrades skip Fisher's update event, so
`fish/config.fish` emits `_tide_init_update` once per `tide --version`, tracked in the universal
`_tide_config_version`. Preserve this; it works on both v6 and v7. The saved theme keeps v6 item
names, and `fish/tide-theme-dump.fish` writes `vcs` back as `git`. Sourcing the theme on v7 migrates
it immediately. Pulling this repository does not install plugins or apply themes.

## Validation

There is no build step. Run `make preflight-check` (or `make doctor`) to inspect machine readiness,
`make preflight` to repair/install missing tooling and links, and `make check` as the umbrella gate
(runs `lint`, `test`, and `scan-secrets`), or run individual targets:

- `make test` (`python3 -m unittest discover -s tests`) for isolated configuration, symlink manager,
  Git hook, and Tide color persistence checks.
- `make link-status` (or `make link` after adding/removing managed files) to verify host symlinks
  stay current, and `make scan-secrets` to scan git history plus staged/working diffs with gitleaks.
- `make lint-python` / `make format-python` (Ruff and Pyright; fix type errors rather than silencing
  them).
- `make lint-md` / `make format-md` (pinned `prettier` + `markdownlint-cli` installed into
  `node_modules/` via `make md-tools`).
- `make lint-shell` (`shellcheck -x` on `.githooks/` and `scripts/*.sh`) and `make lint-fish`
  (`fish --no-config --no-execute` across tracked Fish files).
- `git diff --check`.

For behavior changes, verify the affected shell mode (interactive, noninteractive or login). Startup
and theme scripts can write universal variables; use a temporary `XDG_CONFIG_HOME` with copied
settings for isolated reproduction. Report which host was tested and any untested OS behavior.

Open a new terminal or use `exec fish` to reload all startup files and prompt functions. The
`reload` abbreviation only sources `config.fish`.
