# Transcriptions

Text typed by hand from page images, used to measure OCR accuracy. The OCR command also writes its raw output here by default, so keep the two apart by file name.

## Pages chosen for the Week 3 OCR model comparison

All five are from the 2082 amending Act (PDF SHA-256 `fb766d92…9704a`, see `data/dev/README.md`). The PDF page number and the printed page number are the same.

| Page | Why it was chosen |
|---|---|
| 2 | Six amended Acts on one page, with the most digits of any page. Short instructions with section numbers such as ३ख and २क, which both models can misread. |
| 23 | Continuous text with no amendment instruction. Shows how well ordinary sentences and conjuncts such as ङ्क्र are read. |
| 29 | Text being inserted, with letter-suffixed subsections (६क, ९क, ९ख, ९ग). Finding the right provision depends on these (FR5). |
| 54 | The page where the `nep` and `hin` outputs differ most (3.2% of characters). Mixes inserted text, word substitutions and amounts of money, with both straight and curly quotes. |
| 62 | Section 78, the only repeal in the Act, and three-digit section numbers. A short page. |

These pages were picked to cover different difficulties, not at random, so their error rate is not an estimate for the whole Act.

## Page images

The images are in `images/` (`page-02.png` and so on). They are not in git. To make them again, run this from the repository folder:

```bash
for p in 2 23 29 54 62; do
  pdftoppm -r 300 -png -f $p -l $p data/pdfs/fb766d92ecf2d02a53e48316c6c476426de38c52a05318523139c9029e09704a.pdf data/transcriptions/images/page
done
```

Made with Poppler 26.11.0. Each image is 1748 x 2481 pixels.

## How to transcribe

- Type from the page image, not by correcting OCR output. Otherwise mistakes that look right are easily missed.
- Type exactly what is printed, including any spelling mistakes in the Act and the page number at the bottom.
- Keep the printed line breaks. Leave out the grey diagonal watermark.
- Save each page as `act_2082_page_02.txt`, and so on, in UTF-8.
