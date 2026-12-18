#!/bin/bash
# Install the system packages this checkout needs for running tests, linters, secret scans, and
# pinned Markdown tools (`make md-tools`). See scripts/lib/install-deps.sh, shared with the
# sibling repos, for the format.
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck source=scripts/lib/install-deps.sh
source scripts/lib/install-deps.sh

# An installed executable can be broken after a shared-library upgrade
if has node; then
    if ! node_version=$(node --version 2>&1); then
        printf 'error: installed Node.js at %s cannot run:\n%s\n' "$(command -v node)" "$node_version" >&2
        echo 'Repair or reinstall Node.js with your system package manager, then retry.' >&2
        if has pacman; then
            echo 'On Arch/CachyOS, complete a full system upgrade and check for mismatched repository packages.' >&2
        fi
        exit 1
    fi
fi

requirements() {
    require 'Fish' 'has fish' fish fish fish
    require 'Python 3.11+' 'version_at_least python3 3.11' python@3.14 python314 python
    require 'gitleaks' 'has gitleaks' gitleaks gitleaks gitleaks
    require 'Ruff' 'has ruff' ruff ruff ruff
    require 'Pyright (uv tool install pyright or npm install -g pyright)' 'has pyright' pyright - pyright
    require 'ShellCheck' 'has shellcheck' shellcheck shellcheck shellcheck
    require 'Node.js 22+' 'version_at_least node 22' node nodejs24 nodejs
    require 'npm' 'has npm' node npm11 npm
}

install_deps "$@"
