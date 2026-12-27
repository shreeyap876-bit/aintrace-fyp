"""Reads the text on page images with Tesseract."""

import subprocess
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from app.ocr.render import ToolMissing, find_tool, page_number

# Chosen in the Week 3 comparison (tied on CER, fewer wrong section numbers).
# See docs/ocr-comparison.md
DEFAULT_LANGUAGE = "script/Devanagari"
PAGE_SEGMENTATION_MODE = 6  # treat the page as one uniform block of text


class LanguageMissing(RuntimeError):
    """Tesseract is installed, but not the language data that was asked for."""


class OcrFailed(RuntimeError):
    """Tesseract could not read a page image."""


@dataclass(frozen=True)
class PageText:
    number: int
    text: str


def model_folder_option(tessdata_dir: Path | None) -> list[str]:
    """Tesseract reads its own installed models unless it is given another folder."""
    return [] if tessdata_dir is None else ["--tessdata-dir", str(tessdata_dir)]


def installed_languages(tessdata_dir: Path | None = None) -> set[str]:
    command = [find_tool("tesseract"), "--list-langs", *model_folder_option(tessdata_dir)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise ToolMissing(f"tesseract cannot list its languages: {result.stderr.strip()}")
    # The first line is a heading: List of available languages in "..." (n):
    return {line.strip() for line in result.stdout.splitlines()[1:] if line.strip()}


def check_language(language: str, tessdata_dir: Path | None = None) -> str:
    """Stop early if the language data is missing, before any page is rendered.

    Returns the name to give Tesseract. Script models such as script/Devanagari sit
    in a script/ folder in tessdata_best and Homebrew, but the Debian package used in
    Docker and CI installs the same model at the top level, as plain Devanagari.
    """
    if tessdata_dir is not None and not tessdata_dir.is_dir():
        raise LanguageMissing(f"model folder not found: {tessdata_dir}")
    installed = installed_languages(tessdata_dir)
    if language in installed:
        return language
    if language.startswith("script/") and tessdata_dir is None:
        top_level = language.removeprefix("script/")
        if top_level in installed:
            return top_level
    if tessdata_dir is not None:
        raise LanguageMissing(f"there is no '{language}' model in {tessdata_dir}")
    raise LanguageMissing(f"Tesseract has no '{language}' language data installed")


def ocr_image(
    image: Path, language: str = DEFAULT_LANGUAGE, tessdata_dir: Path | None = None
) -> str:
    """Return the raw text of one page image, OCR mistakes included."""
    command = [find_tool("tesseract"), str(image), "stdout"]
    command += model_folder_option(tessdata_dir)
    command += ["-l", language, "--psm", str(PAGE_SEGMENTATION_MODE)]
    result = subprocess.run(command, capture_output=True, encoding="utf-8", check=False)
    if result.returncode != 0:
        raise OcrFailed(f"tesseract failed on {image.name}: {result.stderr.strip()}")
    # Tesseract ends each page with a form feed
    return result.stdout.replace("\f", "").strip()


def ocr_pages(
    images: Iterable[Path], language: str = DEFAULT_LANGUAGE, tessdata_dir: Path | None = None
) -> Iterator[PageText]:
    """OCR page images one at a time, so the caller can show progress."""
    language = check_language(language, tessdata_dir)
    for image in images:
        yield PageText(page_number(image), ocr_image(image, language, tessdata_dir))
