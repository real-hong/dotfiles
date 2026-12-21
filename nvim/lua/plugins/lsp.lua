-- https://neovim.io/doc/user/diagnostic/
local diagnostic_config = {
  underline = true,
  virtual_text = false,
  virtual_lines = false,
  signs = true,
  update_in_insert = false,
  severity_sort = false,
}

local server_configs = {
  clangd = {
    filetypes = { 'c', 'cpp', 'objc', 'objcpp', 'cuda' },
  },

  -- https://docs.astral.sh/ty/reference/editor-settings/
  ty = {},

  -- https://docs.astral.sh/ruff/editors/setup/#neovim
  ruff = {
    init_options = {
      settings = {
        logLevel = 'error',
      },
    },
    on_attach = function(client)
      client.server_capabilities.hoverProvider = false
    end,
  },

  -- https://rust-analyzer.github.io/book/configuration.html
  rust_analyzer = {
    settings = {
      ['rust-analyzer'] = {
        cargo = {
          features = 'all',
          targetDir = true,
        },
        check = {
          command = 'clippy',
          allTargets = true,
        },
      },
    },
  },
}

return {
  {
    'neovim/nvim-lspconfig',
    config = function()
      vim.diagnostic.config(diagnostic_config)

      for server, opts in pairs(server_configs) do
        vim.lsp.config(server, opts)
      end

      vim.lsp.inlay_hint.enable(true)

      vim.keymap.set('n', '<leader>ti', function()
        vim.lsp.inlay_hint.enable(not vim.lsp.inlay_hint.is_enabled())
      end, { desc = 'Toggle inlay hints' })

      vim.lsp.enable({ 'clangd', 'ty', 'ruff', 'rust_analyzer' })
    end,
  },

  {
    'saghen/blink.cmp',
    dependencies = {
      'saghen/blink.lib',
    },

    build = function()
      require('blink.cmp').build():pwait()
    end,

    opts = {
      keymap = {
        preset = 'enter',
        ['<Tab>'] = { 'select_next', 'snippet_forward', 'fallback' },
        ['<S-Tab>'] = { 'select_prev', 'snippet_backward', 'fallback' },
        -- consume <C-b>/<C-f> at scroll bounds when docs are open so <C-b> does not fall back to blink.pairs wrap
        ['<C-b>'] = {
          'scroll_documentation_up',
          function(cmp)
            return cmp.is_documentation_visible()
          end,
          'fallback',
        },
        ['<C-f>'] = {
          'scroll_documentation_down',
          function(cmp)
            return cmp.is_documentation_visible()
          end,
          'fallback',
        },
      },

      completion = {
        list = {
          selection = {
            preselect = false,
            auto_insert = true,
          },
        },
        documentation = { auto_show = false },
      },

      sources = { default = { 'lsp', 'path', 'buffer' } },

      fuzzy = { implementation = 'rust' },
    },
  },

  {
    'folke/trouble.nvim',
    opts = {}, -- for default options, refer to the configuration section for custom setup.
    cmd = 'Trouble',
    keys = {
      {
        '<leader>xx',
        '<cmd>Trouble diagnostics toggle<cr>',
        desc = 'Diagnostics (Trouble)',
      },
      {
        '<leader>xX',
        '<cmd>Trouble diagnostics toggle filter.buf=0<cr>',
        desc = 'Buffer Diagnostics (Trouble)',
      },
      {
        '<leader>cs',
        '<cmd>Trouble symbols toggle focus=false<cr>',
        desc = 'Symbols (Trouble)',
      },
      {
        '<leader>cl',
        '<cmd>Trouble lsp toggle focus=false win.position=right<cr>',
        desc = 'LSP Definitions / references / ... (Trouble)',
      },
      {
        '<leader>xL',
        '<cmd>Trouble loclist toggle<cr>',
        desc = 'Location List (Trouble)',
      },
      {
        '<leader>xQ',
        '<cmd>Trouble qflist toggle<cr>',
        desc = 'Quickfix List (Trouble)',
      },
    },
  },

  {
    'stevearc/conform.nvim',
    cmd = { 'ConformInfo' },
    keys = {
      {
        '<A-f>',
        function()
          require('conform').format({
            async = true, -- If true the method won't block. Defaults to false. If the buffer is modified before the formatter completes, the formatting will be discarded.
            lsp_format = 'never', -- never use the LSP for formatting (default)
          })
        end,
        mode = { 'n', 'x' },
        desc = 'Format code',
      },
    },
    opts = {
      notify_on_error = true,
      notify_no_formatters = false,

      log_level = vim.log.levels.ERROR,

      formatters_by_ft = {
        c = { 'clang-format' },
        cpp = { 'clang-format' },
        python = { 'ruff_organize_imports', 'ruff_format' },
        lua = { 'stylua' },
        rust = { 'rustfmt' },

        sh = { 'shfmt' },
        bash = { 'shfmt' },
        fish = { 'fish_indent' },

        cmake = { 'cmake_format' },
      },
    },
  },
}
