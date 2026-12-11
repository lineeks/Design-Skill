# PDF workflows

Choose the least destructive path that satisfies the request. Always inspect before transforming.

## Inspect and extract

1. Run `inspect_pdf.py <file> --format md` and `validate_pdf.py <file>`.
2. If the file is encrypted, stop and request an unlocked copy or password. Never attempt recovery.
3. For text extraction, use a configured `pdftotext` or host PDF library. The stdlib inspector does not decode page streams.
4. For tables, trust a dedicated extractor over raw text order and spot-check numbers against the rendered page.
5. Report extraction as a best-effort result; layout columns may reorder text.

## Create

1. Use `create_pdf.py` only for simple vector pages: text, rectangles, ellipses, and lines with standard Latin fonts.
2. Use a design source and a host layout/export tool for custom fonts, CJK text, images, gradients, transparency, or complex wrapping.
3. Keep a JSON spec alongside the output when the PDF may need iteration.
4. Validate, then render every page if possible.

## Merge, split, rotate, watermark

1. Prefer a configured `qpdf` or `mutool` command, or a host PDF library.
2. Preserve the original as read-only input; write to a new output path.
3. Merge in the order the user specified; verify page count after the operation.
4. For split, use one-page-per-file unless the user gives ranges.
5. For rotation, state whether the change is a view transform or a page rewrite.
6. For watermarks, check that text remains readable and the watermark does not cover critical content.
7. Never hand-edit compressed objects or xref tables.

## Forms

1. Inspect for `/AcroForm` and widget fields.
2. Preserve field names and values unless the user asks to rename them.
3. Use a dedicated form tool or library for filling and flattening.
4. Check that appearances render after filling; some viewers ignore values without appearance streams.
5. Avoid printing personal data into logs, metadata, or file names.

## OCR and scanned proof review

1. Confirm the page is an image scan rather than a text PDF.
2. Run OCR with a configured tool and mark the new text layer as generated.
3. Spot-check names, numbers, dates, and captions against the image.
4. Do not overwrite the original scan; deliver a separate searchable file.

## Proof and portfolio QA

- Check bleed, safe margins, and page order.
- Check font substitution and missing glyphs.
- Check image resolution at the intended print size; do not infer DPI from a thumbnail.
- Check contrast of light text over images and dark backgrounds.
- Check links, bookmarks, and metadata leaks.
- Open the final file in more than one viewer if possible; a structural pass is not a rendering pass.
