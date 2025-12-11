import sys
import os
from typing import TypedDict, List, Dict, Any, Optional

# Mocking LangGraph for environment checking if strictly required,
# but implementing as if valid.
try:
    from langgraph.graph import StateGraph, END
except ImportError:
    # Stub for environments without langgraph
    class StateGraph:
        def __init__(self, state_schema): pass
        def add_node(self, name, func): pass
        def add_edge(self, start, end): pass
        def set_entry_point(self, name): pass
        def compile(self): return self
    END = "END"

# Import execution modules
# Assuming running from root as 'python3 -m execution.orchestration_pipeline'
from execution import ingest_news
from execution import deduplicate_articles
from execution import extract_entities
from execution import map_stock_impact
from execution import store_to_db

# ----------------------------------------------------------------------
# 1. State Schema
# ----------------------------------------------------------------------

class Article(TypedDict):
    id: str  # Generated hash
    title: str
    summary: str
    url: str
    pub_date: str
    source: str
    embedding: Optional[List[float]]
    entities: Optional[List[Dict[str, Any]]]  # Extracted entities
    impacts: Optional[List[Dict[str, Any]]]   # Stock impacts

class AgentState(TypedDict):
    # Pipeline inputs
    raw_articles: List[Dict[str, Any]]
    
    # Processing states
    articles: List[Article]
    unique_articles: List[Article]
    
    # Metadata for tracking
    errors: List[str]
    processing_metadata: Dict[str, Any]

# ----------------------------------------------------------------------
# 2. Node Functions
# ----------------------------------------------------------------------

def node_news_ingestion(state: AgentState) -> AgentState:
    print("--- Node: News Ingestion ---")
    # In a real scenario, this would call ingest_news.ingest_news() and return data
    # For now, we mock the return since ingest_news is a stub
    raw_articles = [{"title": "Test Article", "summary": "Market is up", "url": "http://test.com", "source": "Reuters", "pub_date": "2023-10-27"}]
    return {"raw_articles": raw_articles}

def node_deduplication(state: AgentState) -> AgentState:
    print("--- Node: Deduplication ---")
    raw = state.get("raw_articles", [])
    # Convert raw to Article format (mocking generating embeddings etc)
    articles = [
        {
            "id": "1", 
            "title": r["title"], 
            "summary": r["summary"], 
            "url": r["url"], 
            "pub_date": r["pub_date"], 
            "source": r["source"],
            "embedding": [0.1, 0.2],
            "entities": [],
            "impacts": []
        } 
        for r in raw
    ]
    # Call deduplication logic
    unique = deduplicate_articles.deduplicate_articles(articles)
    return {"articles": articles, "unique_articles": unique}

def node_entity_extraction(state: AgentState) -> AgentState:
    print("--- Node: Entity Extraction ---")
    unique = state.get("unique_articles", [])
    for article in unique:
        text = f"{article['title']} {article['summary']}"
        entities = extract_entities.extract_entities(text)
        article['entities'] = entities
    return {"unique_articles": unique}

def node_stock_impact(state: AgentState) -> AgentState:
    print("--- Node: Stock Impact ---")
    unique = state.get("unique_articles", [])
    for article in unique:
        entities = article.get("entities", [])
        impacts = map_stock_impact.map_stock_impact(entities)
        article['impacts'] = impacts
    return {"unique_articles": unique}

def node_storage(state: AgentState) -> AgentState:
    print("--- Node: Storage ---")
    unique = state.get("unique_articles", [])
    store_to_db.store_to_db(unique)
    return {"unique_articles": unique}

# ----------------------------------------------------------------------
# 3. Graph Definition
# ----------------------------------------------------------------------

def build_ingestion_graph():
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("news_ingestion", node_news_ingestion)
    workflow.add_node("deduplication", node_deduplication)
    workflow.add_node("entity_extraction", node_entity_extraction)
    workflow.add_node("stock_impact", node_stock_impact)
    workflow.add_node("storage", node_storage)

    # Add edges
    workflow.set_entry_point("news_ingestion")
    workflow.add_edge("news_ingestion", "deduplication")
    workflow.add_edge("deduplication", "entity_extraction")
    workflow.add_edge("entity_extraction", "stock_impact")
    workflow.add_edge("stock_impact", "storage")
    workflow.add_edge("storage", END)

    return workflow.compile()

# ----------------------------------------------------------------------
# 4. Execution
# ----------------------------------------------------------------------

if __name__ == "__main__":
    app = build_ingestion_graph()
    print("Graph built successfully.")
    
    # Test run
    initial_state = {"raw_articles": [], "errors": [], "processing_metadata": {}}
    try:
        if hasattr(app, "invoke"):
            result = app.invoke(initial_state)
            print("Graph execution finished.")
            print(result)
        else:
            print("LangGraph not installed, skipping execution.")
    except Exception as e:
        print(f"Execution failed: {e}")
