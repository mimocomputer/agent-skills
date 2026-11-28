# Filling a print-only PDF form (no AcroForm) by text overlay

For official forms that ship as PDF but have no fillable fields. Keep the downloaded original and put the values on top of it.

## Recognize it first

- `PdfReader(f).get_fields()` → `None`; `qpdf --json f.pdf` → `"acroform": {"hasacroform": false, "fields": []}`; no `/Widget` objects in the file.
- Tagged and fillable are independent: `/MarkInfo /Marked`, `/StructTreeRoot`, `/Lang` say a screen reader can read the *printed* text — they say nothing about typing into it.
- Typical shape: Word → Acrobat PDFMaker, one page, Arial not embedded, some blanks drawn as vector rules and others as literal underscore runs.

## Setup

Needs `pypdf` + `reportlab`, and `pdfplumber` for the geometry pass. If the ambient Python lacks them, build a throwaway venv instead of touching the system interpreter:

```bash
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python pypdf reportlab pdfplumber
```

Create that venv in your workspace, never inside a skill directory: a `.venv` under a skill leaves dangling interpreter symlinks that break the skill tooling's snapshotting for that entire skill.

## Steps

1. **Look before measuring.** `pdftoppm -r 130 -png -f 1 -l 1 in.pdf page` and inspect the PNG with `vision_analyze`. Text extraction silently drops blanks drawn as vector rules, so only the image shows which blank is an underscore run vs. a rule, and where the tick boxes sit.
2. **Extract geometry** (PDF points, top-origin; A4 = 595.32 × 841.92):
   - `pdftotext -bbox in.pdf out.html` → `<word xMin yMin xMax yMax>`. Every word on a line carries the SAME box (ascent→descent of the font), so `yMin` is the *line's* top, not the glyph's: `size ≈ (yMax − yMin) / 1.117`, `baseline_top ≈ yMin + 0.905 × size` (Arial/WinAnsi metrics).
   - `pdfplumber`: `p.lines` = drawn underlines (`x0`, `x1`, `top`); `p.rects` = tick boxes (small `x0..x1` × `top..bottom`); `p.curves` for anything else. A drawn rule sits ~1.4 pt above its label baseline, so a value placed on the label baseline reads as written on the line.
   - Map each tick box to its label by x-order against the words on the same line.
3. **Build the overlay:** `canvas.Canvas(buf, pagesize=(W, H))`, `drawString(x, H - baseline_top, value)` per field, `drawCentredString(box_cx, H - box_bottom + 1.5, "X")` for ticks. A distinct ink colour keeps the entered data visually separable from the printed form.
4. **Merge and write:**

   ```python
   writer = PdfWriter(clone_from=PdfReader(src))
   writer.pages[0].merge_page(PdfReader(overlay_buf).pages[0])
   writer.write(out)
   ```

   pypdf 7.x raises `DeprecationError` (`replace_contents() for pages not assigned to a writer ... removed in pypdf 7.0.0`) if you merge into `PdfReader(src).pages[0]` and `add_page` afterwards — always `clone_from` first.
5. **Verify**, then iterate the coordinate table only — not the code.

## Coordinate pitfalls

- A value landing one line off its blank almost always means the baseline came from the neighbouring label's line. Read the field's own `yMin`.
- Do not assume every heading has two blank rows. A long rule under "… zusenden an" is often the Ort/Datum/Unterschrift line, with its label printed BELOW the rule. Assign rows from the rendered image, not from the text dump.
- Keep values inside the drawn line's x-range.
- Glyph-drawn tick boxes can be taller than wide — use the rectangle centre, not its top edge.
- Keep the coordinate table as `field → (x_start, baseline_top, max_x)`, where `max_x` is where the drawn rule or underscore run ends — that is the field's width budget — plus a `{field: value}` JSON. Re-runs after a user correction then touch data only.
- Size every value to its own line: while `stringWidth(value, font, size) > (max_x - x_start)`, step the font down by 0.25 pt to a floor of ~6.5 pt, and print a warning when even the floor overflows. Silent shrinking is how a value ends up unreadable; the warning is how you learn the value must be split.
- A value that will not fit even at the floor gets **split across the semantically matching fields** (street and house number into the field that names the property, storey/room into the numbered field) rather than compressed below legibility.

## Verify

- `pdftotext -layout out.pdf -` must show every entered value (the overlay is real text, so it extracts).
- Render at 150 dpi, crop each field region with `PIL.Image.crop`, and inspect the crops with `vision_analyze` — a full-page render at normal zoom hides 1–2 pt misplacements and clipped line ends.
- The output keeps the source's `/StructTreeRoot`; only the added content is untagged.

## Deliver for a blind user

- Overlay content is untagged: it survives text extraction but is not in the tag tree, so screen-reader output depends on the reader. State this plainly; never call the filled PDF screen-reader-verified.
- Ship a plain-text (or Markdown) reading version of every entered value in form order, blanks marked, plus a plain statement that the signature is not set — that file is what the user verifies with NVDA/Braille, and its content belongs in the chat message too.
- Ask the signature route explicitly: print → sign → scan/photo, or a signature image placed at the signature line (`pdf_stamp.py --image`). Legality, privacy and blind-user aids are in `signature-routes.md`.
