"""Cleans common OCR mistakes before the text is split and parsed.

The table was made by hand from the 2082 Act. The order matters, because some
replacements depend on earlier ones.
"""

import re

OCR_FIXES = [
    ("\u200c", ""),
    ("\u200d", ""),
    ("भन््ने", "भन्ने"),
    ("ड़", "ड"),
    ("फ़", "फ"),
    ("ों ", "ो "),
    ("पछे ", "पछि "),
    ("ठाऊँ", "ठाउँ"),
    ("उठाउँ", "ठाउँ"),
    ("'\"", '"'),
    ("शीर्षकमा", "शीर्षक मा"),
    ("पछ्ि", "पछि"),
    ("पछेि", "पछि"),
    ("भनन््ने", "भन्ने"),
    ("शब्दहरूकी ", "शब्दहरूको "),
    ("शब्दहरूको.", "शब्दहरूको"),
    ("प्रतिबन्धात्मकः", "प्रतिबन्धात्मक"),
    ("|]", ""),
    ("|।", ""),
    ("को.-", "को,-"),
    ("को,.-", "को,-"),
    ("दफा इ", "दफा ३"),
    ("दफा र", "दफा २"),
    ("मन््त्रालय", "मन्त्रालय"),
    ("भन्ने -शब्द", "भन्ने शब्द"),
    ("'\"", '"'),
    ("'", '"'),
]

PAGE_NUMBER = re.compile(r"[०-९0-9]+")
PAGE_MARKER = re.compile(r"^=== page \d+ ===$", re.MULTILINE)  # written by app.ocr.run


def clean_ocr_text(raw: str) -> str:
    """Return the OCR text as one line, with known mistakes fixed and page numbers removed."""
    text = PAGE_MARKER.sub("", raw)
    for wrong, right in OCR_FIXES:
        text = text.replace(wrong, right)
    text = re.sub(r"[ \t]+", " ", text)
    lines = [line.strip() for line in text.splitlines()]
    text = " ".join(line for line in lines if line and not PAGE_NUMBER.fullmatch(line))
    return text.replace("“", '"').replace("”", '"')
