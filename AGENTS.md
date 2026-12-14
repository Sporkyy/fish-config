# Project context

This repository is the user's live `~/.config/fish` directory, shared between
macOS (Intel and Apple Silicon) and CachyOS Linux. Apple Silicon Macs use
Homebrew; Intel Macs such as the Mac Mini use MacPorts under `/opt/local`,
because Homebrew has deprecated Intel macOS. Changes can affect the next
shell startup. Read [README.md](README.md) for setup and host-specific details.

## File map

- `config.fish`: interactive abbreviations, `fish_greeting` banner, `bat` `MANPAGER`,
  Tide compatibility, terminal integrations, zoxide and fzf.
- `conf.d/00-env.fish`: environment, non-login Homebrew/ImageMagick fallback,
  and portable tool paths for all shells.
- `conf.d/10-login.fish`: login-only Homebrew `shellenv` and permissions.
- `conf.d/20-cachyos.fish`: selected CachyOS integrations and shortcuts.
- `conf.d/_pure_init.fish` and `conf.d/pure.fish`: empty masks disabling vendor Pure hooks.
- `functions/`: autoloaded Fish helpers, one function per matching filename.
- `fish_plugins`: Fisher plugin manifest; currently Fisher and the
  `plttn/tide` v7 fork.
- `tide-theme.fish`: shared snapshot of durable Tide settings.
- `tide-colors.fish`: generated Quoin color overrides, reapplied at interactive startup.
- `tide-theme-dump.fish`: regenerates that snapshot from this host's settings.
- `.githooks/pre-push`: scans outgoing commits with gitleaks when installed.
- `tests/`: isolated Python tests (standard library only) for the Fish setup.
- `Makefile`, `ruff.toml`, `pyrightconfig.json`: Python lint, format and type
  checks for `tests/`, using the host's Ruff and Pyright.

## Change guidelines

- Keep changes portable. Guard OS-specific code, optional commands and paths;
  use `$HOME` instead of hardcoded user directories.
- Do not assume Homebrew on macOS. Guard `brew` usage, and document or support
  the MacPorts equivalent for Intel Macs.
- Keep interactive work inside `status is-interactive` and login-only work
  inside `status is-login`. Noninteractive shells should remain quiet and fast.
- Prefer abbreviations for command shortcuts, following the existing style.
- Keep machine-specific environment settings in ignored `conf.d/99-local.fish`
  (tracked template: `conf.d/99-local.fish.example`) and late interactive or
  abbreviation overrides in ignored `local.fish` (sourced at the end of `config.fish`).
- `fish_variables` and its temporary files contain local universal variables,
  plugin state and prompt caches. Do not commit them or edit them by hand.
- Fisher-managed plugin files are ignored. Modify shared configuration rather
  than vendoring or editing installed plugins or files under `/etc/fish`.
- Preserve existing uncommitted work and keep fixes scoped to the request.
  The `git-reset-*` helpers discard work; do not use them for routine sync.

## Tide compatibility

All hosts run Tide v7 from the `plttn/tide` fork: Macs through Fisher, and this
CachyOS host through the system `fish-tide` package under `/etc/fish`. Do not
run `fisher update` on CachyOS; it would install a second Tide copy that
shadows the package and resets the theme to Tide's defaults.
Tide v7 renamed the `git`/`jj` prompt items to `vcs`.
Package upgrades skip Fisher's update event, so `config.fish` emits
`_tide_init_update` once per `tide --version`, tracked in the universal
`_tide_config_version`. Preserve this; it works on both v6 and v7.
The saved theme keeps v6 item names, and `tide-theme-dump.fish` writes `vcs`
back as `git`. Sourcing the theme on v7 migrates it immediately. Pulling this repository does not install plugins or apply themes.

## Validation

There is no build step. Run `python3 -m unittest discover -s tests` (or
`make test`) for isolated configuration and Tide color persistence checks.
After editing Python, run `make lint-python` (Ruff and Pyright) and fix type
errors rather than silencing them; `make format-python` applies Ruff's
formatting and safe fixes. Parse each changed Fish file
without loading startup configuration, for example:

```sh
fish --no-config --no-execute config.fish
git diff --check
```

For behavior changes, verify the affected shell mode (interactive,
noninteractive or login). Startup and theme scripts can write universal
variables; use a temporary `XDG_CONFIG_HOME` with copied settings for isolated
reproduction. Report which host was tested and any untested OS behavior.

Open a new terminal or use `exec fish` to reload all startup files and prompt
functions. The `reload` abbreviation only sources `config.fish`.
