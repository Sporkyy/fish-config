# ~/.config/fish/conf.d/uv.env.fish (symlinked from fish/conf.d/uv.env.fish)
#
# Sources the environment script written by uv's standalone installer
# (`curl -LsSf https://astral.sh/uv/install.sh | sh`) at ~/.local/bin/env.fish.
#
# Why this file is kept in the shared repo even though 00-env.fish already adds
# ~/.local/bin to PATH:
#   1. Future standalone uv releases may export additional env vars in
#      ~/.local/bin/env.fish beyond PATH; sourcing it picks those up cleanly.
#   2. Tracking and symlinking this filename prevents a standalone uv install
#      or self-update from dropping an unmanaged file into ~/.config/fish/conf.d/.
#   3. It is guarded on readability (`test -r`), so it is a fast no-op on hosts
#      without uv or where uv came from Homebrew, MacPorts, or pacman (none of
#      which create ~/.local/bin/env.fish).
#   4. Load order: 'u' sorts after 00-env.fish (which already puts ~/.local/bin
#      on PATH), so uv's PATH prepend check is harmless when present.

if test -r "$HOME/.local/bin/env.fish"
    source "$HOME/.local/bin/env.fish"
end
