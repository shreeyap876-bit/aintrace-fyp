# Week 3 Plan: OCR model comparison

**Goal:** measure which Tesseract model reads Nepali Gazette text best, and choose one using evidence.

**Models:** `hin`, `nep` and `script/Devanagari`, all from `tessdata_best`.

**Measures:** character error rate (CER), word error rate (WER), and wrong section numbers counted separately.

## Day 1: page images, models and first pages

- [x] 1.1 Make 300 dpi images of pages 2, 23, 29, 54 and 62.
- [x] 1.2 Download the three `tessdata_best` models. Record their source and SHA-256. (The installed `hin` and `nep` are about 1 MB each, which points to the smaller "fast" versions.)
- [x] 1.3 Add an option to the OCR command to choose the model folder, with a test.
- [x] 1.4 Type page 62 by hand.
- [x] 1.5 Type page 2 by hand.
- [x] 1.6 Type page 23 by hand.
- [x] 1.7 Literature review: write the outline, using the five themes in Section 3.2 of the proposal.
- [x] 1.8 Run the tests, commit and push.

## Day 2: last pages and the scoring script

- [x] 2.1 Type page 29 by hand.
- [x] 2.2 Type page 54 by hand.
- [x] 2.3 Check all five typed pages against the images.
- [x] 2.4 Write down the scoring rules before seeing any results: spaces, line breaks, invisible joiners and quote marks.
- [x] 2.5 Write `evaluation/ocr_accuracy.py`: CER, WER and wrong section numbers.
- [x] 2.6 Test the script on small examples with known answers.
- [x] 2.7 Literature review: write the rule-based and LLM consolidation parts.
- [x] 2.8 Run the tests, commit and push.

## Day 3: results and decision

- [x] 3.1 Run the three models on the five pages with the same settings. Record the tool versions and times.
- [x] 3.2 Score each model and write the results table in `docs/ocr-comparison.md`.
- [x] 3.3 List the main kinds of mistake each model makes.
- [x] 3.4 Choose the model with the lowest CER, as the proposal says. Update the OCR command if the default changes.
- [x] 3.5 Look for one scanned Gazette page to test on. It must not come from a held-out Act.
- [x] 3.6 Literature review: write the Nepali OCR, dated-versions and platform parts.
- [x] 3.7 Write `docs/weekly/week03.md`.
- [x] 3.8 Run the tests, commit and push.

Typing (1.4-1.6, 2.1-2.3) is done by Shreeya from the page images only, following `data/transcriptions/README.md`, without looking at OCR output first. The literature review is for M2, estimated for about 27 December 2026 (check the handbook); the research gap and final check follow in Week 4.

## Limits to state in the report

- Five pages from one Act, chosen for difficulty and not at random.
- The 2082 PDF was exported from Word, so it is cleaner than a scan. OCR is still needed: its old fonts make copied text unusable.
- Typed by one person, so typing mistakes are possible.

## Jira

KAN-17 covers the typing and the scoring script (Days 1 and 2), with KAN-54 for the scoring rules and KAN-55 for the script. KAN-18 covers the models and the comparison (1.2, 1.3 and Day 3).

## Day 1 notes

- Tests: 57 / 57 passing (5 new, for the model folder option). `ruff check` clean.
- Still to do from Day 1: typing pages 62, 2 and 23 (1.4 to 1.6).
- Page images are in `data/transcriptions/images/`, not in git. The command to make them again is in `data/transcriptions/README.md`.
- The three models are in `data/tessdata_best/`, not in git. Their source, sizes and SHA-256 hashes are in the README there.
- The installed `hin`, `nep` and `script/Devanagari` are all the smaller, rounded type (`int_mode=1`). The downloaded ones are not (`int_mode=0`). The Week 2 figures therefore came from the smaller models.
- `--tessdata-dir` chooses the model folder. If a model is missing from that folder the command stops, and does not use the installed one instead.
- All three downloaded models ran on page 62. This only checked that they work. Nothing was scored.
- 1.7: the literature review draft already has sections for all five themes in Section 3.2 of the proposal, so no separate outline was made.

## Day 2 notes

- Tests: 82 / 82 passing (25 new, for the scoring script). `ruff check` clean, and CI now checks `evaluation/` too.
- Still to do: typing all five pages (1.4 to 1.6, 2.1 and 2.2) and checking them (2.3). Day 3 cannot start scoring until they are typed.
- 2.4: the scoring rules are in `evaluation/README.md`. They were committed before the script, and no model has been scored yet.
- 2.6: the script was tested only on short made-up examples, not on OCR output from the chosen pages.
- 2.7: the literature review draft already covers rule-based consolidation (3.1 and 3.2) and LLM consolidation (3.3 and 3.4).

## Day 3 notes

- Typing (1.4 to 1.6, 2.1, 2.2) done by Shreeya. 2.3 done on 27 December against the images, the OCR output and the PDF text layer: ten spaces corrected and three visargas changed to colons (to match the PDF text layer), then re-scored. `nep` and `script/Devanagari` tie on CER; tie-break on wrong section numbers added to `evaluation/README.md`.
- 3.1 to 3.3: results in `docs/ocr-comparison.md`. Final CER: `script/Devanagari` 0.76%, `nep` 0.76%, `hin` 2.89%.
- 3.4: default changed to `script/Devanagari`. Dockerfile and CI install `tesseract-ocr-script-deva`.
- 3.5: page 24 of a scanned 2034 BS Rajpatra Part 2 (मालपोत ऐन, २०३४, a principal Act). Source and results in `docs/ocr-comparison.md`.
- 3.6: already covered in the literature review (sections 1.3, 3.5, 3.6 and 3.8), which has been submitted for M2.
- Tests: 82 / 82 passing, `ruff check` clean.
