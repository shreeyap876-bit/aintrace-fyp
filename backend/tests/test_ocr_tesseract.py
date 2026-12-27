import shutil
import subprocess
from pathlib import Path

import pytest

from app.ocr import render, tesseract
from app.ocr.render import ToolMissing
from app.ocr.tesseract import LanguageMissing, OcrFailed, check_language, ocr_image, ocr_pages

# A drawn image of the title "केही नेपाल ऐन संशोधन गर्ने ऐन", not a scan
NEPALI_PAGE = Path(__file__).parent / "fixtures" / "page-7.png"

has_tesseract = shutil.which("tesseract") is not None
needs_tesseract = pytest.mark.skipif(not has_tesseract, reason="tesseract is not installed")


def default_model_installed() -> bool:
    try:
        check_language(tesseract.DEFAULT_LANGUAGE)
    except LanguageMissing:
        return False
    return True


needs_nepali = pytest.mark.skipif(
    not has_tesseract or not default_model_installed(),
    reason="Tesseract's default Nepali model is not installed",
)


@needs_nepali
def test_nepali_page_is_read():
    (page,) = ocr_pages([NEPALI_PAGE])
    assert page.number == 7
    assert "नेपाल" in page.text
    assert "संशोधन" in page.text
    assert "\f" not in page.text


@needs_tesseract
def test_missing_language_is_reported():
    with pytest.raises(LanguageMissing, match="no-such-model"):
        check_language("no-such-model")


@needs_tesseract
def test_model_is_looked_up_in_the_chosen_folder(tmp_path):
    (tmp_path / "script").mkdir()
    (tmp_path / "script" / "Devanagari.traineddata").touch()
    check_language("script/Devanagari", tmp_path)
    # Installed models do not count when another folder is chosen
    with pytest.raises(LanguageMissing, match="no 'eng' model in"):
        check_language("eng", tmp_path)


def test_script_model_is_found_at_the_top_level(monkeypatch):
    # The Debian package installs script/Devanagari as plain Devanagari
    monkeypatch.setattr(tesseract, "installed_languages", lambda folder=None: {"Devanagari"})
    assert check_language("script/Devanagari") == "Devanagari"
    with pytest.raises(LanguageMissing):
        check_language("script/Latin")


def test_script_model_must_be_in_its_folder_when_a_folder_is_chosen(monkeypatch, tmp_path):
    monkeypatch.setattr(tesseract, "installed_languages", lambda folder=None: {"Devanagari"})
    with pytest.raises(LanguageMissing, match="no 'script/Devanagari' model in"):
        check_language("script/Devanagari", tmp_path)


def test_missing_model_folder_is_reported(tmp_path):
    with pytest.raises(LanguageMissing, match="model folder not found"):
        check_language("nep", tmp_path / "missing")


@pytest.mark.parametrize("folder", [None, Path("models")])
def test_model_folder_is_passed_to_tesseract(monkeypatch, folder):
    commands = []

    def fake_run(command, **kwargs):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0, stdout="text\f", stderr="")

    monkeypatch.setattr(tesseract, "find_tool", lambda name: name)
    monkeypatch.setattr(tesseract.subprocess, "run", fake_run)
    assert ocr_image(NEPALI_PAGE, "nep", folder) == "text"
    (command,) = commands
    if folder is None:
        assert "--tessdata-dir" not in command
    else:
        assert command[command.index("--tessdata-dir") + 1] == "models"


@needs_nepali
def test_broken_image_is_reported(tmp_path):
    broken = tmp_path / "page-1.png"
    broken.write_bytes(b"not an image")
    with pytest.raises(OcrFailed, match="page-1.png"):
        ocr_image(broken)


def test_missing_tesseract_is_reported(monkeypatch):
    monkeypatch.setattr(render.shutil, "which", lambda name: None)
    with pytest.raises(ToolMissing, match="tesseract-ocr"):
        ocr_image(NEPALI_PAGE)
