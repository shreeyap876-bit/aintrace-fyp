import hashlib

import pytest

from app.ocr.storage import NotAPdf, sha256_of, store_pdf, stored_path
from tests.pdf_maker import make_pdf


@pytest.fixture
def pdf(tmp_path):
    return make_pdf(tmp_path / "gazette.pdf", pages=2)


def test_hash_matches_hashlib(pdf):
    assert sha256_of(pdf) == hashlib.sha256(pdf.read_bytes()).hexdigest()


def test_pdf_is_stored_under_its_hash(pdf, tmp_path):
    store = tmp_path / "store"
    stored = store_pdf(pdf, store)

    assert stored.path == store / f"{stored.sha256}.pdf"
    assert stored.path.read_bytes() == pdf.read_bytes()
    assert stored.size == pdf.stat().st_size
    assert not stored.already_stored


def test_same_file_twice_keeps_one_copy(pdf, tmp_path):
    store = tmp_path / "store"
    first = store_pdf(pdf, store)
    copy = tmp_path / "renamed copy.pdf"
    copy.write_bytes(pdf.read_bytes())
    second = store_pdf(copy, store)

    assert second.already_stored
    assert second.sha256 == first.sha256
    assert [p.name for p in store.iterdir()] == [f"{first.sha256}.pdf"]


def test_different_files_get_different_names(tmp_path):
    store = tmp_path / "store"
    one = store_pdf(make_pdf(tmp_path / "a.pdf", text="first"), store)
    two = store_pdf(make_pdf(tmp_path / "b.pdf", text="second"), store)
    assert one.sha256 != two.sha256
    assert len(list(store.iterdir())) == 2


def test_file_that_is_not_a_pdf_is_refused(tmp_path):
    fake = tmp_path / "notes.pdf"
    fake.write_text("not really a PDF", encoding="utf-8")
    with pytest.raises(NotAPdf):
        store_pdf(fake, tmp_path / "store")
    assert not (tmp_path / "store").exists()


def test_missing_file_is_reported(tmp_path):
    with pytest.raises(FileNotFoundError):
        store_pdf(tmp_path / "missing.pdf", tmp_path / "store")


def test_stored_pdf_is_found_by_hash(pdf, tmp_path):
    store = tmp_path / "store"
    stored = store_pdf(pdf, store)
    assert stored_path(stored.sha256, store) == stored.path


@pytest.mark.parametrize("bad", ["abc", "../" + "0" * 61, "G" * 64])
def test_lookup_only_accepts_a_hash(bad, tmp_path):
    with pytest.raises(ValueError):
        stored_path(bad, tmp_path)
