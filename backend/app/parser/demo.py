"""Week 1 demo: how many instructions of an amending Act does the grammar parse?

Run from the backend folder:
    python -m app.parser.demo data/dev/act_2082.txt
"""

import argparse
from collections import Counter
from pathlib import Path

from app.parser.amendment import GRAMMAR_VERSION, OPERATION_TYPE, ParseFailed, parse_instruction
from app.parser.cleanup import clean_ocr_text
from app.parser.flags import FlagReason, suggest_reason
from app.parser.splitter import split_instructions

REPO_ROOT = Path(__file__).resolve().parents[3]


def find_file(path: str) -> Path:
    """Accept a path from the current folder or from the top of the repository."""
    for candidate in (Path(path), REPO_ROOT / path):
        if candidate.is_file():
            return candidate
    raise SystemExit(f"File not found: {path}")


def main() -> None:
    arguments = argparse.ArgumentParser(description="Parse the instructions of an amending Act.")
    arguments.add_argument("file", help="OCR text of the Act")
    source = find_file(arguments.parse_args().file)

    split = split_instructions(clean_ocr_text(source.read_text(encoding="utf-8")))

    labels = Counter()
    flagged: list[tuple[FlagReason, str]] = []
    for instruction in split.instructions:
        try:
            labels[parse_instruction(instruction)["op"]] += 1
        except ParseFailed:
            flagged.append((suggest_reason(instruction), instruction))

    print(f"File: {source.name}   Grammar: {GRAMMAR_VERSION}")
    print(f"\nInstructions found: {len(split.instructions)}")

    print(f"Parsed: {labels.total()}")
    for operation in dict.fromkeys(OPERATION_TYPE.values()):
        detail = {name: labels[name] for name, kind in OPERATION_TYPE.items() if kind == operation}
        parts = ", ".join(f"{name} {count}" for name, count in detail.items() if count)
        print(f"  {operation:<11}{sum(detail.values()):>4}" + (f"   ({parts})" if parts else ""))

    print(f"Flagged: {len(flagged)}")
    reasons = Counter(reason for reason, _ in flagged)
    for reason in FlagReason:
        print(f"  {reason:<22}{reasons[reason]:>3}")

    print("\nFlagged instructions (the reason is a suggestion):")
    for number, (reason, instruction) in enumerate(flagged, 1):
        print(f"{number:>3}. [{reason}] {instruction}")

    print(f"\nSkipped by the splitter, to be checked by hand: {len(split.skipped)}")
    for number, piece in enumerate(split.skipped, 1):
        print(f"{number:>3}. {piece if len(piece) <= 160 else '… ' + piece[-160:]}")


if __name__ == "__main__":
    main()
