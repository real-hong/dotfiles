return {
  {
    'nvim-lualine/lualine.nvim',
    opts = {
      options = {
        icons_enabled = false,
        theme = 'auto',
        component_separators = {
          left = '>',
          right = '<',
        },
        section_separators = {
          left = '>>',
          right = '<<',
        },
        always_show_tabline = false,
        globalstatus = false,
      },
    },
  },

  {
    'akinsho/bufferline.nvim',
    version = '*',
    opts = {
      options = {
        numbers = 'ordinal',
        -- Snacks.bufdelete asks before dropping unsaved changes and keeps the window layout
        close_command = function(bufnr)
          Snacks.bufdelete(bufnr)
        end,
        right_mouse_command = function(bufnr)
          Snacks.bufdelete(bufnr)
        end,
        indicator = {
          icon = '*',
          style = 'icon',
        },
        buffer_close_icon = '[x]',
        modified_icon = 'M',
        close_icon = '[X]',
        left_trunc_marker = '<',
        right_trunc_marker = '>',
        diagnostics = 'nvim_lsp',
        color_icons = false,
        show_buffer_icons = false,
        show_buffer_close_icons = false,
        show_close_icon = false,
        separator_style = 'thick',
      },
    },
  },

  {
    'nvim-tree/nvim-web-devicons',
    lazy = true,
  },

  {
    'EdenEast/nightfox.nvim',
    lazy = false,
    priority = 1000, -- make sure to load this before all the other start plugins
    opts = {},
    config = function(_, opts)
      require('nightfox').setup(opts)

      -- setup must be called before loading
      vim.cmd('colorscheme carbonfox')
    end,
  },
}
