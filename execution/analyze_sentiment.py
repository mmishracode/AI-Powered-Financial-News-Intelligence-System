"""
Sentiment Analysis Script (Bonus)
Analyzes financial news sentiment to provide bullish/bearish signals.
"""
import json
import os
from typing import List, Dict, Any

# Simple rule-based sentiment dictionary for financial context if we don't want to add huge dependencies like NLTK/Transformers right now
# Or we can use TextBlob/VADER if installed. Let's stick to a simple keyword-based approach for the MVP to avoid bloat, 
# or use a very small pre-trained model if available. 
# For this task, a robust dictionary approach is often better than a generic model for "hawkish/dovish" signals.

POSITIVE_TERMS = {
    "surge", "soar", "jump", "rise", "gain", "bull", "bullish", "profit", "growth", "dividend", 
    "buyback", "approve", "positive", "hike", "strong", "outperform", "beat", "record", "high"
}

NEGATIVE_TERMS = {
    "plunge", "dive", "drop", "fall", "loss", "bear", "bearish", "inflation", "worry", "concern", 
    "recession", "downturn", "weak", "miss", "warn", "low", "cut", "risk", "uncertainty"
}

def analyze_sentiment_score(text: str) -> float:
    """
    Returns a score between -1.0 (Very Negative) and 1.0 (Very Positive).
    """
    text_lower = text.lower()
    words = text_lower.split()
    
    score = 0
    count = 0
    
    for word in words:
        # Simple token matching, allows partial matches like "surged"
        cleaned = word.strip('.,?!')
        if any(term in cleaned for term in POSITIVE_TERMS):
            score += 1
            count += 1
        elif any(term in cleaned for term in NEGATIVE_TERMS):
            score -= 1
            count += 1
            
    if count == 0:
        return 0.0
        
    # Normalized score
    normalized = score / max(count, 1)
    return max(-1.0, min(1.0, normalized))

def get_sentiment_label(score: float) -> str:
    if score >= 0.3:
        return "Bullish"
    elif score <= -0.3:
        return "Bearish"
    else:
        return "Neutral"

def process_articles(input_articles: List[Dict[str, Any]] = None):
    """
    Analyzes sentiment for a list of articles.
    If input_articles is provided, processes them directly.
    Otherwise reads from .tmp/unique_stories.json and writes back.
    """
    # If called as a node, we might pass articles. If script, we read file.
    if input_articles is not None:
        articles = input_articles
        write_mode = False
    else:
        # Default file path logic
        input_path = ".tmp/unique_stories.json"
        if not os.path.exists(input_path):
            print("No unique stories found to analyze.")
            return []
        with open(input_path, 'r') as f:
            articles = json.load(f)
        write_mode = True
        
    print(f"--- Analyzing Sentiment for {len(articles)} articles ---")
    
    for article in articles:
        combined_text = f"{article.get('title', '')} {article.get('summary', '')}"
        score = analyze_sentiment_score(combined_text)
        label = get_sentiment_label(score)
        
        article['sentiment_score'] = score
        article['sentiment_label'] = label
        
        # Explainability Bonus: Add a simple reason
        article['sentiment_reason'] = f"detected {label} terms in content"
        
        print(f"Article: {article.get('title')[:30]}... -> {label} ({score:.2f})")
        
    if write_mode:
        with open(input_path, 'w') as f:
            json.dump(articles, f, indent=2)
        print("Sentiment analysis updated in file.")
        
    return articles

if __name__ == "__main__":
    process_articles()
