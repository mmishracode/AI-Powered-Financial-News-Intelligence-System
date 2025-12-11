"""
Process Query Script
Handles user queries and returns results from ChromaDB.
"""
import sys
import argparse
import chromadb
from typing import List, Dict, Any
from execution.generate_embeddings import generate_embeddings

CHROMA_DB_PATH = "data/chroma_db"

def query_chroma(query_text: str, n_results: int = 5) -> List[Dict[str, Any]]:
    """
    Queries ChromaDB for relevant articles.
    """
    print(f"Generating embedding for query: '{query_text}'...")
    query_embedding = generate_embeddings([query_text])[0]
    
    print(f"Searching ChromaDB at {CHROMA_DB_PATH}...")
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    collection = client.get_or_create_collection(name="news_articles")
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )
    
    # Process results into a cleaner format
    formatted_results = []
    
    if not results['ids']:
        return []
        
    num_hits = len(results['ids'][0])
    for i in range(num_hits):
        distance = results['distances'][0][i] if results['distances'] else 0
        meta = results['metadatas'][0][i]
        
        # Explainability Bonus
        explanation = f"Matched with semantic distance {distance:.4f}."
        if 'sentiment_label' in meta:
            explanation += f" Sentiment identified as {meta['sentiment_label']}."
        
        item = {
            "id": results['ids'][0][i],
            "document": results['documents'][0][i],
            "metadata": meta,
            "distance": distance,
            "explanation": explanation
        }
        formatted_results.append(item)
        
    return formatted_results

def format_output(results: List[Dict[str, Any]]):
    print(f"\nFound {len(results)} relevant articles:\n")
    print("-" * 80)
    for i, res in enumerate(results):
        meta = res['metadata']
        print(f"{i+1}. {meta.get('title', 'No Title')}")
        print(f"   Source: {meta.get('source', 'Unknown')} | Date: {meta.get('pub_date', 'N/A')}")
        print(f"   Relevance: {res['distance']:.4f}")
        print(f"   Explanation: {res.get('explanation', 'N/A')}")
        print(f"   Summary: {res['document'][:200]}...")
        # Since we can't easily fetch the sql relational data here without a join, we trust the retrieval
        # In a full app, we would join with SQLite to get the impact confidence.
        print(f"   Link: {meta.get('url', '#')}")
        print("-" * 80)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Query the Financial News System")
    parser.add_argument("query", nargs="?", help="The search query string")
    args = parser.parse_args()
    
    if args.query:
        hits = query_chroma(args.query)
        format_output(hits)
    else:
        # Interactive mode
        while True:
            q = input("\nEnter query (or 'exit'): ")
            if q.lower() in ("exit", "quit"):
                break
            if q.strip():
                hits = query_chroma(q)
                format_output(hits)
