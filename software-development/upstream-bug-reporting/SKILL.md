---
name: upstream-bug-reporting
description: Use when filing a bug upstream. Prove the report arrived.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [bug-report, debian, bts, upstream, email, smtp, greylisting, patch]
    category: software-development
    related_skills: [terminal-ui-accessibility, github-issues, github-pr-workflow]
---

# Filing a Bug (or Patch) Upstream

## When to Use
The user asks you to report a defect, request a change, or send a patch to a project you cannot simply open a PR against — Debian/Ubuntu packages, mailing-list-driven projects, anything whose canonical tracker needs an account you do not have. Also use it to *prove* a report was actually received.

## Core procedure
1. **Search before writing.** Look for existing reports, *including closed and archived ones* — an old archived bug often matches the symptom exactly and explains the project's current defaults.
   - Debian: `https://bugs.debian.org/cgi-bin/pkgreport.cgi?src=<source-package>;archive=both` (`src=` takes a source package; drop `;archive=both` for open bugs only). Titles sit in `<a href="bugreport.cgi?bug=N">`; the surrounding block shows `Date:` and whether it is archived (`Done:`).
   - Search for the symptom words, not just the package name.
2. **Identify the canonical venue and what it costs.** Debian → salsa.debian.org (account needed, MRs allowed) or the BTS by mail (`submit@bugs.debian.org`); projects with no repo → mail the author; GitHub → `gh`. State plainly which paths are closed to you rather than inventing a workaround.
3. **Verify the sending channel before you depend on it.** A hosted mailbox is not automatically deliverable, and a `200` from a send API only means *queued*. Probe the destination non-destructively with `scripts/smtp_deliverability_probe.py` (EHLO / MAIL FROM / RCPT TO, then QUIT — never DATA):
   - `250` accepted at that stage; `451 Greylisted` (postgrey) needs a retry from the *same source IP* after ~5 minutes — so a sender with rotating egress IPs (Amazon SES, and services built on it) loops forever and the mail is silently dropped; `5xx` is a hard block.
   - Check the sender domain too: `dig +short TXT <domain>` for SPF, `dig +short TXT _dmarc.<domain>` for DMARC. No SPF plus `p=reject` means only DKIM can make DMARC pass.
4. **Confirm the report landed, then say what you verified.** Debian BTS: `pkgreport.cgi?submitter=<your-address>` plus the package list. No bug number and no bounce after a reasonable wait means it was dropped — report that as the outcome, never as success.
5. **If the channel is unreliable, hand it over instead of forcing it.** Give the user the ready-to-send report with the exact `To:` and `Subject:` plus the patch; a report sent from the affected user's own mailbox is the canonical outcome anyway. Do not send unauthenticated mail from their server as a domain that server is not authorised to send for (SPF/DKIM/DMARC, IP reputation) without asking first.

## Writing the report
- Put the tracker's pseudo-headers at the very top of the **body**, not the Subject: for the Debian BTS `Package:`, `Version:`, `Severity:`, `Tags:` (e.g. `a11y`, `patch`), then a blank line and the prose. The Subject carries the one-line title (`<package>: <summary>`).
- State the mechanism, not just the symptom: quote the guard in the source, name the option that changes the behaviour, give before/after measurements.
- Include the patch inline as `diff -u` against the installed version and say which layer it belongs to (upstream, package, or caller).
- Disclose plainly if the diagnosis or patch was machine-prepared; the content still has to stand on its own.

## Pitfalls
- **Trusting the send call.** `sent` / `200` / an smtp id are not delivery. Verify at the far end.
- **Calling an archived report a duplicate.** Check whether it is closed before deciding not to file.
- **Assuming a forgeable sender.** Filing "as" the user from infrastructure that is not theirs risks DMARC rejection and their IP's reputation; ask first.
- **Reading a fork PR's checks as "pending".** Workflows on a first-time contributor's PR sit at `action_required` until a maintainer approves them — nothing ran, so neither green nor red is evidence. Report it as "awaiting maintainer approval", and run the project's own gate locally instead (`python scripts/check`, its pinned linter) so the PR is not the first place the code is exercised.
- **Assuming a repo exists.** `debconf` is salsa-only (no GitHub mirror) and `dialog` has no repo at all — a failed `git clone` or an empty `gh repo view` is the answer, not an obstacle to route around.

## Support files
- `scripts/smtp_deliverability_probe.py` — non-destructive MX probe: reply codes for greylisting and blocks, without sending a message.
