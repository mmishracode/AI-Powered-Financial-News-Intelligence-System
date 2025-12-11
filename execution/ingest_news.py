"""
News Ingestion Script
Fetches news from RSS feeds and financial data sources.
"""
import json
import os
import time
import datetime
import hashlib
import feedparser
from typing import List, Dict, Any

# Configuration - Easy to extend
RSS_FEEDS = [
    "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^GSPC&region=US&lang=en-US", # S&P 500
    "http://feeds.marketwatch.com/marketwatch/topstories/",
    "https://www.cnbc.com/id/100003114/device/rss/rss.html" # Top News
]

RAW_OUTPUT_PATH = ".tmp/raw_articles.json"

def generate_id(link: str) -> str:
    """Generates a stable ID from the article link."""
    return hashlib.md5(link.encode()).hexdigest()

def normalize_entry(entry: Any, source: str) -> Dict[str, Any]:
    """Normalizes a feed entry into the standard format."""
    return {
        "id": generate_id(entry.get("link", "")),
        "title": entry.get("title", ""),
        "summary": entry.get("summary", ""),
        "url": entry.get("link", ""),
        "pub_date": entry.get("published", datetime.datetime.now().isoformat()),
        "source": source,
        "embedding": None,
        "entities": [],
        "impacts": []
    }

def ingest_news(source_type: str = "rss", mock_file_path: str = "data/mock_news.json"):
    """
    Main function to ingest news.
    Args:
        source_type: "rss" or "mock"
        mock_file_path: Path to mock json file
    """
    print(f"--- Starting News Ingestion (Source: {source_type}) ---")
    
    all_articles = []
    
    if source_type == "mock":
        if os.path.exists(mock_file_path):
            print(f"Loading mock data from {mock_file_path}...")
            with open(mock_file_path, "r") as f:
                mock_data = json.load(f)
                for entry in mock_data:
                    # Normalize mock entry to ensure it has all fields
                    article = {
                        "id": entry.get("id") or generate_id(entry.get("url", "")),
                        "title": entry.get("title", ""),
                        "summary": entry.get("summary", ""),
                        "url": entry.get("url", ""),
                        "pub_date": entry.get("pub_date", datetime.datetime.now().isoformat()),
                        "source": entry.get("source", "Mock Source"),
                        "embedding": None,
                        "entities": [],
                        "impacts": []
                    }
                    all_articles.append(article)
        else:
            print(f"Mock file {mock_file_path} not found.")
            
    else:
        # RSS Logic
        for feed_url in RSS_FEEDS:
            print(f"Fetching {feed_url}...")
            try:
                feed = feedparser.parse(feed_url)
                if feed.bozo:
                    print(f"Warning: Issue parsing {feed_url}: {feed.bozo_exception}")
                
                source_name = feed.feed.get("title", "Unknown Source")
                print(f"Found {len(feed.entries)} articles from {source_name}")
                
                for entry in feed.entries:
                    article = normalize_entry(entry, source_name)
                    all_articles.append(article)
                time.sleep(1)
            except Exception as e:
                print(f"Error fetching {feed_url}: {e}")

    # Deduplicate by ID immediately on fetch
    unique_map = {a['id']: a for a in all_articles}
    unique_articles = list(unique_map.values())
    
    print(f"Total articles fetched: {len(all_articles)}")
    print(f"Unique articles fetched: {len(unique_articles)}")
    
    # Save to .tmp
    os.makedirs(os.path.dirname(RAW_OUTPUT_PATH), exist_ok=True)
    with open(RAW_OUTPUT_PATH, "w") as f:
        json.dump(unique_articles, f, indent=2)
    
    print(f"Saved to {RAW_OUTPUT_PATH}")
    return unique_articles

if __name__ == "__main__":
    # Default to loading mock for assignment verification if run directly
    ingest_news(source_type="mock")
