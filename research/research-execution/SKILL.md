---
name: research-execution
description: "Use for live research, product claims, accessibility checks."
version: 1.0.0
author: Hermes Agent
license: MIT
---

# Research Execution

Use this skill for live web research, source verification, provider comparisons, and any task where the path used to obtain information matters to the user.

## Core principle

A successful final answer does not erase failed or substituted research steps. The user needs to know which system actually supplied the evidence, especially when the configured backend, billing path, source controls, privacy properties, or output quality may differ.

## Workflow

1. **Identify the intended research path.** Before relying on it, distinguish between model-native search, Hermes `web_search`/`web_extract`, browser automation, direct HTTP retrieval, and local data.
2. **Exercise the real path.** A configuration value or advertised tool is not proof that the backend works. Run one minimal search and, where relevant, one extraction/read operation.
3. **Record provenance while working.** Keep enough evidence to state which tool and backend succeeded, including direct sources used for material claims.
4. **Diagnose a failed primary path once.** Read the exact error and inspect the relevant live configuration/state. Do not silently repeat a failing call.
5. **Fallback only when appropriate.** Use another available path to complete the user’s task when safe, but preserve the distinction between the requested/configured route and the route actually used.
6. **Report both outcome and path.** If the primary tool fails or a material fallback is used, explicitly state:
   - what failed and the concise error/cause;
   - what alternative was used;
   - whether the final result is still live and source-grounded;
   - any material implications (cost, access scope, source coverage, or limitations).
7. **Repair and verify when asked.** After a configuration or plugin fix, repeat the exact operations that had failed. Do not infer success from a restart, a status command, or a successful unrelated tool.

## Product, crowdfunding, and accessibility claims

Use this when the research question is a purchase decision: hardware specs, campaign tiers, availability, or whether a device is usable by a blind user.

1. **Read the live reward page, not launch coverage.** For Kickstarter, extract the `/rewards` URL, not only `/description`. The rewards page separates "Available rewards" from "All gone" and gives backer counts and remaining quantity. A launch-day article or archive snapshot cannot tell you what is still purchasable. Record the UTC time of the check.
2. **Separate the discount bases.** "Up to X% off" usually compares to estimated retail, not to buying add-ons separately. Compute both: bundle vs. base + modules, and bundle vs. stated retail. Report the actual saving, not the marketing number.
3. **Get landed cost from the FAQ.** Shipping, taxes, and eligible countries are usually outside the headline price. Note whether the charge happens at campaign end and whether cancellation is possible before then.
4. **Verify specs against official docs.** Treat press summaries as leads. Check fields marked TBD, "needs verification", or "specifications may change"; do not turn a news article's RAM/storage figure into a final spec.
5. **Treat "runs Linux" as a hardware fact, not an accessibility claim.** Check whether the built-in UI is drawn by a separate MCU or a custom GUI framework. If it is, BRLTTY, speakup, or Orca on the Linux side will not read that UI. Check for a text console over SSH/serial and for audio/braille ports.
6. **Verify a community screen reader as software, not as a promise.** Read the release tag and date, the last commit, the "known limits" section, the voice language, and the install prerequisites. A README describing an accessibility goal is not a usable release. A custom firmware may remove features to fit.
7. **State the evidence level.** Distinguish "I read the release/docs" from "I tested on hardware". Do not present a project's README as proof that a blind user can operate the device.

See `references/product-accessibility-verification.md` for the page fields, evidence hierarchy, RF/SDR capability checks, price trajectory, and repo-health signals.

## Reporting standard

Use direct language. Example:

> The configured web-search backend failed because its provider plugin was disabled. I completed the research through browser automation instead; the result is live-source-based, but it did not use the configured gateway. I have not changed the configuration unless stated.

Do not say that a managed tool, model-native capability, or billing route was used unless a successful real invocation establishes it.

## Escalation and issue reports

When a configuration migration or update leaves a configured capability unavailable:

1. Preserve the minimal reproduction: effective configuration, plugin/provider state, exact failure, version, and a verified workaround.
2. Search the upstream issue tracker before creating a new issue.
3. File a focused bug report for the broken invariant; avoid including secrets, account tokens, or unrelated failures.
4. For an already-tracked feature, add concrete current-version evidence instead of creating a duplicate issue.
5. Verify publication, delivery and permissions separately: a `sent`/`201` response from a submission API means the sender accepted the message, not that the tracker received it — read the tracker back (search by submitter, or the package's bug list) before telling the user it is filed. Creating an issue does not imply permission to apply labels or manage upstream triage.
6. For mail-filed trackers (Debian BTS, project mailing lists) treat delivery as unproven until the tracker shows the report. Such MXs greylist: an `451 Greylisted` answer to `RCPT TO` passes only when the sender retries from the same IP after the delay, which a sender on a rotating IP pool never does — the message is then dropped with no bounce and no error anywhere. Probe the destination before trusting the route (open SMTP, `EHLO`, `MAIL FROM`, `RCPT TO`, stop before `DATA`) and check the sender domain's SPF/DMARC alignment. If the route cannot deliver, hand the user the finished report to send from their own mailbox; do not report it as filed.

## Pitfalls

- **Silent fallback:** Never present browser-based research as successful use of a configured web provider.
- **Config-as-proof:** `backend: ...` does not establish that a matching plugin, credential, or gateway route is active.
- **Requested backend mistaken for the running one:** the tool's own output names the backend that actually ran — a workspace path, session id, or provider field (e.g. a `local-…` workspace while the cloud provider was requested). Read that field and report the backend that ran, not the one you asked for. The two can differ silently, and the user asked about the second one.
- **Success-only reporting:** A good answer obtained through a fallback still needs path disclosure.
- **Overclaiming billing:** API-model pricing, subscription plans, and managed tool gateways may be separate; verify the actual routing before comparing costs.
- **Duplicate upstream issues:** Search and contribute to an existing issue when it already covers the requested capability.
- **`sent` mistaken for `delivered`:** a submission API's success status is not receipt. Mail routes drop silently — greylisting against a sender that rotates IPs, or a sender domain with no SPF under a rejecting DMARC policy — so verify against the tracker itself.
- **"Runs Linux" is not accessibility:** a Linux device with an MCU-driven display or a custom GUI can be unusable despite having BRLTTY/speakup underneath.
- **Launch-day availability is stale:** sold-out tiers and remaining quantities change within hours; read the live rewards page.
- **Discount base confusion:** "up to X% off" is usually vs. estimated retail; the bundle may save only a few dollars vs. separate modules.
- **Community screen reader is not automatically usable:** check release recency and known limits; a project announcement is not a release.
- **"Spectrum analyzer" is not SDR:** RSSI sweeps give signal strength, not IQ; they cannot show overlap or multipath. Quote the project's own limits section.
- **A USB port's presence is not host capability:** verify host vs device role in the MCU/SoC datasheet or firmware USB stack; a device-only port cannot host an SDR stick.
- **Marketing frequency range is not chip range:** read the transceiver datasheet. Firmware cannot extend a chip past its band.
- **Newer model is not a superset:** check every capability the user named on the specific model, including UI accessibility.

## Reference

See `references/research-path-verification.md` for a concise diagnostic and verification checklist, and `references/product-accessibility-verification.md` for crowdfunding page fields and accessibility evidence.
