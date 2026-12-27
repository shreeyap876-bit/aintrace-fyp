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


def timing_summary(render_seconds: float, page_seconds: dict[int, float]) -> str:
    """Time per page and in total, from the OCR seconds of each page number."""
    ocr_seconds = sum(page_seconds.values())
    slowest = max(page_seconds, key=page_seconds.__getitem__)
    fastest = min(page_seconds, key=page_seconds.__getitem__)
    return (
        f"Rendering: {render_seconds:.1f} s, "
        f"{render_seconds / len(page_seconds):.2f} s per page\n"
        f"OCR: {ocr_seconds:.1f} s, {ocr_seconds / len(page_seconds):.2f} s per page "
        f"(fastest: page {fastest}, {page_seconds[fastest]:.2f} s; "
        f"slowest: page {slowest}, {page_seconds[slowest]:.2f} s)"
    )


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
    parser.add_argument(
        "--tessdata-dir",
        type=Path,
        help="folder with the Tesseract models (default: the installed ones)",
    )
    parser.add_argument("--dpi", type=positive, default=DEFAULT_DPI)
    parser.add_argument("--first-page", type=positive)
    parser.add_argument("--last-page", type=positive)
    parser.add_argument("--force", action="store_true", help="replace an existing text file")
    return parser.parse_args(argv)


def run(args: argparse.Namespace) -> None:
    output = args.output or DEFAULT_OUTPUT_DIR / f"{args.pdf.stem}.txt"
    if output.exists() and not args.force:
        raise FileExistsError(f"{output} already exists (use --force to replace it)")
    args.language = check_language(args.language, args.tessdata_dir)

    started = time.perf_counter()
    stored = store_pdf(args.pdf, settings.pdf_store_dir)
    print(f"PDF SHA-256: {stored.sha256}{' (already stored)' if stored.already_stored else ''}")

    with tempfile.TemporaryDirectory(prefix="aintrace-ocr-") as folder:
        render_started = time.perf_counter()
        images = render_pages(
            stored.path, Path(folder), args.dpi, args.first_page, args.last_page
        )
        render_seconds = time.perf_counter() - render_started
        print(f"Rendered {len(images)} page(s) at {args.dpi} dpi")
        pages, page_seconds = [], {}
        page_started = time.perf_counter()
        for page in ocr_pages(images, args.language, args.tessdata_dir):
            page_seconds[page.number] = time.perf_counter() - page_started
            pages.append(page)
            print(
                f"Page {page.number}: {len(page.text)} characters, "
                f"{page_seconds[page.number]:.2f} s"
            )
            page_started = time.perf_counter()

    write_text(output, join_pages(pages))
    print(timing_summary(render_seconds, page_seconds))
    seconds = time.perf_counter() - started
    source = f"from {args.tessdata_dir}" if args.tessdata_dir else "installed with Tesseract"
    print(f"Wrote {output} ({args.language} model {source}, {seconds:.1f} s)")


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
