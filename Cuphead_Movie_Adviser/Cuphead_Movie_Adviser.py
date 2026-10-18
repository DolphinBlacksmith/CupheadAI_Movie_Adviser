"""
Cuphead_Movie_Adviser.py
FR-05, FR-07, FR-08, FR-09 & NFR-01, NFR-02, NFR-05: Streamlit Web Arayüzü ve SQLite İzleme Listesi Modülü.
"""

import os
import sys
import time
import sqlite3
import json
from typing import List, Dict, Any
import psutil
import streamlit as st
from data_loader import load_cached_resources, fetch_movie_poster, get_placeholder_poster
from recommender import recommend_by_reference_movie, recommend_by_nlp_query

st.set_page_config(
    page_title="CUPHEAD MOVIE ADVISER",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Dosyanın bulunduğu klasörü otomatik bul ve SQLite yolunu ayarla
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "watchlist.db")


def init_db() -> None:
    """SQLite izleme listesi tablosunu oluşturur."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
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
        """
    )
    conn.commit()
    conn.close()


def db_add_movie(movie: Dict[str, Any]) -> None:
    """Filmi SQLite veritabanına ekler."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT OR IGNORE INTO watchlist (movie_id, title, release_year, vote_average, genres_json, overview, director, similarity_pct, xai_badges_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                movie["movie_id"],
                movie["title"],
                movie["release_year"],
                movie["vote_average"],
                json.dumps(movie["genres_list"]),
                movie["overview"],
                movie["director"],
                movie["similarity_pct"],
                json.dumps(movie["xai_badges"]),
            ),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def db_remove_movie(movie_id: int) -> None:
    """Filmi SQLite veritabanından çıkarır."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM watchlist WHERE movie_id = ?", (movie_id,))
        conn.commit()
        conn.close()
    except Exception:
        pass


def db_clear_watchlist() -> None:
    """İzleme listesindeki tüm filmleri temizler."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM watchlist")
        conn.commit()
        conn.close()
    except Exception:
        pass


def db_get_watchlist() -> Dict[int, Dict[str, Any]]:
    """Veritabanındaki izleme listesini sözlük olarak döndürür."""
    watchlist_dict = {}
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT movie_id, title, release_year, vote_average, genres_json, overview, director, similarity_pct, xai_badges_json FROM watchlist")
        rows = cursor.fetchall()
        conn.close()
        for row in rows:
            m_id = row[0]
            watchlist_dict[m_id] = {
                "movie_id": m_id,
                "title": row[1],
                "release_year": row[2],
                "vote_average": row[3],
                "genres_list": json.loads(row[4]) if row[4] else [],
                "overview": row[5],
                "director": row[6],
                "similarity_pct": row[7],
                "xai_badges": json.loads(row[8]) if row[8] else [],
            }
    except Exception:
        pass
    return watchlist_dict


# NFR-02: Modern kart ve rozet stilleri
# 1930s Cuphead & Archivo Black Retro Studio Estetiği
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Archivo+Black&family=Special+Elite&display=swap');

    /* Genel Arka Plan: Otantik 1930'lar Koyu Sepia / Mürekkep Kutusu Hissiyatı */
    .stApp {
        background-color: #1f1812;
        background-image: radial-gradient(#2d231b 15%, transparent 16%), radial-gradient(#14100c 15%, transparent 16%);
        background-size: 40px 40px;
        background-position: 0 0, 20px 20px;
        color: #fdf6e2;
        font-family: 'Special Elite', monospace, sans-serif;
    }

    /* Başlıklar - Archivo Black (Tok, Kalın 1930s Afiş Fontu) */
    h1, h2, h3 {
        font-family: 'Archivo Black', sans-serif !important;
        color: #f4d35e !important;
        text-shadow: 3px 3px 0px #000000, 5px 5px 0px #7f4f24;
        letter-spacing: 1px;
    }

    /* Film Kartları - Kalın Siyah Mürekkep Çerçeveli Krem Parşömenler */
    .movie-card {
        border: 4px solid #000000;
        border-radius: 6px;
        padding: 14px;
        margin-bottom: 16px;
        background-color: #fdf6e2;
        color: #1a1a1a !important;
        box-shadow: 5px 5px 0px #000000;
        transition: transform 0.1s ease;
    }
    .movie-card:hover {
        transform: translate(-2px, -2px);
        box-shadow: 7px 7px 0px #000000;
    }

    /* Kart İçi Yazı Okunurluğu Kesin Çözüm */
    .movie-card p, .movie-card span, .movie-card div {
        color: #1a1a1a !important;
    }

    /* Retro Eşleşme Rozeti */
    .badge-sim {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 4px;
        border: 2px solid #000000;
        background-color: #ffb703;
        color: #000000 !important;
        font-weight: 900;
        font-size: 0.85rem;
        margin-right: 6px;
        margin-bottom: 6px;
        box-shadow: 2px 2px 0px #000000;
    }

    /* XAI Rozetleri */
    .badge-xai {
        display: inline-block;
        padding: 3px 8px;
        border-radius: 4px;
        border: 2px solid #000000;
        background-color: #8ecae6;
        color: #000000 !important;
        font-size: 0.78rem;
        font-weight: bold;
        margin-right: 5px;
        margin-bottom: 5px;
        box-shadow: 2px 2px 0px #000000;
    }

    /* Tür Etiketleri */
    .badge-genre {
        display: inline-block;
        padding: 2px 6px;
        border-radius: 3px;
        border: 2px solid #000000;
        background-color: #e56b6f;
        color: #ffffff !important;
        font-size: 0.72rem;
        font-weight: bold;
        margin-right: 4px;
        margin-bottom: 4px;
        box-shadow: 1px 1px 0px #000000;
    }

    /* Streamlit Butonları - Archivo Black ile Kalın Retro Butonlar */
    .stButton>button {
        font-family: 'Archivo Black', sans-serif !important;
        background-color: #e05338 !important;
        color: #fdf6e2 !important;
        border: 3px solid #000000 !important;
        border-radius: 6px !important;
        font-size: 0.85rem !important;
        font-weight: bold !important;
        box-shadow: 4px 4px 0px #000000 !important;
        transition: all 0.1s ease !important;
    }
    .stButton>button:hover {
        background-color: #f48c06 !important;
        color: #000000 !important;
        transform: translate(-1px, -1px);
        box-shadow: 5px 5px 0px #000000 !important;
    }
    .stButton>button:active {
        transform: translate(2px, 2px);
        box-shadow: 1px 1px 0px #000000 !important;
    }

    /* Kenar Çubuğu (Sidebar) Tasarımı */
    [data-testid="stSidebar"] {
        background-color: #2b2118;
        border-right: 4px solid #000000;
        color: #fdf6e2;
    }
    [data-testid="stSidebar"] label {
        color: #f4d35e !important;
        font-weight: bold;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session_state() -> None:
    init_db()
    if "triggered" not in st.session_state:
        st.session_state.triggered = False
    if "last_ref_source" not in st.session_state:
        st.session_state.last_ref_source = ""


def truncate_sentences(text: str, max_sentences: int = 3) -> str:
    if not text:
        return "Bu film için özet bilgisi bulunmamaktadır."
    sentences = text.split(". ")
    snippet = ". ".join(sentences[:max_sentences])
    if not snippet.endswith("."):
        snippet += "."
    return snippet


def render_movie_grid(movies: List[Dict[str, Any]], top_n: int, api_key: str) -> None:
    current_watchlist = db_get_watchlist()
    cols_per_row = min(top_n, 5)
    for row_start in range(0, len(movies), cols_per_row):
        row_movies = movies[row_start : row_start + cols_per_row]
        cols = st.columns(cols_per_row)
        for col, movie in zip(cols, row_movies):
            with col:
                try:
                    poster_url = fetch_movie_poster(movie["movie_id"], movie["title"], api_key)
                except Exception:
                    poster_url = get_placeholder_poster(movie["title"])
                
                try:
                    st.image(poster_url, use_container_width=True)
                except Exception:
                    st.image(get_placeholder_poster(movie["title"]), use_container_width=True)

                st.markdown(f"**{movie['title']}** ({movie['release_year']})")
                st.caption(f"⭐ TMDB Oy Puanı: **{movie['vote_average']:.1f}/10**")

                badges_html = f"<span class='badge-sim'>%{movie['similarity_pct']} Eşleşme</span>"
                for b in movie["xai_badges"]:
                    badges_html += f"<span class='badge-xai'>{b}</span>"
                st.markdown(badges_html, unsafe_allow_html=True)

                if movie["genres_list"]:
                    genres_html = "".join(
                        [f"<span class='badge-genre'>{g}</span>" for g in movie["genres_list"][:3]]
                    )
                    st.markdown(genres_html, unsafe_allow_html=True)

                with st.expander("Konu Özeti"):
                    st.write(truncate_sentences(movie["overview"], max_sentences=3))

                m_id = movie["movie_id"]
                in_list = m_id in current_watchlist
                btn_label = "✅ Listede" if in_list else "➕ İzleme Listeme Ekle"
                
                btn_key = f"add_{m_id}"
                if not in_list:
                    if st.button(btn_label, key=btn_key, use_container_width=True):
                        db_add_movie(movie)
                else:
                    st.button(btn_label, key=btn_key, disabled=True, use_container_width=True)


def main() -> None:
    init_session_state()
    df, similarity_matrix, nlp_vectorizer, nlp_tfidf_matrix = load_cached_resources()

    all_genres = sorted({g for sublist in df["genres_list"] for g in sublist if g})
    valid_years = df[df["release_year"] > 1900]["release_year"]
    min_year = int(valid_years.min()) if not valid_years.empty else 1950
    max_year = int(valid_years.max()) if not valid_years.empty else 2026

    with st.sidebar:
        st.header("⚙️ Filtreler ve Ayarlar")

        st.divider()
        # 🔄 Sayfayı Yenile (Refresh) Butonu
        if st.button("🔄 Sayfayı Yenile", use_container_width=True, type="secondary"):
            st.rerun()


        selected_genres = st.multiselect(
            "🎭 Film Türü (VEYA Mantığı)",
            options=all_genres,
            default=[],
        )

        min_rating = st.slider(
            "⭐ Minimum TMDB Oy Puanı",
            min_value=0.0,
            max_value=9.5,
            value=6.0,
            step=0.5,
        )

        year_range = st.slider(
            "📅 Yayın Yılı Aralığı",
            min_value=min_year,
            max_value=max_year,
            value=(1950, 2026),
        )

        top_n = st.slider(
            "🔢 Öneri Sayısı (Top-N)",
            min_value=3,
            max_value=10,
            value=5,
        )

        st.divider()
        api_key_input = st.text_input(
            "🔑 TMDB API Anahtarı (İsteğe Bağlı)",
            type="password",
        )

        process = psutil.Process(os.getpid())
        ram_mb = process.memory_info().rss / (1024 * 1024)
        st.caption(f"🧠 Anlık RAM Kullanımı: **{ram_mb:.1f} MB** / 1024 MB Limit")

    current_watchlist = db_get_watchlist()

    st.title("🎬 Yapay Zeka Destekli Film Öneri Sistemi")
    st.caption("İçerik Tabanlı Filtreleme, Gelişmiş NLP, XAI ve SQLite İzleme Listesi Mimarisi")

    tab_rec, tab_watch = st.tabs(
        [
            "🔍 Film Öneri & Tematik Arama",
            f"📌 İzleme Listem ({len(current_watchlist)})",
        ]
    )

    with tab_rec:
        search_mode = st.radio(
            "Arama Yöntemi Seçin:",
            options=[
                "🎬 Referans Film Seçerek Öneri Al (FR-02)",
                "💬 Doğal Dil ile Tematik Arama - NLP (FR-04)",
            ],
            horizontal=True,
        )

        if search_mode.startswith("🎬"):
            movie_titles = df["title"].tolist()
            selected_input = st.selectbox(
                "Beğendiğiniz bir referans film seçin:",
                options=movie_titles,
                index=0,
            )
            current_source_key = f"REF::{selected_input}"
        else:
            selected_input = st.text_input(
                "İzlemek istediğiniz konsepti Türkçe veya İngilizce serbest metin olarak yazın:",
                placeholder="Örn: yağmurlu gecede cinayet dedektif veya space travel",
            )
            current_source_key = f"NLP::{selected_input}"

        if current_source_key != st.session_state.last_ref_source:
            st.session_state.triggered = False

        if st.button("🚀 Öneri Getir", type="primary"):
            st.session_state.triggered = True
            st.session_state.last_ref_source = current_source_key

        if st.session_state.triggered:
            if search_mode.startswith("💬") and not selected_input.strip():
                st.warning("Lütfen arama yapmak için bir konsept veya anahtar kelime girin.")
            else:
                try:
                    with st.spinner("Filmler analiz ediliyor..."):
                        t_start = time.perf_counter()
                        if search_mode.startswith("🎬"):
                            recommendations = recommend_by_reference_movie(
                                df=df,
                                similarity_matrix=similarity_matrix,
                                reference_title=selected_input,
                                selected_genres=selected_genres,
                                min_rating=min_rating,
                                year_range=year_range,
                                top_n=top_n,
                            )
                        else:
                            recommendations = recommend_by_nlp_query(
                                df=df,
                                nlp_vectorizer=nlp_vectorizer,
                                nlp_tfidf_matrix=nlp_tfidf_matrix,
                                query_text=selected_input,
                                selected_genres=selected_genres,
                                min_rating=min_rating,
                                year_range=year_range,
                                top_n=top_n,
                            )
                        elapsed_ms = (time.perf_counter() - t_start) * 1000

                    if not recommendations:
                        st.warning(
                            "⚠️ Seçtiğiniz filtre kriterlerine uygun film bulunamadı. Lütfen filtreleri esnetin."
                        )
                    else:
                        st.success(
                            f"✅ Toplam **{len(recommendations)}** film önerisi **{elapsed_ms:.2f} ms** içinde hesaplandı."
                        )
                        render_movie_grid(recommendations, top_n=top_n, api_key=api_key_input)
                except Exception as e:
                    st.error(f"⚠️ Arama sırasında hata oluştu: {str(e)}")
        else:
            st.info("💡 **Film Arşivi Keşif Modu:** Yukarıdan bir arama yöntemi seçip 'Öneri Getir' diyebilir veya sol menüden tür seçerek arşivi filtreleyebilirsin.")
            
            mask = (
                (df["vote_average"] >= min_rating)
                & (df["release_year"] >= year_range[0])
                & (df["release_year"] <= year_range[1])
            )
            home_df = df[mask].copy()

            if selected_genres:
                genre_set = set(selected_genres)
                home_df = home_df[
                    home_df["genres_list"].apply(lambda g_list: bool(genre_set.intersection(g_list)))
                ]

            if home_df.empty:
                st.warning("⚠️ Seçtiğiniz filtre kriterlerine uygun film bulunamadı.")
            else:
                sampled_df = home_df.sample(n=min(top_n * 2, len(home_df))).reset_index(drop=True)
                
                display_movies = []
                for _, row in sampled_df.iterrows():
                    display_movies.append(
                        {
                            "movie_id": int(row["movie_id"]),
                            "title": str(row["title"]),
                            "release_year": int(row["release_year"]),
                            "vote_average": float(row["vote_average"]),
                            "genres_list": list(row["genres_list"]),
                            "overview": str(row["overview"]),
                            "director": str(row["director"]),
                            "similarity_pct": 100,
                            "xai_badges": ["🎲 Rastgele Arşiv Keşfi", f"⭐ {row['vote_average']}/10 Puan"],
                        }
                    )
                
                render_movie_grid(display_movies[:top_n], top_n=top_n, api_key=api_key_input)

    with tab_watch:
        st.subheader("📌 SQLite Kalıcı İzleme Listem ve Favoriler")
        watchlist_items = list(current_watchlist.values())

        if not watchlist_items:
            st.info("İzleme listeniz şu an boş.")
        else:
            col_info, col_clear = st.columns([4, 1])
            with col_info:
                st.write(f"Listenizde toplam **{len(watchlist_items)}** film bulunuyor.")
            with col_clear:
                if st.button("🗑️ Tümünü Temizle", type="secondary", use_container_width=True):
                    db_clear_watchlist()
            
            st.divider()
            for item in watchlist_items:
                c1, c2, c3 = st.columns([1, 5, 1])
                with c1:
                    try:
                        poster = fetch_movie_poster(item["movie_id"], item["title"], api_key_input)
                        st.image(poster, width=90)
                    except Exception:
                        st.image(get_placeholder_poster(item["title"]), width=90)
                with c2:
                    st.markdown(f"### {item['title']} ({item['release_year']})")
                    st.caption(f"⭐ TMDB: {item['vote_average']:.1f} | 🎭 Türler: {', '.join(item['genres_list'])}")
                    st.write(truncate_sentences(item["overview"], max_sentences=2))
                with c3:
                    if st.button("❌ Çıkar", key=f"rem_{item['movie_id']}", use_container_width=True):
                        db_remove_movie(item["movie_id"])
                st.divider()


if __name__ == "__main__":
    from streamlit.web import cli as stcli
    from streamlit import runtime

    if runtime.exists():
        main()
    else:
        sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
        sys.exit(stcli.main())