# Vim cheatsheet

## Moving around

- `w` / `b` jump a word forward / back, `0` and `$` go to line start and end.
- `gg` and `G` go to the top and bottom of the file.
- `Ctrl-d` / `Ctrl-u` scroll half a page.
- `%` jumps to the matching bracket.

## Editing

- `ciw` changes the word under the cursor, `ci"` changes inside quotes.
- `dd` deletes a line, `yy` copies it, `p` pastes below.
- `.` repeats the last change, this is the most useful key in vim.
- `u` undo, `Ctrl-r` redo.

## Search and replace

`:%s/old/new/gc` replaces everywhere and asks before each one. `*` searches for
the word under the cursor.

## Leaving

`:wq` saves and quits, `:q!` quits without saving, `ZZ` is a shortcut for save and quit.
