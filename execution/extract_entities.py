"""
Extract Entities Script
Extracts structured entities from articles using SpaCy.
"""
import json
import os
import spacy
from typing import List, Dict, Any, Tuple

INPUT_PATH = ".tmp/unique_stories.json"
OUTPUT_PATH = ".tmp/stories_with_entities.json"

# Global model cache
_NLP = None

def get_nlp():
    global _NLP
    if _NLP is None:
        print("Loading SpaCy model (en_core_web_sm)...")
        try:
            _NLP = spacy.load("en_core_web_sm")
        except OSError:
            print("Downloading model en_core_web_sm...")
            from spacy.cli import download
            download("en_core_web_sm")
            _NLP = spacy.load("en_core_web_sm")
    return _NLP

def extract_entities(text: str) -> List[Dict[str, Any]]:
    """
    Extracts entities from text using SpaCy NER.
    Returns a list of dicts: {'text': '...', 'label': '...'}
    """
    nlp = get_nlp()
    doc = nlp(text)
    
    # Filter for relevant entity types
    # ORG: Companies, agencies, institutions
    # PERSON: People, including fictional
    # GPE: Countries, cities, states
    # MONEY: Monetary values, including unit
    # EVENT: Named hurricanes, battles, wars, sports events, etc.
    RELEVANT_LABELS = {"ORG", "PERSON", "GPE", "MONEY", "EVENT"}
    
    entities = []
    seen = set()
    
    for ent in doc.ents:
        if ent.label_ in RELEVANT_LABELS:
            # Simple deduplication within the same text
            key = (ent.text, ent.label_)
            if key not in seen:
                entities.append({
                    "text": ent.text,
                    "label": ent.label_
                })
                seen.add(key)
                
    return entities

def process_articles():
    if not os.path.exists(INPUT_PATH):
        print(f"Input file {INPUT_PATH} not found.")
        return

    print(f"Loading articles from {INPUT_PATH}...")
    with open(INPUT_PATH, "r") as f:
        articles = json.load(f)
    
    print(f"Extracting entities for {len(articles)} articles...")
    processed_count = 0
    
    for article in articles:
        # Combine title and summary for better context
        text = f"{article.get('title', '')} . {article.get('summary', '')}"
        
        try:
            ents = extract_entities(text)
            article['entities'] = ents
            processed_count += 1
            if processed_count % 10 == 0:
                print(f"Processed {processed_count} articles...")
        except Exception as e:
            print(f"Error processing article {article.get('id')}: {e}")
            article['entities'] = []

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(articles, f, indent=2)
        
    print(f"Saved {len(articles)} articles with entities to {OUTPUT_PATH}")

if __name__ == "__main__":
    process_articles()
