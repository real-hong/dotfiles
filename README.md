# Dotfiles

My development environment, with [configuration files](#configuration-files) and a [tool list](#tools) grouped by task.

## Configuration files

| Component | Files |
| --- | --- |
| kitty | [kitty.conf](kitty/kitty.conf) |
| tmux | [tmux.conf](tmux/tmux.conf) |
| fish | [config.fish](fish/config.fish) |
| Neovim | [init.lua](nvim/init.lua), [Plugins and key bindings](nvim/README.md), [LSP settings](nvim/lua/plugins/lsp.lua) |
| Xray | [config.json](xray/config.json) |
| Antigravity CLI | [statusline.py](antigravity/statusline.py) |

## Tools

### Terminal and shell

| Task | Tools |
| --- | --- |
| Terminal emulator | [kitty](https://sw.kovidgoyal.net/kitty) |
| Terminal multiplexer | [tmux](https://github.com/tmux/tmux) |
| Interactive shell | [fish](https://fishshell.com) |
| Shell prompt | [Starship](https://github.com/starship/starship) |
| Command history (`history`) | [Atuin](https://github.com/atuinsh/atuin) |
| Directory navigation (`cd`) | [zoxide](https://github.com/ajeetdsouza/zoxide) |

### Editing and debugging

| Task | Tools |
| --- | --- |
| Code editing | [Neovim](https://neovim.io/) |
| Debugging | [CGDB](https://cgdb.github.io), [Pwndbg](https://github.com/pwndbg/pwndbg) |
| Git diff highlighting | [delta](https://github.com/dandavison/delta) |
| Line counting (`cloc`) | [scc](https://github.com/boyter/scc) |
| Hex viewing | [hexyl](https://github.com/sharkdp/hexyl) |

### Python

| Task | Tools |
| --- | --- |
| Package and environment management | [uv](https://docs.astral.sh/uv) |
| Linting and formatting | [Ruff](https://docs.astral.sh/ruff) |
| Type checking and language servers | [Pyrefly](https://pyrefly.org/), [ty](https://docs.astral.sh/ty) |

### Files and search

| Task | Tools |
| --- | --- |
| File management (`ranger`) | [Yazi](https://github.com/sxyazi/yazi) |
| Directory listing (`ls`) | [eza](https://github.com/eza-community/eza) |
| File viewing (`cat`) | [bat](https://github.com/sharkdp/bat) |
| Terminal pager (`less`) | [ov](https://github.com/noborus/ov) |
| File search (`find`) | [fd](https://github.com/sharkdp/fd) |
| Text search (`grep`) | [ripgrep](https://github.com/BurntSushi/ripgrep) |
| Fuzzy matching | [fzf](https://github.com/junegunn/fzf) |
| PDF reading | [Zathura](https://pwmt.org/projects/zathura), [Sioyek](https://sioyek.info) |

### System and network

| Task | Tools |
| --- | --- |
| Process listing (`ps`) | [procs](https://github.com/dalance/procs) |
| System monitoring (`top`) | [btop](https://github.com/aristocratos/btop), [htop](https://github.com/htop-dev/htop) |
| GPU monitoring | [NVTOP](https://github.com/Syllo/nvtop) |
| Directory sizes (`du`) | [dust](https://github.com/bootandy/dust), [gdu](https://github.com/dundee/gdu) |
| Filesystem usage (`df`) | [dysk](https://github.com/Canop/dysk) |
| Proxy | [Xray](https://github.com/XTLS/Xray-core), [mihomo](https://github.com/MetaCubeX/mihomo) |
