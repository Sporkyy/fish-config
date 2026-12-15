# The following lines were added by Docker Desktop to add commands to your PATH.
# Docker Desktop is macOS/Windows-only; CachyOS installs docker via pacman
# with no equivalent ~/.docker/bin shim.
if test (uname) = Darwin; and test -d "$HOME/.docker/bin"
    fish_add_path --global --path --append "$HOME/.docker/bin"
end
# End of Docker Desktop section.

# ~/.config/fish/config.fish
# Interactive-shell setup for abbreviations and terminal integrations.
# Environment and login-shell setup live in conf.d/00-env.fish and
# conf.d/10-login.fish.

if status is-interactive

    # MARK: OS detection (macOS vs Linux, for cross-platform sections below)
    set -l os (uname)

    # MARK: Colors!
    set -gx CLICOLOR 1
    if test "$TERM" != dumb; and test "$TERM_PROGRAM" != Apple_Terminal
        set -gx COLORTERM truecolor
    end

    # MARK: Agent/Copilot sessions
    # Automated terminals get a minimal prompt instead of tide: the Nerd Font
    # glyphs and multi-line frame render as garbage in captured output, and
    # the welcome banner is pure noise there.
    set -l agent_session false
    for agent_var in COPILOT CLAUDECODE CURSOR_AGENT ANTIGRAVITY_AGENT
        if set -q $agent_var; and string match -qir '^(1|true|yes|on)$' -- "$$agent_var"
            set agent_session true
            break
        end
    end

    if test "$agent_session" = true
        function fish_prompt
            echo -n (prompt_pwd)'$ '
        end
    end

    # MARK: Welcome message (macchina)
    # Suppress Fish's default greeting on fresh clones and print the host
    # banner once per top-level terminal session via fish_greeting (covers
    # login shells on macOS and non-login desktop terminals on Linux, while
    # skipping reload, exec fish, nested subshells, VS Code, and agent terms).
    set -g fish_greeting
    function fish_greeting --inherit-variable os --inherit-variable agent_session
        if test "$agent_session" = true; or test "$TERM" = dumb; or test "$TERM_PROGRAM" = vscode
            return
        end
        if set -q __fish_banner_shown
            return
        end
        set -gx __fish_banner_shown 1
        if type -q macchina
            macchina
        else if test "$os" = Linux; and test -r /usr/share/cachyos-fish-config/cachyos-config.fish; and type -q fastfetch
            fastfetch
        end
    end

    # MARK: Abbreviations
    # abbr expands to the real command in your history, unlike alias.

    # Use MacPorts or Homebrew bash instead of macOS system bash, in PATH order
    if test "$os" = Darwin
        for bash_bin in /opt/local/bin/bash /opt/homebrew/bin/bash /usr/local/bin/bash
            if test -x "$bash_bin"
                abbr -a bash "$bash_bin"
                break
            end
        end
    end

    # Directory Navigation
    abbr -a .. 'cd ..'
    abbr -a ... 'cd ../..'
    abbr -a .... 'cd ../../..'
    abbr -a ..... 'cd ../../../..'
    abbr -a ...... 'cd ../../../../..'
    abbr -a ....... 'cd ../../../../../..'
    abbr -a ........ 'cd ../../../../../../..'

    # File Listing (eza with fallback to macOS ls)
    if type -q eza
        abbr -a ls 'eza --icons --group-directories-first'
        abbr -a la 'eza -a --icons --group-directories-first'
        abbr -a ll 'eza -l --icons --group-directories-first --git'
        abbr -a lal 'eza -la --icons --group-directories-first --git'
        abbr -a lla 'eza -la --icons --group-directories-first --git'
        abbr -a lt 'eza -T --icons --group-directories-first --level=2'
        abbr -a lta 'eza -T -a --icons --group-directories-first --level=2'
        abbr -a lsize 'eza -la --icons --sort=size --reverse'
    else
        if test "$os" = Darwin
            # BSD ls: -G enables color
            abbr -a ls 'ls -G'
            abbr -a la 'ls -AG'
            abbr -a ll 'ls -lhG'
            abbr -a lal 'ls -AlhG'
            abbr -a lla 'ls -AlhG'
            abbr -a lsize 'ls -AlhSG'
        else
            # GNU ls: --color=auto enables color
            abbr -a ls 'ls --color=auto'
            abbr -a la 'ls -A --color=auto'
            abbr -a ll 'ls -lh --color=auto'
            abbr -a lal 'ls -Alh --color=auto'
            abbr -a lla 'ls -Alh --color=auto'
            abbr -a lsize 'ls -AlhS --color=auto'
        end
        if type -q tree
            abbr -a lt 'tree -C -L 2'
            abbr -a lta 'tree -a -C -L 2'
        else
            abbr -a lt "find . -maxdepth 2 -not -path '*/.*'"
            abbr -a lta 'find . -maxdepth 2'
        end
    end

    # bat - cat with syntax highlighting and git integration
    if type -q bat
        abbr -a cat 'bat --paging=never'
        abbr -a catt 'bat --paging=always'
        abbr -a bathelp 'bat --list-themes'
        if not set -q MANPAGER; and command -q col
            set -gx MANROFFOPT -c
            set -gx MANPAGER "sh -c 'col -bx | bat -l man -p'"
        end
    end

    # ripgrep - faster grep with better defaults
    if type -q rg
        abbr -a rg 'rg --smart-case'
        abbr -a rgf 'rg --files-with-matches'
        abbr -a rgi 'rg --ignore-case'
    end

    # tldr - simplified man pages
    if type -q tldr
        abbr -a help tldr
    end

    # fd - faster, user-friendly find alternative
    if type -q fd
        abbr -a fnd fd
        abbr -a fdf 'fd --type f'
        abbr -a fdd 'fd --type d'
    end

    # dust - more intuitive du with tree view
    if type -q dust
        abbr -a du dust
        abbr -a dud 'dust -d 1'
    else
        abbr -a du 'du -h'
        abbr -a duh --set-cursor 'du -h -d 1 % | sort -h'
    end

    # duf - better df with colorful output
    if type -q duf
        abbr -a df duf
    else
        abbr -a df 'df -h'
    end

    # procs - modern ps replacement
    if type -q procs
        abbr -a ps procs
        abbr -a pst 'procs --tree'
        abbr -a psw 'procs --watch'
    end

    # bottom - better top/htop
    if type -q btm
        abbr -a top btm
        abbr -a htop btm
    end

    # sd - simpler sed alternative
    if type -q sd
        abbr -a sdr sd
    end

    # delta - beautiful git diff viewer (configured in ~/.gitconfig; this is for manual use)
    if type -q delta
        abbr -a diff delta
    end

    # Additional useful tools
    if type -q jq
        abbr -a jqp --set-cursor 'jq -C % | less -R'
    end
    if type -q shellcheck
        abbr -a sc shellcheck
    end
    if type -q hyperfine
        abbr -a bench hyperfine
    end
    if type -q tokei
        abbr -a loc tokei
    end

    # File Operations
    abbr -a mkdir 'mkdir -p'
    abbr -a cp 'cp -i'
    abbr -a mv 'mv -i'
    abbr -a rm 'rm -i'
    abbr -a rmdp 'rmdir -p'

    # Search fallback
    abbr -a grep 'grep --color=auto'
    if not type -q fd
        abbr -a ff 'find . -name'
    end

    # Network & Web
    abbr -a myip 'curl -s ifconfig.me'
    if test "$os" = Darwin
        abbr -a localip 'ipconfig getifaddr (route -n get default 2>/dev/null | awk "/interface:/{print \$2}")'
        abbr -a flushdns 'sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder'
    else
        abbr -a localip "ip -4 addr show scope global | awk '/inet/{print \$2}' | cut -d/ -f1 | head -n1"
        # No flushdns abbr on Linux: the right command depends on the
        # resolver in use (systemd-resolved vs nscd vs dnsmasq, etc).
    end
    abbr -a serve 'python3 -m http.server 8000'

    # File & Directory
    if test "$os" = Darwin
        abbr -a o 'open .'
    else
        abbr -a o 'xdg-open .'
    end
    abbr -a path 'string join \n -- $PATH'
    abbr -a take mkcd

    # Fish config shortcuts
    abbr -a reload 'source "$__fish_config_dir/config.fish"'
    set -l fish_config_source (status filename)
    if test "$fish_config_source" = "$__fish_config_dir/config.fish"
        abbr -a fishconfig 'code "$__fish_config_dir/config.fish"'
    else
        abbr -a fishconfig 'code '(string escape -- "$fish_config_source")
    end

    # Git Shortcuts
    abbr -a g git
    abbr -a gs 'git status'
    abbr -a ga 'git add'
    abbr -a gaa 'git add --all'
    abbr -a gc 'git commit'
    abbr -a gcm 'git commit -m'
    abbr -a gp 'git push'
    abbr -a gl 'git pull'
    abbr -a gd 'git diff'
    abbr -a gsw 'git switch'
    abbr -a grs 'git restore'
    abbr -a gb 'git branch'
    abbr -a glog 'git log --oneline --graph --decorate -10'
    abbr -a glgg 'git log --graph --max-count=5'
    abbr -a glgga 'git log --graph --decorate --all'

    # git-absorb - automatically fixup commits
    if type -q git-absorb
        abbr -a gabs 'git absorb'
        abbr -a gabsr 'git absorb --and-rebase'
    end

    # Homebrew (macOS by default; also works if the user has Linuxbrew installed)
    if type -q brew
        abbr -a brewinfo 'set -l leaves (brew leaves); if test (count $leaves) -gt 0; brew desc --eval-all $leaves; end'
    end

    # MacPorts (macOS; alternative to Homebrew, e.g. on Intel Macs)
    if type -q port
        abbr -a portup 'sudo port selfupdate && sudo port upgrade outdated'
        abbr -a portinfo 'port installed requested'
    end

    # Docker
    abbr -a d docker
    abbr -a dc 'docker compose'
    abbr -a dps 'docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"'
    abbr -a dstopall 'set -l ids (docker ps -q); if test (count $ids) -gt 0; docker stop $ids; end'
    abbr -a dprune 'docker system prune -af'

    # Python shortcuts
    abbr -a py python3
    abbr -a pip pip3

    # MARK: Tide prompt
    # Installed via Fisher on Macs or the fish-tide package on CachyOS. Run
    # `tide configure` to redo the wizard.
    # Package upgrades don't emit Fisher's update event, so run Tide's own
    # upgrade handler (e.g. v7's git/jj to vcs migration) once per installed
    # version before the prompt loads. Repeating it after Fisher is harmless.
    if functions -q tide
        set -l tide_version (tide --version)
        if test "$tide_version" != "$_tide_config_version"
            emit _tide_init_update
            set -U _tide_config_version $tide_version
        end
        # Restore Quoin colors after pulling changes or reinstalling Tide.
        if test -r "$__fish_config_dir/tide-colors.fish"
            source "$__fish_config_dir/tide-colors.fish"
        end
    end

    # MARK: Autosuggestions
    # Italic to set suggestions apart from typed text, since Quoin's bright
    # black is now readable; no --theme option, so theme changes leave it alone
    set -g fish_color_autosuggestion brblack --italics

    # MARK: iTerm2 Shell Integration
    if test "$TERM_PROGRAM" = "iTerm.app"; and test -f "$HOME/.iterm2_shell_integration.fish"
        source "$HOME/.iterm2_shell_integration.fish"
    end

    # MARK: VSCode Shell Integration
    if test "$TERM_PROGRAM" = vscode; and not set -q VSCODE_SHELL_INTEGRATION
        set -l vscode_shell_integration
        set -l vscode_shell_integration_candidates
        if test "$os" = Darwin
            set vscode_shell_integration_candidates \
                "$HOME/Applications/Visual Studio Code.app/Contents/Resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish" \
                "$HOME/Applications/Visual Studio Code - Insiders.app/Contents/Resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish" \
                "/Applications/Visual Studio Code.app/Contents/Resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish" \
                "/Applications/Visual Studio Code - Insiders.app/Contents/Resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish"
        else
            # Common Linux package locations, including Arch packages.
            set vscode_shell_integration_candidates \
                "/usr/share/code/resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish" \
                "/usr/share/code-insiders/resources/app/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish" \
                "/usr/lib/code/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish" \
                "/usr/lib/code-insiders/out/vs/workbench/contrib/terminal/common/scripts/shellIntegration.fish"
        end

        for vscode_shell_integration in $vscode_shell_integration_candidates
            if test -f "$vscode_shell_integration"
                break
            end
        end
        # Hardcoded paths are the fast path (no Electron launch). Fall back to
        # the official locator for Flatpak/AppImage/non-standard installs.
        if not test -f "$vscode_shell_integration"; and command -q code
            set vscode_shell_integration (code --locate-shell-integration-path fish 2>/dev/null)
        end
        test -f "$vscode_shell_integration"; and source "$vscode_shell_integration"
    end

    # MARK: Zoxide (smarter cd)
    # Use `z <dir>` to jump to frequently visited directories and `zi` to pick
    # interactively.
    if type -q zoxide
        zoxide init fish | source
    end

    # MARK: fzf (fuzzy finder)
    # Ctrl+T find files, Ctrl+R search history, Alt+C cd into a directory.
    if type -q fzf
        fzf --fish | source
        # Back fzf with fd when available: respects .gitignore and is faster
        # than the default find-based walker.
        if type -q fd
            set -gx FZF_DEFAULT_COMMAND 'fd --type f --hidden --follow --exclude .git'
            set -gx FZF_CTRL_T_COMMAND $FZF_DEFAULT_COMMAND
            set -gx FZF_ALT_C_COMMAND 'fd --type d --hidden --follow --exclude .git'
        end
    end

    # MARK: Config reload hook
    # `set _reload_config 1` from anywhere re-sources this file, which is how
    # editors/scripts can pick up config changes without restarting the shell.
    function reload-config --on-variable _reload_config
        source "$__fish_config_dir/config.fish"
    end

    # MARK: RVM
    # RVM has no official fish support. If you need Ruby version switching,
    # use rbenv/chruby/asdf (all have first-class fish integration) instead
    # of trying to source RVM's bash script here.

end

# Machine-local overrides that must run after all conf.d scripts and
# interactive settings above (conf.d/99-local.fish runs earlier).
if test -r "$__fish_config_dir/local.fish"
    source "$__fish_config_dir/local.fish"
end
