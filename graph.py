from typing import TypedDict, List, Dict, Any, Annotated
from langgraph.graph import StateGraph, END
import operator

# Import existing execution modules
from execution import ingest_news
from execution import deduplicate_articles
from execution import extract_entities
from execution import map_stock_impact
from execution import store_to_db
from execution import analyze_sentiment

# Define the State
class AgentState(TypedDict):
    source_type: str
    articles: List[Dict[str, Any]]
    duplicates: List[Dict[str, Any]]
    status: str

# Node Functions
def ingest_node(state: AgentState):
    print("\n[Node: Ingest]")
    # Use the correct mock file that contains the RBI duplicates
    articles = ingest_news.ingest_news(source_type=state['source_type'], mock_file_path="data/mock_articles.json")
    return {"articles": articles}

def dedupe_node(state: AgentState):
    print("\n[Node: Deduplicate]")
    unique, duplicates = deduplicate_articles.deduplicate_articles(state['articles'])
    return {"articles": unique, "duplicates": duplicates}

def extract_node(state: AgentState):
    print("\n[Node: Extract Entities]")
    # We need to adapt the extract logic slightly if it expects to read from file
    # But for now, we assume we can pass data if we modify the extract script or just let it read the file written by previous steps if they do write.
    # The existing scripts are file-centric. 
    # To be safe and clean, we should let them mostly operate on files if that's how they are built, 
    # OR we invoke the functions that process lists.
    # Looking at main.py, it calls extract_entities.process_articles() which reads from file. 
    # Let's ensure dedupe_node writes to the file expected by extract.
    
    # Actually, deduplicate_articles.deduplicate_articles RETURNS list, but doesn't write to .tmp/unique_stories.json unless run as main.
    # So we should write it here or modify dedupe_node to write.
    
    # Let's explicitly save for the file-based agents
    import json
    import os
    with open(".tmp/unique_stories.json", "w") as f:
        json.dump(state['articles'], f, indent=2)
        
    extract_entities.process_articles() # Reads .tmp/unique_stories.json, writes .tmp/stories_with_entities.json
    
    # Reload to update state
    with open(".tmp/stories_with_entities.json", "r") as f:
        updated_articles = json.load(f)
        
    return {"articles": updated_articles}

def sentiment_node(state: AgentState):
    print("\n[Node: Sentiment Analysis]")
    # Pass articles directly to avoid file IO if possible, but our function supports list input
    updated_articles = analyze_sentiment.process_articles(state['articles'])
    return {"articles": updated_articles}

def impact_node(state: AgentState):
    print("\n[Node: Stock Impact]")
    # Save the articles with sentiment/entities for impact script
    import json
    with open(".tmp/stories_with_entities.json", "w") as f:
        json.dump(state['articles'], f, indent=2)
        
    map_stock_impact.process_articles() # Reads stories_with_entities.json, writes stories_with_impact.json
    
    with open(".tmp/stories_with_impact.json", "r") as f:
        updated_articles = json.load(f)
        
    return {"articles": updated_articles}

def storage_node(state: AgentState):
    print("\n[Node: Storage]")
    # Save one last time for storage script
    import json
    with open(".tmp/stories_with_impact.json", "w") as f:
        json.dump(state['articles'], f, indent=2)
        
    store_to_db.process_articles()
    return {"status": "Complete"}

# Build the Graph
workflow = StateGraph(AgentState)

workflow.add_node("ingest", ingest_node)
workflow.add_node("deduplicate", dedupe_node)
workflow.add_node("extract", extract_node)
workflow.add_node("sentiment", sentiment_node) # Bonus
workflow.add_node("impact", impact_node)
workflow.add_node("store", storage_node)

# Linear flow
workflow.set_entry_point("ingest")
workflow.add_edge("ingest", "deduplicate")
workflow.add_edge("deduplicate", "sentiment") # Analyze sentiment on unique stories
workflow.add_edge("sentiment", "extract")     # Extract entities
workflow.add_edge("extract", "impact")        # Map impacts
workflow.add_edge("impact", "store")
workflow.add_edge("store", END)

# Compile
app_graph = workflow.compile()
