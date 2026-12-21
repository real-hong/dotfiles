local tabline_ordinals

local function tabline_format(buf_id, label)
  if not tabline_ordinals then
    tabline_ordinals = {}
    local idx = 0
    for _, id in ipairs(vim.api.nvim_list_bufs()) do
      if vim.bo[id].buflisted then
        idx = idx + 1
        tabline_ordinals[id] = idx
      end
    end
    vim.schedule(function()
      tabline_ordinals = nil
    end)
  end
  local idx = tabline_ordinals[buf_id]
  if not idx then
    tabline_ordinals = nil
    return tabline_format(buf_id, label)
  end
  return string.format(' %d %s ', idx, label)
end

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
    'nvim-mini/mini.tabline',
    init = function()
      vim.api.nvim_create_autocmd({ 'BufAdd', 'BufDelete', 'BufWipeout', 'OptionSet' }, {
        group = vim.api.nvim_create_augroup('mini_tabline_ordinals', { clear = true }),
        callback = function(ev)
          if ev.event ~= 'OptionSet' or ev.match == 'buflisted' then
            tabline_ordinals = nil
          end
        end,
      })
    end,
    opts = {
      show_icons = false,
      format = tabline_format,
    },
  },

  {
    'nvim-mini/mini.icons',
    lazy = false,
    opts = {},
    init = function()
      package.preload['nvim-web-devicons'] = function()
        require('mini.icons').mock_nvim_web_devicons()
        return package.loaded['nvim-web-devicons']
      end
    end,
  },

  {
    'EdenEast/nightfox.nvim',
    lazy = false,
    priority = 1000, -- make sure to load this before all the other start plugins
    opts = {
      groups = {
        all = {
          BlinkPairsOrange = { fg = 'palette.orange' },
          BlinkPairsPurple = { fg = 'palette.magenta' },
          BlinkPairsBlue = { fg = 'palette.blue' },
        },
      },
    },
    config = function(_, opts)
      require('nightfox').setup(opts)

      -- setup must be called before loading
      vim.cmd('colorscheme carbonfox')
    end,
  },
}
