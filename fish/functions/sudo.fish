function sudo --description 'Elevate via Privileges.app when installed before running sudo'
    set -l privileges_cli /Applications/Privileges.app/Contents/MacOS/PrivilegesCLI
    if not test -x "$privileges_cli"
        set privileges_cli "$HOME/Applications/Privileges.app/Contents/MacOS/PrivilegesCLI"
    end
    if test -x "$privileges_cli"; and test (count $argv) -gt 0
        set -l needs_elevation true
        set -l skip_next false
        set -l argc (count $argv)
        for i in (seq $argc)
            if test "$skip_next" = true
                set skip_next false
                continue
            end
            switch "$argv[$i]"
                case --
                    break
                case --help -V --version -k -K --reset-timestamp --remove-timestamp -n --non-interactive
                    set needs_elevation false
                    break
                case -h
                    if test $argc -eq 1
                        set needs_elevation false
                        break
                    end
                    set skip_next true
                case -B -C -c -D -g -p -R -r -T -t -U -u --chdir --chroot --close-from --group --host --other-user --prompt --role --command-timeout --type --user
                    set skip_next true
                case '-*'
                    continue
                case '*'
                    break
            end
        end
        set -l current_user "$USER"
        test -n "$current_user"; or set current_user (id -un)
        if test "$needs_elevation" = true; and not dseditgroup -o checkmember -m "$current_user" admin >/dev/null 2>&1
            "$privileges_cli" --add; or return $status
        end
    end
    command sudo $argv
end
