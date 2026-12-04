function git-reset-safe --description 'Stash changes first, then reset to remote default branch'
    set -l target (_git_reset_fetch_target); or return $status
    set -l branch $target[1]
    set -l dirty (git status --porcelain --untracked-files=normal); or return $status
    set -l stashed false
    if set -q dirty[1]
        echo "💾 Stashing local changes first..."
        git stash push -u -m "Auto-stash before reset "(date); or return $status
        set stashed true
    end
    echo "🔄 Resetting to remote $branch..."
    git reset --hard "$target[2]"; or return $status
    if test "$stashed" = true
        echo "✅ Reset complete. Your changes are saved in stash."
        echo "📋 To recover stashed changes: git stash pop"
    else
        echo "✅ Reset complete. Working tree was already clean (no stash created)."
    end
end
