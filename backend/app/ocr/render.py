"""Turns the pages of a PDF into PNG images for Tesseract, using pdftoppm (Poppler)."""

import re
import shutil
import subprocess
from pathlib import Path

DEFAULT_DPI = 300


class ToolMissing(RuntimeError):
    """A command-line program the OCR pipeline needs is not installed."""


class RenderFailed(RuntimeError):
    """pdftoppm could not render the PDF."""


PACKAGES = {"pdftoppm": "poppler-utils", "pdfinfo": "poppler-utils", "tesseract": "tesseract-ocr"}


def find_tool(name: str) -> str:
    path = shutil.which(name)
    if path is None:
        raise ToolMissing(f"{name} is not installed (it comes with {PACKAGES[name]})")
    return path


def page_count(pdf: Path) -> int:
    """Number of pages, read with pdfinfo."""
    result = subprocess.run(
        [find_tool("pdfinfo"), str(pdf)], capture_output=True, text=True, check=False
    )
    match = re.search(r"^Pages:\s+(\d+)", result.stdout, re.MULTILINE)
    if result.returncode != 0 or match is None:
        raise RenderFailed(f"could not read {pdf.name}: {result.stderr.strip()}")
    return int(match.group(1))


def render_pages(
    pdf: Path,
    out_dir: Path,
    dpi: int = DEFAULT_DPI,
    first_page: int | None = None,
    last_page: int | None = None,
) -> list[Path]:
    """Render pages to <out_dir>/page-<n>.png and return the images in page order."""
    if dpi <= 0:
        raise ValueError("dpi must be positive")
    if first_page is not None and last_page is not None and first_page > last_page:
        raise ValueError("first_page is after last_page")

    command = [find_tool("pdftoppm"), "-r", str(dpi), "-png"]
    if first_page is not None:
        command += ["-f", str(first_page)]
    if last_page is not None:
        command += ["-l", str(last_page)]

    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("page-*.png"):  # pages left by an earlier run
        old.unlink()
    command += [str(pdf), str(out_dir / "page")]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RenderFailed(f"pdftoppm failed on {pdf.name}: {result.stderr.strip()}")

    # pdftoppm pads page numbers to the width of the last page (page-01, page-10 …)
    images = sorted(out_dir.glob("page-*.png"), key=lambda image: page_number(image))
    if not images:
        raise RenderFailed(f"pdftoppm produced no pages for {pdf.name}")
    return images


def page_number(image: Path) -> int:
    return int(image.stem.rsplit("-", 1)[1])
