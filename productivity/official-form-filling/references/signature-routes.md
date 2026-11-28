# Signature routes for an official form

Almost every official form ends in a signature line. Answer two separate questions: what is legally enough, and how does this user actually get ink (or an image) onto it.

## What is legally enough

- **Simple electronic signature (EES)** — a scanned or pasted image of a handwritten signature, or a typed name. Does not satisfy statutory written form: § 126 BGB requires "eigenhändig", and mechanical reproduction (a scan) is not eigenhändig. Case law on this is settled.
- **Qualified electronic signature (QES)** — § 126a BGB, legally equivalent to a handwritten signature. Needs a provider/creation device (D-Trust, DocuSign, Youtrust, Aareon, eID-based wallets); costs money and is overkill for a routine application.
- **The distinction that actually matters:** an *application* (Antrag, Anzeige, Widerspruch) is usually **not** a schriftformbedürftiges Rechtsgeschäft — it is a declaration with a signature field. A pasted signature image is accepted in practice for these. The **contract** that the office issues in response is the document that must be signed properly. Say which of the two you are talking about instead of answering "yes"/"no".
- Signature stamps (Faksimile) and copies are only usable for simple transactions; they fail wherever Eigenhändigkeit or Schriftform is required. Do not recommend them for anything notarial or declaratory.

## Privacy

- A signature image is a **reusable asset**: anyone who has it can sign as the user. Treat it like a credential, not like form data.
- The image does not have to reach the model provider. Embed it with a local script; never load it with `vision_analyze`; keep the pixels out of the chat where possible; state plainly what you did and did not send, and offer to delete the file afterwards.
- Do not overclaim about provider retention policies. If the pixels never leave the machine, retention is moot — say that instead of vouching for a third party's policy.

## Getting a real handwritten signature from a blind user

- **Unterschriftenschablone** (metal signature template that bounds the field) is the standard aid; the user signs by hand with it.
- A sighted person may guide the hand — that is permissible as long as the mark expresses the user's own will.
- Where written form genuinely applies, a blind person must sign by hand; the template is the tool, not a stamp.

## Placing a scanned signature image

The user sends a photo or scan of a signed sheet: the ink sits somewhere on an arbitrary page, and the user cannot check what you cut out. Do the whole thing computationally — do not look at it.

1. **Crop to the ink.** Threshold to a boolean ink mask, label connected components (`scipy.ndimage.label`), drop components under ~50 px (scanner specks, stray dots), and take the bounding box of what remains with an ~8 px margin. `scripts/crop_signature.py scan.png` prints the component table and writes the crop.
2. **Confirm it is handwriting before trusting the crop.** Components of printed text share one baseline; handwriting does not — a wide spread of component bottom edges is the positive signal, and a tight one means the scan holds printed text you are about to paste onto a form. Warn as well when any row is >40 % ink, which means a printed rule is inside the crop. State which test you ran and what it returned: that check is the only thing standing in for eyes.
3. **Size to the band, never to fixed numbers.** Measure the free vertical space between the printed rule above the signature line and the line itself, cap the image height to that minus ~2 pt, and derive the width from the image's aspect ratio. Setting width and height independently is what produces a squashed or overhanging signature.
4. **Verify placement numerically, then offer to look.** Render the page, take the ink row-bands inside the image's column range, and require a clean gap to the text above plus the intended column extent — that proves non-overlap without decoding the pixels. Then offer a visual check as an explicit opt-in ("say the word and I will look at it"), never as a silent step; a signature is not something to inspect on the user's behalf unasked.
5. **Pull it from any shared link and clean up.** Delete the transfer copy after fetching and verify the delete with a PROPFIND on the URL, keep the local crop for re-runs, and tell the user the transfer copy is gone — a signature under a public share link is a standing liability.

## Rescuing a deadline that is today

- Send the filled PDF by e-mail today and hand in the signed original afterwards, or state in writing that the application follows. An e-mail is a timestamp; a missing signature is usually curable, a missed deadline is not.
- Say this explicitly — the user is weighing a security question against a date, and the date is the one that cannot be recovered.
