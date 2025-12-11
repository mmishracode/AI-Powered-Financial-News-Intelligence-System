# AI-Powered Financial News Intelligence System

A multi-agent AI system built with LangGraph that processes real-time financial news, eliminates redundancy, extracts market entities, and provides context-aware query responses for traders and investors.

## 🚀 Features

- **Intelligent Deduplication**: Uses semantic embeddings (`sentence-transformers`) to identify and consolidate duplicate news stories across different sources (Accuracy target $\ge$ 95%).
- **Entity Extraction & Impact Mapping**: Automatically extracts Companies, Sectors, Regulators, and People using `spaCy` NER and maps them to stock tickers with confidence scores.
- **Context-Aware Recommendations**: Retrieves relevant news based on natural language queries, understanding relationships like "Sector" vs "Company".
- **Multi-Agent Architecture**: Orchestrated using LangGraph for robust state management.

## 🛠️ Tech Stack

- **Framework**: LangGraph, FastAPI
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2`
- **Vector DB**: ChromaDB
- **NER**: spaCy (`en_core_web_sm`)
- **Storage**: SQLite (Metadata), JSON (Intermediates)

## 📦 Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/financial-news-intelligence.git
    cd financial-news-intelligence
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    python -m spacy download en_core_web_sm
    ```

## 🏃 Usage

### 1. Run the API Server
Start the FastAPI server:
```bash
python main.py
```
The server will run on `http://0.0.0.0:8000`.

### 2. Ingest Data
Trigger the ingestion pipeline (defaults to `mock` data for demonstration):
```bash
curl -X POST http://localhost:8000/ingest -H "Content-Type: application/json" -d '{"source_type": "mock"}'
```
This process will:
1.  Load 30+ mock articles (including duplicates).
2.  Deduplicate them.
3.  Extract entities and map impacts.
4.  Store them in the local database.

### 3. Query the System
Perform natural language searches:

**Example 1: Company Specific**
```bash
curl -X POST http://localhost:8000/query -H "Content-Type: application/json" -d '{"query": "HDFC Bank news"}'
```

**Example 2: Regulatory Impact**
```bash
curl -X POST http://localhost:8000/query -H "Content-Type: application/json" -d '{"query": "RBI policy changes"}'
```

**Example 3: Sector Update**
```bash
curl -X POST http://localhost:8000/query -H "Content-Type: application/json" -d '{"query": "Banking sector update"}'
```

## 📂 Directory Structure

- `main.py`: Entry point (FastAPI + Pipeline trigger).
- `execution/`: Individual agent logic scripts.
    - `ingest_news.py`: Fetch & Normalize.
    - `deduplicate_articles.py`: RAG-based deduplication.
    - `extract_entities.py`: NER processing.
    - `map_stock_impact.py`: Ticker mapping.
    - `store_to_db.py`: Persistence (SQLite + Chroma).
    - `process_query.py`: Retrieval.
- `data/`: Stores SQLite db, ChromaDB, and mock json.
- `directives/`: Standard Operating Procedures for agents.

