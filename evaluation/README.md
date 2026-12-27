# Evaluation

## OCR accuracy: scoring rules

Written on 25 December 2026, before any model was scored, so that the rules could not be chosen to suit a result. If a rule changes later, the change and the reason are recorded here and every model is scored again.

Each typed page in `data/transcriptions/` is compared with the OCR text of the same page. The typed page is treated as correct.

### Made the same in both texts before comparing

| What | Rule | Why |
|---|---|---|
| Line breaks | A line break, tab or run of spaces becomes one space. Spaces at the start and end are removed. | Where a line ends is page layout, not wording. |
| Spaces | One space counts as one character. A missing or extra space between words is an error. | A missing space joins two words, which the parser may not accept. |
| Invisible joiners | Zero-width joiner, non-joiner, zero-width space and byte order mark are removed. | They cannot be seen on the page, so a typist cannot know whether they are there. |
| Quote marks | Curly quotes become straight ones. Double and single quotes stay different. | The shape does not change the meaning. A missing quote mark still counts, because quotes show where inserted words begin and end. |
| Unicode form | Both texts are put in NFC form. | The same letter can be stored in more than one way. |

Nothing else is changed. Punctuation, page numbers, and Nepali digits read as English digits all count as errors in the two rates below. So does any text OCR picks up from the watermark.

### Measures

- **Character error rate (CER)** = (wrong + missing + extra characters) / characters in the typed page. Characters are Unicode code points, so a vowel sign counts separately from its consonant.
- **Word error rate (WER)** = the same sum over words. Words are split at spaces, and punctuation stays attached to its word.
- **Wrong section numbers** = how many provision numbers in the typed page were not read correctly, out of all of them.

The wrong, missing and extra counts are the smallest number that turns one text into the other (Levenshtein distance). For all pages together, the errors are added up and divided by the total length, so a long page counts for more than a short one. Both rates can be above 100% if OCR adds a lot of text.

The model with the lowest CER over all pages is chosen, as the proposal says. The other two measures are reported next to it.

**Added on 27 December 2026, after the Week 3 results were seen:** if two models have the same CER, the one with fewer wrong section numbers is chosen, then the one with the lower WER. This was needed because `nep` and `script/Devanagari` tied at 34 character errors. Wrong section numbers come first because a misread number can still parse and change the wrong section.

### What counts as a section number

1. Numbers after दफा or उपदफा, including lists such as दफा ५, ६ र ७ख.
2. Labels in brackets, such as (१), (९क) and (ख).
3. Numbers of up to three digits followed by a full stop, such as ७८. or ३ज.

A number is correct only if all its digits and its letter are correct, with no extra ones. ५६ read as ५१६ is one wrong number. Spaces and punctuation around the number are ignored here, and an English digit with the same value is accepted, because it still points to the same provision. Numbers that OCR invents where the page has none are not counted here, but they do raise the CER.

## Running the script

From the `backend` folder, with one OCR text file for each model:

```bash
python ../evaluation/ocr_accuracy.py hin.txt nep.txt devanagari.txt
```

The OCR files are written by `python -m app.ocr.run`. The script finds the typed pages in `data/transcriptions/` by name (`act_2082_page_02.txt`) and scores only those. It prints a table for each page and for all pages together, then lists every section number that was read wrongly. It stops with an error if an OCR file lacks one of the typed pages. The tests are in `backend/tests/test_ocr_accuracy.py`.
