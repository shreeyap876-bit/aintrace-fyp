# Week 2 Progress Log: AinTrace

**Student:** Shreeya Parajuli (2508853) · **Supervisor:** Chiranjivi Khanal
**Week:** 2 of 20 · **Dates:** 18 to 20 December 2026 · **Meeting date:** ____

## 1. What was done this week

**1. Storing PDFs and rendering pages**
- Each PDF is checked, named by its SHA-256 hash and stored once in `data/pdfs/` (not in git).
- Pages are rendered to PNG at 300 dpi with `pdftoppm`.

**2. OCR command**
- `python -m app.ocr.run <file.pdf>` stores the PDF, renders it, reads each page with Tesseract (`--psm 6`) and writes one text file with page markers.
- It prints the time for each page, then the rendering and OCR totals.
- Poppler and Tesseract with Nepali are installed in the backend Docker image and in CI.

**3. Time to process a full Act**

The 2082 amending Act, 62 A5 pages at 300 dpi, one page at a time, on an Apple M5 laptop on battery (Tesseract 5.5.4, Poppler 26.11.0):

| | `nep` model | `hin` model |
|---|---|---|
| Rendering | 35.5 s (0.57 s per page) | 35.6 s (0.57 s per page) |
| OCR | 53.5 s (0.86 s per page) | 68.2 s (1.10 s per page) |
| Fastest page | page 62, 0.45 s | page 62, 0.54 s |
| Slowest page | page 2, 0.99 s | page 2, 1.27 s |
| **Total** | **89.0 s** | **103.8 s** |

A second `nep` run took 88.9 s and gave exactly the same text. The `hin` model was timed once.

**4. New OCR output compared with `data/dev/act_2082.txt`**

| Text | Characters that differ | Instructions found | Parsed | Flagged | Skipped |
|---|---|---|---|---|---|
| `act_2082.txt` (`hin`, Week 1) | - | 185 | 162 | 23 | 9 |
| New run, `hin` | 0.38% | 182 | 154 | 28 | 9 |
| New run, `nep` | 1.71% | 189 | 151 | 38 | 2 |

The difference is the edit distance, ignoring spacing and invisible joiner characters. It shows how far the texts differ, **not** which one is right. The parser counts are development results, not accuracy figures.

**5. Pages to transcribe**
- Five pages chosen for the Week 3 comparison: 2, 23, 29, 54 and 62. The reasons and typing rules are in `data/transcriptions/README.md`.

**6. Tests**
- 52 / 52 passing on the development laptop, `ruff check` clean.

## 2. What can be shown

1. The OCR command running on a few pages: `python -m app.ocr.run act_2082.pdf --first-page 1 --last-page 3`.
2. The text file it writes, with page markers.
3. The parser demo on the old and new text, and the table above.
4. The five chosen pages.

## 3. Problems and decisions

- **The Week 1 text cannot be reproduced exactly.** The same model and settings on this laptop change 0.38% of the characters, and that alone moves the parsed count from 162 to 154. The tool versions behind `act_2082.txt` were not recorded, so different versions are the likely cause but this is not confirmed. From now on, versions are recorded with each result. `act_2082.txt` stays as it is, because the tests depend on it.
- **`nep` seems to read words better but parses less.** It gets words such as सम्झौता, सञ्चय and सङ्ख्या right where `hin` does not. But the clean-up table was written for `hin` mistakes, and `nep` makes different ones: stray marks (`को-`, `को.`) and digits read as letters (दफा ३ख as दफा उख). One stray mark is enough for the grammar to refuse a sentence. Neither model should be chosen on the parsed count alone.
- **Wrong section numbers are the serious errors.** On page 12, `nep` reads दफा ५६ as दफा ५१६, and the instruction still parses, with the wrong section as its target. Flagging does not catch this, so the editor has to check the numbers against the page image.
- **This PDF is not a scan.** It was exported from Word, so its pages are clean apart from a watermark. Scanned Gazettes will probably be slower and less accurate, so these figures are a best case.
- **OCR of an Act takes about a minute and a half**, too long for a web request. This supports running it as a background job (FR1).

## 4. Plan for next week (Week 3: OCR model comparison)

- Transcribe the five pages by hand.
- Write a script in `evaluation/` for character and word error rates, and count errors in section numbers separately.
- Compare `nep` and `hin` on the five pages and choose the default model.
- Extend the clean-up table for the chosen model, without guessing section numbers.
- Find at least one scanned Gazette PDF to test the pipeline on.

## 5. Questions for the supervisor

1. Are five pages enough for the OCR comparison, or should pages from a second Act be added?
2. Should the comparison include a scanned Gazette, since the 2082 Act PDF was exported from Word?

## 6. Supervisor comments

_______________________________________________

_______________________________________________
