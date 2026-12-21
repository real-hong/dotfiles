-- Leader keys must be set before lazy.nvim loads
vim.g.mapleader = ' '
vim.g.maplocalleader = '\\'

-- https://neovim.io/doc/user/options.html
vim.o.number = true
vim.o.termguicolors = true
vim.o.laststatus = 2
vim.o.showtabline = 2
vim.o.cursorline = true
vim.o.pumheight = 20
vim.o.showmode = false
vim.o.colorcolumn = '100'
vim.o.wrap = true

vim.o.clipboard = 'unnamedplus'

vim.o.ignorecase = true
vim.o.smartcase = true

vim.o.expandtab = true
vim.o.shiftwidth = 2
vim.o.tabstop = 2
vim.o.smartindent = true

vim.o.backup = false
vim.o.writebackup = false
vim.o.swapfile = false

vim.opt.list = true
vim.opt.listchars:append('space:⋅')

vim.g.netrw_banner = 0
vim.g.netrw_liststyle = 3
vim.g.netrw_winsize = -30
