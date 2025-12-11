# Storage & Indexing Agent Directive

## Goal
Persist processed articles, structured entity data, and vector embeddings into permanent storage (SQLite and ChromaDB) to enable retrieval and historical analysis.

## Input
- A JSON file of fully processed stories (`.tmp/stories_with_impact.json`).

## Tool to Use
- `execution/store_to_db.py`

## Output
- Updated SQLite database (`data/financial_news.db`) with tables `articles`, `entities`, `impacts`.
- Updated ChromaDB collection (`data/chroma_db`) with article embeddings.

## Error Handling & Edge Cases
- **Database Locks**: If SQLite is locked by another process, retry after a short delay.
- **Duplicate Records**: Use `INSERT OR REPLACE` or `upsert` logic to prevent crashing on duplicate primary keys.
- **Self-Annealing Loop**: If storage schema requirements change (e.g., adding a 'sentiment_score' column), update the `init_db` function in `store_to_db.py`, migrate data if necessary, and update this directive's schema definition.
