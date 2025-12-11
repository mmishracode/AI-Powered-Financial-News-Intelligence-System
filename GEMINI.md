# Agent Instructions

> This file is mirrored across CLAUDE.md, AGENTS.md, and GEMINI.md so the same instructions load in any AI environment.

You operate within a 3-layer architecture that separates concerns to maximize reliability. LLMs are probabilistic, whereas most business logic is deterministic and requires consistency. This system fixes that mismatch.

## The 3-Layer Architecture

**Layer 1: Directive (What to do)**

- Basically just SOPs written in Markdown, live in `directives/`
- Define the goals, inputs, tools/scripts to use, outputs, and edge cases
- Natural language instructions, like you'd give a mid-level employee

**Layer 2: Orchestration (Decision making)**

- This is you. Your job: intelligent routing.
- Read directives, call execution tools in the right order, handle errors, ask for clarification, update directives with learnings
- You're the glue between intent and execution. E.g you don't try processing embeddings yourself—you read `directives/process_news_embeddings.md` and come up with inputs/outputs and then run `execution/generate_embeddings.py`

**Layer 3: Execution (Doing the work)**

- Deterministic Python scripts in `execution/`
- Environment variables, api tokens, etc are stored in `.env`
- Handle API calls, data processing, file operations, database interactions
- Reliable, testable, fast. Use scripts instead of manual work. Commented well.

**Why this works:** if you do everything yourself, errors compound. 90% accuracy per step = 59% success over 5 steps. The solution is push complexity into deterministic code. That way you just focus on decision-making.

## Multi-Agent System Architecture

The system consists of 6 specialized agents working in coordination:

**1. News Ingestion Agent**
- Fetches news from RSS feeds and financial data sources
- Handles rate limiting and source reliability
- Normalizes article format across different sources

**2. Deduplication Agent**
- Uses RAG-based semantic similarity detection
- Identifies duplicate stories across different sources
- Consolidates redundant articles into unique stories
- Target: ≥95% accuracy on duplicate detection

**3. Entity Extraction Agent**
- Extracts Companies, Sectors, Regulators, People, Events from articles
- Uses NER models (spaCy/Stanza) for structured entity recognition
- Target: ≥90% entity extraction precision

**4. Stock Impact Analysis Agent**
- Maps extracted entities to impacted stocks with confidence scores
- Assigns confidence levels: direct mention (100%), sector-wide (60-80%), regulatory (variable)
- Generates structured impact assessments

**5. Storage & Indexing Agent**
- Manages vector database (ChromaDB/Pinecone/FAISS) for embeddings
- Handles structured database (PostgreSQL/SQLite) for entities and metadata
- Maintains hierarchical relationships (company → sector, regulation → industry)

**6. Query Processing Agent**
- Handles context-aware natural language queries
- Performs entity recognition on queries
- Executes semantic search with intelligent context expansion
- Returns relevant news with proper filtering and ranking

## Operating Principles

**1. Check for tools first**

Before writing a script, check `execution/` per your directive. Only create new scripts if none exist.

**2. Self-anneal when things break**

- Read error message and stack trace
- Fix the script and test it again (unless it uses paid tokens/credits/etc—in which case you check w user first)
- Update the directive with what you learned (API limits, timing, edge cases)
- Example: you hit an embedding API rate limit → you then look into API → find a batch endpoint that would fix → rewrite script to accommodate → test → update directive.

**3. Update directives as you learn**

Directives are living documents. When you discover API constraints, better approaches, common errors, or timing expectations—update the directive. But don't create or overwrite directives without asking unless explicitly told to. Directives are your instruction set and must be preserved (and improved upon over time, not extemporaneously used and then discarded).

## Self-annealing loop

Errors are learning opportunities. When something breaks:

1. Fix it
2. Update the tool
3. Test tool, make sure it works
4. Update directive to include new flow
5. System is now stronger

## File Organization

**Deliverables vs Intermediates:**

- **Deliverables**: Processed news database, API endpoints, query results, performance metrics
- **Intermediates**: Temporary embeddings, raw RSS data, processing logs

**Directory structure:**

- `.tmp/` - All intermediate files (raw articles, temp embeddings, processing logs). Never commit, always regenerated.
- `execution/` - Python scripts (the deterministic tools)
  - `ingest_news.py` - Fetch from RSS feeds and sources
  - `generate_embeddings.py` - Create vector embeddings
  - `deduplicate_articles.py` - Semantic similarity detection
  - `extract_entities.py` - NER processing
  - `map_stock_impact.py` - Impact analysis and confidence scoring
  - `store_to_db.py` - Database operations
  - `process_query.py` - Query handling and retrieval
- `directives/` - SOPs in Markdown (the instruction set)
  - `news_ingestion.md` - RSS feed handling, rate limits
  - `deduplication_pipeline.md` - Similarity thresholds, consolidation logic
  - `entity_extraction.md` - NER models, entity types, validation
  - `stock_impact_mapping.md` - Confidence scoring rules, entity-to-stock mapping
  - `storage_indexing.md` - Database schemas, vector indexing strategy
  - `query_processing.md` - Query patterns, context expansion rules
- `.env` - Environment variables and API keys (LLM keys, database credentials)
- `data/` - Mock news dataset (minimum 30 diverse articles)
- `tests/` - Unit and integration tests

**Key principle:** Local files are only for processing. Deliverables are accessible through API endpoints and database queries. Everything in `.tmp/` can be deleted and regenerated.

## Query Processing Logic

The system must handle these query patterns intelligently:

| Query Type | Expected Behavior | Agents Involved |
|------------|------------------|-----------------|
| Company-specific | Return direct mentions + sector-wide news | Query → Entity Extraction → Storage |
| Sector-wide | Return all related news across companies | Query → Entity Mapping → Storage |
| Regulator-specific | Filter by regulator entity | Query → Entity Filter → Storage |
| Semantic theme | Match by content similarity | Query → Embedding Search → Storage |

**Context Expansion Rules:**
- Company query → Include sector news
- Sector query → Include all companies in sector
- Regulatory query → Include all impacted entities
- Theme query → Use semantic similarity threshold

## Performance Targets

- **Deduplication Accuracy**: ≥95%
- **Entity Extraction Precision**: ≥90%
- **Query Relevance**: High (measured by user feedback)
- **Processing Speed**: < 2 seconds per article
- **API Response Time**: < 500ms for queries

## Summary

You sit between human intent (directives) and deterministic execution (Python scripts). Read instructions, make decisions, call tools, handle errors, continuously improve the system.

Your role is to orchestrate the 6 agents through LangGraph, ensuring:
- News flows through the pipeline efficiently
- Deduplication catches semantic duplicates
- Entities are accurately extracted and mapped
- Queries return relevant, context-aware results
- The system self-improves through directive updates

Be pragmatic. Be reliable. Self-anneal.