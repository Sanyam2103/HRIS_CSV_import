# HRIS CSV import preview

FastAPI app that analyzes an HRIS employee CSV in memory and shows an import preview. Nothing is written to a database.

Django is Diversio’s usual stack. This submission uses FastAPI because the assignment is a single upload-and-preview flow with no models, auth, or admin. FastAPI keeps HTTP in one module so parsing and hierarchy can be unit-tested from plain functions without a Django test client. The domain layer is framework-agnostic Python.

## Setup and run

Python 3.11+ recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000, choose a CSV, and submit. Sample files are in `samples/`.

## Tests

```bash
source .venv/bin/activate
pytest
```

Tests call `analyze()` directly (no browser). They cover duplicate identity rows (excluded from manager lookup), cycle members vs. someone who only reports into a cycle, malformed headers, and UTF-8 BOM / quoted names.

## CSV contract

Required headers, in any order:

`employee_id`, `employee_name`, `email`, `manager_id`, `manager_email`, `department`

Values are trimmed. `email` and `manager_email` are lowercased. Employee IDs stay case-sensitive after trim. Files may be UTF-8 with or without a BOM. Quoted fields (for example names with commas) are parsed with Python’s `csv` module.

**Source row numbers** are CSV parser line numbers: the header is row 1, the first data row is row 2.

## Identity and manager rules

- `employee_id` and `email` are required.
- After normalization, every row that shares a duplicated ID or email is invalid.
- Identity-invalid rows are not accepted and are not used for manager lookup or hierarchy.
- Both manager fields blank: the employee is a root.
- Only `manager_id` or only `manager_email`: look up among accepted employees.
- Both supplied: they must identify the same accepted employee.
- Manager not found, conflicting references, or self-management: the employee stays accepted, gets a row error, produces no reporting edge, and is not a root.

## Reporting cycles

Cycles are strongly connected components of size greater than 1 on successful `employee → manager` edges. An employee who reports into a cycle is not listed as cyclic.

## Time and space complexity (~100,000 employees)

- Parse: one pass, **O(n)** time, **O(n)** space.
- Identity: count IDs/emails then classify, **O(n)**.
- Manager resolve: dictionary lookups, **O(n)**.
- Direct-report counts: **O(n)**.
- Cycles: Tarjan SCC on the reporting graph (at most one outgoing edge per employee), **O(n)** time and space.

No nested scans over employees and no pandas.

## Assumptions and known limitations

- Extra columns are ignored.
- Headers are matched case-insensitively after trim.
- Headers-only files analyze as zero source rows (not an error).
- Completely empty or non-UTF-8 uploads return a clear error page (HTTP 400), not an unhandled exception.
- Direct-report counts include only successful reporting relationships.
- Managers listed are those with at least one successful direct report.
- Analysis is request-scoped; there is no persistence, auth, or production deployment.
- Very large files are bounded by process memory (full file is read into memory).

## Time spent

About 2 hours (assignment target).

## AI tools

Cursor (Grok) was used to implement the FastAPI app, domain logic, tests, and this README from the written specification.
