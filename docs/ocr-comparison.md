# OCR model comparison (Week 3)

**Result:** `nep` and `script/Devanagari` tied on character error rate (CER) over the five typed pages, with 34 errors each (0.76%). `script/Devanagari` misread fewer section numbers (2 of 90 against 3 of 90) and had a lower word error rate (5.03% against 5.31%), so it is now the default model. `hin` was clearly worse at 2.89%.

The rule written before scoring (`evaluation/README.md`) chooses the model with the lowest CER. It had no rule for a tie. The tie-break on wrong section numbers was added on 27 December 2026, after the results were seen, and is recorded as such in `evaluation/README.md`.

## Set-up

| | |
|---|---|
| Date | 27 December 2026 |
| Pages | 2, 23, 29, 54 and 62 of the 2082 amending Act (PDF SHA-256 `fb766d92…9704a`), typed by hand by Shreeya. The reasons for choosing them are in `data/transcriptions/README.md`. |
| Models | `hin`, `nep` and `script/Devanagari` from `tessdata_best` 4.1.0. Hashes are in `data/tessdata_best/README.md`. |
| Settings | 300 dpi, `--psm 6`, the same for all three models |
| Tools | Tesseract 5.5.4, Leptonica 1.87.0, Poppler 26.11.0 |
| Machine | Apple M5 laptop on mains power |
| Scoring | `evaluation/ocr_accuracy.py`, rules in `evaluation/README.md` (written before scoring, commit `0bdb761`) |

The command for each model, from `backend/`:

```bash
.venv/bin/python -m app.ocr.run <act_2082.pdf> -l <model> --tessdata-dir ../data/tessdata_best -o results/week3/<model>.txt
.venv/bin/python ../evaluation/ocr_accuracy.py results/week3/hin.txt results/week3/nep.txt results/week3/Devanagari.txt
```

The whole Act (62 pages) was read, and the five typed pages were scored. The OCR output is in `backend/results/week3/`, which is not in git.

## Results

All pages together (4,466 characters, 735 words, 90 section numbers):

| Model | CER | WER | Wrong section numbers | Character errors |
|---|---|---|---|---|
| `hin` | 2.89% | 15.10% | 7 of 90 | 129 |
| `nep` | **0.76%** | 5.31% | 3 of 90 | 34 |
| `script/Devanagari` | **0.76%** | **5.03%** | **2 of 90** | 34 |

WER is word error rate. The differences between `nep` and `script/Devanagari` on WER and section numbers are small too.

By page:

| Page | Characters | `hin` CER | `nep` CER | `Devanagari` CER | `hin` WER | `nep` WER | `Devanagari` WER |
|---|---|---|---|---|---|---|---|
| 2 | 1081 | 2.59% | 0.74% | 0.65% | 11.92% | 4.15% | 3.11% |
| 23 | 1037 | 2.70% | 0.39% | 0.48% | 13.75% | 3.75% | 4.38% |
| 29 | 970 | 3.30% | 0.72% | 1.03% | 19.87% | 5.96% | 5.96% |
| 54 | 1001 | 3.30% | 1.20% | 0.90% | 16.46% | 7.32% | 6.71% |
| 62 | 377 | 2.12% | 0.80% | 0.80% | 13.43% | 5.97% | 5.97% |

`nep` had the lower CER on pages 23 and 29, `script/Devanagari` on pages 2 and 54, and they were equal on page 62. Neither model is better on every page.

Wrong section numbers:

| Model | Page | Printed | Read as |
|---|---|---|---|
| `hin` | 2 | ग२ | गर२ |
| `hin` | 2 | ३ख | इख |
| `hin` | 2 | ञ२ | जर२ |
| `hin` | 2 | ञ३ | ज३ |
| `hin` | 54 | ३ | डे |
| `hin` | 62 | १५० | १४५० |
| `hin` | 62 | १२५ | १२४५ |
| `nep` | 29 | ५ | १ |
| `nep` | 62 | २ | २२ |
| `nep` | 62 | १२५ | १२४ |
| `script/Devanagari` | 2 | ञ२ | जञ२ |
| `script/Devanagari` | 2 | ञ३ | जञ |

The `nep` mistakes are the dangerous kind. १२५ read as १२४ is still a valid section number, so the parser would accept it and change the wrong section. The `script/Devanagari` mistakes put an extra or missing letter in a clause label, which is easier to notice.

## Time

For the whole Act, 62 pages:

| Model | Rendering | OCR | OCR per page | Total |
|---|---|---|---|---|
| `hin` | 17.9 s | 58.0 s | 0.94 s | 75.9 s |
| `nep` | 18.1 s | 58.1 s | 0.94 s | 76.2 s |
| `script/Devanagari` | 18.1 s | 59.1 s | 0.95 s | 77.1 s |

Each model was timed once. Speed does not separate them. These times are not comparable with Week 2, which used the smaller installed models on battery power.

## Main kinds of mistake

Counted from the character alignment on the five pages.

**`hin` (129 errors)**
- Extra marks that are not on the page: 23 full stops, 12 anusvara (ं) and 9 spaces.
- Nepali-only letters read as Hindi ones: ङ as ड (7 times) and ञ as ज, ब or च.
- Vowel signs: ै read as े (9 times).
- Digits: an extra digit inside a number (१५० as १४५०) and ३ read as a letter.

**`nep` (34 errors)**
- Extra spaces (7).
- Colons: 4 extra, 1 left out, and 1 visarga read as a colon.
- Opening brackets left out (4).
- Digits read as other digits: ५ as १, ४ or the English 2.

**`script/Devanagari` (34 errors)**
- Extra spaces (10).
- Vowel signs: ै as े (5) and ौ as ो (3).
- ञ read as ज, or an extra ज before it.
- Stray marks: backticks and quote marks (3).

Extra spaces are the most common error for both of the better models. A space inside a word splits it in two, which can stop the grammar matching a phrase.

## Limits

- Five pages from one Act, chosen for difficulty and not at random. The error rates are not an estimate for the whole Act or for other Acts.
- The 2082 PDF was exported from Word, so it is cleaner than a scanned Gazette. A scan is likely to give higher error rates.
- One person typed the pages, so typing mistakes are possible. See "Checking the typed pages" below.
- `nep` and `script/Devanagari` tie on CER. Before the three colons were corrected, `script/Devanagari` was one character ahead, so one typing decision is enough to change the order.

## Checking the typed pages (2.3)

The typed pages were checked a second time on 27 December 2026, after the first scoring. Three things were compared with each typed page: the page image, the OCR output of all three models, and the PDF's own text layer. The text layer is not usable as a transcription, because its conjuncts come out wrong, but it does record where the Word document had spaces and which mark was typed.

**Corrected spaces:** ten, all confirmed by the text layer.

| Page | Was | Now |
|---|---|---|
| 2 | `ऐन,२०१८` (line 2), `ऐन,२०१९`, `ऐन,२०२०` (line 11) | `ऐन, २०१८`, `ऐन, २०१९`, `ऐन, २०२०` |
| 2 | `(११)"भन्ने` | `(११)" भन्ने` |
| 23 | `उत्पादन,प्रशोधन`, `लगाउन,नियन्त्रण`, `पशु,पशुजन्य` | a space after each comma |
| 54 | `पर्नेछ। "` | `पर्नेछ।"` |
| 62 | `ऐन,२०२०,`, `ऐन,२०६३ ।` | `ऐन, २०२०,`, `ऐन, २०६३।` |

No letters or digits were wrong. Every other place where the models disagreed with the typing was checked, and the typing was right (for example वन and पूरक on page 54, and सम्झौता on pages 2 and 29). The pages were scored again after the corrections.

**Corrected marks:** three visargas changed to colons. In this font a colon and a visarga look the same, so the image cannot settle it. The text layer stores the mark in छः- (after छ) as a visarga, but stores a colon in `छन्:-` on page 29, and in `खारेजी:` and `छन्:-` on page 62. The typed pages had a visarga in all three. They now have colons, to match the character in the source document.

CER over all five pages at each stage:

| Typed pages | `hin` | `nep` | `script/Devanagari` |
|---|---|---|---|
| As first typed | 3.14% | 0.96% | 0.94% |
| After the ten spaces | 2.93% | 0.81% | 0.78% |
| After the three colons (final) | 2.89% | 0.76% | 0.76% |

## What changed in the code

- The default model in `backend/app/ocr/tesseract.py` is now `script/Devanagari`.
- The Dockerfile and CI now install `tesseract-ocr-script-deva` as well as `tesseract-ocr-nep`.
- That package installs the model as `Devanagari`, not `script/Devanagari`. The OCR command now accepts either name when no model folder is chosen. Before this fix the default failed in Docker, and CI did not notice because the Nepali OCR test skipped itself.
- The default still uses the installed model files. They are the smaller rounded type (`int_mode=1`), not the `tessdata_best` files scored here. To get the scored model, pass `--tessdata-dir ../data/tessdata_best`.

## Scanned Gazette page (3.5)

The 2082 Act is a Word export, so one real scan was found to see how the pipeline copes with one.

| | |
|---|---|
| Source | Nepal Rajpatra Part 2, 2034 BS, scanned by eGangotri at Nepal Sanskrit University, Dang. Internet Archive item `caxf-nepal-rajpatra-bhag-2-nepali-law-journal-kathmandu`, licence CC0 1.0. Downloaded on 27 December 2026. |
| File | 48 pages, 20,442,909 bytes, SHA-256 `ced308f7cb2c4a787269131134dff731e172c67693029fd066b46ca797d4f389`. Stored in `data/pdfs/`, not in git. |
| Contents | Acts No. 21 to 26 of 2034. Nos. 21 to 24 are amending Acts (Industrial Enterprise, Commercial Bank, National Transport Management, Royal Nepal Airlines Corporation). No. 25 is the मालपोत ऐन, २०३४, a new principal Act. |
| Page chosen | PDF page 24 (printed page २४), in the मालपोत ऐन, २०३४. It is not an amending Act, so it cannot be part of the held-out set of amending Acts. |
| Model | `script/Devanagari` from `tessdata_best`, the same settings as above |

The whole issue was read once. Rendering took 282.3 s (5.88 s per page) and OCR 191.9 s (4.00 s per page), 474.2 s in all. That is about four times slower per page than the 2082 Act, because the scanned pages are larger colour images.

This page has not been typed, so it has no error rate. Looking at the output against the image shows problems the 2082 pages did not have:

- The scan cuts off the right edge of some lines, so the ends of those words are missing from the output.
- The old typeface prints अ in a form close to श्र, and OCR reads it as श्र (श्रधीनमा for अधीनमा).
- The digitisation label at the top of each page ("Digitization: eGangotri…") is read as text.
- Stains and show-through from the back of the page add stray marks such as `!`, `;` and `ft`.

The clean-up step will need rules for the header label and the old अ form before scanned Gazettes can be parsed.
