# Neovim Configurations

This is my Neovim configurations

## Getting started using Lua in Neovim

* [nvim-lua-guide](https://github.com/nanotee/nvim-lua-guide)

## Awesome Neovim

* [awesome-neovim](https://github.com/rockerBOO/awesome-neovim)

## Plugins

* Plugin Manager: [lazy.nvim](https://github.com/folke/lazy.nvim)
* LSP:
  * LSP Configurations: [nvim-lspconfig](https://github.com/neovim/nvim-lspconfig)
  * Diagnostics: [trouble.nvim](https://github.com/folke/trouble.nvim)
* Completion: [blink.cmp](https://github.com/Saghen/blink.cmp)
* Syntax:
  * nvim-treesitter: [nvim-treesitter](https://github.com/nvim-treesitter/nvim-treesitter)
  * nvim-treesitter-textobjects: [nvim-treesitter-textobjects](https://github.com/nvim-treesitter/nvim-treesitter-textobjects)
  * nvim-surround: [nvim-surround](https://github.com/kylechui/nvim-surround)
* Fuzzy Finder: [fzf-lua](https://github.com/ibhagwan/fzf-lua)
* Bars and Lines:
  * Statusline: [lualine.nvim](https://github.com/nvim-lualine/lualine.nvim)
  * Tabline: [mini.tabline](https://github.com/nvim-mini/mini.tabline)
* Icon: [mini.icons](https://github.com/nvim-mini/mini.icons)
* Git: [gitsigns.nvim](https://github.com/lewis6991/gitsigns.nvim)
* Motion: [flash.nvim](https://github.com/folke/flash.nvim)
* Editing Support:
  * blink.pairs: [blink.pairs](https://github.com/saghen/blink.pairs)
  * render-markdown.nvim: [render-markdown.nvim](https://github.com/MeanderingProgrammer/render-markdown.nvim)
* Formatting:
  * Format Runner: [conform.nvim](https://github.com/stevearc/conform.nvim)
* Colorscheme: [nightfox.nvim](https://github.com/EdenEast/nightfox.nvim)

## Key Bindings

`Leader` is `Space`, `LocalLeader` is `\`.

| Key              | Action                                         |
| ---------------- | ---------------------------------------------- |
| Meta + e         | Toggle file explorer                           |
| Meta + f         | Format code (buffer or visual selection)       |
| Meta + n         | Goto next buffer                               |
| Meta + p         | Goto previous buffer                           |
| Meta + 1..9      | Goto buffer 1..9                               |
| Meta + d         | Delete current buffer                          |
| s                | Flash jump (`n`, `x`, `o`)                     |
| S                | Flash Treesitter (`n`, `o`)                    |
| r                | Remote Flash (`o`)                             |
| R                | Flash Treesitter search (`o`, `x`)             |
| Ctrl + S         | Toggle Flash search (`c`) / Signature help (`i`, `s`) |
| gd / Ctrl + ]    | Go to definition                               |
| Ctrl + T         | Go to previous                                 |
| K                | Hover                                          |
| grn              | Rename                                         |
| gra              | Code action                                    |
| grr              | References                                     |
| gri              | Implementation                                 |
| grt              | Type definition                                |
| grx              | Run CodeLens                                   |
| gO               | Document symbols (loclist)                     |
| ]d / [d          | Next / previous diagnostic (with float)        |
| Leader + xx      | Show workspace diagnostics (Trouble)           |
| Leader + xX      | Show buffer diagnostics (Trouble)              |
| Leader + xL      | Location list (Trouble)                        |
| Leader + xQ      | Quickfix list (Trouble)                        |
| Leader + cs      | Symbols (Trouble)                              |
| Leader + cl      | LSP definitions / references (Trouble)         |
| Leader + ff      | Find files                                     |
| Leader + fg      | Live grep                                      |
| Leader + fb      | Buffers                                        |
| Leader + fo      | Recent files                                   |
| Leader + fr      | Resume last search                             |
| Leader + fs      | Document symbols (fzf)                         |
| Leader + fh      | Help pages                                     |
| Leader + fk      | Search keymaps                                 |
| ]c / [c          | Next / previous git hunk                       |
| Leader + hs / hr | Stage / reset git hunk                         |
| Leader + hS / hR | Stage / reset git buffer                       |
| Leader + hp / hi | Preview git hunk (float / inline)              |
| Leader + hb      | Blame current line (full)                      |
| Leader + hd / hD | Diff against index / last commit               |
| Leader + hq / hQ | Buffer / all git hunks to quickfix             |
| Leader + tb      | Toggle current line blame                      |
| Leader + tw      | Toggle word diff                               |
| Leader + ti      | Toggle inlay hints                             |
| af / if          | Select function (outer / inner)                |
| ac / ic          | Select class (outer / inner)                   |
| aa / ia          | Select parameter (outer / inner)               |
| ih               | Select git hunk                                |
| ]m / [m          | Next / previous function start                 |
| ]M / [M          | Next / previous function end                   |
| ]] / [[          | Next / previous class start                    |
| ][ / []          | Next / previous class end                      |
| Leader + sa      | Swap parameter with next                       |
| Leader + sA      | Swap parameter with previous                   |
