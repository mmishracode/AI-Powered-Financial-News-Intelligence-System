"""
Map Stock Impact Script
Maps extracted entities to stocks and assigns confidence scores.
"""
import json
import os
from typing import List, Dict, Any

INPUT_PATH = ".tmp/stories_with_entities.json"
OUTPUT_PATH = ".tmp/stories_with_impact.json"

# Static mapping for MVP (Expandable)
ENTITY_MAP = {
    "HDFC Bank": "HDB",
    "HDFC": "HDB",
    "ICICI Bank": "IBN",
    "ICICI": "IBN",
    "RBI": "REGULATORY",
    "Reserve Bank of India": "REGULATORY",
    "Apple": "AAPL",
    "Apple Inc.": "AAPL",
    "Google": "GOOGL",
    "Alphabet": "GOOGL",
    "Microsoft": "MSFT",
    "Amazon": "AMZN",
    "Amazon.com": "AMZN",
    "Tesla": "TSLA",
    "Nvidia": "NVDA",
    "Meta": "META",
    "Facebook": "META",
    "Netflix": "NFLX",
    "AMD": "AMD",
    "Intel": "INTC",
    "Salesforce": "CRM",
    "Oracle": "ORCL",
    "IBM": "IBM",
    "JPMorgan": "JPM",
    "Chase": "JPM",
    "Goldman Sachs": "GS",
    "Bank of America": "BAC",
    "Fed": "MARKET_WIDE",
    "Federal Reserve": "MARKET_WIDE",
    "SEC": "REGULATORY",
}

def map_impact(entity_text: str, entity_label: str) -> Dict[str, Any]:
    """
    Maps a single entity to a ticker/impact.
    """
    if entity_label not in ["ORG", "PERSON"]:
        return None
    
    # fuzzy matching or exact match
    # 1. Exact match
    if entity_text in ENTITY_MAP:
        return {
            "entity": entity_text,
            "ticker": ENTITY_MAP[entity_text],
            "confidence": 1.0,
            "sentiment": "Neutral" # Placeholder for sentiment analysis
        }
    
    # 2. Case insensitive match locally
    # (In a real system, would use search API)
    for key, ticker in ENTITY_MAP.items():
        if key.lower() in entity_text.lower():
             return {
                "entity": entity_text,
                "ticker": ticker,
                "confidence": 0.9,
                "sentiment": "Neutral"
            }
            
    return None

def map_stock_impact(article_entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Maps a list of entities to stock impacts.
    """
    impacts = []
    seen = set()
    
    for ent in article_entities:
        result = map_impact(ent.get("text", ""), ent.get("label", ""))
        if result:
            # Deduplicate by ticker per article
            if result["ticker"] not in seen:
                impacts.append(result)
                seen.add(result["ticker"])
                
    return impacts

def process_articles():
    if not os.path.exists(INPUT_PATH):
        print(f"Input file {INPUT_PATH} not found.")
        return

    print(f"Loading articles from {INPUT_PATH}...")
    with open(INPUT_PATH, "r") as f:
        articles = json.load(f)
    
    print(f"Mapping stock impact for {len(articles)} articles...")
    mapped_count = 0
    total_impacts = 0
    
    for article in articles:
        entities = article.get("entities", [])
        impacts = map_stock_impact(entities)
        article["impacts"] = impacts
        
        if impacts:
            mapped_count += 1
            total_impacts += len(impacts)
            
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(articles, f, indent=2)
        
    print(f"Saved {len(articles)} articles to {OUTPUT_PATH}")
    print(f"Found impacts for {mapped_count} articles (Total {total_impacts} impact mappings).")

if __name__ == "__main__":
    process_articles()
