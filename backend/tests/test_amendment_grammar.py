"""The 17 hand-written cases from the feasibility prototype.

Where the three 2075 cases come from is recorded in docs/test-case-sources.md.
"""

import json
from pathlib import Path

import pytest

from app.parser.amendment import ParseFailed, parse_instruction

CASES = json.loads((Path(__file__).parent / "amendment_cases.json").read_text(encoding="utf-8"))
# One sentence is deliberately garbled OCR. The right result for it is a flag.
GARBLED = [case for case in CASES if "garbled" in case["source"]]
READABLE = [case for case in CASES if "garbled" not in case["source"]]


@pytest.mark.parametrize("case", READABLE, ids=lambda case: f"{case['expect']}: {case['source']}")
def test_operation_is_recognised(case):
    assert parse_instruction(case["text"])["op"] == case["expect"]


@pytest.mark.parametrize("case", GARBLED, ids=lambda case: case["source"])
def test_garbled_instruction_is_not_guessed(case):
    with pytest.raises(ParseFailed):
        parse_instruction(case["text"])
