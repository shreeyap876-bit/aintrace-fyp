"""Runs the parser on the whole 2082 Act.

The numbers are the feasibility prototype's results on development data. They are
here to catch accidental changes, and are not accuracy figures.
"""

from collections import Counter
from pathlib import Path

import pytest

from app.parser.amendment import ParseFailed, parse_instruction
from app.parser.cleanup import clean_ocr_text
from app.parser.flags import FlagReason, suggest_reason
from app.parser.splitter import split_instructions

ACT = Path(__file__).resolve().parents[2] / "data" / "dev" / "act_2082.txt"


@pytest.fixture(scope="module")
def split():
    return split_instructions(clean_ocr_text(ACT.read_text(encoding="utf-8")))


def test_number_of_instructions_found(split):
    assert len(split.instructions) == 185


def test_unusual_pieces_are_kept_for_checking(split):
    assert len(split.skipped) == 9


def test_parsed_and_flagged_totals(split):
    parsed, reasons = 0, Counter()
    for instruction in split.instructions:
        try:
            parse_instruction(instruction)
            parsed += 1
        except ParseFailed:
            reasons[suggest_reason(instruction)] += 1

    assert parsed == 162
    assert reasons == {
        FlagReason.OCR: 9,
        FlagReason.SPLITTING: 4,
        FlagReason.COMBINED: 5,
        FlagReason.NEW_PATTERN: 5,
    }
