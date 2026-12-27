# OCR model comparison (Week 3)

**Result:** `script/Devanagari` had the lowest character error rate (CER) over the five typed pages, 0.94%, so it is now the default model. `nep` was almost the same at 0.96%. The gap is one character out of 4,459, which is too small to show that one model is better than the other. `hin` was clearly worse at 3.14%.

The choice follows the rule written before scoring (`evaluation/README.md`): the model with the lowest CER over all pages is chosen.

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

All pages together (4,459 characters, 90 section numbers):

| Model | CER | WER | Wrong section numbers | Character errors |
|---|---|---|---|---|
| `hin` | 3.14% | 17.58% | 7 of 90 | 140 |
| `nep` | 0.96% | 7.55% | 3 of 90 | 43 |
| `script/Devanagari` | **0.94%** | **7.14%** | **2 of 90** | 42 |

WER is word error rate. `script/Devanagari` also had the lowest WER and the fewest wrong section numbers, but those differences from `nep` are small too.

By page:

| Page | Characters | `hin` CER | `nep` CER | `Devanagari` CER | `hin` WER | `nep` WER | `Devanagari` WER |
|---|---|---|---|---|---|---|---|
| 2 | 1077 | 2.97% | 1.11% | 1.02% | 16.40% | 8.47% | 7.41% |
| 23 | 1034 | 3.00% | 0.68% | 0.77% | 17.83% | 7.64% | 8.28% |
| 29 | 970 | 3.40% | 0.72% | 1.13% | 19.87% | 5.96% | 6.62% |
| 54 | 1002 | 3.19% | 1.10% | 0.80% | 15.76% | 6.06% | 5.45% |
| 62 | 376 | 3.19% | 1.60% | 1.06% | 19.70% | 12.12% | 9.09% |

`nep` was better on pages 23 and 29, and `script/Devanagari` on pages 2, 54 and 62. Neither model is better on every page.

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

**`hin` (140 errors)**
- Extra marks that are not on the page: 23 full stops, 12 anusvara (ं) and 16 spaces.
- Nepali-only letters read as Hindi ones: ङ as ड (7 times) and ञ as ज, ब or च.
- Vowel signs: ै read as े (9 times).
- Digits: an extra digit inside a number (१५० as १४५०) and ३ read as a letter.

**`nep` (43 errors)**
- Extra spaces inside words (14).
- The visarga ः read as a colon, and extra colons (7 in all).
- Opening brackets left out (4).
- Digits read as other digits: ५ as १, ४ or the English 2.

**`script/Devanagari` (42 errors)**
- Extra spaces inside words (17).
- Vowel signs: ै as े (5) and ौ as ो (3).
- ञ read as ज, or an extra ज before it.
- Stray marks: backticks and quote marks (3).

The extra spaces are the most common error for both of the better models. They split a word in two, which can stop the grammar matching a phrase.

## Limits

- Five pages from one Act, chosen for difficulty and not at random. The error rates are not an estimate for the whole Act or for other Acts.
- The 2082 PDF was exported from Word, so it is cleaner than a scanned Gazette. A scan is likely to give higher error rates.
- One person typed the pages, so typing mistakes are possible. On page 62, all three models read the mark after छन् as a colon. It was checked against the image and is a visarga (ः), as typed, so this is an OCR error in all three models.
- The gap between `nep` and `script/Devanagari` is one character. One typing mistake on any page could reverse the result.

## What changed in the code

- The default model in `backend/app/ocr/tesseract.py` is now `script/Devanagari`.
- The Dockerfile and CI now install `tesseract-ocr-script-deva` as well as `tesseract-ocr-nep`.
- The default still uses the installed model files. They are the smaller rounded type (`int_mode=1`), not the `tessdata_best` files scored here. To get the scored model, pass `--tessdata-dir ../data/tessdata_best`.
