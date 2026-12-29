---
name: lineeks-pdf
description: Read, inspect, split, merge, rotate, watermark, and validate PDF files with standard-library workflows and optional external tools. Use for PDF portfolios, proposals, proofs, form workflows, extraction, OCR, or any .pdf input/output task; do not use for slide decks or editable source documents.
license: Apache-2.0
---

# lineeks-pdf

Handle PDFs as design deliverables and review artifacts. This skill provides dependency-free inspection, structural validation, and simple PDF creation from a JSON spec. Advanced operations use tools already available on the host; never pretend a missing tool was used.

## Scope

- Use when the user mentions a `.pdf` file as input or output, including portfolios, proposals, proofs, forms, merge/split requests, extraction, or OCR.
- Do not use for slide decks (use `lineeks-pptx`) or for editing the editable source of a document.
- Prefer the original design source over patching a generated PDF. Use PDF editing only when the source is unavailable or the user explicitly asks for the PDF.
- Never embed credentials, personal data, or private file paths in generated metadata or reports.

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Python 3 standard library only | `inspect_pdf.py`, `validate_pdf.py`, and `create_pdf.py` for simple text-and-shape PDFs |
| 2. Enhanced | Configured host tools (`qpdf`, `pdftotext`, `pdftoppm`, `tesseract`, `mutool`) or a host PDF library | Merge, split, rotate, watermark, linearize, text extraction, rendering and visual QA, OCR, and AcroForm work |
| 3. Fallback | A required tool is missing | Report the exact blocker and the tool to install; deliver only what tier 1 verified, and state which checks were skipped |

## Layout

```
<skill_dir>/
├── SKILL.md
├── config.example.json
├── references/
│   ├── pdf-workflows.md
│   └── qa-checklist.md
└── scripts/
    ├── pdf_common.py
    ├── inspect_pdf.py
    ├── validate_pdf.py
    └── create_pdf.py
```

## References

| File | Read when | Covers |
| --- | --- | --- |
| [`references/pdf-workflows.md`](references/pdf-workflows.md) | Step 1, classifying the task | Routes for inspect, create, transform, OCR, form, and proof QA |
| [`references/qa-checklist.md`](references/qa-checklist.md) | Step 5, proof QA | Structural, visual, compliance, and honest-reporting checks |

## Configuration

Copy `config.example.json` to `config.json` only if you need different thresholds or tool paths. The bundled scripts need no configuration.

```json
{
  "external_tools": {
    "qpdf": "",
    "pdftotext": "",
    "pdftoppm": "",
    "tesseract": "",
    "mutool": ""
  },
  "min_pages": 1,
  "max_file_size_mb": 100,
  "preview_dpi": 150,
  "require_visual_qa": true
}
```

Empty tool paths mean "not configured". Check availability before promising an operation. If a required tool is missing, say what could not be done and what the user needs to install.

## Workflow

1. **Classify the task.** Use [`references/pdf-workflows.md`](references/pdf-workflows.md) to choose a route: inspect, create, transform, OCR, form, or proof QA.
2. **Inspect first.** Run `python scripts/inspect_pdf.py <input.pdf> --format md`. It reports header version, EOF marker, approximate page count, encryption, metadata, fonts, images, annotations, and form fields. Counts are raw-object estimates; object streams may hide content, so state them as estimates.
3. **Validate structure.** Run `python scripts/validate_pdf.py <input.pdf>`. It checks the header, EOF marker, trailer root, page count, and encryption flag. A pass does not prove the file renders correctly.
4. **Choose the implementation path.**
   - Simple text-and-shape PDF: write a JSON spec and run `python scripts/create_pdf.py --spec <spec.json> --output <output.pdf>`.
   - Merge, split, rotate, watermark, or linearize: use a configured host tool such as `qpdf`, or a host library if the client provides one. Do not hand-edit a compressed PDF.
   - Text/table extraction: use `pdftotext` or a host PDF library. The stdlib inspector does not decode page content.
   - Scanned pages: OCR with a configured tool. Report that the text layer is generated and should be proofread.
   - AcroForm work: use a dedicated form tool or library. Preserve field names and need-to-know data.
5. **Proof QA.** If a renderer is configured, rasterize every page to images and inspect them. Use [`references/qa-checklist.md`](references/qa-checklist.md). Regenerate after every fix.
6. **Deliver.** Give the absolute path, page count, file size, and exactly which checks were run. State any skipped visual or OCR check explicitly.

## Creating simple PDFs

`create_pdf.py` writes a PDF from a JSON spec using only the standard library. It supports:

- Page sizes: `A4`, `LETTER`, or custom `{ "width": 595, "height": 842 }` in points.
- Vector rectangles, ellipses, and lines with hex colors.
- Text blocks using the standard Latin fonts `Helvetica`, `Helvetica-Bold`, `Courier`, `Courier-Bold`, `Times-Roman`, and `Times-Bold`.
- Coordinates in points, measured from the bottom-left corner of the page.

It does **not** embed custom fonts, raster images, CJK text, gradients, transparency, or real text wrapping. For those, use a host layout tool and keep the design source. A spec with unsupported characters fails with a clear error instead of silently producing tofu boxes.

Example spec:

```json
{
  "title": "Portfolio Cover",
  "author": "Studio",
  "pages": [
    {
      "size": "A4",
      "background": "F7FAFC",
      "items": [
        {"type": "rect", "x": 56, "y": 700, "w": 180, "h": 6, "fill": "1F5E70"},
        {"type": "text", "text": "Portfolio 2026", "x": 56, "y": 650,
         "size": 28, "font": "Helvetica-Bold", "color": "102A43"},
        {"type": "text", "text": "Selected design work", "x": 56, "y": 620,
         "size": 14, "font": "Helvetica", "color": "486581"},
        {"type": "line", "x1": 56, "y1": 590, "x2": 539, "y2": 590,
         "color": "D6E2EA", "width": 1}
      ]
    }
  ]
}
```

Validate generated files with `validate_pdf.py` and render them if a renderer is available.

## Scripts

```bash
python scripts/inspect_pdf.py input.pdf --format md
python scripts/inspect_pdf.py input.pdf --format json
python scripts/validate_pdf.py input.pdf
python scripts/validate_pdf.py input.pdf --min-pages 12
python scripts/create_pdf.py --spec cover.json --output cover.pdf
```

`inspect_pdf.py` and `validate_pdf.py` use raw byte scanning and do not decode compressed object streams. Treat their results as structural triage, not as a full PDF parser.

## Failure modes

| Symptom | Fix |
| --- | --- |
| `missing %%EOF` | The file is truncated; request the original export again. |
| `encrypted PDF` | Ask for the password or an unlocked export; do not attempt to crack it. |
| Page count is zero but the file opens | Content is likely inside object streams; use a host PDF parser or renderer to confirm. |
| `unsupported character` in create spec | Use Latin text with standard fonts, or generate the page with a host tool that can embed a font. |
| Visual defects are suspected but no renderer exists | Say that visual QA was not performed; do not infer quality from structural validation. |
| A merge or form edit would need an unconfigured tool | Report the blocker and list the specific tool; never fabricate the output. |
