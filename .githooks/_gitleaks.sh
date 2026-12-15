# shellcheck shell=sh
# Shared gitleaks discovery and fail-closed guard for Git hooks and Make.

find_gitleaks() {
    # Honor explicit override (including empty string to simulate missing tool in tests).
    if [ "${GITLEAKS_BIN+set}" = "set" ]; then
        if [ -n "$GITLEAKS_BIN" ] && [ -x "$GITLEAKS_BIN" ]; then
            printf '%s\n' "$GITLEAKS_BIN"
            return 0
        fi
        return 1
    fi

    if command -v gitleaks >/dev/null 2>&1; then
        command -v gitleaks
        return 0
    fi

    # Fallback prefixes for GUI Git clients with minimal PATH (MacPorts before Homebrew).
    for candidate in \
        /opt/local/bin/gitleaks \
        /opt/homebrew/bin/gitleaks \
        /usr/local/bin/gitleaks \
        "$HOME/.local/bin/gitleaks"
    do
        if [ -x "$candidate" ]; then
            printf '%s\n' "$candidate"
            return 0
        fi
    done

    return 1
}

require_gitleaks() {
    action=${1:-scan}

    # shellcheck disable=SC2034  # Read by callers after sourcing this helper.
    if ! GITLEAKS=$(find_gitleaks); then
        echo "error: gitleaks is not installed; blocking $action to prevent accidental secret leaks." >&2
        echo "  macOS (Apple Silicon): brew install gitleaks" >&2
        echo "  macOS (Intel/MacPorts): sudo port install gitleaks" >&2
        echo "  Arch/CachyOS:          sudo pacman -S gitleaks" >&2
        if [ "$action" = "commit" ] || [ "$action" = "push" ]; then
            echo "To bypass in an emergency, re-run with --no-verify." >&2
        fi
        exit 1
    fi
}
