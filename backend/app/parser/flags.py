"""Suggests why an instruction could not be parsed.

This is only a hint for the person reviewing the flag. It never changes the
instruction and never turns a flag into an operation.
"""

import re
from enum import StrEnum


class FlagReason(StrEnum):
    COMBINED = "combined instruction"
    SPLITTING = "splitting error"
    OCR = "OCR error"
    NEW_PATTERN = "new pattern"


QUOTED = re.compile(r'"[^"]*"')

# "राखी", "झिकी" and "थपी" mean "having substituted / deleted / added, and then ...",
# so the sentence makes more than one change.
JOINING_VERB = re.compile(r"(राखी|झिकी|थपी)(?=\s)")

# Character sequences that correct Nepali does not contain, or digits read as letters.
OCR_DAMAGE = re.compile(
    r"््"  # two halants in a row
    r"|[०-९][ा-ौ]"  # vowel sign attached to a digit
    r"|\((श|र)[क-ह]\)"  # (१क) read as (शक), (२ख) read as (रख)
    r"|[०-९]र[क-ह]\."  # ३ख. read as ३रख.
    r"|खण्ड \([0-9]"  # a clause letter read as a Latin digit
)

# Misread spellings of the keywords भन्ने, शब्दहरू and ठाउँ seen in the 2082 Act
MISREAD_KEYWORD = re.compile(r"भनन|शब्दह(?!रू)|ठा(?!उँ)\S*ँ")


def suggest_reason(instruction: str) -> FlagReason:
    outside_quotes = QUOTED.sub(" ", instruction)

    if JOINING_VERB.search(outside_quotes):
        return FlagReason.COMBINED

    half_a_quote = instruction.count('"') % 2 == 1
    # "words X are placed" with no "in place of" or "after" means the first half was cut off
    first_half_missing = "राखिए" in outside_quotes and not re.search("सट्टा|पछि", outside_quotes)
    if half_a_quote or first_half_missing:
        return FlagReason.SPLITTING

    if OCR_DAMAGE.search(outside_quotes) or MISREAD_KEYWORD.search(outside_quotes):
        return FlagReason.OCR

    return FlagReason.NEW_PATTERN
