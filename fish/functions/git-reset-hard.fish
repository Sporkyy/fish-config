function git-reset-hard --description 'Hard reset to remote default branch (discards all local changes)'
    set -l target (_git_reset_fetch_target); or return $status
    set -l branch $target[1]
    echo "🚨 Hard reset to origin/$branch (this will discard ALL local changes)..."
    git reset --hard "$target[2]"; or return $status
    echo "✅ Local branch now matches remote $branch exactly"
end
