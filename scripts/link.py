#!/usr/bin/env python3
"""Manage symlinks and shims between this repository and host config directories."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tomllib
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
ALL_TOPICS = ("fish", "git", "gh", "home", "alacritty", "iterm2")
DEFAULT_SYSTEM_APPS = Path("/Applications")
LOCAL_CONFIG_FILENAME = "fish-config-local.toml"

FISH_SUBDIR = "fish"
START_MARKER = "# >>> fish-config managed >>>"
END_MARKER = "# <<< fish-config managed <<<"
FISH_MANAGED_ROOT_FILES = ("tide-colors.fish", "fish_plugins")
FISH_LINK_DIRS = (Path("."), Path("conf.d"), Path("functions"))


@dataclass(frozen=True)
class LinkContext:
    """Resolved host environment for planning and executing topic links."""

    repo_dir: Path
    home: Path
    xdg_config: Path
    os_name: str
    system_apps: Path
    fish_target_override: Path | None
    legacy_fish_only: bool


@dataclass(frozen=True)
class TopicSpec:
    """Declarative specification for a managed configuration topic."""

    name: str
    target_dir: Path
    managed: dict[Path, Path]
    scan_dirs: tuple[Path, ...]
    os_filter: str | None = None
    app_bundle: str | None = None
    cli_cmd: str | None = None
    has_fish_shim: bool = False


@dataclass(frozen=True)
class ShimPlan:
    """Planned state transition for ~/.config/fish/config.fish."""

    action: str
    content: str | None


@dataclass(frozen=True)
class TopicPlan:
    """Computed actions and conflicts for one active topic."""

    spec: TopicSpec
    shim: ShimPlan | None
    link_actions: list[tuple[Path, Path, str]]
    stale: list[Path]
    conflicts: list[Path]


def detect_os() -> str:
    """Return 'darwin' on macOS and 'linux' elsewhere."""
    return "darwin" if sys.platform == "darwin" else "linux"


def fish_source_dir(repo_dir: Path) -> Path:
    """Return the Fish configuration directory inside the repository."""
    return repo_dir / FISH_SUBDIR


def resolve_fish_override(target_arg: str | None) -> Path | None:
    """Return an explicit Fish target override from --target or $FISH_CONFIG_DIR."""
    if target_arg:
        return Path(target_arg).expanduser()
    fish_config_dir = os.environ.get("FISH_CONFIG_DIR", "").strip()
    if fish_config_dir:
        return Path(fish_config_dir).expanduser()
    return None


def resolve_xdg_config(xdg_arg: str | None, home: Path) -> Path:
    """Resolve the XDG configuration root directory."""
    if xdg_arg:
        return Path(xdg_arg).expanduser()
    xdg_env = os.environ.get("XDG_CONFIG_HOME", "").strip()
    if xdg_env:
        return Path(xdg_env).expanduser()
    return home / ".config"


def resolve_system_apps(system_apps_arg: str | None) -> Path:
    """Resolve the macOS system /Applications directory."""
    if system_apps_arg:
        return Path(system_apps_arg).expanduser()
    env_apps = os.environ.get("DOTFILES_SYSTEM_APPS_DIR", "").strip()
    if env_apps:
        return Path(env_apps).expanduser()
    return DEFAULT_SYSTEM_APPS


def build_context(
    repo_dir: Path,
    *,
    target_arg: str | None = None,
    home_arg: str | None = None,
    xdg_arg: str | None = None,
    os_arg: str | None = None,
    system_apps_arg: str | None = None,
    topics_arg: str | None = None,
) -> LinkContext:
    """Construct a LinkContext from CLI args and environment variables."""
    home = Path(home_arg).expanduser() if home_arg else Path.home()
    xdg_config = resolve_xdg_config(xdg_arg, home)
    os_name = os_arg if os_arg else detect_os()
    system_apps = resolve_system_apps(system_apps_arg)
    fish_override = resolve_fish_override(target_arg)
    # Preserve backwards compatibility when --target or $FISH_CONFIG_DIR is used alone.
    legacy_fish_only = fish_override is not None and topics_arg is None
    return LinkContext(
        repo_dir=repo_dir,
        home=home,
        xdg_config=xdg_config,
        os_name=os_name,
        system_apps=system_apps,
        fish_target_override=fish_override,
        legacy_fish_only=legacy_fish_only,
    )


def parse_topic_list(raw: str | None, flag_name: str) -> list[str] | None:
    """Parse and validate a comma-separated list of topic names."""
    if raw is None:
        return None
    items = [part.strip() for part in raw.split(",") if part.strip()]
    if not items:
        raise ValueError(f"{flag_name} requires at least one topic name")
    valid = set(ALL_TOPICS)
    seen: set[str] = set()
    ordered: list[str] = []
    for name in items:
        if name not in valid:
            raise ValueError(
                f"unknown topic '{name}' in {flag_name} (valid: {', '.join(ALL_TOPICS)})"
            )
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def load_local_topic_overrides(xdg_config: Path) -> tuple[set[str], set[str]]:
    """Load enable/disable topic lists from optional <xdg_config>/fish-config-local.toml."""
    path = xdg_config / LOCAL_CONFIG_FILENAME
    if not path.is_file():
        return set(), set()
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"invalid TOML in {path}: {exc}") from exc

    valid = set(ALL_TOPICS)
    parsed: dict[str, set[str]] = {}
    for key in ("enable", "disable"):
        val = data.get(key, [])
        if not isinstance(val, list) or not all(isinstance(item, str) for item in val):
            raise ValueError(f"{path}: '{key}' must be an array of topic names")
        for item in val:
            if item not in valid:
                raise ValueError(
                    f"{path}: unknown topic '{item}' in '{key}' (valid: {', '.join(ALL_TOPICS)})"
                )
        parsed[key] = set(val)
    return parsed["enable"], parsed["disable"]


def fish_managed_symlinks(repo_dir: Path) -> dict[Path, Path]:
    """Return relative target paths mapped to tracked Fish runtime source files."""
    fish_dir = fish_source_dir(repo_dir)
    links: dict[Path, Path] = {}
    for subdir in ("conf.d", "functions"):
        src_dir = fish_dir / subdir
        if not src_dir.is_dir():
            continue
        for src in sorted(src_dir.glob("*.fish")):
            if src.is_file() and not (
                subdir == "conf.d" and src.name == "99-local.fish"
            ):
                links[Path(subdir) / src.name] = src
    for name in FISH_MANAGED_ROOT_FILES:
        src = fish_dir / name
        if src.is_file():
            links[Path(name)] = src
    return links


def build_topic_specs(ctx: LinkContext) -> dict[str, TopicSpec]:
    """Build TopicSpec definitions for the given LinkContext."""
    repo = ctx.repo_dir
    fish_target = (
        ctx.fish_target_override
        if ctx.fish_target_override is not None
        else ctx.xdg_config / "fish"
    )
    os_git = "config.macos" if ctx.os_name == "darwin" else "config.linux"
    os_alacritty = (
        "alacritty.macos.toml" if ctx.os_name == "darwin" else "alacritty.linux.toml"
    )

    specs = (
        TopicSpec(
            name="fish",
            target_dir=fish_target,
            managed=fish_managed_symlinks(repo),
            scan_dirs=FISH_LINK_DIRS,
            has_fish_shim=True,
        ),
        TopicSpec(
            name="git",
            target_dir=ctx.xdg_config / "git",
            managed={
                Path("config"): repo / "git" / "config",
                Path("ignore"): repo / "git" / "ignore",
                Path("os.gitconfig"): repo / "git" / os_git,
            },
            scan_dirs=(Path("."),),
        ),
        TopicSpec(
            name="gh",
            target_dir=ctx.xdg_config / "gh",
            managed={Path("config.yml"): repo / "gh" / "config.yml"},
            scan_dirs=(Path("."),),
        ),
        TopicSpec(
            name="home",
            target_dir=ctx.home,
            managed={Path(".hushlogin"): repo / "home" / "hushlogin"},
            scan_dirs=(Path("."),),
        ),
        TopicSpec(
            name="alacritty",
            target_dir=ctx.xdg_config / "alacritty",
            managed={
                Path("alacritty.toml"): repo / "alacritty" / os_alacritty,
                Path("themes") / "quoin.toml": repo
                / "alacritty"
                / "themes"
                / "quoin.toml",
            },
            scan_dirs=(Path("."), Path("themes")),
            app_bundle="Alacritty.app",
            cli_cmd="alacritty",
        ),
        TopicSpec(
            name="iterm2",
            target_dir=ctx.home
            / "Library"
            / "Application Support"
            / "iTerm2"
            / "DynamicProfiles",
            managed={
                Path("quoin.json"): repo / "iterm2" / "DynamicProfiles" / "quoin.json"
            },
            scan_dirs=(Path("."),),
            os_filter="darwin",
            app_bundle="iTerm.app",
        ),
    )
    return {spec.name: spec for spec in specs}


def is_app_installed(spec: TopicSpec, ctx: LinkContext) -> bool:
    """Return True when an optional app topic is detected on this host."""
    if spec.cli_cmd and shutil.which(spec.cli_cmd):
        return True
    if ctx.os_name == "darwin" and spec.app_bundle:
        for apps_dir in (ctx.home / "Applications", ctx.system_apps):
            if (apps_dir / spec.app_bundle).exists():
                return True
    return False


def select_topics(
    ctx: LinkContext,
    specs: dict[str, TopicSpec],
    *,
    explicit_topics: list[str] | None,
    skip_topics: set[str],
    local_enable: set[str],
    local_disable: set[str],
) -> tuple[list[TopicSpec], list[tuple[TopicSpec, str]]]:
    """Partition selected topics into (active, [(skipped_spec, reason)])."""
    if explicit_topics is not None:
        candidates = explicit_topics
    elif ctx.legacy_fish_only:
        candidates = ["fish"]
    else:
        candidates = list(ALL_TOPICS)

    active: list[TopicSpec] = []
    skipped: list[tuple[TopicSpec, str]] = []
    explicit_mode = explicit_topics is not None

    for name in candidates:
        spec = specs[name]
        if spec.os_filter and spec.os_filter != ctx.os_name:
            skipped.append((spec, f"{spec.os_filter} only"))
            continue
        if name in skip_topics:
            skipped.append((spec, "skipped via --skip-topics"))
            continue
        if explicit_mode:
            active.append(spec)
            continue
        if name in local_disable:
            skipped.append((spec, f"disabled in {LOCAL_CONFIG_FILENAME}"))
            continue
        if name in local_enable:
            active.append(spec)
            continue
        if spec.app_bundle is not None or spec.cli_cmd is not None:
            if is_app_installed(spec, ctx):
                active.append(spec)
            else:
                skipped.append((spec, "not installed"))
            continue
        active.append(spec)

    return active, skipped


def escape_fish_single_quoted(value: str) -> str:
    """Escape a string for use inside Fish single quotes."""
    return value.replace("\\", "\\\\").replace("'", "\\'")


def render_config_shim(repo_dir: Path) -> str:
    """Render the managed config.fish loader block."""
    escaped = escape_fish_single_quoted(
        str((fish_source_dir(repo_dir) / "config.fish").resolve())
    )
    return "\n".join(
        [
            START_MARKER,
            "# Generated by fish-config (`make link`). Edit fish/config.fish in the repository instead.",
            f"if test -r '{escaped}'",
            f"    source '{escaped}'",
            "end",
            END_MARKER,
        ]
    )


def find_marker_span(lines: list[str]) -> tuple[int, int] | None:
    """Return (start_idx, end_idx) inclusive for the managed block, or None."""
    start_idx: int | None = None
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped == START_MARKER and start_idx is None:
            start_idx = idx
        elif stripped == END_MARKER and start_idx is not None:
            return start_idx, idx
    return None


def replace_managed_block(existing: str, block: str) -> str:
    """Replace the existing managed block in config.fish, preserving surrounding lines."""
    lines = existing.splitlines()
    span = find_marker_span(lines)
    if span is None:
        raise ValueError("Managed markers not found")
    start_idx, end_idx = span
    updated = lines[:start_idx] + block.splitlines() + lines[end_idx + 1 :]
    return "\n".join(updated) + "\n"


def strip_managed_block(existing: str) -> str | None:
    """Remove the managed block from config.fish, returning None if not present."""
    lines = existing.splitlines()
    span = find_marker_span(lines)
    if span is None:
        return None
    start_idx, end_idx = span
    before = lines[:start_idx]
    after = lines[end_idx + 1 :]
    while before and not before[-1].strip():
        before.pop()
    while after and not after[0].strip():
        after.pop(0)
    combined = before + ([""] if before and after else []) + after
    if not combined:
        return ""
    return "\n".join(combined) + "\n"


def resolve_symlink_target(link_path: Path) -> Path:
    """Resolve a symlink's target path without requiring the target to exist."""
    raw = Path(os.readlink(link_path))
    if raw.is_absolute():
        return raw.resolve()
    return (link_path.parent / raw).resolve()


def is_within_repo(link_path: Path, repo_dir: Path) -> bool:
    """Return True when link_path is a symlink pointing inside repo_dir."""
    if not link_path.is_symlink():
        return False
    return resolve_symlink_target(link_path).is_relative_to(repo_dir.resolve())


def topic_scan_root(spec: TopicSpec, repo_dir: Path) -> Path:
    """Return the repo subtree owned by spec for stale/unlink symlink scanning."""
    if spec.name == "fish":
        return repo_dir
    return repo_dir / spec.name


def find_stale_repo_symlinks(
    spec: TopicSpec, repo_dir: Path, managed: dict[Path, Path]
) -> list[Path]:
    """Find symlinks under managed dirs pointing into repo_dir that are no longer tracked."""
    stale: list[Path] = []
    scan_root = topic_scan_root(spec, repo_dir)
    for rel_dir in spec.scan_dirs:
        directory = spec.target_dir / rel_dir
        if not directory.is_dir():
            continue
        for entry in sorted(directory.iterdir()):
            if not entry.is_symlink():
                continue
            rel = entry.relative_to(spec.target_dir)
            if rel not in managed and is_within_repo(entry, scan_root):
                stale.append(rel)
    return stale


def find_all_repo_symlinks(spec: TopicSpec, repo_dir: Path) -> list[Path]:
    """Find all symlinks under managed dirs pointing into repo_dir."""
    found: list[Path] = []
    scan_root = topic_scan_root(spec, repo_dir)
    for rel_dir in spec.scan_dirs:
        directory = spec.target_dir / rel_dir
        if not directory.is_dir():
            continue
        for entry in sorted(directory.iterdir()):
            if entry.is_symlink() and is_within_repo(entry, scan_root):
                found.append(entry.relative_to(spec.target_dir))
    return found


def files_identical(path_a: Path, path_b: Path) -> bool:
    """Return True if both paths are regular files with identical bytes."""
    return (
        path_a.is_file()
        and path_b.is_file()
        and path_a.read_bytes() == path_b.read_bytes()
    )


def backup_path(path: Path, backup_root: Path, rel: Path, dry_run: bool) -> None:
    """Move a conflicting file or symlink into backup_root/rel."""
    dest = backup_root / rel
    print(f"backup {rel} -> {dest}")
    if dry_run:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), str(dest))


def is_self_target(spec: TopicSpec, repo_dir: Path) -> bool:
    """Return True if spec.target_dir points at repo_dir or its topic source root."""
    target_resolved = spec.target_dir.resolve()
    forbidden = {repo_dir.resolve(), (repo_dir / spec.name).resolve()}
    if spec.name == "alacritty":
        forbidden.add((repo_dir / "alacritty" / "themes").resolve())
    elif spec.name == "iterm2":
        forbidden.add((repo_dir / "iterm2" / "DynamicProfiles").resolve())
    return target_resolved in forbidden


def plan_fish_shim(repo_dir: Path, target: Path) -> tuple[ShimPlan, bool]:
    """Plan updates for config.fish and report whether it has a conflict."""
    shim_block = render_config_shim(repo_dir)
    cfg_dest = target / "config.fish"
    cfg_src = fish_source_dir(repo_dir) / "config.fish"

    if cfg_dest.is_symlink():
        if is_within_repo(cfg_dest, repo_dir):
            return ShimPlan("replace-symlink", shim_block + "\n"), False
        return ShimPlan("replace-conflict", shim_block + "\n"), True
    if cfg_dest.exists():
        existing_text = cfg_dest.read_text(encoding="utf-8", errors="surrogateescape")
        if find_marker_span(existing_text.splitlines()) is not None:
            candidate = replace_managed_block(existing_text, shim_block)
            if candidate != existing_text:
                return ShimPlan("update-block", candidate), False
            return ShimPlan("noop", None), False
        if files_identical(cfg_dest, cfg_src):
            return ShimPlan("replace-identical", shim_block + "\n"), False
        return ShimPlan("replace-conflict", shim_block + "\n"), True
    return ShimPlan("create", shim_block + "\n"), False


def plan_topic(spec: TopicSpec, repo_dir: Path) -> TopicPlan:
    """Compute symlink actions, Fish shim plan, stale links, and conflicts for one topic."""
    conflicts: list[Path] = []
    shim: ShimPlan | None = None

    if spec.has_fish_shim:
        shim, shim_conflict = plan_fish_shim(repo_dir, spec.target_dir)
        if shim_conflict:
            conflicts.append(Path("config.fish"))

    link_actions: list[tuple[Path, Path, str]] = []
    for rel, src in spec.managed.items():
        if not src.is_file():
            raise FileNotFoundError(f"managed source file missing: {src}")
        dest = spec.target_dir / rel
        src_resolved = src.resolve()
        if dest.is_symlink():
            if resolve_symlink_target(dest) == src_resolved:
                continue
            if is_within_repo(dest, repo_dir):
                link_actions.append((rel, src_resolved, "update"))
            else:
                conflicts.append(rel)
                link_actions.append((rel, src_resolved, "replace-conflict"))
        elif dest.exists():
            if not dest.is_dir() and files_identical(dest, src):
                link_actions.append((rel, src_resolved, "replace-identical"))
            else:
                conflicts.append(rel)
                link_actions.append((rel, src_resolved, "replace-conflict"))
        else:
            link_actions.append((rel, src_resolved, "create"))

    stale = find_stale_repo_symlinks(spec, repo_dir, spec.managed)
    return TopicPlan(
        spec=spec,
        shim=shim,
        link_actions=link_actions,
        stale=stale,
        conflicts=conflicts,
    )


def apply_topic_plan(
    plan: TopicPlan, *, timestamp: str, dry_run: bool, multi_topic: bool
) -> None:
    """Execute a validated TopicPlan."""
    spec = plan.spec
    target = spec.target_dir
    prefix = f"[{spec.name}] " if multi_topic else ""
    has_work = (
        (plan.shim is not None and plan.shim.action != "noop")
        or bool(plan.link_actions)
        or bool(plan.stale)
    )
    if not has_work:
        return

    backup_root = target / f".fish-config-backup-{timestamp}"
    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)

    if plan.shim is not None and plan.shim.action != "noop" and plan.shim.content:
        cfg_dest = target / "config.fish"
        if plan.shim.action == "replace-conflict":
            backup_path(cfg_dest, backup_root, Path("config.fish"), dry_run)
        elif plan.shim.action == "replace-symlink" and not dry_run:
            cfg_dest.unlink()
        print(f"{prefix}shim config.fish ({plan.shim.action})")
        if not dry_run:
            if cfg_dest.is_symlink():
                cfg_dest.unlink()
            cfg_dest.write_text(
                plan.shim.content, encoding="utf-8", errors="surrogateescape"
            )

    for rel, src_resolved, action in plan.link_actions:
        dest = target / rel
        if action == "replace-conflict":
            backup_path(dest, backup_root, rel, dry_run)
        elif action in ("update", "replace-identical") and not dry_run:
            dest.unlink()
        print(f"{prefix}link {rel} -> {src_resolved}")
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.symlink_to(src_resolved)

    for rel in plan.stale:
        print(f"{prefix}prune stale symlink {rel}")
        if not dry_run:
            (target / rel).unlink()


def cmd_link(
    ctx: LinkContext,
    active: list[TopicSpec],
    *,
    force: bool,
    dry_run: bool,
) -> int:
    """Link all active topics after an atomic conflict pre-flight across all of them."""
    for spec in active:
        if is_self_target(spec, ctx.repo_dir):
            print(
                f"error: target directory matches repository ({ctx.repo_dir}); migrate repo out of {spec.target_dir} first.",
                file=sys.stderr,
            )
            return 1

    plans = [plan_topic(spec, ctx.repo_dir) for spec in active]
    all_conflicts = [
        (plan.spec.target_dir / rel) for plan in plans for rel in plan.conflicts
    ]
    if all_conflicts and not force:
        for dest in all_conflicts:
            print(
                f"conflict: {dest} differs from managed config (re-run with --force / FORCE=1 to back up and overwrite)",
                file=sys.stderr,
            )
        return 1

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    multi_topic = not ctx.legacy_fish_only
    for plan in plans:
        apply_topic_plan(
            plan, timestamp=timestamp, dry_run=dry_run, multi_topic=multi_topic
        )
    return 0


def cmd_unlink(
    ctx: LinkContext,
    specs_to_unlink: list[TopicSpec],
    *,
    dry_run: bool,
) -> int:
    """Remove managed symlinks and the Fish loader block for selected topics."""
    for spec in specs_to_unlink:
        if is_self_target(spec, ctx.repo_dir):
            print(
                f"error: target directory matches repository ({ctx.repo_dir}); refusing to unlink repository files.",
                file=sys.stderr,
            )
            return 1

    multi_topic = not ctx.legacy_fish_only
    for spec in specs_to_unlink:
        if not spec.target_dir.exists():
            continue
        prefix = f"[{spec.name}] " if multi_topic else ""
        for rel in find_all_repo_symlinks(spec, ctx.repo_dir):
            print(f"{prefix}unlink {rel}")
            if not dry_run:
                (spec.target_dir / rel).unlink()

        if spec.has_fish_shim:
            cfg_dest = spec.target_dir / "config.fish"
            if cfg_dest.is_symlink() and is_within_repo(cfg_dest, ctx.repo_dir):
                print(f"{prefix}unlink config.fish")
                if not dry_run:
                    cfg_dest.unlink()
            elif cfg_dest.is_file():
                existing_text = cfg_dest.read_text(
                    encoding="utf-8", errors="surrogateescape"
                )
                stripped = strip_managed_block(existing_text)
                if stripped is not None:
                    if stripped == "":
                        print(
                            f"{prefix}remove config.fish (contained only managed block)"
                        )
                        if not dry_run:
                            cfg_dest.unlink()
                    else:
                        print(f"{prefix}strip managed block from config.fish")
                        if not dry_run:
                            cfg_dest.write_text(
                                stripped, encoding="utf-8", errors="surrogateescape"
                            )

    return 0


def topic_status_entries(
    spec: TopicSpec, ctx: LinkContext
) -> tuple[list[tuple[str, str]], bool]:
    """Return ([(label, state)], all_ok) for one active topic."""
    entries: list[tuple[str, str]] = []
    ok = True

    if spec.has_fish_shim:
        shim_block = render_config_shim(ctx.repo_dir)
        cfg_dest = spec.target_dir / "config.fish"
        if cfg_dest.is_symlink():
            cfg_state = "conflict (symlink)"
            ok = False
        elif cfg_dest.is_file():
            existing_text = cfg_dest.read_text(
                encoding="utf-8", errors="surrogateescape"
            )
            if find_marker_span(existing_text.splitlines()) is None:
                cfg_state = "unmanaged file (needs `make link`)"
                ok = False
            elif replace_managed_block(existing_text, shim_block) != existing_text:
                cfg_state = "outdated shim (needs `make link`)"
                ok = False
            else:
                cfg_state = "ok (managed shim)"
        else:
            cfg_state = "missing"
            ok = False
        entries.append(("config.fish", cfg_state))

    for rel, src in spec.managed.items():
        dest = spec.target_dir / rel
        src_resolved = src.resolve()
        if dest.is_symlink():
            if resolve_symlink_target(dest) == src_resolved:
                state = "ok"
            elif is_within_repo(dest, ctx.repo_dir):
                state = "stale target"
                ok = False
            else:
                state = "conflict (external symlink)"
                ok = False
        elif dest.exists():
            state = "conflict (regular file)"
            ok = False
        else:
            state = "missing"
            ok = False
        entries.append((str(rel), state))

    for rel in find_stale_repo_symlinks(spec, ctx.repo_dir, spec.managed):
        entries.append((str(rel), "stale repo symlink (will be pruned on `make link`)"))
        ok = False

    return entries, ok


def cmd_status(
    ctx: LinkContext,
    active: list[TopicSpec],
    skipped: list[tuple[TopicSpec, str]],
) -> int:
    """Report link status for active and skipped topics."""
    print(f"Repo:   {ctx.repo_dir}")
    if ctx.legacy_fish_only and active:
        spec = active[0]
        print(f"Target: {spec.target_dir}")
        if is_self_target(spec, ctx.repo_dir):
            print("Status: unmigrated (target is the repository itself)")
            return 1
        entries, ok = topic_status_entries(spec, ctx)
        for label, state in entries:
            print(f"  {label}: {state}")
        return 0 if ok else 1

    print(f"OS:     {ctx.os_name}")
    overall_ok = True
    skipped_map = {spec.name: reason for spec, reason in skipped}
    active_map = {spec.name: spec for spec in active}

    for name in ALL_TOPICS:
        if name in skipped_map:
            print(f"[{name}] skipped ({skipped_map[name]})")
            continue
        if name not in active_map:
            continue
        spec = active_map[name]
        print(f"[{name}] Target: {spec.target_dir}")
        if is_self_target(spec, ctx.repo_dir):
            print("  Status: unmigrated (target is the repository itself)")
            overall_ok = False
            continue
        entries, topic_ok = topic_status_entries(spec, ctx)
        for label, state in entries:
            print(f"  {label}: {state}")
        if not topic_ok:
            overall_ok = False
        if name == "git" and (ctx.home / ".gitconfig").exists():
            print(
                "  note: ~/.gitconfig exists and overrides ~/.config/git/config; "
                "migrate host-local settings to ~/.config/git/local and remove ~/.gitconfig"
            )

    return 0 if overall_ok else 1


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Link managed configuration topics from this repository into host config dirs."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for name in ("link", "unlink", "status"):
        sub = subparsers.add_parser(name)
        sub.add_argument(
            "--target",
            help="Target Fish config dir (default: $FISH_CONFIG_DIR, $XDG_CONFIG_HOME/fish, or ~/.config/fish)",
        )
        sub.add_argument(
            "--topics",
            help=f"Comma-separated list of topics to manage ({', '.join(ALL_TOPICS)})",
        )
        sub.add_argument(
            "--skip-topics",
            help="Comma-separated list of topics to skip",
        )
        sub.add_argument(
            "--home",
            help="Override home directory (for testing)",
        )
        sub.add_argument(
            "--xdg-config",
            help="Override XDG_CONFIG_HOME (for testing)",
        )
        sub.add_argument(
            "--os",
            choices=("darwin", "linux"),
            help="Override detected OS (darwin or linux)",
        )
        sub.add_argument(
            "--system-apps",
            help="Override macOS /Applications directory (for testing)",
        )
        if name in ("link", "unlink"):
            sub.add_argument(
                "--dry-run",
                action="store_true",
                help="Print planned changes without modifying files",
            )
        if name == "link":
            sub.add_argument(
                "--force",
                action="store_true",
                help="Back up conflicting files and replace them",
            )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for link management CLI."""
    args = build_parser().parse_args(argv)
    try:
        explicit_topics = parse_topic_list(args.topics, "--topics")
        skip_list = parse_topic_list(args.skip_topics, "--skip-topics") or []
        ctx = build_context(
            REPO_DIR,
            target_arg=args.target,
            home_arg=args.home,
            xdg_arg=args.xdg_config,
            os_arg=args.os,
            system_apps_arg=args.system_apps,
            topics_arg=args.topics,
        )
        local_enable, local_disable = load_local_topic_overrides(ctx.xdg_config)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    specs = build_topic_specs(ctx)
    active, skipped = select_topics(
        ctx,
        specs,
        explicit_topics=explicit_topics,
        skip_topics=set(skip_list),
        local_enable=local_enable,
        local_disable=local_disable,
    )

    if args.command == "link":
        return cmd_link(ctx, active, force=args.force, dry_run=args.dry_run)
    if args.command == "unlink":
        if explicit_topics is not None:
            unlink_specs = [
                specs[name] for name in explicit_topics if name not in set(skip_list)
            ]
        elif ctx.legacy_fish_only:
            unlink_specs = [specs["fish"]]
        else:
            unlink_specs = [
                specs[name]
                for name in ALL_TOPICS
                if name not in set(skip_list)
                and (
                    specs[name].os_filter is None
                    or specs[name].os_filter == ctx.os_name
                )
            ]
        return cmd_unlink(ctx, unlink_specs, dry_run=args.dry_run)
    return cmd_status(ctx, active, skipped)


if __name__ == "__main__":
    raise SystemExit(main())
