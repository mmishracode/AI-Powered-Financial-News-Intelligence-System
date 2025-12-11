from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
import sys
import traceback

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import Execution Modules
from execution import ingest_news
from execution import deduplicate_articles
from execution import extract_entities
from execution import map_stock_impact
from execution import store_to_db
from execution import process_query

app = FastAPI(title="AI-Powered Financial News Intelligence System")

class IngestRequest(BaseModel):
    source_type: str = "mock" # "rss" or "mock"

class QueryRequest(BaseModel):
    query: str

@app.get("/")
def home():
    return {"message": "Financial News Intelligence System is Running", "docs_url": "/docs"}

@app.post("/ingest")
async def run_pipeline(request: IngestRequest):
    """
    Triggers the news processing pipeline via LangGraph.
    """
    try:
        from graph import app_graph
        print(f"Starting LangGraph Pipeline ({request.source_type})...")
        
        # Initial State
        initial_state = {
            "source_type": request.source_type,
            "articles": [],
            "duplicates": [],
            "status": "Starting"
        }
        
        # Invoke Graph
        final_state = app_graph.invoke(initial_state)
        
        articles = final_state.get("articles", [])
        duplicates = final_state.get("duplicates", [])
        
        return {
            "status": "success", 
            "articles_processed": len(articles),
            "duplicates_found": len(duplicates),
            "final_status": final_state.get("status")
        }
        
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def search_news(request: QueryRequest):
    """
    Queries the processed news.
    """
    try:
        results = process_query.query_chroma(request.query)
        return {"results": results}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
