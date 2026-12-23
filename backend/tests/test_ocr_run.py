import shutil

import pytest

from app.ocr import run, tesseract
from app.ocr.storage import sha256_of
from app.ocr.tesseract import PageText
from app.parser.cleanup import clean_ocr_text
from tests.pdf_maker import make_pdf

needs_ocr_tools = pytest.mark.skipif(
    any(shutil.which(tool) is None for tool in ("pdftoppm", "tesseract"))
    or "eng" not in tesseract.installed_languages(),
    reason="Poppler or Tesseract with English data is not installed",
)


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    """Keep test files out of the real data folders."""
    folder = tmp_path / "store"
    monkeypatch.setattr(run.settings, "pdf_store_dir", folder)
    monkeypatch.setattr(run, "DEFAULT_OUTPUT_DIR", tmp_path / "transcriptions")
    return folder


@needs_ocr_tools
def test_pdf_becomes_a_text_file(tmp_path, store, capsys):
    pdf = make_pdf(tmp_path / "act.pdf", pages=3)
    # The test PDF is in English, so the English model reads it
    assert run.main([str(pdf), "-l", "eng", "--first-page", "2"]) == 0

    text = (tmp_path / "transcriptions" / "act.txt").read_text(encoding="utf-8")
    assert text.startswith("=== page 2 ===\n")
    assert "=== page 3 ===" in text
    assert "=== page 1 ===" not in text
    assert text.count("test page") == 2
    assert (store / f"{sha256_of(pdf)}.pdf").is_file()

    printed = capsys.readouterr().out
    assert "Rendering: " in printed
    assert "OCR: " in printed


def test_existing_text_file_is_not_replaced(tmp_path, capsys):
    pdf = make_pdf(tmp_path / "act.pdf")
    output = tmp_path / "corrected.txt"
    output.write_text("typed by hand", encoding="utf-8")

    assert run.main([str(pdf), "-o", str(output)]) == 1
    assert output.read_text(encoding="utf-8") == "typed by hand"
    assert "--force" in capsys.readouterr().err


@needs_ocr_tools
def test_force_replaces_the_text_file(tmp_path):
    pdf = make_pdf(tmp_path / "act.pdf")
    output = tmp_path / "act.txt"
    output.write_text("old", encoding="utf-8")
    assert run.main([str(pdf), "-o", str(output), "-l", "eng", "--force"]) == 0
    assert output.read_text(encoding="utf-8").startswith("=== page 1 ===")


@needs_ocr_tools
def test_errors_are_messages_not_tracebacks(tmp_path, capsys):
    not_pdf = tmp_path / "notes.pdf"
    not_pdf.write_text("hello", encoding="utf-8")
    assert run.main([str(not_pdf), "-l", "eng"]) == 1
    assert "not a PDF" in capsys.readouterr().err

    assert run.main([str(tmp_path / "missing.pdf"), "-l", "eng"]) == 1
    assert "file not found" in capsys.readouterr().err


@needs_ocr_tools
def test_model_folder_option_is_used(tmp_path, capsys):
    pdf = make_pdf(tmp_path / "act.pdf")
    models = tmp_path / "models"
    models.mkdir()
    # An empty folder: the installed English model must not be used instead
    assert run.main([str(pdf), "-l", "eng", "--tessdata-dir", str(models)]) == 1
    assert "no 'eng' model in" in capsys.readouterr().err
    assert not (tmp_path / "transcriptions" / "act.txt").exists()


def test_parser_clean_up_removes_page_markers():
    text = run.join_pages([PageText(1, "दफा ५ को"), PageText(12, "सट्टा")])
    assert clean_ocr_text(text) == "दफा ५ को सट्टा"


def test_timing_summary_gives_totals_averages_and_extremes():
    summary = run.timing_summary(1.0, {4: 1.0, 5: 4.0})
    assert "Rendering: 1.0 s, 0.50 s per page" in summary
    assert "OCR: 5.0 s, 2.50 s per page" in summary
    assert "fastest: page 4, 1.00 s" in summary
    assert "slowest: page 5, 4.00 s" in summary
