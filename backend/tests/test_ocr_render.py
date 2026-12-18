import shutil

import pytest

from app.ocr import render
from app.ocr.render import RenderFailed, ToolMissing, page_count, render_pages
from tests.pdf_maker import make_pdf

needs_poppler = pytest.mark.skipif(
    shutil.which("pdftoppm") is None or shutil.which("pdfinfo") is None,
    reason="poppler-utils is not installed",
)

A4_WIDTH_INCHES = 595 / 72


@needs_poppler
def test_every_page_is_rendered_in_order(tmp_path):
    pdf = make_pdf(tmp_path / "act.pdf", pages=3)
    images = render_pages(pdf, tmp_path / "pages")
    assert [image.name for image in images] == ["page-1.png", "page-2.png", "page-3.png"]
    assert page_count(pdf) == 3


@needs_poppler
def test_pages_sort_by_number_not_by_name(tmp_path):
    pdf = make_pdf(tmp_path / "act.pdf", pages=11)
    images = render_pages(pdf, tmp_path / "pages", dpi=20)
    assert [render.page_number(image) for image in images] == list(range(1, 12))


@needs_poppler
def test_pages_are_rendered_at_300_dpi(tmp_path):
    pdf = make_pdf(tmp_path / "act.pdf")
    (image,) = render_pages(pdf, tmp_path / "pages")
    # pdftoppm rounds the size up to a whole pixel
    assert abs(png_width(image.read_bytes()) - A4_WIDTH_INCHES * 300) <= 1


@needs_poppler
def test_page_range(tmp_path):
    pdf = make_pdf(tmp_path / "act.pdf", pages=4)
    images = render_pages(pdf, tmp_path / "pages", dpi=20, first_page=2, last_page=3)
    assert [render.page_number(image) for image in images] == [2, 3]


@needs_poppler
def test_old_pages_are_cleared(tmp_path):
    out = tmp_path / "pages"
    render_pages(make_pdf(tmp_path / "long.pdf", pages=3), out, dpi=20)
    images = render_pages(make_pdf(tmp_path / "short.pdf", pages=1), out, dpi=20)
    assert len(images) == 1


@needs_poppler
def test_broken_pdf_is_reported(tmp_path):
    broken = tmp_path / "broken.pdf"
    broken.write_bytes(b"%PDF-1.4\nthis is not a real PDF")
    with pytest.raises(RenderFailed):
        render_pages(broken, tmp_path / "pages")
    with pytest.raises(RenderFailed):
        page_count(broken)


def test_missing_pdftoppm_is_reported(tmp_path, monkeypatch):
    monkeypatch.setattr(render.shutil, "which", lambda name: None)
    with pytest.raises(ToolMissing, match="pdftoppm"):
        render_pages(tmp_path / "act.pdf", tmp_path / "pages")


@pytest.mark.parametrize("options", [{"dpi": 0}, {"first_page": 3, "last_page": 2}])
def test_bad_options_are_refused(tmp_path, options):
    with pytest.raises(ValueError):
        render_pages(tmp_path / "act.pdf", tmp_path / "pages", **options)


def png_width(data: bytes) -> int:
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return int.from_bytes(data[16:20], "big")
