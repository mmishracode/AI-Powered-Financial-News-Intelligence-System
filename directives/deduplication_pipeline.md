# Deduplication Agent Directive

## Goal
Identify and consolidate semantic duplicates from the raw news feed, achieving $\ge95\%$ accuracy. The system must handle semantic similarity—articles with different wording but identical meaning should be recognized as duplicates.

## Input
- A list of new, normalized articles from the Ingestion Agent (typically loaded from `.tmp/raw_articles.json`).

## Tool to Use
- `execution/deduplicate_articles.py`

## Output
- A list of unique stories, saved to `.tmp/unique_stories.json`, passed to the Entity Extraction Agent.

## Error Handling & Edge Cases
- **Embedding Generation Failures**: If the embedding model fails or hits a rate limit, the script should log the error and potential fallback to title-only matching or skip the batch.
- **Inconclusive Similarity**: If similarity scores are borderline ($0.90 < score < 0.95$), articles should ideally be flagged for human review or treated as separate but related. For this automated system, treat as unique but log the proximity.
- **Self-Annealing Loop**: If the script fails (e.g., `RuntimeWarning` in matrix math), read the stack trace, fix the script (e.g., handle zero-vectors or NaN), and update this directive if a new constraint is discovered.
