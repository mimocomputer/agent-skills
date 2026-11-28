---
name: abandoned-software-recovery
description: Use when software vanished from the web; recover it.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [web-archive, wayback, recovery, wince-cab, retro-software, accessibility]
    related_skills: [blocked-page-recovery, research-execution, bnote-dev]
---

# Abandoned Software Recovery

Recover software, firmware, and files that have disappeared from the live web:
discontinued apps, dead download links, vendor-abandoned device software, and
files referenced by old forum/blog posts that now 404.

## When to Use
- The user names software/games/files they once had and cannot find, or links a
  dead vendor page and asks you to locate the downloads.
- A download link 404s, a vendor site is parked/suspended, or you must decide
  whether an old build runs on a specific piece of hardware.
- Not for a fetch blocked by 403/429/WAF/paywall on a still-live page — that is
  `blocked-page-recovery`.

## Procedure

### 1. Find the community archive first
For niche software a preservation community usually already has it, with working
download links that beat digging through the Wayback for usability. Search
`<name> + archive|download`. For blind-accessible and legacy notetaker software
see `references/accessible-software-archives.md`.

Trust the archive's *files*, not its *platform labels*: a "PC" section can hold
x86 console builds while the notetaker build sits under `mobile/` as a `.cab`.
When the exact build is lost, a sibling build of the same codebase for a related
platform is often the closest surviving substitute — pull it and label it untested
(step 5/6).

### 2. Enumerate with the Wayback CDX API — don't click captures one by one
The CDX index is queryable and cheap. List every capture of a site:

    curl -s "http://web.archive.org/cdx/search/cdx?url=DOMAIN*&output=text&fl=original,timestamp,statuscode,length&collapse=urlkey&limit=5000"

- `collapse=urlkey` dedupes to one row per URL; drop it to see every timestamp.
- List every downloadable binary ever seen: pipe through
  `grep -iE '\.(zip|exe|cab|msi|7z|tar|gz)$'`.
- To PROVE whether one specific file survives, query its exact URL and read the
  output. An empty result means it was **never crawled** — state that plainly
  instead of implying it might still be somewhere.

### 3. Fetch original bytes from a capture
Insert `id_` right after the timestamp to get the raw file without the Wayback
banner:

    https://web.archive.org/web/TIMESTAMPid_/http://original/url

A capture whose `statuscode` is 302 is a dead redirect (parked or suspended
domain) — nothing was saved; do not expect a payload from it.

### 4. Verify every download
- Check HTTP code, byte size, and magic bytes (`file -b`) — not just that the
  request returned 200.
Zip integrity via `unzip -t` or Python `zipfile.ZipFile(z).testzip()`; a missing
`unzip` binary is not a broken archive — check the tool exists before trusting a
failure.
- A "file" download that is text/html is an error/redirect page — discard it
  and re-fetch with the correct capture or `id_` URL.

### 5. Identify binary architecture before promising compatibility
Run `file -b` on the extracted binaries:
- `Intel i386 ... Mono/.Net assembly` → a .NET assembly: IL, CPU-**independent**.
  The i386 tag is the PE default; it runs anywhere the CLR / .NET Compact
  Framework is present, including ARM devices.
- `Windows CE ... (DLL), ARMv4` → native ARM Windows CE: runs on ARM WinCE
  devices (notetakers, PDAs, industrial handhelds).
- `Intel i386 (console|GUI)` → native x86: PC-only, will NOT run on ARM.
- A managed (.NET) `.exe` shipped beside a native companion DLL tagged
  `Windows CE ... (DLL), ARMv4` (e.g. a `*Device.d` / `*Device.dll` backend) is a
  **notetaker/handheld build**, not a desktop port — that DLL is the hardware
  abstraction. Inspect the companion DLLs, not just the main exe, before judging
  compatibility.

State compatibility honestly ("ARM WinCE + .NET CF — a real chance, needs
on-device testing"), never assert that it runs.

### 6. Reconstruct packaged installers (Windows CE / Mobile CABs)
WinCE CABs are the usual packaging for notetaker/handheld builds. `cabextract`
emits numeric member names (`foo.002`); the real filenames live in the CAB's
install header. Use `scripts/wince_cab_extract.py` to rebuild a clean,
correctly-named folder — it parses the header and pairs names to members 1:1.
Requires `cabextract` (`sudo apt-get install -y cabextract`).

### 7. Deliver
Deliver files through the user's file-transfer channel (a cloud share folder
they can write to), never as chat attachments. Pitfall: when a helper hands the
remote path straight to curl, raw spaces are rejected — URL-encode the **remote**
path (`%20`) while keeping the local path literal.
Ship zips only when the consumer needs them (e.g. a device with a built-in
unzip); otherwise deliver the plain files. Give each zip a top-level folder named
after the app so it extracts cleanly on-device.

## Honesty rules (this user)
- Separate "preserved" from "lost": if the exact build was never archived, say
  it is gone and name what survives in its place.
- Never present a reconstruction as the original. Label it and name the
  uncertainty (missing runtime, untested path).
- Cite the CDX evidence when claiming something does not exist.

## Files
- `references/accessible-software-archives.md` — where blind-accessible and
  legacy notetaker software is preserved.
- `scripts/wince_cab_extract.py` — rebuild a WinCE/WinMobile CAB with real
  filenames.
