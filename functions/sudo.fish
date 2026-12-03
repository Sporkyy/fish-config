function sudo --description 'Elevate via Privileges.app when installed before running sudo'
    set -l privileges_cli /Applications/Privileges.app/Contents/MacOS/PrivilegesCLI
    if test -x "$privileges_cli"
        set -l needs_elevation true
        switch "$argv[1]"
            case -h --help -V --version -k -K --reset-timestamp --remove-timestamp
                set needs_elevation false
        end
        if test "$needs_elevation" = true; and not dseditgroup -o checkmember -m "$USER" admin >/dev/null 2>&1
            "$privileges_cli" --add; or return $status
        end
    end
    command sudo $argv
end
