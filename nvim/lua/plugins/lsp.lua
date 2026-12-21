-- https://neovim.io/doc/user/diagnostic/
local diagnostic_config = {
  underline = true,
  virtual_text = false,
  virtual_lines = false,
  signs = true,
  update_in_insert = false,
  severity_sort = false,
  jump = {
    on_jump = function(_, bufnr)
      if not vim.api.nvim_buf_is_valid(bufnr) or vim.api.nvim_get_current_buf() ~= bufnr then
        return
      end
      vim.diagnostic.open_float({ bufnr = bufnr, scope = 'cursor', focus = false })
    end,
  },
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

      vim.api.nvim_create_autocmd('LspAttach', {
        group = vim.api.nvim_create_augroup('UserLspAttach', { clear = true }),
        callback = function(ev)
          local client = vim.lsp.get_client_by_id(ev.data.client_id)
          if client and client:supports_method('textDocument/definition', ev.buf) then
            vim.keymap.set('n', 'gd', vim.lsp.buf.definition, {
              buffer = ev.buf,
              desc = 'Go to definition',
            })
          end
        end,
      })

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
        ['<Tab>'] = {
          function(cmp)
            if cmp.get_selected_item() then
              return cmp.select_next()
            end
          end,
          'snippet_forward',
          'select_next',
          'fallback',
        },
        ['<S-Tab>'] = {
          function(cmp)
            if cmp.get_selected_item() then
              return cmp.select_prev()
            end
          end,
          'snippet_backward',
          'select_prev',
          'fallback',
        },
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
        '<M-f>',
        function()
          local mode = vim.api.nvim_get_mode().mode
          local range
          -- conform handles 'v' and 'V' ranges natively, but not visual-block ('\22')
          if mode == '\22' then
            local srow = vim.fn.getpos('v')[2]
            local erow = vim.fn.getpos('.')[2]
            if erow < srow then
              srow, erow = erow, srow
            end
            local end_line = vim.api.nvim_buf_get_lines(0, erow - 1, erow, true)[1] or ''
            range = {
              start = { srow, 0 },
              ['end'] = { erow, #end_line },
            }
          end

          require('conform').format({
            async = true, -- If true the method won't block. Defaults to false. If the buffer is modified before the formatter completes, the formatting will be discarded.
            lsp_format = 'never', -- never use the LSP for formatting (default)
            range = range,
          })

          -- Exit visual mode synchronously after conform captures the selection range
          if mode:find('[vV\22]') then
            vim.api.nvim_feedkeys(
              vim.api.nvim_replace_termcodes('<Esc>', true, false, true),
              'n',
              false
            )
          end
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
        python = function()
          -- ruff_organize_imports does not support range formatting and shifts line numbers
          if vim.fn.mode():find('[vV\22]') then
            return { 'ruff_format' }
          end
          return { 'ruff_organize_imports', 'ruff_format' }
        end,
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
