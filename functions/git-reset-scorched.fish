function git-reset-scorched --description 'Reset + clean everything including ignored files'
    argparse y/yes -- $argv; or return $status
    git rev-parse --is-inside-work-tree >/dev/null; or return $status
    set -l target (_git_reset_fetch_target); or return $status
    set -l branch $target[1]
    if not set -q _flag_yes
        read -l -P "SCORCHED EARTH: delete ALL changes, untracked, AND ignored files in "(pwd)" (reset to origin/$branch)? [y/N] " confirm
        if not string match -qir '^(y|yes)$' -- "$confirm"
            echo "Aborted."
            return 1
        end
    end
    echo "💥 SCORCHED EARTH: removing EVERYTHING not in git..."
    git reset --hard "$target[2]"; or return $status
    git clean -fdx; or return $status
    echo "🔥 Repository completely scorched and rebuilt from remote"
end
