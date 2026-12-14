# Environment
set -gx EDITOR nvim

# PATH
fish_add_path -g "$HOME/.local/bin"
fish_add_path -g "$HOME/.cargo/bin"
fish_add_path -g "$HOME/go/bin"

status is-interactive; or return 0

# Aliases
alias nv=nvim

# Ubuntu's /usr/sbin/bat is the Bacula console.
if command -q batcat
    alias cat=batcat
else if command -q bat; and not contains -- (command -s bat) /usr/sbin/bat /sbin/bat
    alias cat=bat
end

if command -q eza
    alias ls=eza
    alias ll="eza -lgH"
end

# Proxy
set -l proxy_url http://127.0.0.1:10808
alias run-codex="HTTP_PROXY=$proxy_url HTTPS_PROXY=$proxy_url codex"
alias run-claude="HTTP_PROXY=$proxy_url HTTPS_PROXY=$proxy_url claude"
alias run-agy="HTTP_PROXY=$proxy_url HTTPS_PROXY=$proxy_url agy"

# Shell integrations
command -q starship; and starship init fish | source
command -q zoxide; and zoxide init fish | source
command -q atuin; and atuin init fish | source
