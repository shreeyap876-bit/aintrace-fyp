"""OCR one Gazette PDF into a text file.

    python -m app.ocr.run gazette.pdf

Stores the PDF under its hash, renders the pages, reads them with Tesseract and
writes the raw text with a marker line before each page.
"""

import argparse
import os
import sys
import tempfile
import time
from collections.abc import Iterable
from pathlib import Path

from app.config import REPO_ROOT, settings
from app.ocr.render import DEFAULT_DPI, RenderFailed, ToolMissing, render_pages
from app.ocr.storage import store_pdf
from app.ocr.tesseract import (
    DEFAULT_LANGUAGE,
    LanguageMissing,
    OcrFailed,
    PageText,
    check_language,
    ocr_pages,
)

DEFAULT_OUTPUT_DIR = REPO_ROOT / "data" / "transcriptions"


def join_pages(pages: Iterable[PageText]) -> str:
    """One text with a marker line before each page. The parser's clean-up removes the markers."""
    return "\n".join(f"=== page {page.number} ===\n{page.text}\n" for page in pages)


def write_text(path: Path, text: str) -> None:
    """Write to a temporary name first, so a failed run never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".part")
    try:
        temporary.write_text(text, encoding="utf-8")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return number


def parse_arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m app.ocr.run", description="OCR one Gazette PDF into a text file."
    )
    parser.add_argument("pdf", type=Path)
    parser.add_argument(
        "-o", "--output", type=Path, help="text file to write (default: data/transcriptions/)"
    )
    parser.add_argument("-l", "--language", default=DEFAULT_LANGUAGE, help="Tesseract model")
    parser.add_argument("--dpi", type=positive, default=DEFAULT_DPI)
    parser.add_argument("--first-page", type=positive)
    parser.add_argument("--last-page", type=positive)
    parser.add_argument("--force", action="store_true", help="replace an existing text file")
    return parser.parse_args(argv)


def run(args: argparse.Namespace) -> None:
    output = args.output or DEFAULT_OUTPUT_DIR / f"{args.pdf.stem}.txt"
    if output.exists() and not args.force:
        raise FileExistsError(f"{output} already exists (use --force to replace it)")
    check_language(args.language)

    started = time.perf_counter()
    stored = store_pdf(args.pdf, settings.pdf_store_dir)
    print(f"PDF SHA-256: {stored.sha256}{' (already stored)' if stored.already_stored else ''}")

    with tempfile.TemporaryDirectory(prefix="aintrace-ocr-") as folder:
        images = render_pages(
            stored.path, Path(folder), args.dpi, args.first_page, args.last_page
        )
        print(f"Rendered {len(images)} page(s) at {args.dpi} dpi")
        pages = []
        for page in ocr_pages(images, args.language):
            pages.append(page)
            print(f"Page {page.number}: {len(page.text)} characters")

    write_text(output, join_pages(pages))
    seconds = time.perf_counter() - started
    print(f"Wrote {output} ({args.language} model, {seconds:.1f} s)")


def main(argv: list[str] | None = None) -> int:
    args = parse_arguments(argv)
    try:
        run(args)
    except (OSError, ValueError, ToolMissing, LanguageMissing, RenderFailed, OcrFailed) as e:
        message = f"file not found: {e}" if isinstance(e, FileNotFoundError) else str(e)
        print(f"error: {message}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
