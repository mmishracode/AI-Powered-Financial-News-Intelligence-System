"""
Deduplicate Articles Script
Identifies and consolidates duplicate stories using semantic similarity.
"""
import json
import os
import numpy as np
from typing import List, Dict, Any
from sklearn.metrics.pairwise import cosine_similarity
from execution.generate_embeddings import generate_embeddings

INPUT_PATH = ".tmp/raw_articles.json"
OUTPUT_PATH = ".tmp/unique_stories.json"
SIMILARITY_THRESHOLD = 0.65

def load_articles(path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f)

def save_articles(articles: List[Dict[str, Any]], path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(articles, f, indent=2)

from typing import Tuple

def deduplicate_articles(article_list: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Deduplicates a list of articles using RAG-based semantic similarity.
    
    Args:
        article_list: List of raw article dictionaries.
        
    Returns:
        tuple: (unique_stories, duplicates_identified)
    """
    print(f"--- Deduplicating {len(article_list)} articles ---")
    
    if not article_list:
        return [], []

    # 1. Prepare texts for embedding (Title + Summary)
    texts = [f"{a['title']} {a['summary']}" for a in article_list]
    
    # 2. Generate Embeddings (Simulated/Real call)
    print("Generating embeddings...")
    embeddings = generate_embeddings(texts)
    
    # Update articles with embeddings
    for i, article in enumerate(article_list):
        article['embedding'] = embeddings[i]

    # 3. Clustering / Deduplication
    unique_stories = []
    duplicates_identified = []
    processed_indices = set()
    
    # Convert to numpy for fast calc
    emb_matrix = np.array(embeddings)
    
    for i in range(len(article_list)):
        if i in processed_indices:
            continue
            
        # Current cluster representative
        current_article = article_list[i]
        processed_indices.add(i)
        
        # Calculate similarity with all OTHERS
        sim_scores = cosine_similarity([emb_matrix[i]], emb_matrix)[0]
        
        # Find duplicates
        cluster_duplicates = []
        for j in range(len(article_list)):
            if i == j: continue
            if j in processed_indices: continue
            
            # Placeholder for >= 95% threshold logic (adjusted to 0.85 for MVP data)
            if sim_scores[j] >= SIMILARITY_THRESHOLD:
                dup = article_list[j]
                cluster_duplicates.append(dup)
                duplicates_identified.append(dup)
                processed_indices.add(j)
        
        if cluster_duplicates:
            print(f"Found duplicates for '{current_article['title']}':")
            for dup in cluster_duplicates:
                print(f" - {dup['title']} ({sim_scores[article_list.index(dup)]:.2f})")
            
            # Merge logic: Keep longest summary as primary
            cluster = [current_article] + cluster_duplicates
            primary = max(cluster, key=lambda x: len(x.get('summary', '')))
            unique_stories.append(primary)
        else:
            unique_stories.append(current_article)

    print(f"Reduced {len(article_list)} articles to {len(unique_stories)} unique stories. Found {len(duplicates_identified)} duplicates.")
    return unique_stories, duplicates_identified

if __name__ == "__main__":
    # Standalone run
    raw_data = load_articles(INPUT_PATH)
    if raw_data:
        unique, duplicates = deduplicate_articles(raw_data)
        save_articles(unique, OUTPUT_PATH)
        print(f"Saved to {OUTPUT_PATH}")
    else:
        print("No raw articles found.")
