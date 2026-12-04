function _git_reset_fetch_target --description 'Resolve and fetch the origin branch to reset to'
    set -l branch "$argv[1]"
    if test -z "$branch"
        set -l remote_head (git ls-remote --symref origin HEAD); or return $status
        set branch (string match -rg '^ref: refs/heads/(.+)\tHEAD$' -- $remote_head)
        if not set -q branch[1]
            echo 'Cannot determine the default branch on origin. Use git-reset-to-remote with a branch name.' >&2
            return 1
        end
    end

    # Fetch the selected branch even if the configured refspec only tracks other branches.
    set -l remote_ref "refs/remotes/origin/$branch"
    echo "🔄 Fetching latest from origin/$branch..." >&2
    git fetch origin "+refs/heads/$branch:$remote_ref" >&2; or return $status

    # Keep the same commit if another fetch runs while a confirmation is open.
    set -l commit (git rev-parse --verify "$remote_ref^{commit}"); or return $status
    printf '%s\n' "$branch" "$commit"
end
