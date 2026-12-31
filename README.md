# CompanyFinder
Typo-tolerant company search for CAs, lawyers and business owners.

    pip install -r requirements.txt
    python app.py          # http://127.0.0.1:5000
    pytest                 # tests
    gunicorn app:app       # production (Linux or macOS)

## Architecture
    browser (static/) -> app.py (validation, JSON API) -> search.py (ranking) -> companies.csv

- `GET /api/filters`: states, statuses, total
- `GET /api/search?q=&state=&status=&offset=`: 20 results per page, total, filter-hidden count, suggestions

## Decisions
- Matching ignores legal suffixes and word order, and handles cut-short words, typos and similar-sounding spellings. `python evaluate.py` measures this.
- In-memory search: 600 rows need no database. At lakhs of rows, replace `search.py` with PostgreSQL `pg_trgm`.
- Names that score 80+ match; 55 to 79 appear only as suggestions.
- The URL holds the search, so a result list can be shared.

## Before real launch
Needs rate limiting, HTTPS, a data refresh process and browser testing.
