# AinTrace

[![CI](https://github.com/shreeyap876-bit/aintrace-fyp/actions/workflows/ci.yml/badge.svg)](https://github.com/shreeyap876-bit/aintrace-fyp/actions/workflows/ci.yml)

Point-in-time access to Nepali legislation. "Ain" (ऐन) is the Nepali word for an Act.

Final year project (6CS007), BSc (Hons) Computer Science
Shreeya Parajuli (2508853), Herald College Kathmandu / University of Wolverhampton
Supervisor: Chiranjivi Khanal

## The problem

Nepal does not reissue a law when it changes. Parliament passes an amending Act with instructions such as "in section 5, for the words X substitute Y", and only the latest consolidated text is published. To find out what a section said on a past date, someone has to collect the original Act and every amendment and apply each change by hand.

## What AinTrace does

1. Reads amendment instructions from Nepal Gazette PDFs using OCR.
2. Turns each instruction into a typed operation with a rule-based grammar. Anything the grammar cannot parse is flagged, never guessed.
3. Lets an editor approve, correct or reject each operation.
4. Applies approved operations in effective-date order and keeps every version.
5. Shows readers the wording of an Act on a chosen date, with the source of each change.

AinTrace is a study aid and research project. It does not give legal advice, and the Nepal Gazette remains the authoritative source.

## Folder structure

| Folder | Contents |
|---|---|
| `backend/` | FastAPI app, parser, consolidation engine and tests |
| `frontend/` | Next.js website |
| `data/` | OCR text, annotations and transcriptions |
| `evaluation/` | Metrics scripts and results |
| `docs/` | Requirements, design diagrams and weekly logs |

## Running everything with Docker

```bash
cp .env.example .env      # then change POSTGRES_PASSWORD, in both places
docker compose up --build
```

| Service | Address |
|---|---|
| Website | http://localhost:3000 |
| API health check | http://localhost:8000/health |
| PostgreSQL | localhost:5433 |
| Redis | localhost:6379 |

## Running the backend on its own

Needs Python 3.12.

```bash
cp .env.example .env
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

The API runs at http://localhost:8000. `GET /health` reports whether the API and the database are up, and the API docs are at `/docs`.

Run the tests with `pytest` from the `backend` folder.

## Running the frontend on its own

Needs Node 22 or newer.

```bash
cd frontend
npm install
npm run dev
```

The landing page at http://localhost:3000 shows whether the API is up.

## OCR a Gazette PDF

Needs Poppler and Tesseract with the Nepali data:

```bash
brew install poppler tesseract tesseract-lang                        # macOS
sudo apt install poppler-utils tesseract-ocr tesseract-ocr-nep       # Ubuntu
```

From the `backend` folder, with the virtual environment active:

```bash
python -m app.ocr.run path/to/gazette.pdf
```

This stores the PDF in `data/pdfs/` under its SHA-256 hash, renders the pages at 300 dpi, reads them with Tesseract and writes the text to `data/transcriptions/`. Use `-o` to choose the output file, `--first-page` and `--last-page` for part of a PDF, and `--help` for the other options. The text is raw OCR output, mistakes included.

`-l` chooses the Tesseract model and `--tessdata-dir` the folder it is read from. For example, with the models described in `data/tessdata_best/README.md`:

```bash
python -m app.ocr.run path/to/gazette.pdf -l script/Devanagari --tessdata-dir ../data/tessdata_best
```

The command prints the time for each page and in total. The 62-page 2082 Act takes about 90 seconds on an Apple M5 laptop. The timings and a comparison of the Nepali and Hindi models are in `docs/weekly/week02.md`.

## Parser demo

From the `backend` folder, with the virtual environment active:

```bash
python -m app.parser.demo data/dev/act_2082.txt
```

This reads the OCR text of the 2082 amending Act, then prints how many instructions were found, how many were parsed for each operation type, and every flagged instruction with a suggested reason. The 2082 Act is development data, so these counts are not accuracy figures.
