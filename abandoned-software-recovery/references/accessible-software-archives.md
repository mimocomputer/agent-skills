# Archives for blind-accessible & legacy notetaker software

Use when hunting discontinued apps/games for blind users or old HIMS/Freedom
Scientific notetakers (BrailleSense, PAC Mate, Voice Sense).

## Audiogames Archive — agarchive.net
Preserves downloadable binaries for abandoned audio games, organised per
developer and per platform. Developer pages: `/pages/devs/<dev>.html`.
Files are served from flat dirs, e.g. `/games/<dev>/` (PC/desktop) and
`/games/<dev>/mobile/` (Windows Mobile / WinCE `.cab` builds). Directory
listings are enabled — `curl -sL <dir>` and grep `href=` to enumerate.

## AudioGames.net
Database + forum. Per-title pages `db.php?action=view&id=<Title>` (often 403s
bots); the `fog.audiogames.net` mirror serves `list-games/listgames.php`.
Download links usually point back to the (dead) developer site — use them as
leads, then pull the file from agarchive or the Wayback.

## Vendor download centers (HIMS / Selvas BLV)
- Manuals and firmware: `selvasblv.com/wp-content/resources/...` and
  `/wp-content/uploads/...` (the `/download/` index may 403 to bots).
- `himsintl.com` support/resource pages list drivers and release notes.
Vendor sites keep drivers/manuals, rarely third-party games.

## Internet Archive
`https://archive.org/advancedsearch.php?q=<terms>&fl[]=identifier&fl[]=title&rows=30&output=json`
— good for scanned manuals and preserved software items; `mediatype:software`
filters downloads.

## Domain conventions worth knowing
A WinCE CAB's install header records the destination as `%CE1%` (Program
Files) / `%CE2%` (Windows) + a Start-Menu shortcut. BrailleSoft-era BrailleSense
add-ons were instead shipped as plain folder zips to unzip into a `/HIMS`
folder at the device root, then appear under the device's "Programs" menu.
