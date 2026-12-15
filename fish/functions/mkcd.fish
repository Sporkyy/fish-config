function mkcd --description 'Make a directory and cd into it'
    if test (count $argv) -ne 1; or test -z "$argv[1]"
        echo 'Usage: mkcd <directory>' >&2
        return 2
    end
    mkdir -p -- "$argv[1]" && cd -- "$argv[1]"
end
