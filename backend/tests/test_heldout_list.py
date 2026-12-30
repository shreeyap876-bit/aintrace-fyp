"""Checks that the held-out list stays frozen and apart from the development data."""

import re

import pytest

from app.config import REPO_ROOT
from app.ocr.storage import sha256_of

LIST = (REPO_ROOT / "data" / "heldout-list.md").read_text(encoding="utf-8")

# Written here as well, so changing the list by accident fails a test
FROZEN = {
    "2074 omnibus": "dc13f6a8932fad69f772e667ac7a33695e54fca5de87814bf41ffa2f25eb0150",
    "2075": "026f37fa1500b6faf51127527af012ba1402c23ac6f174af276f4019f792daf8",
    "2081": "04d7a4b913d0c308c7c252850ddd46627601705388ce4ccfeb6906088caa32e3",
    "Fallback": "485b1044a82c9d05f87d30c8449387cf37ddc498c4268cf8e89cd502048c279e",
}


def test_list_has_exactly_the_frozen_hashes():
    assert set(re.findall(r"`([0-9a-f]{64})`", LIST)) == set(FROZEN.values())


def test_development_act_is_not_held_out():
    readme = (REPO_ROOT / "data" / "dev" / "README.md").read_text(encoding="utf-8")
    development = set(re.findall(r"`([0-9a-f]{64})`", readme))
    assert development, "the development Act's hash is missing from data/dev/README.md"
    assert development.isdisjoint(FROZEN.values())


@pytest.mark.parametrize("sha256", FROZEN.values(), ids=FROZEN.keys())
def test_stored_pdf_is_the_frozen_file(sha256):
    """The PDFs are not in the repository, so this runs only where they are stored."""
    path = REPO_ROOT / "data" / "pdfs" / f"{sha256}.pdf"
    if not path.is_file():
        pytest.skip("PDF is not stored on this machine")
    assert sha256_of(path) == sha256
