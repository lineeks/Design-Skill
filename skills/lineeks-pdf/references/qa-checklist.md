# PDF QA checklist

Run these checks before calling a PDF deliverable complete.

## Structural

- [ ] Header is `%PDF-x.y` and the file has an `%%EOF` marker.
- [ ] Page count matches the intended number of pages.
- [ ] File opens without a repair prompt in at least one viewer.
- [ ] Encryption status is expected and documented.
- [ ] Metadata contains no private data, stale names, or temporary paths.

## Visual

- [ ] Every page is rendered and inspected, not just the first.
- [ ] No content is clipped at trim, bleed, or safe margins.
- [ ] Page order and orientation are correct.
- [ ] Fonts render with expected glyphs; no tofu boxes or unexpected substitutions.
- [ ] Text has adequate contrast over images and backgrounds.
- [ ] Images are sharp at the intended display or print size.
- [ ] Watermarks, page numbers, and logos do not collide with content.
- [ ] Links, bookmarks, and annotations point to correct targets.

## Compliance for generated files

- [ ] Text uses only standard Latin fonts when created with `create_pdf.py`.
- [ ] All numeric coordinates are inside the page box.
- [ ] The generated spec is saved if the design may need iteration.
- [ ] Validation passed and the output path is absolute in the final reply.

## Honest reporting

State exactly what was checked. If no renderer was available, say "visual QA was not performed". If OCR was skipped, say the file may not be searchable. If a transform required an unconfigured tool, report the blocker instead of claiming success.
