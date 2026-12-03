function php-cs-fixer --description 'Run php-cs-fixer under PHP 8.5 to match Lando/Pantheon'
    # Prefer Homebrew's PHP 8.5 executable because the formula's unversioned
    # shebang may select a newer PHP. Fall back to the installed command on
    # systems without that Homebrew layout.
    set -l php_prefix
    set -l fixer_prefix
    if set -q HOMEBREW_PREFIX; and test -d "$HOMEBREW_PREFIX/opt"
        set php_prefix "$HOMEBREW_PREFIX/opt/php@8.5"
        set fixer_prefix "$HOMEBREW_PREFIX/opt/php-cs-fixer"
    else if type -q brew
        set php_prefix (brew --prefix php@8.5 2>/dev/null)
        set fixer_prefix (brew --prefix php-cs-fixer 2>/dev/null)
    end

    if test -n "$php_prefix"; and test -n "$fixer_prefix"
        set -l php_bin "$php_prefix/bin/php"
        if test -x "$php_bin"; and test -d "$fixer_prefix"
            set -l phar (find -H "$fixer_prefix" -maxdepth 3 -name '*.phar' 2>/dev/null | head -n 1)
            if test -n "$phar"
                "$php_bin" "$phar" $argv
                return $status
            end
        end
    end

    command php-cs-fixer $argv
end
