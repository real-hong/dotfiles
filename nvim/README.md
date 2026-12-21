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
* Fuzzy Finder and File Explorer: [snacks.nvim](https://github.com/folke/snacks.nvim)
* Bars and Lines:
  * Statusline: [lualine.nvim](https://github.com/nvim-lualine/lualine.nvim)
  * Tabline: [bufferline.nvim](https://github.com/akinsho/bufferline.nvim)
* Icon: [nvim-web-devicons](https://github.com/nvim-tree/nvim-web-devicons)
* Git: [gitsigns.nvim](https://github.com/lewis6991/gitsigns.nvim)
* Motion: [flash.nvim](https://github.com/folke/flash.nvim)
* Editing Support:
  * nvim-autopairs: [nvim-autopairs](https://github.com/windwp/nvim-autopairs)
  * render-markdown.nvim: [render-markdown.nvim](https://github.com/MeanderingProgrammer/render-markdown.nvim)
* Formatting:
  * Format Runner: [conform.nvim](https://github.com/stevearc/conform.nvim)
* Colorscheme: [nightfox.nvim](https://github.com/EdenEast/nightfox.nvim)

## Key Bindings

| Key         | Action                                    |
| ----------- | ----------------------------------------- |
| Meta + e    | Toggle Snacks explorer                    |
| Meta + f    | Format code                               |
| Meta + n    | Goto next tab                             |
| Meta + p    | Goto previous tab                         |
| Meta + d    | Close current tab                         |
| Ctrl + ]    | Go to definition                          |
| Ctrl + T    | Go to previous                            |
| K           | Hover                                     |
| grn         | Rename                                    |
| gra         | Code action                               |
| grr         | References                                |
| gri         | Implementation                            |
| Leader + xx | Show all diagnostic messages              |
| Leader + ff | Search files                              |
| Leader + fg | Live grep                                 |
| Leader + fb | Search buffer                             |
| Leader + tb | Blame current line                        |
| Leader + ti | Toggle inlay hints                        |
| af / if     | Select function (outer / inner)           |
| ac / ic     | Select class (outer / inner)              |
| aa / ia     | Select parameter (outer / inner)          |
| ]m / [m     | Next / previous function start            |
| ]M / [M     | Next / previous function end              |
| ]] / [[     | Next / previous class start               |
| ][ / []     | Next / previous class end                 |
| Leader + a  | Swap parameter with next                  |
| Leader + A  | Swap parameter with previous              |
