---
name: terminal-ui-accessibility
description: Debug TUI cursor/selection feedback for braille users.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [accessibility, braille, screen-reader, tui, ncurses, dialog, whiptail, debconf, pty]
    category: software-development
    related_skills: [accessible-visual-verification, systematic-debugging, upstream-bug-reporting]
---

# Terminal UI Accessibility (cursor and selection feedback)

## When to Use
A blind or screen-reader user reports that a full-screen terminal program is unusable — "the cursor stays on OK and Cancel", "the arrow keys move something I cannot read", "only left/right does anything". Applies to ncurses/dialog/whiptail/debconf and any TUI. Also use it to *verify* that a fix restored readable feedback, and to decide which layer to fix.

**The mechanism to reason with:** a braille display shows the terminal *cursor position* and the character under it. Colour, background bars, and reverse video are invisible. Any program that signals the current selection only by colour is unreadable on braille, no matter how obvious it looks on screen. A moving colour bar is NOT evidence of usable feedback.

For documents and rendered pages (not terminals), use `accessible-visual-verification` instead.

## Core procedure
1. **Reproduce in a pty, never by eyeballing a real terminal.** Run the real command under a pseudo-terminal and emulate the screen with `pyte`, so cursor position and every cell's attributes are readable from Python. Start from `scripts/pty_probe.py`.
2. **Record the baseline as two facts:** which row/column the cursor sits on, and which list row (if any) carries a distinguishing attribute (bg colour, reverse video, bold). "Cursor parked on the button row while the highlight moves" is exactly this measurement, and it is the evidence to quote.
3. **Send keys the way the program expects.** ncurses keypad mode wants *application-mode* cursor keys: Down `\eOB`, Up `\eOA`. Normal-mode `\e[B`/`\e[A` silently do nothing in `dialog` (whiptail/newt accepts both). A harness that sends `\e[B` and concludes "arrow keys do not work" is reporting its own bug.
4. **A/B before blaming a version.** Compare against a known-good program and against other builds of the same one (dialog vs whiptail, old binary vs new). Identical behaviour across versions means the difference is *which program runs*, not a regression — say so, because the user's hypothesis will usually be "something regressed in testing".
5. **Verify the real end-to-end command**, not just the widget in isolation, including as root when the real path needs it. Abort with Escape/back-out rather than committing a change, then confirm live state is unchanged and package state is clean (`dpkg --audit`, `dpkg -l <pkg>`).
6. **Fix at the right layer, then re-measure.** Re-run the same probe and show the cursor now follows the selection. The measurement before/after is the deliverable, not a claim that it works now.

## Fix patterns
- **Prefer installing the already-correct implementation over patching a caller.** `debconf` picks the first of whiptail → dialog → Xdialog that exists and passes `--version` (`/usr/share/perl5/Debconf/FrontEnd/Dialog.pm`). whiptail always places the cursor on the selected list entry; dialog does not unless `--visit-items` is passed. `apt-get install whiptail` therefore repairs every debconf menu at once.
- **If the caller must be patched,** pass `--visit-items` to `dialog` only and guard on the program name — whiptail does not understand the option.
- **A TUI that hides the cursor is broken for braille, however good the colour looks.** `curs_set(0)` (ncurses) makes the current selection invisible to a braille display; the fix is `curs_set(1)` — guarded, because a terminal may refuse — plus parking the cursor on the current row with `stdscr.move(y, 0)` before every `refresh()`. Put both in the shared draw helper, not per menu, so every screen benefits at once. See `references/hermes-curses-cursor.md`.
- **Land the fix upstream.** Once the layer is known, see `upstream-bug-reporting` for picking the tracker, proving the mail channel works, and confirming the report arrived.
- **Test a patch without touching the live tree:** copy the module and load it with `PERL5LIB=<patchdir>` (plus `DEBCONF_FORCE_DIALOG=1` to force the dialog path). Never edit `/usr/share/perl5` to experiment.

## Pitfalls
- **Treating a moving highlight as fixed.** The braille failure is precisely that the highlight moves while the cursor does not. Check the cursor, per cell, every time.
- **Mutating the live system to test.** Copy the module instead; when you must run the real root command, kill it cleanly and re-verify package state afterwards (`dpkg --audit` must be silent).
- **Reporting expected package behaviour as damage.** On current Ubuntu, `dpkg-reconfigure tzdata` removes `/etc/timezone` even when aborted — tzdata's postinst does this deliberately ("Removing now unused /etc/timezone") and `/etc/localtime` is authoritative. Absence of `/etc/timezone` is not breakage; do not raise it as one.
- **Assuming a helper program is installed.** Cloud/server images routinely ship `dialog` without `whiptail`, which silently changes which implementation renders every debconf question. Check what will actually be picked before theorising about versions.
- **Missing a test double the fix now needs.** Adding a `move()` call breaks the project's fake screens: they implement only the methods the old code used. Update each double — and assert the new position is on-screen, which catches the off-by-one the fix can introduce. If the doubles are centralised in a fixture, split it so existing tests keep their shape instead of rewriting them all.
- **Reading the wrapper instead of the source.** The cursor rule lives in the widget source (`menubox.c` for dialog); confirm it there rather than inferring from observed behaviour alone.

## Support files
- `scripts/pty_probe.py` — run any command under a pty, send keys, print cursor position and per-row attributes.
- `references/dialog-debconf-cursor.md` — the debconf/dialog/whiptail mechanism, the `--visit-items` patch, and where to look in the source.
- `references/hermes-curses-cursor.md` — the same failure inside a Python/ncurses app (Hermes' own menus): where the cursor is hidden, the fix, and the repo's gates.
