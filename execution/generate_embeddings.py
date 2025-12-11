"""
Generate Embeddings Script
Creates vector embeddings for text using SentenceTransformers.
"""
import numpy as np
from typing import List, Union
try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

# Global model cache to avoid reloading
_MODEL = None

def get_model():
    global _MODEL
    if _MODEL is None:
        if SentenceTransformer is None:
            raise ImportError("sentence_transformers is not installed.")
        print("Loading embedding model (all-MiniLM-L6-v2)...")
        _MODEL = SentenceTransformer('all-MiniLM-L6-v2')
    return _MODEL

def generate_embedding(text: str) -> List[float]:
    """
    Generates embedding for a single text string.
    """
    model = get_model()
    embedding = model.encode(text)
    return embedding.tolist()

def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Generates embeddings for a list of texts.
    """
    if not texts:
        return []
    model = get_model()
    embeddings = model.encode(texts)
    return embeddings.tolist()

if __name__ == "__main__":
    # Test
    emb = generate_embeddings(["This is a test logic.", "Another generic test."])
    print(f"Generated {len(emb)} embeddings, dim={len(emb[0])}")
