# Restore Fish's built-in fish_title so vendor prompt packages (such as
# fish-pure-prompt on CachyOS) do not override window titles or rely on
# uninitialized Pure variables.
if status list-files functions/fish_title.fish >/dev/null 2>&1
    status get-file functions/fish_title.fish | source
else if test -r "$__fish_data_dir/functions/fish_title.fish"
    source "$__fish_data_dir/functions/fish_title.fish"
else
    function fish_title
        set -l ssh
        set -q SSH_TTY; and set ssh "["(prompt_hostname | string sub -l 10 | string collect)"]"
        if set -q argv[1]
            echo -- $ssh (string sub -l 20 -- $argv[1]) (prompt_pwd)
        else
            set -l command (status current-command)
            test "$command" = fish; and set command
            echo -- $ssh (string sub -l 20 -- $command) (prompt_pwd)
        end
    end
end
