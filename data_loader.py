"""
data_loader.py
NFR-01 & NFR-03: Verilerin @st.cache_resource ile Belleğe Yüklenmesi ve HD Afiş Çekimi.
"""

import os
import pickle
import base64
from urllib.parse import quote
from typing import Tuple, Any
import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import streamlit as st
from model import build_and_save_models, ARTIFACTS_DIR

# Aldığın TMDB API anahtarını buraya yapıştırabilirsin:
DEFAULT_TMDB_API_KEY = "4175f77ba307459f12133e779abd45a6"


@st.cache_resource(show_spinner="Yapay zeka modelleri ve film veritabanı belleğe yükleniyor...")
def load_cached_resources() -> Tuple[pd.DataFrame, np.ndarray, Any, Any]:
    """
    NFR-01: 5000x5000 float32 matrisi ve veri kümesini @st.cache_resource ile belleğe tek seferde alır.
    """
    df_path = os.path.join(ARTIFACTS_DIR, "movies_df.pkl")
    sim_path = os.path.join(ARTIFACTS_DIR, "similarity_float32.npy")
    vec_path = os.path.join(ARTIFACTS_DIR, "nlp_vectorizer.pkl")
    mat_path = os.path.join(ARTIFACTS_DIR, "nlp_tfidf_matrix.pkl")

    if not (
        os.path.exists(df_path)
        and os.path.exists(sim_path)
        and os.path.exists(vec_path)
        and os.path.exists(mat_path)
    ):
        return build_and_save_models()

    df = pd.read_pickle(df_path)
    similarity_matrix = np.load(sim_path)
    with open(vec_path, "rb") as f:
        nlp_vectorizer = pickle.load(f)
    with open(mat_path, "rb") as f:
        nlp_tfidf_matrix = pickle.load(f)

    return df, similarity_matrix, nlp_vectorizer, nlp_tfidf_matrix


def get_placeholder_poster(title: str = "Afiş Bulunamadı") -> str:
    """FR-05 & NFR-03: Afiş bulunamadığında gösterilecek yerel SVG afişi."""
    safe_title = (title[:22] + "...") if len(title) > 25 else title
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="300" height="450" viewBox="0 0 300 450">
        <defs>
            <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#1e293b;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#0f172a;stop-opacity:1" />
            </linearGradient>
        </defs>
        <rect width="300" height="450" rx="12" fill="url(#bg)" stroke="#334155" stroke-width="2"/>
        <circle cx="150" cy="185" r="42" fill="#334155"/>
        <text x="150" y="198" font-family="sans-serif" font-size="36" fill="#94a3b8" text-anchor="middle">🎬</text>
        <text x="150" y="265" font-family="sans-serif" font-size="16" font-weight="bold" fill="#e2e8f0" text-anchor="middle">Afiş Bulunamadı</text>
        <text x="150" y="295" font-family="sans-serif" font-size="13" fill="#64748b" text-anchor="middle">{safe_title}</text>
    </svg>
    """
    b64 = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{b64}"


def _create_retry_session() -> requests.Session:
    session = requests.Session()
    retries = Retry(total=1, backoff_factor=0.2, status_forcelist=[500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retries))
    return session


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_movie_poster(movie_id: int, title: str, api_key: str = "") -> str:
    """NFR-03: TMDB API veya yedek servis üzerinden HD afiş çeker."""
    effective_key = (
        api_key.strip()
        or DEFAULT_TMDB_API_KEY.strip()
        or os.environ.get("TMDB_API_KEY", "").strip()
    )

    session = _create_retry_session()

    if effective_key:
        tmdb_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={effective_key}&language=en-US"
        try:
            response = session.get(tmdb_url, timeout=3.0)
            response.raise_for_status()
            poster_path = response.json().get("poster_path")
            if poster_path:
                return f"https://image.tmdb.org/t/p/w500/{poster_path}"
        except Exception:
            pass

    try:
        search_url = f"https://itunes.apple.com/search?term={quote(title)}&media=movie&entity=movie&limit=1"
        resp = session.get(search_url, timeout=2.5)
        if resp.status_code == 200:
            results = resp.json().get("results", [])
            if results:
                artwork = results[0].get("artworkUrl100", "")
                if artwork:
                    return artwork.replace("100x100bb", "600x900bb")
    except Exception:
        pass

    return get_placeholder_poster(title)