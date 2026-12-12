# Week 1 Progress Log: AinTrace

**Student:** Shreeya Parajuli (2508853) · **Supervisor:** Chiranjivi Khanal
**Week:** 1 of 20 · **Dates:** ____ to ____ · **Meeting date:** ____

## 1. What was done this week

**1. Project repository**
- GitHub repo with the planned folder structure (backend, frontend, data, evaluation, docs).
- README with the project summary and how to run it, `.gitignore` and `.env.example` (no secrets in git).

**2. Requirements and design documents**
- `docs/requirements.md`: 19 functional and 10 non-functional requirements with MoSCoW priorities and measurable targets, taken from the approved proposal.
- `docs/design/`: system architecture, system workflow, use case diagram and Gantt chart (draw.io files and PNG exports).

**3. Development environment**
- Docker Compose running PostgreSQL, Redis, the API and the website.
- FastAPI backend with `GET /health`, which checks the database connection and answers 503 if the database is down.
- Next.js landing page that shows "AinTrace" and the API status.

**4. Feasibility prototype moved into the project**
- OCR text of the Some Nepal Acts Amendment Act 2082 in `data/dev/` (development data only).
- Lark grammar in `backend/app/parser/grammar/v0.lark`.
- The 17 hand-written cases as pytest tests. 16 must parse to the expected operation. The last one is garbled on purpose and must be flagged.
- Demo command, `python -m app.parser.demo data/dev/act_2082.txt`:

| Result | Count |
|---|---|
| Instructions found | 185 |
| Parsed | 162 |
| - substitute | 117 |
| - insert | 33 |
| - delete | 12 |
| - renumber | 0 |
| - repeal | 0 |
| Flagged | 23 |
| - OCR error | 9 |
| - combined instruction | 5 |
| - new pattern | 5 |
| - splitting error | 4 |
| Skipped by the splitter | 9 |

These match the prototype. "Parsed" means the grammar produced an operation, not that the operation was checked, so this is not an accuracy figure.

**5. Continuous integration**
- GitHub Actions runs the backend tests and builds the frontend on every push. Current result: 23 / 23 tests passing.

## 2. What can be shown

1. The GitHub repo and this week's commit history.
2. The green CI check on the latest commit.
3. `docker compose up`, then the landing page and `/health` in the browser.
4. The demo command running on the 2082 Act.
5. The requirements document and the design diagrams.

## 3. Problems and decisions

- **The splitter skips 9 real instructions.** The prototype counted these as "inserted text", but reading them shows they are instructions whose numbering was misread, or that start in a way the splitter does not expect. One is section 78, the only repeal in the Act, which is why repeal shows 0. The demo now lists them instead of hiding them. The true number of instructions is therefore higher than 185. To be fixed with the splitter in Week 4.
- **Two OCR fixes are too broad.** The clean-up table changes "दफा र" to "दफा २" and "दफा इ" to "दफा ३" everywhere. This is a guess about a section number, so it should become a flag. Kept for now so the v0 results match the prototype.
- **Combined instructions** (two changes in one sentence) are flagged for now and will be handled in Weeks 6–8.
- **The flag reasons are suggestions** from simple rules written for this Act. They help with reviewing and do not affect parsing.
- **Port 5433** is used for PostgreSQL on the host, because 5432 is often taken by a local install.

## 4. Plan for next week (Week 2: OCR pipeline)

- Build the `ocr/` module:
  - store each uploaded PDF named by its SHA-256 hash
  - render pages at 300 dpi with pdftoppm
  - run Tesseract with `--psm 6`
- Add a command to OCR any Gazette PDF into a text file.
- Write tests for the OCR module, and record how long a full Act takes to process.
- Start choosing 3–5 pages to transcribe by hand, for the OCR model comparison in Week 3.

## 5. Questions for the supervisor

1. Is a 20-week build plan acceptable? The Gantt chart in the proposal shows 26 weeks.
2. Does a public demo URL count as "available externally" on the registration form?
3. Is it fine to use the 2082 Act as development data and keep other amending Acts as the held-out test set?
4. Three of the 17 test cases come from a 2075 amending Act. If it is the 2075 Labour Act amendment, can that Act still be in the held-out set?

## 6. Supervisor comments

_______________________________________________

_______________________________________________
