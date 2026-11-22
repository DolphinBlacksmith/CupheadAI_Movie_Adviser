"""
build_semantic_index.py
Sentence-Transformers (paraphrase-multilingual-MiniLM-L12-v2) kullanarak
4803 film için çok dilli (TR/EN) semantik embedding matrisini üretir ve kaydeder.
"""

import os
import time
import pickle
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

def generate_movie_descriptions(df: pd.DataFrame) -> list:
    descriptions = []
    for _, row in df.iterrows():
        title = str(row.get("title", "")).strip()
        genres = ", ".join(row.get("genres_list", []))
        director = str(row.get("director", "")).strip()
        cast = ", ".join(row.get("cast_list", [])[:4])
        keywords = ", ".join(row.get("keywords_list", [])[:8])
        overview = str(row.get("overview", "")).strip()
        year = str(row.get("release_year", "")).strip()

        desc = (
            f"Title: {title} ({year}). "
            f"Genres: {genres}. "
            f"Directed by {director}. "
            f"Cast: {cast}. "
            f"Themes and Keywords: {keywords}. "
            f"Synopsis: {overview}"
        )
        descriptions.append(desc)
    return descriptions

def build_semantic_embeddings():
    df_path = os.path.join(ARTIFACTS_DIR, "movies_df.pkl")
    print(f"Loading {df_path}...")
    df = pd.read_pickle(df_path)

    descriptions = generate_movie_descriptions(df)
    print(f"Generated {len(descriptions)} natural movie descriptions.")

    print(f"Loading SentenceTransformer model '{MODEL_NAME}'...")
    start_time = time.time()
    model = SentenceTransformer(MODEL_NAME)
    print(f"Model loaded in {time.time() - start_time:.2f}s.")

    print("Encoding all movies into 384-dimensional dense semantic vectors...")
    start_encode = time.time()
    embeddings = model.encode(
        descriptions,
        batch_size=64,
        show_progress_bar=True,
        normalize_embeddings=True  # Cosine similarity = dot product
    )
    encode_time = time.time() - start_encode
    print(f"Encoding completed in {encode_time:.2f}s. Shape: {embeddings.shape}")

    # Kaydet
    output_emb_path = os.path.join(ARTIFACTS_DIR, "semantic_embeddings.npy")
    np.save(output_emb_path, embeddings.astype(np.float32))
    print(f"Saved dense embeddings to: {output_emb_path}")

    # Hızlı test
    test_queries = [
        "ortaçağda geçen büyücü filmi izlemek istiyorum",
        "rainy night detective murder mystery neo-noir",
        "yapay zekaya aşık olan yalnız bir adam",
        "uzayda mahsur kalan astronot hayatta kalma mücadelesi"
    ]

    print("\n--- TEST SORGULARI ---")
    for q in test_queries:
        q_emb = model.encode([q], normalize_embeddings=True)[0]
        scores = np.dot(embeddings, q_emb)
        top_indices = np.argsort(scores)[::-1][:5]
        print(f"\nSorgu: '{q}'")
        for rank, idx in enumerate(top_indices, 1):
            m = df.iloc[idx]
            print(f"  {rank}. {m['title']} ({m['release_year']}) - Benzerlik: %{scores[idx]*100:.1f} | Tür: {m['genres_list']}")

if __name__ == "__main__":
    build_semantic_embeddings()
