function git-reset-to-remote --description 'Hard reset to any remote branch (pass branch name as argument)'
    set -l target (_git_reset_fetch_target "$argv[1]"); or return $status
    set -l branch $target[1]
    echo "🚨 Hard reset to origin/$branch (this will discard ALL local changes)..."
    git reset --hard "$target[2]"; or return $status
    echo "✅ Local branch now matches remote $branch exactly"
end
