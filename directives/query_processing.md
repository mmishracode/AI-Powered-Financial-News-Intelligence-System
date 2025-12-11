# Query Processing Agent Directive

## Goal
Interpret natural language queries, apply context expansion (e.g., Company -> Sector), and retrieve relevant news articles from the vector database with high relevance and low latency (< 500ms).

## Input
- A natural language query string from the user.

## Tool to Use
- `execution/process_query.py`

## Output
- A list of relevant article objects/summaries presented to the user.

## Error Handling & Edge Cases
- **No Results**: If vector search returns distances above a wide threshold (low relevance), inform the user "No relevant news found" instead of showing Hallucinations/Noise.
- **Model mismatch**: Ensure the query embedding model matches the ingestion embedding model exactly.
- **Self-Annealing Loop**: If specific query types (e.g., "Regulatory updates") consistently yield poor results, adjust the `process_query` logic to include keyword boosting or meta-filtering, and update this directive.
