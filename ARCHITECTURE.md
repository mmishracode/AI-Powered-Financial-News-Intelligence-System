# System Architecture

## Overview
The system follows a sequential multi-agent pipeline for data processing and a synchronous RAG pipeline for retrieval.

```mermaid
graph TD
    A[Start] --> B[News Ingestion Agent];
    B --> C[Deduplication Agent];
    C --> D[Entity Extraction Agent];
    D --> E[Stock Impact Agent];
    E --> F[Storage Agent];
    F --> G[End];

    User[User Query] --> H[Query Processing Agent];
    H --> I[(ChromaDB + SQLite)];
    I --> H;
    H --> User;
```

## Agents

### 1. News Ingestion Agent
- **Role**: Fetches raw data from RSS feeds or Mock sources.
- **Logic**: Normalizes diverse formats into a standard `Article` schema. Generates unique IDs.

### 2. Deduplication Agent
- **Role**: Eliminates redundancy.
- **Technique**: Generates embeddings for `Title + Summary`. Calculates Cosine Similarity. Groups articles with Similarity > 0.85.
- **Output**: A reduced list of unique stories.

### 3. Entity Extraction Agent
- **Role**: Identifies market entities.
- **Technique**: Uses `spaCy` NER to extract `ORG`, `PERSON`, `GPE`. Filters for relevance.

### 4. Stock Impact Analysis Agent
- **Role**: Maps entities to actionable investment data.
- **Technique**: Maps Company Names to Tickers (e.g., "Google" -> "GOOGL"). Assigns confidence (Direct Mention = 1.0).

### 5. Storage & Indexing Agent
- **Role**: Persists state.
- **Tech**: 
    - **SQLite**: Stores structured metadata (Source, Date, Entities).
    - **ChromaDB**: Stores vector embeddings for semantic search.

### 6. Query Processing Agent
- **Role**: Retrieval.
- **Technique**: Vector search against ChromaDB. Hybrid filtering (future scope).

## Data Flow
1.  **Raw Data** -> 2. **Clean Data** -> 3. **Enriched Data** -> 4. **Indexed Data**.
