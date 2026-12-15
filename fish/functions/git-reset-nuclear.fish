function git-reset-nuclear --description 'Hard reset + clean untracked files'
    argparse y/yes -- $argv; or return $status
    git rev-parse --is-inside-work-tree >/dev/null; or return $status
    set -l target (_git_reset_fetch_target); or return $status
    set -l branch $target[1]
    if not set -q _flag_yes
        read -l -P "Discard ALL tracked changes and untracked files in "(pwd)" (reset to origin/$branch)? [y/N] " confirm
        if not string match -qir '^(y|yes)$' -- "$confirm"
            echo "Aborted."
            return 1
        end
    end
    echo "🚨 Nuclear reset: discarding ALL changes and untracked files..."
    git reset --hard "$target[2]"; or return $status
    git clean -fd; or return $status
    echo "✅ Repository completely clean and matches remote"
end
