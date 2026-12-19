"""Reads the text on page images with Tesseract."""

import subprocess
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from app.ocr.render import ToolMissing, find_tool, page_number

DEFAULT_LANGUAGE = "nep"
PAGE_SEGMENTATION_MODE = 6  # treat the page as one uniform block of text


class LanguageMissing(RuntimeError):
    """Tesseract is installed, but not the language data that was asked for."""


class OcrFailed(RuntimeError):
    """Tesseract could not read a page image."""


@dataclass(frozen=True)
class PageText:
    number: int
    text: str


def installed_languages() -> set[str]:
    result = subprocess.run(
        [find_tool("tesseract"), "--list-langs"], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise ToolMissing(f"tesseract cannot list its languages: {result.stderr.strip()}")
    # The first line is a heading: List of available languages in "..." (n):
    return {line.strip() for line in result.stdout.splitlines()[1:] if line.strip()}


def check_language(language: str) -> None:
    """Stop early if the language data is missing, before any page is rendered."""
    if language not in installed_languages():
        raise LanguageMissing(f"Tesseract has no '{language}' language data installed")


def ocr_image(image: Path, language: str = DEFAULT_LANGUAGE) -> str:
    """Return the raw text of one page image, OCR mistakes included."""
    command = [find_tool("tesseract"), str(image), "stdout"]
    command += ["-l", language, "--psm", str(PAGE_SEGMENTATION_MODE)]
    result = subprocess.run(command, capture_output=True, encoding="utf-8", check=False)
    if result.returncode != 0:
        raise OcrFailed(f"tesseract failed on {image.name}: {result.stderr.strip()}")
    # Tesseract ends each page with a form feed
    return result.stdout.replace("\f", "").strip()


def ocr_pages(images: Iterable[Path], language: str = DEFAULT_LANGUAGE) -> Iterator[PageText]:
    """OCR page images one at a time, so the caller can show progress."""
    for image in images:
        yield PageText(page_number(image), ocr_image(image, language))
