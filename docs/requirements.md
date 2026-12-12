# Requirements

Taken from the approved project proposal. Priorities follow MoSCoW: **Must** is needed for the project to answer its question, **Should** is important but not essential, **Could** is done only if time allows.

## Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR1 | Upload a Gazette PDF and run OCR as a background job | Must |
| FR2 | Split OCR text into individual amendment instructions | Must |
| FR3 | Parse each instruction into one of the six typed operations | Must |
| FR4 | Flag unparsed instructions for manual entry | Must |
| FR5 | Find the target provision, including letter-suffixed sections such as 30क | Must |
| FR6 | Editor approves, corrects or rejects each operation | Must |
| FR7 | Apply approved operations in effective-date order with `valid_from` / `valid_to` | Must |
| FR8 | Return the text of an Act on a chosen date (`as_of`) | Must |
| FR9 | Show each change's source: PDF hash, instruction, approval, date | Must |
| FR10 | Convert all dates between BS and AD | Must |
| FR11 | Record an ordinance lapse date with its source and a contested flag | Must |
| FR12 | Public search, browsing and viewing of an Act on a date | Must |
| FR13 | Enforce roles: administrator, editor and public reader | Must |
| FR14 | Append-only audit log of editor and admin actions | Must |
| FR15 | Compare two dates of an Act with changes highlighted (`diff`) | Should |
| FR16 | Rebuild an Act and confirm identical output (`verify`) | Should |
| FR17 | Provide citable links to a provision on a date | Should |
| FR18 | Editor-entered per-provision commencement dates | Should |
| FR19 | Email alerts and export of an Act version | Could |

The six operation types in FR3 are `substitute`, `insert`, `delete`, `renumber`, `repeal` and `substitute_term` (a term replaced through a whole Act).

## Non-functional requirements

| ID | Category | Requirement and measure | Priority |
|---|---|---|---|
| NFR1 | Reliability | Nothing applied without approval; identical rebuilds (matching hashes) | Must |
| NFR2 | Traceability | 100% of applied operations have provenance | Must |
| NFR3 | Performance | `as_of()` within 2 s (95th percentile); OCR never blocks the UI | Must |
| NFR4 | Usability | Mean SUS ≥ 68; task completion ≥ 80% | Must |
| NFR5 | Security | API-level role checks; Argon2 hashing; HTTPS; input validation | Must |
| NFR6 | Privacy | No personal data stored about participants | Must |
| NFR7 | Accessibility | WCAG 2.2 AA; Lighthouse accessibility ≥ 90 | Must |
| NFR8 | Localisation | Correct Nepali Unicode; dates in BS with AD | Must |
| NFR9 | Maintainability | Versioned grammar; ≥ 70% coverage on parser and engine; CI passing | Should |
| NFR10 | Deployability | One-command Docker start; public demo | Should |

## Out of scope

- Legal advice, or deciding legal effect (including disputed ordinance lapses)
- Every Nepali Act: only selected Acts are covered
- Regulations, bylaws, and provincial or local laws
- English translations
- Automatic detection of commencement dates
- Case law
- Replacing the Nepal Gazette as the authoritative source
