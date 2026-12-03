function git-reset-nuclear --description 'Hard reset + clean untracked files'
    argparse y/yes -- $argv; or return $status
    git rev-parse --is-inside-work-tree >/dev/null; or return $status
    set -l branch (git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null | string replace -r '^origin/' '')
    if test -z "$branch"
        set branch main
    end
    if not set -q _flag_yes
        read -l -P "Discard ALL tracked changes and untracked files in "(pwd)" (reset to origin/$branch)? [y/N] " confirm
        if not string match -qir '^(y|yes)$' -- "$confirm"
            echo "Aborted."
            return 1
        end
    end
    echo "🔄 Fetching latest from origin..."
    git fetch origin; or return $status
    echo "🚨 Nuclear reset: discarding ALL changes and untracked files..."
    git reset --hard "origin/$branch"; or return $status
    git clean -fd; or return $status
    echo "✅ Repository completely clean and matches remote"
end
