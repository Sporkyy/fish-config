function git-reset-safe --description 'Stash changes first, then reset to remote default branch'
    set -l branch (git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null | string replace -r '^origin/' '')
    if test -z "$branch"
        set branch main
    end
    echo "🔄 Fetching latest from origin..."
    git fetch origin; or return $status
    set -l dirty (git status --porcelain); or return $status
    set -l stashed false
    if set -q dirty[1]
        echo "💾 Stashing local changes first..."
        git stash push -u -m "Auto-stash before reset "(date); or return $status
        set stashed true
    end
    echo "🔄 Resetting to remote $branch..."
    git reset --hard "origin/$branch"; or return $status
    if test "$stashed" = true
        echo "✅ Reset complete. Your changes are saved in stash."
        echo "📋 To recover stashed changes: git stash pop"
    else
        echo "✅ Reset complete. Working tree was already clean (no stash created)."
    end
end
