function git-reset-hard --description 'Hard reset to remote default branch (discards all local changes)'
    set -l branch (git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null | string replace -r '^origin/' '')
    if test -z "$branch"
        set branch main
    end
    echo "🔄 Fetching latest from origin..."
    git fetch origin; or return $status
    echo "🚨 Hard reset to origin/$branch (this will discard ALL local changes)..."
    git reset --hard "origin/$branch"; or return $status
    echo "✅ Local branch now matches remote $branch exactly"
end
