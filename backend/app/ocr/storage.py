"""Keeps each uploaded Gazette PDF under the SHA-256 hash of its bytes.

The hash is the PDF's identity: it is what provenance records point to (FR9), and
storing the same file twice keeps one copy.
"""

import hashlib
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

PDF_SIGNATURE = b"%PDF-"
CHUNK_SIZE = 1024 * 1024


class NotAPdf(ValueError):
    """The file does not start with the PDF signature."""


@dataclass(frozen=True)
class StoredPdf:
    sha256: str
    path: Path
    size: int
    already_stored: bool


def sha256_of(path: Path) -> str:
    """Hash a file in chunks, so large PDFs are not read into memory at once."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def is_pdf(path: Path) -> bool:
    with path.open("rb") as file:
        return file.read(len(PDF_SIGNATURE)) == PDF_SIGNATURE


def store_pdf(source: Path, store_dir: Path) -> StoredPdf:
    """Copy a PDF into the store as <sha256>.pdf and return where it is."""
    if not source.is_file():
        raise FileNotFoundError(source)
    if not is_pdf(source):
        raise NotAPdf(f"{source.name} is not a PDF file")

    sha256 = sha256_of(source)
    target = store_dir / f"{sha256}.pdf"
    size = source.stat().st_size
    if target.is_file():
        return StoredPdf(sha256, target, size, already_stored=True)

    # Copy to a temporary name first, so a half-written file never has the final name
    store_dir.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=store_dir, suffix=".part")
    os.close(handle)
    try:
        shutil.copyfile(source, temporary)
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    return StoredPdf(sha256, target, size, already_stored=False)


def stored_path(sha256: str, store_dir: Path) -> Path:
    """Find a stored PDF by its hash."""
    if len(sha256) != 64 or any(c not in "0123456789abcdef" for c in sha256):
        raise ValueError("not a SHA-256 hash")
    path = store_dir / f"{sha256}.pdf"
    if not path.is_file():
        raise FileNotFoundError(path)
    return path
