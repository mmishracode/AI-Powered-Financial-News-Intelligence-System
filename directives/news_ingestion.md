# News Ingestion Agent Directive

## Goal
Fetch financial news from configured RSS feeds or mock sources, normalize the data format, and handle rate limits to ensure reliable data intake.

## Input
- Configured RSS feed URLs (in `execution/ingest_news.py` or `.env`) or a mock data file (`data/mock_news.json`).
- `source_type` argument ("rss" or "mock").

## Tool to Use
- `execution/ingest_news.py`

## Output
- A JSON file containing a list of normalized article objects: `.tmp/raw_articles.json`.

## Error Handling & Edge Cases
- **Feed Unreachable/Parse Error**: If a feed returns a 404 or malformed XML (`bozo` exception), log the warning and skip to the next feed. Do not crash the entire ingestion process.
- **Rate Limiting**: If many feeds are queried, implement a short sleep/delay between requests to avoid IP bans.
- **Self-Annealing Loop**: If a feed structure changes and breaks the parser, update the normalization logic in `ingest_news.py` to handle the new format, then update this directive to reflect any new source-specific quirks.
