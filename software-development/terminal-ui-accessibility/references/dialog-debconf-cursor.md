# debconf / dialog / whiptail: why the cursor leaves the list

## Mechanism
- `debconf` renders `select` and `multiselect` questions as a menu/checklist.
  `/usr/share/perl5/Debconf/FrontEnd/Dialog.pm` chooses the program by looking
  for the first of **whiptail → dialog → Xdialog** that exists and whose
  `--version` check succeeds. `DEBCONF_FORCE_DIALOG=1` / `DEBCONF_FORCE_XDIALOG=1`
  override the preference.
- `Debconf::Element::Dialog::Select` / `::Multiselect` then invoke the chosen
  program with a plain `--menu` / `--checklist`, and never pass `--visit-items`.
- In `dialog`, list widgets move the terminal cursor onto the selected item only
  when `--visit-items` is set: in `menubox.c` the `wmove()` to the item is
  guarded by `if (button < 0)`, and `button` is initialised to -1 only when
  `dialog_state.visit_items` is set. Without it the cursor stays on the OK/Cancel
  row and the current entry is marked by a colour bar alone.
- `whiptail` (newt) has no such option: there the cursor *is* the selection
  indicator and always sits on the current list entry. That is why the identical
  debconf question is readable on a braille display under whiptail and not under
  dialog.
- `--visit-items` is long-standing and was added at the request of a blind user
  as an accessibility aid; `dialog(1)` documents it as a visual aid for exactly
  that reason. So a caller that omits it is a configuration gap in the caller,
  not a dialog bug to file against dialog.

## Fix
- Simplest and widest: `sudo apt-get install whiptail`. debconf then uses it
  automatically for every menu, with no patching.
- If the dialog path must be kept, pass `--visit-items` when
  `$this->program eq 'dialog'` inside `startdialog` (`Dialog.pm`, immediately
  before the Xdialog special-casing). whiptail must NOT receive the option.
- Test without touching `/usr/share/perl5`: copy the module tree and run with
  `PERL5LIB=<dir>`, forcing the dialog path with `DEBCONF_FORCE_DIALOG=1`.

## Where to look
- `/usr/share/perl5/Debconf/FrontEnd/Dialog.pm` — program selection and the
  argument assembly in `startdialog`.
- `/usr/share/perl5/Debconf/Element/Dialog/Select.pm` — the `--menu` invocation.
- dialog source `menubox.c` — cursor and `--visit-items` logic.
- Debian BTS, e.g.
  `https://bugs.debian.org/cgi-bin/pkgreport.cgi?src=debconf;archive=both`:
  old closed reports describe the same "cursor keys do not work with dialog"
  complaint. They are the historical reason whiptail is preferred, they are
  archived, and they are not duplicates to reopen — search before filing.
- Pseudo-headers for a mail-filed Debian bug report go at the very top of the
  body: `Package:`, `Version:`, `Severity:`, optional `Tags:`. Valid tags
  include `a11y`, `patch`.
