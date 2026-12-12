"""Splits cleaned OCR text into single amendment instructions."""

import re
from dataclasses import dataclass

# Every instruction ends with one of these verbs: substituted, added, deleted,
# repealed, renumbered.
END_VERB = re.compile(
    r"(राखिएक[ोा] छ(न्)?|थपिएक[ोा] छ(न्)?|झिकिएक[ोा] छ(न्)?"
    r"|खारेज गरिएक[ोा] छ(न्)?|कायम गरिएक[ोा] छ(न्)?)"
)

# Text being inserted comes in quotes after "छः-". It can contain the same verbs,
# so it is removed before splitting.
INSERTED_TEXT = re.compile(r'(छ\s*[ः:]\s*-?)\s*"[^"]*"')

FIRST_WORD = r"(दफा|देहायका|उपदफा|खण्ड|प्रतिबन्धात्मक)"

# Places where an instruction can begin: after "(१)", "को,-", "मा संशोधन :", "।" and so on.
START = re.compile(
    r"(?:\([०-९0-9क-ह]+\)|को\s*,\s*-|मा संशोधन\s*:|।|ऐन,\s*[०-९0-9]+\s*को|^)\s*" + FIRST_WORD
)


@dataclass(frozen=True)
class SplitResult:
    instructions: list[str]
    # Pieces that end in an amendment verb but do not start like an instruction.
    # They are kept so that nothing disappears without being seen.
    skipped: list[str]


def _trim_to_start(chunk: str) -> str:
    """Drop everything before the last place an instruction could begin."""
    chunk = chunk.strip(" ।:-ःँ")
    starts = [match.start(1) for match in START.finditer(chunk)]
    if starts:
        chunk = chunk[starts[-1] :]
    return chunk.strip()


def split_instructions(text: str) -> SplitResult:
    text = INSERTED_TEXT.sub(r"\1", text)

    instructions, skipped = [], []
    previous_end = 0
    for verb in END_VERB.finditer(text):
        piece = _trim_to_start(text[previous_end : verb.end()])
        previous_end = verb.end()
        if re.match(FIRST_WORD, piece):
            instructions.append(piece)
        else:
            skipped.append(piece)
    return SplitResult(instructions, skipped)
