# Development data

`act_2082.txt` is the OCR text of केही नेपाल ऐन संशोधन गर्ने ऐन, २०८२ (Some Nepal Acts Amendment Act, No. 6 of 2082), 62 pages.

| | |
|---|---|
| Source PDF SHA-256 | `fb766d92ecf2d02a53e48316c6c476426de38c52a05318523139c9029e09704a` |
| Page images | `pdftoppm` at 300 dpi |
| OCR | Tesseract, `hin` model, `--psm 6` |

The text is the raw OCR output, mistakes included. Clean-up happens in the parser so the original stays unchanged.

The Tesseract and Poppler versions were not recorded. Running the same settings again with Tesseract 5.5.4 and Poppler 26.11.0 gives slightly different text (see `docs/weekly/week02.md`), so do not regenerate this file: the tests depend on it.

This Act is used to write and tune the grammar, so results on it are development results, not accuracy figures. Held-out Acts never go in this folder. They are listed in `data/heldout-list.md`.
