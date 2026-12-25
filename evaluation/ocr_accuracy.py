"""Scores OCR text against pages typed by hand.

Run from the backend folder, with one OCR text file for each model:
    python ../evaluation/ocr_accuracy.py hin.txt nep.txt

The OCR files are the ones written by app.ocr.run, with a marker line before each
page. Only pages that have been typed are scored. The rules are in README.md.
"""

import argparse
import re
import sys
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

TYPED_DIR = Path(__file__).resolve().parents[1] / "data" / "transcriptions"
TYPED_NAME = re.compile(r"_page_(\d+)\.txt$")
PAGE_MARKER = re.compile(r"^=== page (\d+) ===$", re.MULTILINE)

INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff"))
QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"})
ENGLISH_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

# A letter belongs to the number (३ख) only if no other Devanagari letter or sign follows it,
# so the को in "५को" is not taken as a suffix.
NUMBER = r"[०-९0-9]+(?:[क-ह](?![\u0900-\u0963\u0971-\u097f]))?"
SHORT_NUMBER = NUMBER.replace("]+", "]{1,3}", 1)
AFTER_DAFA = re.compile(rf"दफा\s*\(?{NUMBER}\)?(?:\s*(?:,|र|वा|देखि)\s*\(?{NUMBER}\)?)*")
IN_BRACKETS = re.compile(rf"\(\s*({SHORT_NUMBER}|[क-ह][०-९0-9]*)\s*\)")
BEFORE_STOP = re.compile(rf"(?<!\S)({SHORT_NUMBER})\.(?=\s|$)")


def normalise(text: str) -> str:
    """Remove the differences that the scoring rules ignore."""
    text = unicodedata.normalize("NFC", text).translate(INVISIBLE).translate(QUOTES)
    return " ".join(text.split())


def align(typed: Sequence, ocr: Sequence) -> tuple[int, list[tuple[int | None, int | None]]]:
    """Return the edit distance and the matching positions in both texts.

    A pair is (position in typed, position in ocr). None on one side means the item
    is missing from that text.
    """
    missing, extra = 1, 2  # 0 means a pair, equal or not
    distances = list(range(len(ocr) + 1))
    steps = [bytearray([extra]) * (len(ocr) + 1)]
    for i, wanted in enumerate(typed, 1):
        previous, distances = distances, [i]
        row = bytearray([missing])
        for j, found in enumerate(ocr, 1):
            choices = (
                previous[j - 1] + (wanted != found),
                previous[j] + 1,
                distances[j - 1] + 1,
            )
            best = min(choices)
            distances.append(best)
            row.append(choices.index(best))
        steps.append(row)

    pairs = []
    i, j = len(typed), len(ocr)
    while i or j:
        step = steps[i][j]
        i -= step != extra
        j -= step != missing
        pairs.append((None if step == extra else i, None if step == missing else j))
    return distances[-1], pairs[::-1]


def section_numbers(text: str) -> list[tuple[int, int]]:
    """Start and end of every provision number in the text."""
    spans = {match.span(1) for match in IN_BRACKETS.finditer(text)}
    spans |= {match.span(1) for match in BEFORE_STOP.finditer(text)}
    for mention in AFTER_DAFA.finditer(text):
        for number in re.compile(NUMBER).finditer(text, *mention.span()):
            spans.add(number.span())
    return sorted(spans)


def number_value(text: str) -> str:
    """Only the digits, letters and vowel signs, with English digits made Nepali."""
    kept = (char for char in text if unicodedata.category(char)[0] in "LMN")
    return "".join(kept).translate(ENGLISH_DIGITS)


def read_as(span: tuple[int, int], pairs: list, ocr: str) -> str:
    """The OCR text at the place of one number, with extra characters touching it."""
    inside = [k for k, (i, _) in enumerate(pairs) if i is not None and span[0] <= i < span[1]]
    first, last = inside[0], inside[-1]

    def is_extra(k: int) -> bool:
        return 0 <= k < len(pairs) and pairs[k][0] is None and not ocr[pairs[k][1]].isspace()

    while is_extra(first - 1):
        first -= 1
    while is_extra(last + 1):
        last += 1
    return "".join(ocr[j] for _, j in pairs[first : last + 1] if j is not None)


@dataclass
class Score:
    characters: int = 0
    character_errors: int = 0
    words: int = 0
    word_errors: int = 0
    numbers: int = 0
    wrong_numbers: list[tuple[str, str]] = field(default_factory=list)  # (typed, read as)

    @property
    def cer(self) -> float:
        return self.character_errors / self.characters

    @property
    def wer(self) -> float:
        return self.word_errors / self.words

    def __add__(self, other: "Score") -> "Score":
        return Score(
            self.characters + other.characters,
            self.character_errors + other.character_errors,
            self.words + other.words,
            self.word_errors + other.word_errors,
            self.numbers + other.numbers,
            self.wrong_numbers + other.wrong_numbers,
        )


def score_page(typed: str, ocr: str) -> Score:
    typed, ocr = normalise(typed), normalise(ocr)
    if not typed:
        raise ValueError("the typed page is empty")
    character_errors, pairs = align(typed, ocr)
    word_errors, _ = align(typed.split(), ocr.split())

    spans = section_numbers(typed)
    wrong = []
    for span in spans:
        wanted, found = typed[slice(*span)], read_as(span, pairs, ocr)
        if number_value(wanted) != number_value(found):
            wrong.append((wanted, found))
    return Score(
        len(typed), character_errors, len(typed.split()), word_errors, len(spans), wrong
    )


def load_typed_pages(folder: Path) -> dict[int, str]:
    pages = {}
    for path in sorted(folder.glob("*.txt")):
        if match := TYPED_NAME.search(path.name):
            number = int(match[1])
            if number in pages:
                raise ValueError(f"page {number} was typed twice in {folder}")
            pages[number] = path.read_text(encoding="utf-8")
    if not pages:
        raise ValueError(f"no typed pages (such as act_2082_page_02.txt) in {folder}")
    return dict(sorted(pages.items()))


def split_ocr_pages(text: str) -> dict[int, str]:
    """Page number and text, from the marker lines."""
    parts = PAGE_MARKER.split(text)
    return {
        int(number): page for number, page in zip(parts[1::2], parts[2::2], strict=True)
    }


def score_file(path: Path, typed_pages: dict[int, str]) -> dict[int, Score]:
    ocr_pages = split_ocr_pages(path.read_text(encoding="utf-8"))
    # A page left out by mistake must not make a model look better
    if absent := [str(number) for number in typed_pages if number not in ocr_pages]:
        raise ValueError(f"{path} has no page {', '.join(absent)}")
    scores = {}
    for number, typed in typed_pages.items():
        try:
            scores[number] = score_page(typed, ocr_pages[number])
        except ValueError as e:
            raise ValueError(f"page {number}: {e}") from e
    return scores


def table_row(name: str, page: object, score: Score) -> str:
    return (
        f"| {name} | {page} | {score.characters} | {score.cer:.2%} | {score.wer:.2%} "
        f"| {len(score.wrong_numbers)} of {score.numbers} |"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score OCR text against typed pages.")
    parser.add_argument("ocr", nargs="+", type=Path, help="OCR text files, one for each model")
    parser.add_argument("--typed-dir", type=Path, default=TYPED_DIR)
    args = parser.parse_args(argv)

    try:
        typed_pages = load_typed_pages(args.typed_dir)
        results = {path: score_file(path, typed_pages) for path in args.ocr}
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    print("| OCR file | Page | Characters | CER | WER | Wrong section numbers |")
    print("|---|---|---|---|---|---|")
    for path, scores in results.items():
        for number, score in scores.items():
            print(table_row(path.stem, number, score))
        print(table_row(path.stem, "all", sum(scores.values(), Score())))

    print("\nWrong section numbers:")
    for path, scores in results.items():
        for number, score in scores.items():
            for wanted, found in score.wrong_numbers:
                print(f"{path.stem}, page {number}: {wanted} read as {found or 'nothing'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
