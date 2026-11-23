"""
server.py
Cuphead AI - Vintage Film Öneri Sistemi FastAPI Sunucusu.
REST API Endpoints + Statik Dosya Sunumu + SQLite İzleme Listesi + TMDB Afiş Desteği.
"""

import os
import sqlite3
import json
import logging
from typing import List, Optional, Dict, Any
import requests
import psutil
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from semantic_recommender import SemanticMovieRecommender

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DB_PATH = os.path.join(BASE_DIR, "watchlist.db")
TMDB_API_KEY = "4175f77ba307459f12133e779abd45a6"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"

app = FastAPI(
    title="Cuphead Movie Adviser API",
    description="1930s Vintage Fleischer Style AI Movie Recommendation System",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Bellekte afiş URL önbelleği
POSTER_CACHE: Dict[int, Optional[str]] = {}

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS watchlist (
                movie_id INTEGER PRIMARY KEY,
                title TEXT,
                release_year INTEGER,
                vote_average REAL,
                genres_json TEXT,
                overview TEXT,
                director TEXT,
                similarity_pct INTEGER,
                xai_badges_json TEXT
            )
        """)
        conn.commit()

init_db()

# Recommender Singleton yükle
recommender = SemanticMovieRecommender.get_instance()

def fetch_poster_url(movie_id: int) -> Optional[str]:
    """TMDB API'den film afişi URL'sini çeker ve önbelleğe alır."""
    if movie_id in POSTER_CACHE:
        return POSTER_CACHE[movie_id]

    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}&language=tr-TR"
        res = requests.get(url, timeout=2.5)
        if res.status_code == 200:
            data = res.json()
            poster_path = data.get("poster_path")
            if poster_path:
                full_url = f"{TMDB_IMAGE_BASE}{poster_path}"
                POSTER_CACHE[movie_id] = full_url
                return full_url
        
        # İngilizce dene
        url_en = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}&language=en-US"
        res_en = requests.get(url_en, timeout=2.0)
        if res_en.status_code == 200:
            data = res_en.json()
            poster_path = data.get("poster_path")
            if poster_path:
                full_url = f"{TMDB_IMAGE_BASE}{poster_path}"
                POSTER_CACHE[movie_id] = full_url
                return full_url
    except Exception as e:
        logging.warning("Poster çekilemedi (ID: %d): %s", movie_id, e)

    POSTER_CACHE[movie_id] = None
    return None

class PromptRequest(BaseModel):
    prompt: str
    top_n: int = 10
    selected_genres: Optional[List[str]] = None
    min_rating: float = 0.0
    min_year: Optional[int] = None
    max_year: Optional[int] = None

class MovieRequest(BaseModel):
    title: str
    top_n: int = 10
    selected_genres: Optional[List[str]] = None
    min_rating: float = 0.0
    min_year: Optional[int] = None
    max_year: Optional[int] = None

class WatchlistItem(BaseModel):
    movie_id: int
    title: str
    release_year: int
    vote_average: float
    genres: List[str]
    overview: str
    director: str
    similarity_percentage: int
    reasons: List[str]

@app.get("/api/movies/titles")
def get_movie_titles():
    """Tüm filmlerin başlık listesini döner (Dropdown / Arama için)."""
    titles = sorted(recommender.movies_df["title"].dropna().unique().tolist())
    return {"count": len(titles), "titles": titles}

@app.get("/api/movies/search")
def search_movies_api(q: str = Query("", min_length=1)):
    """Canlı anlık tamamlama ve film arama önerileri döner."""
    suggestions = recommender.search_movie_suggestions(q, limit=15)
    return {"query": q, "suggestions": suggestions}


@app.get("/api/genres")
def get_genres():
    """Tüm mevcut film türlerini döner."""
    all_genres = set()
    for glist in recommender.movies_df["genres_list"]:
        if isinstance(glist, list):
            for g in glist:
                all_genres.add(g)
    return {"genres": sorted(list(all_genres))}

@app.post("/api/recommend/prompt")
def recommend_prompt(req: PromptRequest):
    """Gelişmiş doğal dil / prompt tabanlı semantik öneri endpointi."""
    year_range = None
    if req.min_year or req.max_year:
        min_y = req.min_year if req.min_year else 1900
        max_y = req.max_year if req.max_year else 2030
        year_range = (min_y, max_y)

    recs = recommender.recommend_by_prompt(
        prompt=req.prompt,
        top_n=req.top_n,
        selected_genres=req.selected_genres,
        min_rating=req.min_rating,
        year_range=year_range
    )

    # Afişleri ekle
    for movie in recs:
        movie["poster_url"] = fetch_poster_url(movie["movie_id"])

    return {"status": "success", "count": len(recs), "recommendations": recs}

@app.post("/api/recommend/movie")
def recommend_movie(req: MovieRequest):
    """Referans filme göre benzerlik önerisi endpointi."""
    year_range = None
    if req.min_year or req.max_year:
        min_y = req.min_year if req.min_year else 1900
        max_y = req.max_year if req.max_year else 2030
        year_range = (min_y, max_y)

    recs = recommender.recommend_by_reference_movie(
        movie_title=req.title,
        top_n=req.top_n,
        selected_genres=req.selected_genres,
        min_rating=req.min_rating,
        year_range=year_range
    )

    for movie in recs:
        movie["poster_url"] = fetch_poster_url(movie["movie_id"])

    return {"status": "success", "count": len(recs), "recommendations": recs}

@app.get("/api/watchlist")
def get_watchlist():
    """SQLite veritabanındaki kayıtlı filmleri bilet formatında listeler."""
    with get_db() as conn:
        cursor = conn.execute("SELECT * FROM watchlist ORDER BY movie_id DESC")
        rows = cursor.fetchall()

    items = []
    for r in rows:
        items.append({
            "movie_id": r["movie_id"],
            "title": r["title"],
            "release_year": r["release_year"],
            "vote_average": r["vote_average"],
            "genres": json.loads(r["genres_json"]) if r["genres_json"] else [],
            "overview": r["overview"],
            "director": r["director"],
            "similarity_percentage": r["similarity_pct"],
            "reasons": json.loads(r["xai_badges_json"]) if r["xai_badges_json"] else [],
            "poster_url": fetch_poster_url(r["movie_id"])
        })
    return {"count": len(items), "items": items}

@app.post("/api/watchlist")
def add_to_watchlist(item: WatchlistItem):
    """Filmi SQLite veritabanına ekler."""
    with get_db() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO watchlist 
            (movie_id, title, release_year, vote_average, genres_json, overview, director, similarity_pct, xai_badges_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            item.movie_id,
            item.title,
            item.release_year,
            item.vote_average,
            json.dumps(item.genres, ensure_ascii=False),
            item.overview,
            item.director,
            item.similarity_percentage,
            json.dumps(item.reasons, ensure_ascii=False)
        ))
        conn.commit()
    return {"status": "success", "message": f"'{item.title}' izleme biletine eklendi!"}

@app.delete("/api/watchlist/{movie_id}")
def remove_from_watchlist(movie_id: int):
    """Filmi SQLite izleme listesinden siler."""
    with get_db() as conn:
        conn.execute("DELETE FROM watchlist WHERE movie_id = ?", (movie_id,))
        conn.commit()
    return {"status": "success", "message": "Film izleme listesinden çıkarıldı."}

@app.get("/api/benchmark/summary")
def get_benchmark_summary():
    """100 Senaryolu Doğruluk ve Benchmark Özetini döner."""
    report_file = os.path.join(BASE_DIR, "docs", "BENCHMARK_REPORT.md")
    if not os.path.exists(report_file):
        report_file = os.path.join(BASE_DIR, "BENCHMARK_REPORT.md")
    content = ""
    if os.path.exists(report_file):
        with open(report_file, "r", encoding="utf-8") as f:
            content = f.read()

    return {
        "total_cases": 100,
        "hit_at_5_rate": 100.0,
        "hit_at_10_rate": 100.0,
        "mean_reciprocal_rank": 0.963,
        "avg_latency_ms": 117.6,
        "report_markdown": content
    }

@app.get("/api/stats")
def get_system_stats():
    """Anlık RAM ve sistem kullanımını döner."""
    process = psutil.Process(os.getpid())
    ram_mb = process.memory_info().rss / (1024 * 1024)
    total_movies = len(recommender.movies_df)

    with get_db() as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM watchlist")
        watchlist_count = cursor.fetchone()[0]

    return {
        "status": "online",
        "total_movies_indexed": total_movies,
        "watchlist_count": watchlist_count,
        "ram_usage_mb": round(ram_mb, 1),
        "model_name": "paraphrase-multilingual-MiniLM-L12-v2 + Hybrid TF-IDF"
    }

# Statik dosyaları sun
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
def serve_index():
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Cuphead AI Server is running! Static UI not found yet."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8501, reload=False)

