# Week 3 Progress Log: AinTrace

**Student:** Shreeya Parajuli (2508853) · **Supervisor:** Chiranjivi Khanal
**Week:** 3 · **Dates:** 23 to 27 December 2026 · **Meeting date:** ____

## 1. What was done this week

**1. Typed pages**
- Pages 2, 23, 29, 54 and 62 of the 2082 amending Act were typed by hand from 300 dpi page images (4,466 characters in all). They are in `data/transcriptions/`.
- They were checked again against the images and the PDF's text layer. Ten spaces were corrected, and three visargas became colons to match the PDF's text layer. The models were then scored again.

**2. OCR models**
- Three `tessdata_best` 4.1.0 models were downloaded: `hin`, `nep` and `script/Devanagari`. Their source and SHA-256 hashes are in `data/tessdata_best/README.md`.
- The installed models turned out to be the smaller rounded type (`int_mode=1`), so the Week 2 figures came from those.
- `--tessdata-dir` was added to the OCR command to choose the model folder.

**3. Scoring script**
- The scoring rules were written and committed before any model was scored (`evaluation/README.md`).
- `evaluation/ocr_accuracy.py` gives the character error rate (CER), word error rate (WER) and wrong section numbers.

**4. Comparison**

All five pages together, Tesseract 5.5.4, `--psm 6`, 300 dpi:

| Model | CER | WER | Wrong section numbers |
|---|---|---|---|
| `hin` | 2.89% | 15.10% | 7 of 90 |
| `nep` | 0.76% | 5.31% | 3 of 90 |
| `script/Devanagari` | 0.76% | 5.03% | 2 of 90 |

Per-page results, the wrong numbers and the main kinds of mistake are in `docs/ocr-comparison.md`. Reading the whole Act took 76 to 77 s with each model.

**5. Default model**
- `nep` and `script/Devanagari` tied on CER. `script/Devanagari` misread fewer section numbers, so it is now the default. The Dockerfile and CI install it too.

**6. Scanned Gazette page**
- A scanned 2034 BS Nepal Rajpatra Part 2 (48 pages, CC0, from the Internet Archive) was read with the new default. Page 24, from the मालपोत ऐन, २०३४, was chosen as the test page because it is a principal Act, not an amending one.
- OCR took 4.00 s per page, about four times the 2082 Act. The scan cuts off line ends, and the old form of अ is read as श्र. Details are in `docs/ocr-comparison.md`.

**7. Tests**
- 82 / 82 passing on the development laptop, `ruff check` clean.

## 2. What can be shown

1. A typed page next to its page image.
2. The scoring script run on the three OCR files, and its table.
3. `docs/ocr-comparison.md`, with the list of wrong section numbers.

## 3. Problems and decisions

- **`nep` and `script/Devanagari` tied.** Both had 34 character errors out of 4,466. The rule fixed before scoring had no tie-break, so one was added after the results were seen: fewer wrong section numbers, then lower WER. It is recorded with its date in `evaluation/README.md`.
- **Wrong section numbers matter more than CER.** `nep` read दफा १२५ as १२४, which is still a valid number, so the parser would change the wrong section. The `script/Devanagari` mistakes were in clause labels (ञ२ read as जञ२), which are easier to notice.
- **`hin` is not suitable.** Its CER is more than three times higher. It reads Nepali letters such as ङ and ञ as Hindi ones and adds full stops and anusvara that are not on the page. The Week 1 development text came from `hin`.
- **The default uses the installed model files, not the scored ones.** The installed `script/Devanagari` is the smaller rounded type. Whether to use the `tessdata_best` files by default is still open.
- **Colon or visarga.** They look the same in this font, so the image could not settle it. The PDF's text layer has a colon in three places where the typed pages had a visarga (page 29 छन्:-, page 62 खारेजी: and छन्:-). The typed pages were changed to colons to match it.
- **Scans are much harder than the 2082 PDF.** On the 2034 scan, OCR misses cut-off line ends, reads the old अ as श्र and picks up the digitisation label. The page has not been typed, so there is no error rate for it yet.

## 4. Plan for next week (Week 4)

- Decide whether the default should use the `tessdata_best` model files.
- Type page 24 of the 2034 scan and score it, to measure the drop on a real scan.
- Finish the literature review: the research gap and the final check.

## 5. Questions for the supervisor

1. The two best models tied on CER, and the tie-break was added after the results were seen. Is that acceptable if it is stated openly, or should more pages be typed before the choice is final?
2. Should the default use the larger `tessdata_best` model files, even though they are not installed by the system package?

## 6. Supervisor comments

_______________________________________________

_______________________________________________
