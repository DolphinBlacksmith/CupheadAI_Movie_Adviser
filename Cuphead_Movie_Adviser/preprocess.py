"""
preprocess.py
FR-01: Gelişmiş Veri Ön İşleme ve Özel İsim (Oyuncu/Yönetmen) Öznitelik Mühendisliği Modülü.
"""

import os
import ast
import logging
from typing import List
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MOVIES_PATH = os.path.join(BASE_DIR, "data", "tmdb_5000_movies.csv")
DEFAULT_CREDITS_PATH = os.path.join(BASE_DIR, "data", "tmdb_5000_credits.csv")


def parse_json_names(json_str: str, limit: int = 0) -> List[str]:
    """JSON formatındaki string içerisinden 'name' alanlarını liste olarak çıkarır."""
    try:
        items = ast.literal_eval(json_str)
        if not isinstance(items, list):
            return []
        if limit > 0:
            items = items[:limit]
        return [str(item.get("name", "")).strip() for item in items if "name" in item]
    except (ValueError, SyntaxError, TypeError):
        return []


def extract_director(crew_str: str) -> str:
    """Crew JSON string'i içerisinden yönetmeni (Director) bulur ve döndürür."""
    try:
        crew = ast.literal_eval(crew_str)
        if not isinstance(crew, list):
            return ""
        for member in crew:
            if member.get("job") == "Director":
                return str(member.get("name", "")).strip()
        return ""
    except (ValueError, SyntaxError, TypeError):
        return ""


def clean_and_merge_tokens(items: List[str]) -> List[str]:
    """İsimlerdeki boşlukları kaldırarak tekil token haline getirir (Örn: 'Hayden Christensen' -> 'haydenchristensen')."""
    return [item.replace(" ", "").lower() for item in items if item]


def load_and_preprocess_data(
    movies_path: str = DEFAULT_MOVIES_PATH,
    credits_path: str = DEFAULT_CREDITS_PATH,
) -> pd.DataFrame:
    """
    TMDB veri setlerini okur, birleştirir, eksik satırları temizler ve
    oyuncu/yönetmen özniteliklerini güçlendirilmiş 'tags' havuzuna dönüştürür.
    """
    logging.info(f"Veri setleri okunuyor:\n - {movies_path}\n - {credits_path}")
    movies = pd.read_csv(movies_path)
    credits = pd.read_csv(credits_path)

    movies = movies.rename(columns={"id": "movie_id"})
    df = movies.merge(credits[["movie_id", "cast", "crew"]], on="movie_id", how="inner")

    initial_count = len(df)
    df = df.dropna(subset=["movie_id", "title"]).copy()
    dropped_count = initial_count - len(df)
    logging.info(f"Eksik 'title' veya 'movie_id' nedeniyle çıkarılan satır sayısı: {dropped_count}")

    text_cols = ["overview", "genres", "keywords", "cast", "crew", "release_date", "title"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna("")

    df["release_year"] = pd.to_datetime(df["release_date"], errors="coerce").dt.year.fillna(0).astype(int)
    df["vote_average"] = pd.to_numeric(df["vote_average"], errors="coerce").fillna(0.0)

    df["genres_list"] = df["genres"].apply(lambda x: parse_json_names(x))
    df["keywords_list"] = df["keywords"].apply(lambda x: parse_json_names(x))
    df["cast_list"] = df["cast"].apply(lambda x: parse_json_names(x, limit=5))
    df["director"] = df["crew"].apply(extract_director)

    title_tokens = df["title"].apply(lambda t: [t.lower().replace(" ", "")] + t.lower().split())
    genres_tokens = df["genres_list"].apply(clean_and_merge_tokens)
    keywords_tokens = df["keywords_list"].apply(clean_and_merge_tokens)
    cast_tokens = df["cast_list"].apply(clean_and_merge_tokens)
    director_token = df["director"].apply(lambda d: [d.replace(" ", "").lower(), d.lower()] if d else [])
    overview_tokens = df["overview"].apply(lambda x: str(x).lower().split())

    df["tags"] = (
        overview_tokens
        + title_tokens
        + genres_tokens * 3
        + keywords_tokens * 3
        + cast_tokens * 3
        + director_token * 3
    ).apply(lambda tokens: " ".join([str(t) for t in tokens if t]))

    selected_cols = [
        "movie_id",
        "title",
        "overview",
        "release_year",
        "vote_average",
        "genres_list",
        "keywords_list",
        "cast_list",
        "director",
        "tags",
    ]
    cleaned_df = df[selected_cols].reset_index(drop=True)
    logging.info(f"Gelişmiş ön işleme tamamlandı. Toplam film sayısı: {len(cleaned_df)}")
    return cleaned_df