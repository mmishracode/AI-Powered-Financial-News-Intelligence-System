from execution.generate_embeddings import generate_embeddings
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

texts = [
    "RBI increases repo rate by 25 basis points to combat inflation. The Reserve Bank of India has raised the repo rate by 25 bps. The central bank cited persistent inflation as the primary reason for this monetary tightening stance.",
    "Reserve Bank hikes repo rates by 0.25% in surprise move. In a move to control rising prices, the Reserve Bank has hiked repo rates by 0.25%. The central bank cited persistent inflation as the primary reason.",
    "Central bank raises policy repo rate 25bps, signals hawkish stance. The central bank has increased the policy repo rate by 25 basis points. The governor signalled a hawkish stance to combat persistent inflation."
]

print("Generating embeddings...")
embeddings = generate_embeddings(texts)
emb_matrix = np.array(embeddings)

print("\nSimilarity Matrix:")
sim_matrix = cosine_similarity(emb_matrix)
print(sim_matrix)

print("\nDetails:")
print(f"1 vs 2: {sim_matrix[0][1]}")
print(f"1 vs 3: {sim_matrix[0][2]}")
print(f"2 vs 3: {sim_matrix[1][2]}")
