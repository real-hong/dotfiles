return {
  {
    'kylechui/nvim-surround',
    version = '^4.0.0',
    event = 'VeryLazy',
    opts = {},
  },

  {
    'ibhagwan/fzf-lua',
    event = 'VeryLazy',
    cmd = 'FzfLua',
    opts = function()
      local cpus = #((vim.uv or vim.loop).cpu_info() or {})
      -- Cap fd at 24 threads to avoid Linux VFS spinlock contention; unleash all threads for rg
      local fd_threads = math.max(1, math.min(cpus > 0 and cpus or 8, 24))
      local rg_threads = math.max(1, cpus > 0 and cpus or 8)

      return {
        'max-perf',
        ui_select = {},
        files = {
          fd_opts = string.format(
            '--threads=%d --color=never --type f --type l --exclude .git --exclude .jj',
            fd_threads
          ),
          rg_opts = string.format(
            '--threads=%d --color=never --files -g "!.git" -g "!.jj"',
            rg_threads
          ),
        },
        grep = {
          rg_opts = string.format(
            '--threads=%d --color=never --column --line-number --no-heading --smart-case --max-columns=4096 -e',
            rg_threads
          ),
        },
      }
    end,
    keys = {
      -- find
      {
        '<leader>fb',
        function()
          require('fzf-lua').buffers()
        end,
        desc = 'Buffers',
      },
      {
        '<leader>ff',
        function()
          require('fzf-lua').files()
        end,
        desc = 'Find Files',
      },
      {
        '<leader>fg',
        function()
          require('fzf-lua').live_grep_native()
        end,
        desc = 'Grep',
      },
      {
        '<leader>fh',
        function()
          require('fzf-lua').helptags()
        end,
        desc = 'Help Pages',
      },
      {
        '<leader>fk',
        function()
          require('fzf-lua').keymaps()
        end,
        desc = 'Keymaps',
      },
      {
        '<leader>fo',
        function()
          require('fzf-lua').oldfiles()
        end,
        desc = 'Recent Files',
      },
      {
        '<leader>fr',
        function()
          require('fzf-lua').resume()
        end,
        desc = 'Resume Find',
      },
      {
        '<leader>fs',
        function()
          require('fzf-lua').lsp_document_symbols()
        end,
        desc = 'Document Symbols',
      },
    },
  },

  {
    'lewis6991/gitsigns.nvim',
    event = { 'BufReadPre', 'BufNewFile' },
    cmd = 'Gitsigns',
    opts = {
      preview_config = {
        border = 'single',
      },
      on_attach = function(bufnr)
        local gitsigns = require('gitsigns')

        local function map(mode, l, r, desc)
          vim.keymap.set(mode, l, r, { buffer = bufnr, desc = desc })
        end

        -- Navigation
        map('n', ']c', function()
          if vim.wo.diff then
            vim.cmd.normal({ vim.v.count1 .. ']c', bang = true })
          else
            gitsigns.nav_hunk('next')
          end
        end, 'Next hunk')

        map('n', '[c', function()
          if vim.wo.diff then
            vim.cmd.normal({ vim.v.count1 .. '[c', bang = true })
          else
            gitsigns.nav_hunk('prev')
          end
        end, 'Previous hunk')

        -- Actions
        map('n', '<leader>hs', gitsigns.stage_hunk, 'Stage hunk')
        map('n', '<leader>hr', gitsigns.reset_hunk, 'Reset hunk')

        map('x', '<leader>hs', function()
          gitsigns.stage_hunk({ vim.fn.line('.'), vim.fn.line('v') })
        end, 'Stage hunk')

        map('x', '<leader>hr', function()
          gitsigns.reset_hunk({ vim.fn.line('.'), vim.fn.line('v') })
        end, 'Reset hunk')

        map('n', '<leader>hS', gitsigns.stage_buffer, 'Stage buffer')
        map('n', '<leader>hR', gitsigns.reset_buffer, 'Reset buffer')
        map('n', '<leader>hp', gitsigns.preview_hunk, 'Preview hunk')
        map('n', '<leader>hi', gitsigns.preview_hunk_inline, 'Preview hunk inline')

        map('n', '<leader>hb', function()
          gitsigns.blame_line({ full = true })
        end, 'Blame line')

        map('n', '<leader>hd', gitsigns.diffthis, 'Diff against index')

        map('n', '<leader>hD', function()
          gitsigns.diffthis('~')
        end, 'Diff against last commit')

        map('n', '<leader>hQ', function()
          gitsigns.setqflist('all')
        end, 'All hunks to quickfix')
        map('n', '<leader>hq', gitsigns.setqflist, 'Buffer hunks to quickfix')

        -- Toggles
        map('n', '<leader>tb', gitsigns.toggle_current_line_blame, 'Toggle line blame')
        map('n', '<leader>tw', gitsigns.toggle_word_diff, 'Toggle word diff')

        -- Text object
        map({ 'o', 'x' }, 'ih', gitsigns.select_hunk, 'Select hunk')
      end,
    },
  },

  {
    'folke/flash.nvim',
    event = 'VeryLazy',
    ---@type Flash.Config
    opts = {},
    keys = {
      {
        's',
        mode = { 'n', 'x', 'o' },
        function()
          require('flash').jump()
        end,
        desc = 'Flash',
      },
      {
        'S',
        -- visual-mode S is left to nvim-surround
        mode = { 'n', 'o' },
        function()
          require('flash').treesitter()
        end,
        desc = 'Flash Treesitter',
      },
      {
        'r',
        mode = 'o',
        function()
          require('flash').remote()
        end,
        desc = 'Remote Flash',
      },
      {
        'R',
        mode = { 'o', 'x' },
        function()
          require('flash').treesitter_search()
        end,
        desc = 'Treesitter Search',
      },
      {
        '<c-s>',
        mode = { 'c' },
        function()
          require('flash').toggle()
        end,
        desc = 'Toggle Flash Search',
      },
    },
  },

  {
    'saghen/blink.pairs',
    dependencies = {
      'saghen/blink.lib',
    },
    build = function()
      require('blink.pairs').build():pwait(60000)
    end,
    ---@module 'blink.pairs'
    ---@type blink.pairs.Config
    opts = {},
  },

  {
    'MeanderingProgrammer/render-markdown.nvim',
    ft = { 'markdown' },
    dependencies = {
      'nvim-treesitter/nvim-treesitter',
      'nvim-mini/mini.icons',
    },
    opts = {
      -- needs utftex / latex2text, which are not installed
      latex = { enabled = false },
    },
  },
}
