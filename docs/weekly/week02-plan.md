# Week 2 Plan: OCR pipeline

The Week 2 goals from the Week 1 log, split over three days.

## Day 1: storing PDFs and rendering pages

- [x] `app/ocr/storage.py`: check that an upload is a PDF, name it by its SHA-256 hash and copy it into `data/pdfs/`. Storing the same file twice keeps one copy.
- [x] `app/ocr/render.py`: render pages to PNG at 300 dpi with `pdftoppm`, optionally a page range. Clear errors when `pdftoppm` is missing or the PDF is broken.
- [x] `PDF_STORE_DIR` setting, so the storage folder can be changed.
- [x] Tests for both, using a small PDF made inside the tests (no Gazette file in git).
- [x] CI installs `poppler-utils` so the render tests run there too.

## Day 2: Tesseract and the OCR command

- [x] `app/ocr/tesseract.py`: run Tesseract with `-l nep --psm 6` on each page image and return the text per page.
- [x] `python -m app.ocr.run <file.pdf>`: store the PDF, render, OCR and write one text file, with page markers, to `data/transcriptions/` or a chosen path.
- [x] Tests for the Tesseract step (skipped if Tesseract or the Nepali data is missing) and for the command.
- [x] Install `poppler-utils`, `tesseract-ocr` and `tesseract-ocr-nep` in the backend Docker image and in CI.

## Day 3: timing, transcription pages and the log

- [x] OCR a full Gazette Act and record the time per page and in total.
- [x] Compare the new OCR output with `data/dev/act_2082.txt` and run the parser demo on it.
- [x] Choose 3–5 pages to transcribe by hand for the Week 3 OCR model comparison, with the reason for each choice.
- [x] Write `docs/weekly/week02.md`, update the README.

## Day 1 notes

- Tests: 42 / 42 passing (23 from Week 1, 10 storage, 9 render). `ruff check` clean.
- The render tests need `pdftoppm` and `pdfinfo`. They are skipped where Poppler is missing, and CI now installs it, so they do run on every push.
- pdftoppm rounds the image size up to a whole pixel: an A4 page at 300 dpi is 2480 px wide, not 2479.
- `render_pages` deletes old `page-*.png` files in the output folder first, so pages from an earlier, longer PDF are never mixed in.
- The storage copies to a temporary file and then renames it, so a half-copied PDF never has a hash name.
- No real Gazette PDF is in `data/pdfs/` yet. One is needed for the Day 3 timing.

## Day 2 notes

- Tests: 51 / 51 passing (9 new: 4 Tesseract, 5 command). `ruff check` clean.
- Each page in the text file starts with a marker line such as `=== page 3 ===`, so an instruction can be traced to its page. The parser's clean-up removes these lines.
- The command does not replace an existing text file unless `--force` is given, because hand-corrected transcriptions are kept in the same folder.
- `--language` chooses the Tesseract model, ready for the Week 3 comparison. `act_2082.txt` was made with `hin`, but the new command uses `nep` by default, so the Day 3 comparison should run both.
- The Nepali test reads a small drawn image of the 2082 Act's title, not a scan. It shows that the step works, not how accurate the OCR is.
- The backend Docker image builds with the new packages, and the OCR command reads the Nepali test page inside the container.
- Inside Docker, the `api` container has no `data/` folder mounted yet. That is needed when uploads arrive (Week 13).
- Still needed for Day 3: a real Gazette PDF.

## Day 3 notes

- Tests: 52 / 52 passing (1 new, for the timing summary). `ruff check` clean.
- The PDF used has the same SHA-256 as the one recorded in `data/dev/README.md`.
- The OCR command now prints the time per page, and the rendering and OCR totals.
- Full Act with `nep`: 89.0 s for 62 pages. With `hin`: 103.8 s.
- Parsed instructions: 162 on `act_2082.txt`, 154 on the new `hin` text, 151 on the new `nep` text. The reasons are in `week02.md`.
- Pages to transcribe: 2, 23, 29, 54 and 62. See `data/transcriptions/README.md`.
