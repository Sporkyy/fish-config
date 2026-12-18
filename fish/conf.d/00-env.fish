# ~/.config/fish/conf.d/00-env.fish
# Environment variables loaded for every fish invocation, interactive or not.
# Keep this file minimal so non-interactive commands remain lightweight.

# MARK: ARCHFLAGS
# Match the host architecture. These dotfiles are shared across Intel and
# Apple Silicon Macs, so a hardcoded -arch breaks native extension builds
# (pip, gem) on whichever machine it does not match.
set -l os (uname)
if test "$os" = Darwin
    switch (uname -m)
        case arm64
            set -gx ARCHFLAGS '-arch arm64'
        case x86_64
            set -gx ARCHFLAGS '-arch x86_64'
    end
end

# MARK: Tool paths
# Rebuild the same priority in login, non-login, and nested shells without
# saving machine paths to universal fish_user_paths on every startup.
set -l prefixes
switch "$os"
    case Darwin
        set prefixes /opt/local /opt/homebrew /usr/local
    case Linux
        set prefixes /home/linuxbrew/.linuxbrew /usr/local
end
set -l preferred "$HOME/.local/bin" "$HOME/.cargo/bin" \
    "$HOME/.cache/lm-studio/bin" "$HOME/.lando/bin" "$HOME/.photon/bin"
if test "$os" = Darwin
    set -a preferred "$HOME/.docker/bin"
    for vscode_app in "$HOME/Applications/Visual Studio Code.app" "/Applications/Visual Studio Code.app"
        if test -d "$vscode_app/Contents/Resources/app/bin"
            set -a preferred "$vscode_app/Contents/Resources/app/bin"
            break
        end
    end
end
for prefix in $prefixes
    set -a preferred $prefix/bin $prefix/sbin
end
set -l system_dirs /System/Cryptexes/App/usr/bin /usr/bin /bin /usr/sbin /sbin
set -l leading
set -l trailing
set -l seen_system false
for dir in $PATH
    # Normalize trailing slashes so inherited entries do not duplicate ours.
    set dir (string replace -r '([^/])/+$' '$1' -- "$dir")
    if contains -- "$dir" $system_dirs
        set seen_system true
    end
    if contains -- "$dir" $preferred
        continue
    end
    if test "$seen_system" = false; and test -n "$dir"
        if not contains -- "$dir" $leading
            set -a leading "$dir"
        end
    else if not contains -- "$dir" $leading; and not contains -- "$dir" $trailing
        set -a trailing "$dir"
    end
end
set -l ordered $leading
for dir in $preferred
    if test -d "$dir"; and not contains -- "$dir" $ordered
        set -a ordered "$dir"
    end
end
for dir in $trailing
    if not contains -- "$dir" $ordered
        set -a ordered "$dir"
    end
end
set -gx PATH $ordered

# MARK: Homebrew & ImageMagick (non-login fallback without spawning `brew`)
if not set -q HOMEBREW_PREFIX
    set -l brew_bin (command -s brew 2>/dev/null)
    if test -z "$brew_bin"
        for candidate in /opt/homebrew/bin/brew /usr/local/bin/brew /home/linuxbrew/.linuxbrew/bin/brew
            if test -x $candidate
                set brew_bin $candidate
                break
            end
        end
    end
    if test -x "$brew_bin"
        set -l brew_prefix (string replace -r '/bin/brew$' '' -- "$brew_bin")
        set -gx HOMEBREW_PREFIX "$brew_prefix"
        set -q HOMEBREW_CELLAR; or set -gx HOMEBREW_CELLAR "$brew_prefix/Cellar"
        if not set -q HOMEBREW_REPOSITORY
            if test -d "$brew_prefix/Homebrew"
                set -gx HOMEBREW_REPOSITORY "$brew_prefix/Homebrew"
            else
                set -gx HOMEBREW_REPOSITORY "$brew_prefix"
            end
        end
    end
end

if set -q HOMEBREW_PREFIX; and test -d "$HOMEBREW_PREFIX/opt/imagemagick"
    set -gx MAGICK_HOME "$HOMEBREW_PREFIX/opt/imagemagick"
    if test -d "$MAGICK_HOME/bin"; and not contains -- "$MAGICK_HOME/bin" $PATH
        set -gx PATH $PATH "$MAGICK_HOME/bin"
    end
end

# An empty MANPATH entry keeps the system's default manual search paths.
if test "$os" = Darwin; and test -d /opt/local/share/man
    set -l man_entries /opt/local/share/man
    if set -q HOMEBREW_PREFIX; and test -d "$HOMEBREW_PREFIX/share/man"
        set -a man_entries "$HOMEBREW_PREFIX/share/man"
    end
    for entry in $MANPATH
        if not contains -- "$entry" $man_entries
            set -a man_entries "$entry"
        end
    end
    if not contains -- '' $man_entries
        set -a man_entries ''
    end
    set -gx MANPATH $man_entries
end

# Docker completions are also needed by interactive non-login shells.
if test "$os" = Darwin; and test -d "$HOME/.docker/completions"
    if not contains -- "$HOME/.docker/completions" $fish_complete_path
        set -ga fish_complete_path "$HOME/.docker/completions"
    end
end
