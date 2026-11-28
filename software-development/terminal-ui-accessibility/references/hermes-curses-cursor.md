# Cursor-invisible curses menus (Python/ncurses)

A concrete instance of the pattern in this skill: an application whose menus signal the current row
only by colour and a glyph, with the terminal cursor switched off. Reported as unusable with a
braille display; the same defect hits screen readers that track the terminal cursor.

## Where it lives
- `hermes_cli/curses_ui.py`:
  - `_init_colors()` calls `curses.curs_set(0)` — hides the cursor for the whole session.
  - `_draw()` marks the selected row with `A_BOLD | color_pair(1)` and a leading `→`, then
    `refresh()` — it never moves the cursor.
- Those two helpers are shared, so **every** menu is affected: model/provider picker, tools
  configuration, skills, MCP catalog, plugin toggles, session browse. Fix once in the helper.

## Fix
```python
try:
    curses.curs_set(1)          # a braille display follows the cursor, not colour
except curses.error:
    pass                        # some terminals refuse; the menu must still run
```
plus, in the draw helper, track the row the selection is on and before `refresh()`:
```python
stdscr.move(max(0, min(cursor_y, max_y - reserve_bottom - 1)), 0)
```
Keep the highlight and the `→` marker — they cost nothing and sighted users rely on them. When a
filter matches nothing, park the cursor on the "No matches" row rather than off-screen.

## Measure it, do not eyeball it
Drive the real widget function under a pty with `pyte` and print, per keypress, the cursor position
and whether it is visible. Before/after is the deliverable:
```
[initial] cursor=(col=12, row=6) visible=False   ->   cursor=(col=0, row=3) visible=True
[DOWN 1]  cursor=(col=12, row=6) visible=False   ->   cursor=(col=0, row=4) visible=True
```

## Repo gates worth running before opening the PR
- `python scripts/check` — the project's own blocking lint + code-health ratchet (needs `ruff` or
  `uv` on `PATH`); it reports "N checks, ok" when clean.
- Conventional Commits with a scope from the project's list (`fix(cli): ...`).
- Test doubles: fake screens that implement `addnstr`/`refresh` also need `move()`. Record the
  moves and assert the row is on-screen.
- Running the suite from a git worktree *inside* the application's real home directory can trip the
  project's own I/O guard (`tests/home_io_guard.py`) — confirm such a failure is environmental by
  stashing the patch and re-running that one test before blaming the change.
