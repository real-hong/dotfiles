local map = vim.keymap.set

local function is_edit_buf(buf)
  return vim.bo[buf].buftype == '' and vim.bo[buf].filetype ~= 'netrw'
end

-- Switch to an ordinary editing window first if focused in a sidebar/special window (e.g. netrw)
local function focus_edit_win()
  if is_edit_buf(0) then
    return true
  end
  local alt = vim.fn.win_getid(vim.fn.winnr('#'))
  if alt ~= 0 and vim.api.nvim_win_is_valid(alt) and is_edit_buf(vim.api.nvim_win_get_buf(alt)) then
    vim.api.nvim_set_current_win(alt)
    return true
  end
  for _, win in ipairs(vim.api.nvim_tabpage_list_wins(0)) do
    if
      vim.api.nvim_win_get_config(win).relative == ''
      and is_edit_buf(vim.api.nvim_win_get_buf(win))
    then
      vim.api.nvim_set_current_win(win)
      return true
    end
  end
  return false
end

-- Delete current buffer without disrupting window layout
local function bufdelete()
  if not focus_edit_win() then
    return
  end
  local buf = vim.api.nvim_get_current_buf()
  if not vim.api.nvim_buf_is_valid(buf) then
    return
  end

  if vim.bo[buf].modified then
    local name = vim.fn.bufname(buf)
    local ok, choice = pcall(
      vim.fn.confirm,
      string.format('Save changes to %q?', name ~= '' and name or '[No Name]'),
      '&Yes\n&No\n&Cancel'
    )
    if not ok or choice == 0 or choice == 3 then
      return
    elseif choice == 1 then
      vim.api.nvim_buf_call(buf, vim.cmd.write)
    end
  end

  local info = vim.tbl_filter(function(b)
    return b.bufnr ~= buf
  end, vim.fn.getbufinfo({ buflisted = 1 }))
  table.sort(info, function(a, b)
    return a.lastused > b.lastused
  end)

  local fallback_buf = info[1] and info[1].bufnr or vim.api.nvim_create_buf(true, false)

  for _, win in ipairs(vim.fn.win_findbuf(buf)) do
    local next_buf = fallback_buf
    vim.api.nvim_win_call(win, function()
      local alt = vim.fn.bufnr('#')
      if alt > 0 and alt ~= buf and vim.bo[alt].buflisted then
        next_buf = alt
      end
    end)
    vim.api.nvim_win_set_buf(win, next_buf)
  end

  if vim.api.nvim_buf_is_valid(buf) then
    local ei = vim.o.eventignore
    vim.o.eventignore = 'DiagnosticChanged'
    pcall(vim.cmd.bdelete, { count = buf, bang = true })
    vim.o.eventignore = ei
  end
end

local function goto_buffer(index)
  local count = 0
  for _, buf in ipairs(vim.api.nvim_list_bufs()) do
    if vim.bo[buf].buflisted then
      count = count + 1
      if count == index then
        if focus_edit_win() then
          vim.api.nvim_set_current_buf(buf)
        end
        return
      end
    end
  end
end

-- Better up/down movement on wrapped lines (keep physical line step in Visual Line mode V)
map({ 'n', 'x' }, 'j', "v:count == 0 && mode(1) !=# 'V' ? 'gj' : 'j'", {
  desc = 'Down',
  expr = true,
  silent = true,
})
map({ 'n', 'x' }, 'k', "v:count == 0 && mode(1) !=# 'V' ? 'gk' : 'k'", {
  desc = 'Up',
  expr = true,
  silent = true,
})

-- tabline / buffers
map('n', '<M-p>', function()
  if focus_edit_win() then
    vim.cmd.bprevious()
  end
end, { desc = 'Previous buffer' })
map('n', '<M-n>', function()
  if focus_edit_win() then
    vim.cmd.bnext()
  end
end, { desc = 'Next buffer' })
map('n', '<M-d>', bufdelete, { desc = 'Delete buffer' })
for i = 1, 9 do
  map('n', '<M-' .. i .. '>', function()
    goto_buffer(i)
  end, { desc = 'Go to buffer ' .. i })
end

-- explorer
map('n', '<M-e>', '<cmd>Lexplore<cr>', { desc = 'Toggle explorer' })
