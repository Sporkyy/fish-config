#!/bin/bash
# One-click pre-flight for this checkout: check the machine, the package manager, the system
# requirements, Git hooks, the pinned Markdown tools (node_modules/), and managed dotfiles links,
# and repair whatever can be repaired safely without a person. Homebrew (Apple Silicon /opt/homebrew
# or Intel /usr/local), MacPorts (/opt/local), and pacman (CachyOS) are handled; PKG_MANAGER
# overrides package manager detection.
#
#   scripts/preflight.sh            check and repair
#   scripts/preflight.sh --check    check only; change nothing
#   scripts/preflight.sh --force    check and repair, backing up conflicting link targets
#
# Exit status: 0 when everything works (warnings allowed), 1 when something still needs a person,
# 2 for bad arguments. Repairs reuse the repo's own entry points (scripts/install-deps.sh,
# `make md-tools`, `scripts/link.py link`) so there is one way to set up each piece.
#
# macOS ships bash 3.2, so this avoids associative arrays and never expands an empty array.

set -uo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
REPO=${REPO:-$(cd "$SCRIPT_DIR/.." && pwd -P)}
# shellcheck source=scripts/lib/install-deps.sh
source "$SCRIPT_DIR/lib/install-deps.sh"

ERRORS=0
WARNINGS=0
REPAIRS=0
HEAL=1
FORCE=0

section() { printf '\n%s\n' "$1"; }
ok() { printf '  ✓ %s\n' "$1"; }
note() { printf '  · %s\n' "$1"; }
repaired() {
    printf '  ⟳ %s\n' "$1"
    REPAIRS=$((REPAIRS + 1))
}
warn() {
    printf '  ! %s\n' "$1"
    WARNINGS=$((WARNINGS + 1))
}
fail() {
    printf '  ✗ %s\n' "$1"
    ERRORS=$((ERRORS + 1))
}

# Run a repair step with its output indented under the current line, or say what it would do.
heal() {
    if ((!HEAL)); then
        note "would run: $*"
        return 1
    fi
    note "running: $*"
    "$@" 2>&1 | sed 's/^/      /'
    return "${PIPESTATUS[0]}"
}

native_arch() {
    if [[ $(sysctl -n hw.optional.arm64 2>/dev/null) == 1 ]]; then
        echo arm64
    else
        uname -m
    fi
}

translated() { [[ $(sysctl -n sysctl.proc_translated 2>/dev/null) == 1 ]]; }

# Remove a directory, retrying while Finder or an editor recreates .DS_Store inside it.
remove_tree() {
    local _
    for _ in 1 2 3 4 5; do
        rm -rf -- "$1" 2>/dev/null
        [[ ! -e $1 ]] && return 0
        sleep 1
    done
    rm -rf -- "$1"
}

# Append standard tool prefixes that are missing from PATH without reordering caller entries
# (so isolated test PATH stubs and active virtualenvs keep precedence).
extend_path() {
    local dir
    for dir in "$HOME/.local/bin" /opt/local/bin /opt/local/sbin /opt/homebrew/bin /usr/local/bin /home/linuxbrew/.linuxbrew/bin; do
        if [[ -d $dir && ":$PATH:" != *":$dir:"* ]]; then PATH="$PATH:$dir"; fi
    done
    export PATH
}

md_tools_work() {
    [[ -f $REPO/node_modules/.package-lock.json ]] &&
        [[ ! $REPO/package-lock.json -nt $REPO/node_modules/.package-lock.json ]] &&
        "$REPO/node_modules/.bin/prettier" --version >/dev/null 2>&1 &&
        "$REPO/node_modules/.bin/markdownlint" --version >/dev/null 2>&1
}

check_machine() {
    section "Machine"
    local arch shell_arch
    arch=$(native_arch)
    shell_arch=$(uname -m)
    if [[ $(uname -s) != Darwin ]]; then
        ok "$(uname -s) $shell_arch"
        return
    fi
    ok "macOS $(sw_vers -productVersion), $( [[ $arch == arm64 ]] && echo 'Apple Silicon' || echo Intel ) ($arch)"
    if translated; then
        warn "this shell runs under Rosetta as $shell_arch; open a native terminal"
    fi
}

check_manager() {
    section "Package manager"
    detect_manager
    if [[ -z $MANAGER ]]; then
        fail "no Homebrew, MacPorts, or pacman found: install a package manager or set PKG_MANAGER"
        return
    fi
    local others=()
    [[ $MANAGER != brew ]] && find_manager brew "${BREW_PATHS[@]}" >/dev/null && others+=(Homebrew)
    [[ $MANAGER != port ]] && find_manager port /opt/local/bin/port >/dev/null && others+=(MacPorts)
    case $MANAGER in
        brew) ok "Homebrew at $(dirname "$(dirname "$MANAGER_BIN")")" ;;
        port) ok "MacPorts at $(dirname "$(dirname "$MANAGER_BIN")")" ;;
        *) ok "$MANAGER at $MANAGER_BIN" ;;
    esac
    if ((${#others[@]})); then
        local alt
        alt=$([[ $MANAGER == brew ]] && printf port || printf brew)
        note "also installed: ${others[*]}; set PKG_MANAGER=$alt to use it instead"
    fi
    if [[ $MANAGER == brew && $(native_arch) == arm64 && $MANAGER_BIN == /usr/local/* ]]; then
        warn "this is Intel Homebrew, which runs under Rosetta on Apple Silicon; native Homebrew lives in /opt/homebrew"
    fi
}

check_system() {
    section "System requirements"
    local out status last args=()
    ((HEAL)) || args=(--dry-run)
    out=$("$REPO/scripts/install-deps.sh" ${args[@]+"${args[@]}"} 2>&1)
    status=$?
    hash -r
    last=${out##*$'\n'}
    if [[ $out == *"Would run:"* ]]; then
        printf '%s\n' "$out" | sed 's/^/      /'
        fail "system packages missing (run 'make preflight' to install)"
    elif [[ $out == *"Running:"* ]]; then
        printf '%s\n' "$out" | sed 's/^/      /'
        if ((status == 0)); then repaired "installed the missing system packages"; fi
    fi
    if [[ $last == "System requirements present:"* ]]; then
        ok "$last"
    elif [[ $out == *"Install manually"* ]]; then
        if [[ $out != *"Would run:"* && $out != *"Running:"* ]]; then
            printf '%s\n' "$out" | sed 's/^/      /'
        fi
        fail "manual package installation required (see above)"
    elif ((status != 0)) && [[ $out != *"Would run:"* ]]; then
        printf '%s\n' "$out" | sed 's/^/      /'
        fail "system packages are still missing"
    fi
}

check_hooks() {
    section "Git hooks"
    local hooks_path
    hooks_path=$(git -C "$REPO" config --get core.hooksPath 2>/dev/null || true)
    if [[ $hooks_path == ".githooks" ]]; then
        ok "core.hooksPath is .githooks"
        return
    fi
    warn "core.hooksPath is '${hooks_path:-unset}' (expected .githooks)"
    if heal git -C "$REPO" config core.hooksPath .githooks &&
        [[ $(git -C "$REPO" config --get core.hooksPath 2>/dev/null || true) == ".githooks" ]]; then
        repaired "configured core.hooksPath = .githooks"
    else
        fail "Git hooks not configured (run: git config core.hooksPath .githooks)"
    fi
}

check_md_tools() {
    section "Pinned Markdown tools"
    if ! has npm; then
        fail "npm is missing, so Prettier and markdownlint cannot be installed"
        return
    fi
    if md_tools_work; then
        ok "Prettier $("$REPO/node_modules/.bin/prettier" --version), markdownlint $("$REPO/node_modules/.bin/markdownlint" --version)"
        return
    fi
    warn "node_modules is missing or out of step with package-lock.json"
    if ((!HEAL)); then
        note "would run: make -C $REPO md-tools"
        fail "Markdown tools unavailable (run: make md-tools)"
        return
    fi
    if heal make -C "$REPO" md-tools && md_tools_work; then
        repaired "installed the pinned Markdown tools"
    elif heal remove_tree "$REPO/node_modules" && heal make -C "$REPO" md-tools && md_tools_work; then
        repaired "reinstalled the pinned Markdown tools"
    else
        fail "Markdown tools unavailable (run: make md-tools)"
    fi
}

check_links() {
    section "Dotfiles links"
    if ! has python3; then
        fail "python3 is missing, so dotfiles links cannot be checked"
        return
    fi
    local status_out status_code xdg_cfg
    status_out=$(python3 "$REPO/scripts/link.py" status 2>&1)
    status_code=$?
    if ((status_code == 0)); then
        ok "all active dotfiles links are healthy"
    else
        printf '%s\n' "$status_out" | grep -E 'missing|conflict|stale|outdated|unmanaged|unmigrated|error:' | sed 's/^/      /'
        if [[ $status_out == *"unmigrated"* ]]; then
            fail "dotfiles links cannot proceed until the repository is moved out of target"
        elif [[ $status_out == *"conflict"* ]]; then
            if ((HEAL && FORCE)); then
                if heal python3 "$REPO/scripts/link.py" link --force &&
                    python3 "$REPO/scripts/link.py" status >/dev/null 2>&1; then
                    repaired "linked managed dotfiles (conflicts backed up)"
                else
                    fail "dotfiles links still need attention (run: make link FORCE=1)"
                fi
            else
                fail "dotfiles link conflicts need attention (review above or run: make preflight FORCE=1 or make link FORCE=1)"
            fi
        elif ((!HEAL)); then
            note "would run: python3 $REPO/scripts/link.py link"
            fail "dotfiles links are missing or outdated (run: make link)"
        elif heal python3 "$REPO/scripts/link.py" link &&
            python3 "$REPO/scripts/link.py" status >/dev/null 2>&1; then
            repaired "linked managed dotfiles"
        else
            fail "dotfiles links still need attention (run: make link)"
        fi
    fi

    xdg_cfg=${XDG_CONFIG_HOME:-$HOME/.config}
    if [[ -e $HOME/.gitconfig || -L $HOME/.gitconfig ]]; then
        warn "$HOME/.gitconfig exists and shadows $xdg_cfg/git/config; migrate host-local settings to $xdg_cfg/git/local"
    fi
    if [[ ! -f $xdg_cfg/git/local ]]; then
        warn "$xdg_cfg/git/local is missing; copy git/local.example for per-host Git identity"
    fi
}

main() {
    if (($# == 0)); then
        :
    elif (($# == 1)) && [[ $1 == --check ]]; then
        HEAL=0
    elif (($# == 1)) && [[ $1 == --force ]]; then
        FORCE=1
    else
        echo "Usage: $0 [--check | --force]" >&2
        exit 2
    fi
    cd "$REPO" || exit 1
    extend_path
    local mode='check and repair'
    if ((!HEAL)); then
        mode='check only'
    elif ((FORCE)); then
        mode='check and repair, force'
    fi
    echo "Pre-flight for $REPO ($mode)"
    check_machine
    check_manager
    check_system
    check_hooks
    check_md_tools
    check_links
    section "Summary"
    if ((ERRORS)); then
        fail "$ERRORS problem(s) need a person, $WARNINGS warning(s), $REPAIRS repair(s)"
        exit 1
    fi
    ok "ready: $WARNINGS warning(s), $REPAIRS repair(s)"
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then main "$@"; fi
