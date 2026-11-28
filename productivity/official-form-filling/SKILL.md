---
name: official-form-filling
description: Find, triage and fill official PDF forms accessibly.
version: 1.0.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [forms, pdf, bureaucracy, accessibility, overlay]
    category: productivity
    related_skills: [pdf, accessible-visual-verification, ocr-and-documents]
---

# Official Form Filling

Fill a real, official form (housing, benefits, university administration) and hand back something the office accepts *and* the user can verify. For a blind user the verification artifact matters as much as the form itself.

## When to Use

- "Find me the form for X and let's get it filled."
- Any administrative PDF the user has to submit, usually signed.
- NOT for authoring a new document from scratch — that is the `pdf` skill.

## Procedure

1. **Find the authoritative current version.** The issuing body's own site beats aggregator hits; its form-index page lists the current file. Search the office's own term, not the colloquial one (the housing office's "Fortsetzungs-Mietverhältnis" finds the form; "Verlängerung des Mietverhältnisses" finds aggregators and other cities' forms). Fetch the PDF yourself (`curl -sSL -o form.pdf <url>`) — never link the user to a version you have not downloaded. Filenames usually carry a version marker (`stand-2023`, `okt14`): take the newest the index offers, and check whether the body publishes a *second* variant for a different constellation (single vs. joint contract, with/without annex). Ask which constellation applies rather than assuming.
2. **Harvest the case file before interviewing the user.** When the user mentions a letter or mail they received — or forwards one — read it first: the case officer's own message carries the unit/room number, the contract end date, the contact person, and often a deadline or a term cap that differs from the form's generic rule. When the officer's statement is more specific and more restrictive, it wins; give the user both dates and say which one is binding. For standing identifiers the user assumes you already have (phone number, personal number), search your own archives, then present the candidate **with its source and ask for confirmation** — never print a guessed identifier on a form that goes to an authority.
3. **Triage accessibility before promising anything.** Two independent checks on `/Root`:
   - Readable by a screen reader: `/MarkInfo /Marked`, `/StructTreeRoot`, `/Lang`.
   - Fillable: `/AcroForm` present with non-empty `fields`, plus `/Widget` annotations. `qpdf --json f.pdf` reporting `"acroform": {"hasacroform": false}` together with a zero `/Widget` count means print-only.
   Report both results separately, in plain words, so the user knows what they can and cannot do with the file.
4. **Pick the route.** Fillable → fill the fields (and flatten if display fidelity matters). Print-only → overlay the values as text onto the downloaded original; full recipe in `references/overlay-fill.md`.
5. **Read the form's own small print.** Official forms state their deadline and required enclosures in the header text ("spätestens 4 Monate vor Vertragsende", "Legen Sie bitte … eine aktuelle Immatrikulation bei"). Extract those, compute the deadline against today's date, and give the resulting date and the days remaining — a form handed in after the deadline is worth nothing. Reconcile against step 2 before announcing a date. Re-run `date` right before finalizing and put the send day on the document, not the day work started: a session that crosses midnight silently turns "due today" into "due yesterday", and an Antrag dated before it was sent reads as back-dated. Check the sender's own date on a forwarded letter too — it may be weeks old, with the deadline inside it already gone. Also scan for hardship or special-regulation clauses (disability, care responsibilities, exam phase) that change the entitlement and typically need a separate explanatory sheet; offer to draft it — and check whether the user is even outside the regular entitlement before drafting one. Take the duration cap from the issuing body's own rule page, not from the form: the form carries the deadline, while the caps and their exceptions sit on a separate page of the same site. Measure an entitlement clock from the tenancy or contract start, never from the user's semester of study — a tenant who moved in during their 5th semester is in their 4th residence semester, not their 8th. Ask when the tenancy began and count residence periods from there before telling the user how much entitlement is left.
6. **Deliver two artifacts.**
   - The filled original PDF — for printing, signing, scanning.
   - A plain-text reading version of every entered value in form order, blanks marked, and an explicit statement of the signature state — *not set, left for a pen* when the line is blank, *set from your scan* when an image was placed. It must never claim a signature is missing that is visibly on the page; the user trusts this file instead of looking. This is what a blind user actually verifies.
   Then ask the signature route — routes, legality, privacy, and the recipe for cropping and placing a scan in `references/signature-routes.md` (helper: `scripts/crop_signature.py`) — and give the submission address, contact and opening hours.

## Pitfalls

- **Never rebuild the form.** Overlay onto the downloaded original; a self-made look-alike gets rejected.
- **Never call the filled PDF screen-reader-verified.** Overlay and merge content is untagged; the plain-text reading version is the verified artifact. Say which checks ran and which did not.
- **Map tick boxes by x-order against the words on the same line** — never infer which box is "ja" and which is "nein" from position alone.
- **Take baselines from the field's own line, not the neighbouring one**; one-line-off placement is the standard failure.
- **Quote the office's own terms verbatim** (`WohnService`, `Verlängerung`, `befristet bis`, `Pers. Nr.`) in both the data request and the reading version — the user has to match them against their own paperwork. This covers proper nouns the user says aloud: take street and place names from the issuing body's own letter or the contract, never from the user's spelling — they cannot see the form, and a one-letter slip ("Walther-" for "Walter-") goes unnoticed. Geocode a delivery address against OSM before it goes on the document, and say what you checked.
- **Keep signature pixels out of the model context.** Place a signature image with a local script or `pdf_stamp.py --image`; never run `vision_analyze` on it, and offer to delete the file afterwards. A signature is a reusable asset, not form data.
- **A value that does not fit its line gets split, not shrunk.** Past the line end it reads as "unvollständig oder unleserlich ausgefüllt", and a 5 pt value is just as unreadable — put the street and house number in the field that names the property and the short identifier in the numbered field.
- **Answer the question each field actually asks, and volunteer no date the form does not request.** Read the whole label, not the keyword: a study-end field wants the semester end ("SS 2027 (Semesterende 30.09.2027)"), while a thesis *submission* date volunteered there ("voraussichtlich April 2027") hands the clerk a reason to end the contract on that date — offices align the contract end with the study end. Exam fields ask *which* exams are pending, not when the thesis is due. When a date the user cares about has no field, keep it off the document and say why. Then run `pdftotext filled.pdf -` and check every date in the document against the field it sits in; a date left over from an earlier draft is the usual survivor.

## User Preferences

- Bundle every value the form needs into ONE message; do not interview field by field. In the planning phase ask rather than assume; once the values arrive, iterate on the artifact without asking again.
- The user is blind: describe placements and results in words, never "see the attached image", and repeat the reading version's content in the chat message so it is readable without opening the file.
- Keep uncertainties visible; an honest gap beats a confident guess on a document that goes to an authority.
- When a later check contradicts something you told the user earlier, correct it in place and name which statement was wrong — do not quietly change the artifact. The user works from your numbers and will act on the stale ones otherwise.

## Verification

- `pdftotext -layout filled.pdf -` shows every entered value.
- Render the page and crop each field region, then inspect with `vision_analyze` — the agent can see; the user cannot.
- Diff the renders instead of eyeballing them: render the blank original and the filled page at the same dpi and run `scripts/check_overlay.py` — it prints every block of ink present only in the filled page, with the x-ranges of the added text, so each value can be checked against its printed line numerically. This also verifies a placed signature without loading its pixels into the model.
- Re-read the reading version against the values the user supplied before delivering.
