# OCR models for the Week 3 comparison

Three Tesseract models from the official `tessdata_best` repository, release 4.1.0 (commit `e2aad9b983032bb1beff9133104a67cdbb87ca4d`), downloaded on 23 December 2026. Licence: Apache 2.0. Source: https://github.com/tesseract-ocr/tessdata_best

The model files are not in git because they are large. The SHA-256 hashes show whether a new download is the same file.

| Model | File | Size (bytes) | SHA-256 |
|---|---|---|---|
| `hin` | `hin.traineddata` | 11,895,564 | `bd2e65a2184af08a167b0be2439e91fa5edbc4394399ca2f692b843ae26e78d6` |
| `nep` | `nep.traineddata` | 12,387,399 | `54907633d05bb9fae7dbfb3d8a61ddf2f579127375aa53b8afc657efb34a79f0` |
| `script/Devanagari` | `script/Devanagari.traineddata` | 28,561,664 | `7ffe34c3cf6d512d2713a83c1f7ca580ae19e2e17d2b71c3f70e225652f907ce` |

## Download them again

From this folder:

```bash
mkdir -p script
for m in hin nep script/Devanagari; do
  curl -fL -o $m.traineddata https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/4.1.0/$m.traineddata
done
shasum -a 256 *.traineddata script/*.traineddata
```

## How they differ from the installed models

The models that Homebrew installs (`tesseract-lang` 4.1.0) are different files. `combine_tessdata -l <file>` prints `int_mode=1` for the installed `hin`, `nep` and `script/Devanagari`, and `int_mode=0` for the three files here. `int_mode=1` means the model's weights were rounded to whole numbers, which makes it smaller and faster. The Week 2 results used the installed models, so they cannot be compared directly with the Week 3 results.
