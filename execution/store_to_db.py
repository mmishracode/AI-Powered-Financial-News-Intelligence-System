"""
Store to DB Script
Stores processed data to SQLite and ChromaDB.
"""
import json
import os
import sqlite3
import chromadb
from typing import List, Dict, Any

INPUT_PATH = ".tmp/stories_with_impact.json"
SQLITE_DB_PATH = "data/financial_news.db"
CHROMA_DB_PATH = "data/chroma_db"

def init_sqlite():
    """Initializes SQLite tables."""
    os.makedirs(os.path.dirname(SQLITE_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(SQLITE_DB_PATH)
    cursor = conn.cursor()
    
    # Articles Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS articles (
            id TEXT PRIMARY KEY,
            title TEXT,
            summary TEXT,
            url TEXT,
            pub_date TEXT,
            source TEXT
        )
    ''')
    
    # Entities Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS entities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id TEXT,
            text TEXT,
            label TEXT,
            FOREIGN KEY(article_id) REFERENCES articles(id)
        )
    ''')
    
    # Impacts Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS impacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id TEXT,
            ticker TEXT,
            confidence REAL,
            sentiment TEXT,
            FOREIGN KEY(article_id) REFERENCES articles(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def store_sqlite(articles: List[Dict[str, Any]]):
    """Stores articles and relational data to SQLite."""
    conn = sqlite3.connect(SQLITE_DB_PATH)
    cursor = conn.cursor()
    
    print(f"Storing {len(articles)} articles to SQLite...")
    
    for article in articles:
        # Upsert Article
        cursor.execute('''
            INSERT OR REPLACE INTO articles (id, title, summary, url, pub_date, source)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            article['id'],
            article.get('title', ''),
            article.get('summary', ''),
            article.get('url', ''),
            article.get('pub_date', ''),
            article.get('source', '')
        ))
        
        # Insert Entities (Clean first for this article to avoid duplicates on re-run)
        cursor.execute('DELETE FROM entities WHERE article_id = ?', (article['id'],))
        for ent in article.get('entities', []):
            cursor.execute('''
                INSERT INTO entities (article_id, text, label)
                VALUES (?, ?, ?)
            ''', (article['id'], ent.get('text'), ent.get('label')))
            
        # Insert Impacts
        cursor.execute('DELETE FROM impacts WHERE article_id = ?', (article['id'],))
        for imp in article.get('impacts', []):
            cursor.execute('''
                INSERT INTO impacts (article_id, ticker, confidence, sentiment)
                VALUES (?, ?, ?, ?)
            ''', (article['id'], imp.get('ticker'), imp.get('confidence'), imp.get('sentiment')))
            
    conn.commit()
    conn.close()

def store_chroma(articles: List[Dict[str, Any]]):
    """Stores embeddings to ChromaDB."""
    print(f"Storing embeddings to ChromaDB at {CHROMA_DB_PATH}...")
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    collection = client.get_or_create_collection(name="news_articles")
    
    ids = []
    embeddings = []
    documents = []
    metadatas = []
    
    for article in articles:
        if article.get('embedding'):
            ids.append(article['id'])
            embeddings.append(article['embedding'])
            documents.append(f"{article.get('title', '')}. {article.get('summary', '')}")
            metadatas.append({
                "title": article.get('title', ''),
                "source": article.get('source', ''),
                "pub_date": article.get('pub_date', ''),
                "url": article.get('url', '')
            })
            
    if ids:
        # Upsert in batches if needed, but Chroma handles small batches fine
        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
        print(f"Upserted {len(ids)} embeddings to ChromaDB.")
    else:
        print("No embeddings found to store.")

def process_articles():
    if not os.path.exists(INPUT_PATH):
        print(f"Input file {INPUT_PATH} not found.")
        return

    with open(INPUT_PATH, "r") as f:
        articles = json.load(f)
        
    init_sqlite()
    store_sqlite(articles)
    store_chroma(articles)
    print("Storage complete.")

if __name__ == "__main__":
    process_articles()
