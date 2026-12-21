local map = vim.keymap.set

-- Switch to an ordinary editing window first if focused in a sidebar/special window (e.g. Snacks explorer)
local function focus_edit_win()
  if vim.bo.buftype == '' then
    return true
  end
  local alt = vim.fn.win_getid(vim.fn.winnr('#'))
  if
    alt ~= 0
    and vim.api.nvim_win_is_valid(alt)
    and vim.bo[vim.api.nvim_win_get_buf(alt)].buftype == ''
  then
    vim.api.nvim_set_current_win(alt)
    return true
  end
  for _, win in ipairs(vim.api.nvim_tabpage_list_wins(0)) do
    if
      vim.api.nvim_win_get_config(win).relative == ''
      and vim.bo[vim.api.nvim_win_get_buf(win)].buftype == ''
    then
      vim.api.nvim_set_current_win(win)
      return true
    end
  end
  return false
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

-- tabline / buffers
map('n', '<M-p>', function()
  if focus_edit_win() then
    vim.cmd.bprevious()
  end
end)
map('n', '<M-n>', function()
  if focus_edit_win() then
    vim.cmd.bnext()
  end
end)
map('n', '<M-d>', function()
  Snacks.bufdelete()
end)
for i = 1, 9 do
  map('n', '<M-' .. i .. '>', function()
    goto_buffer(i)
  end)
end

-- explorer
map('n', '<M-e>', function()
  Snacks.explorer()
end)
