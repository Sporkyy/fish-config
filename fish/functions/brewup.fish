function brewup --description 'Update Homebrew packages and recover from Fish upgrades'
    if not type -q brew
        echo 'brewup: Homebrew is not installed' >&2
        return 127
    end

    command brew update; and command brew upgrade; and command brew cleanup
    set -l brew_status $status

    # Tide captures the running Fish executable path. If Homebrew removed that
    # version during upgrade or cleanup, replace this process before Tide draws
    # the prompt, even if a later formula or cleanup step returned non-zero.
    set -l running_fish (status fish-path)
    if not test -x "$running_fish"
        set -l current_fish (command -s fish)
        if test -x "$current_fish"
            if test $brew_status -ne 0
                echo "brewup: Homebrew exited with status $brew_status; restarting Fish to recover from removed binary" >&2
            end
            if status is-login
                exec "$current_fish" --login
            else
                exec "$current_fish"
            end
        end
    end

    return $brew_status
end
