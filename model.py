"""
model.py
FR-02, FR-04 & NFR-05: 3-Gram TF-IDF Vektörleştirme ve Float32 Kosinüs Matrisi Modülü.
"""

import os
import pickle
import logging
from typing import Tuple
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from preprocess import (
    load_and_preprocess_data,
    BASE_DIR,
    DEFAULT_MOVIES_PATH,
    DEFAULT_CREDITS_PATH,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")


def build_and_save_models(
    movies_path: str = DEFAULT_MOVIES_PATH,
    credits_path: str = DEFAULT_CREDITS_PATH,
) -> Tuple[pd.DataFrame, np.ndarray, TfidfVectorizer, np.ndarray]:
    """
    Veriyi işler, 3-gram destekli TF-IDF matrislerini ve float32 kosinüs benzerliği matrisini oluşturup kaydeder.
    """
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    df = load_and_preprocess_data(movies_path, credits_path)

    # 1. Ana Öneri Motoru (FR-02)
    logging.info("Ana öneri motoru için TF-IDF ve Kosinüs Benzerliği hesaplanıyor...")
    tag_vectorizer = TfidfVectorizer(max_features=12000, stop_words="english", ngram_range=(1, 3))
    tag_matrix = tag_vectorizer.fit_transform(df["tags"])

    # NFR-05: Bellek optimizasyonu için float32 dönüşümü (~100 MB)
    similarity_matrix = cosine_similarity(tag_matrix).astype(np.float32)

    # 2. Gelişmiş Doğal Dil Arama Motoru (FR-04): 3-gram ve başlık/oyuncu ağırlıklı
    logging.info("Gelişmiş Doğal Dil Arama (NLP) modeli oluşturuluyor...")
    title_text = df["title"].fillna("").str.lower()
    overview_text = df["overview"].fillna("").str.lower()
    keywords_text = df["keywords_list"].apply(lambda x: " ".join(x).lower())
    genres_text = df["genres_list"].apply(lambda x: " ".join(x).lower())
    cast_text = df["cast_list"].apply(lambda x: " ".join(x).lower())
    director_text = df["director"].fillna("").str.lower()

    nlp_corpus = (
        (title_text + " ") * 4
        + (genres_text + " ") * 3
        + (keywords_text + " ") * 3
        + (cast_text + " ") * 3
        + (director_text + " ") * 2
        + overview_text
    )

    nlp_vectorizer = TfidfVectorizer(
        max_features=20000,
        stop_words="english",
        ngram_range=(1, 3),
        sublinear_tf=True,
    )
    nlp_tfidf_matrix = nlp_vectorizer.fit_transform(nlp_corpus).astype(np.float32)

    # Artifacts kaydetme (Hatasız temiz yollar)
    df.to_pickle(os.path.join(ARTIFACTS_DIR, "movies_df.pkl"))
    np.save(os.path.join(ARTIFACTS_DIR, "similarity_float32.npy"), similarity_matrix)
    with open(os.path.join(ARTIFACTS_DIR, "nlp_vectorizer.pkl"), "wb") as f:
        pickle.dump(nlp_vectorizer, f)
    with open(os.path.join(ARTIFACTS_DIR, "nlp_tfidf_matrix.pkl"), "wb") as f:
        pickle.dump(nlp_tfidf_matrix, f)

    logging.info(f"Tüm gelişmiş model dosyaları '{ARTIFACTS_DIR}' klasörüne kaydedildi.")
    return df, similarity_matrix, nlp_vectorizer, nlp_tfidf_matrix


if __name__ == "__main__":
    build_and_save_models()