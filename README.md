# Agent Skills (public subset)

Public, sanitized copies of selected skills from my private
[Hermes Agent](https://hermes-agent.nousresearch.com/) skill collection.
Generated automatically from the private source — do not edit here,
changes are overwritten on the next sync.

Personal identifiers and account details have been removed from these copies.

## Skills

### vector-score-to-musicxml

Use when transcribing vector PDF scores to MusicXML.

**Category:** creative
**Tags:** musicxml, pdf, music, transcription, musescore
**Path:** `creative/vector-score-to-musicxml/`

### musicxml-engraving-accessibility

Audit and fix MusicXML/MXL scores for DAISY accessibility.

**Category:** creative
**Tags:** musicxml, mxl, music-braille, daisy, accessibility, musescore, engraving
**Path:** `creative/musicxml-engraving-accessibility/`

### makebraille

Use when converting MusicXML or CapX scores to music Braille via dzb lesen's MakeBraille service. Vault-backed login, batch conversion, verified end-to-end plumbing.

**Category:** creative
**Tags:** braille, music, accessibility, musicxml, capx, dzb-lesen, vault, daisy
**Path:** `creative/makebraille/`

### musescore-headless-plugin

Use when a MuseScore 4 QML plugin must run headless.

**Category:** productivity
**Tags:** musescore, plugin, qml, headless, xvfb, xdotool
**Path:** `productivity/musescore-headless-plugin/`

### abandoned-software-recovery

Use when software vanished from the web; recover it.

**Tags:** web-archive, wayback, recovery, wince-cab, retro-software, accessibility
**Path:** `abandoned-software-recovery/`

### terminal-ui-accessibility

Debug TUI cursor/selection feedback for braille users.

**Category:** software-development
**Tags:** accessibility, braille, screen-reader, tui, ncurses, dialog, whiptail, debconf, pty
**Path:** `software-development/terminal-ui-accessibility/`

### research-execution

Use for live research, product claims, accessibility checks.

**Category:** research
**Path:** `research/research-execution/`

### upstream-bug-reporting

Use when filing a bug upstream. Prove the report arrived.

**Category:** software-development
**Tags:** bug-report, debian, bts, upstream, email, smtp, greylisting, patch
**Path:** `software-development/upstream-bug-reporting/`

### coding-workflow

Use when coding a repo: plan, Codex build, review, PR.

**Category:** software-development
**Tags:** coding, codex, delegation, review, planning, workflow
**Path:** `software-development/coding-workflow/`

### host-resource-triage

Use when a Linux host is short on RAM, swap or disk.

**Category:** sysadmin
**Tags:** linux, memory, swap, zram, systemd, tuning, embedded
**Path:** `sysadmin/host-resource-triage/`

### cloud-browser-sessions

Use when a headless agent needs a persistent-login browser.

**Tags:** browser, cdp, browser-use, cloud-browser, login, cookies, headless, portal, 2fa
**Path:** `cloud-browser-sessions/`

### used-market-valuation

Use when pricing used gear for sale from listing data.

**Category:** productivity
**Tags:** Pricing, Resale, Listings, Research
**Path:** `productivity/used-market-valuation/`

### consumer-deal-research

Use when finding the cheapest all-in consumer deal.

**Category:** productivity
**Tags:** Deals, Prices, Comparison, Contracts, Shopping, Research
**Path:** `productivity/consumer-deal-research/`

### sip-telephony

Use when an existing SIP number should make agent calls.

**Category:** productivity
**Tags:** telephony, sip, voip, asterisk, freeswitch, twilio, vapi, livekit, openai-realtime, calls, tts, stt
**Path:** `productivity/sip-telephony/`

### official-form-filling

Find, triage and fill official PDF forms accessibly.

**Category:** productivity
**Tags:** forms, pdf, bureaucracy, accessibility, overlay
**Path:** `productivity/official-form-filling/`

### accessible-visual-verification

Verify doc page bounds for blind users via rendered pages.

**Category:** productivity
**Tags:** accessibility, blind, screen-reader, vision, pdf, verification
**Path:** `productivity/accessible-visual-verification/`

## Install

Copy a skill directory into your Hermes skills tree, for example:

```bash
mkdir -p ~/.hermes/skills/creative
cp -r creative/vector-score-to-musicxml ~/.hermes/skills/creative/
```

Some skills reference general-purpose skills such as `pdf` (which ships
with Hermes Agent) and `ocr-and-documents` or
`accessible-visual-verification` (available separately). If a referenced
skill is not in this repo, it is not a missing file — look for it in your
own Hermes skills tree or the Hermes skill collection.

## License

MIT — see [LICENSE](LICENSE).
