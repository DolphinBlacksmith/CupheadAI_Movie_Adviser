"""
recommender.py
FR-02, FR-03, FR-04 & FR-06: Öneri Motoru, Çok Kriterli Filtreleme, Türkçe/İngilizce NLP Arama ve XAI Rozetleri.
"""

import re
from urllib.parse import quote
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import pandas as pd
import requests
from sklearn.metrics.pairwise import cosine_similarity

TR_TO_EN_CINEMA_LEXICON: Dict[str, str] = {
    "uzay": "space astronauts galaxy",
    "gezegen": "planet alien mars",
    "mars": "mars planet astronaut",
    "zaman": "time travel future past",
    "yolculuk": "journey travel adventure",
    "yolculuğu": "travel time journey",
    "dedektif": "detective investigation police mystery",
    "cinayet": "murder killer homicide crime",
    "katil": "serial killer assassin murder",
    "seri": "serial killer",
    "yağmur": "rainy night neo-noir dark",
    "gece": "night dark noir",
    "karanlık": "darkness shadow noir",
    "psikolojik": "psychological mind mental twist",
    "gerilim": "thriller suspense tension mystery",
    "korku": "horror scary ghost monster",
    "hayalet": "ghost haunted paranormal spirit",
    "zombi": "zombie undead apocalypse virus",
    "salgın": "virus pandemic outbreak infection",
    "kıyamet": "apocalypse post-apocalyptic survival",
    "distopya": "dystopia totalitarian future",
    "distopik": "dystopian future society",
    "yapay": "artificial intelligence ai robot",
    "zeka": "artificial intelligence cyber",
    "robot": "robot android cyborg machine",
    "siber": "cyberpunk hacker virtual reality",
    "hacker": "hacker computer cyber",
    "savaş": "war battle military soldier",
    "asker": "soldier military army war",
    "ikinci": "world war ii nazi",
    "dünya": "world earth global",
    "aşk": "love romance romantic relationship",
    "romantik": "romantic love couple",
    "ayrılık": "breakup divorce heartbreak",
    "komedi": "comedy funny humor",
    "eğlenceli": "funny comedy hilarious",
    "aile": "family children parents home",
    "çocuk": "child kid boy girl",
    "animasyon": "animation animated pixar",
    "büyü": "magic wizard spell fantasy",
    "sihir": "magic wizard sorcerer",
    "fantastik": "fantasy magic mythical dragon",
    "ejderha": "dragon medieval knight",
    "ortaçağ": "medieval knight castle sword",
    "şövalye": "knight sword medieval",
    "suç": "crime mafia gangster heist",
    "mafya": "mafia gangster mob crime",
    "soygun": "heist bank robbery thief",
    "banka": "bank heist robbery money",
    "hırsız": "thief stealing heist",
    "hapishane": "prison jail escape inmate",
    "kaçış": "escape prison survival chase",
    "intikam": "revenge vengeance payback",
    "intikamı": "revenge vengeance",
    "dövüş": "martial arts fight boxing",
    "boks": "boxing boxer fight ring",
    "spor": "sports team championship",
    "araba": "car racing fast driver",
    "yarış": "racing race car speed",
    "hız": "fast speed chase",
    "ajan": "secret agent spy espionage cia",
    "casus": "spy espionage secret agent",
    "süper": "superhero superpower marvel dc",
    "kahraman": "hero superhero saving",
    "uzaylı": "alien extraterrestrial ufo invasion",
    "istila": "invasion alien attack",
    "müzik": "music musician band concert",
    "piyano": "piano pianist music",
    "okul": "high school student teacher college",
    "lise": "high school teenager",
    "gençlik": "teenager youth high school",
    "doktor": "doctor hospital medical",
    "hastane": "hospital doctor patient",
    "avukat": "lawyer court trial judge",
    "mahkeme": "courtroom trial lawyer justice",
    "batı": "western cowboy sheriff desert",
    "kovboy": "cowboy western sheriff gunslinger",
    "çöl": "desert survival sand",
    "ada": "island stranded survival ocean",
    "deniz": "sea ocean ship underwater",
    "köpekbalığı": "shark ocean attack",
    "uçak": "airplane flight crash hijack",
    "tren": "train passenger express",
    "rüya": "dream subconscious mind",
    "hafıza": "memory amnesia forget",
    "kayıp": "missing lost disappearance",
    "gizem": "mystery secret clue",
    "gizemli": "mysterious mystery secret",
    "biyografi": "biography true story life",
    "gerçek": "true story biography based",
    "tarih": "history historical period",
    "tarihi": "historical empire king",
    "vampir": "vampire blood Dracula",
    "kurtadam": "werewolf monster",
    "cadı": "witch witchcraft curse",
    "lanet": "curse haunted evil",
    "şeytan": "demon exorcism devil possession",
    "dinozor": "dinosaur jurassic park",
    "felaket": "disaster earthquake tsunami survival",
    "deprem": "earthquake disaster",
}


def translate_and_expand_query(query_text: str) -> Tuple[str, List[str]]:
    """Kullanıcının Türkçe/İngilizce sorgusunu analiz eder ve genişletir."""
    clean_query = query_text.strip().lower()
    if not clean_query:
        return "", []

    words = re.findall(r"\w+", clean_query)
    expanded_terms: List[str] = []
    matched_concepts_tr: List[str] = []

    for w in words:
        found_in_lexicon = False
        if w in TR_TO_EN_CINEMA_LEXICON:
            expanded_terms.append(TR_TO_EN_CINEMA_LEXICON[w])
            matched_concepts_tr.append(w)
            found_in_lexicon = True
        else:
            for tr_root, en_equiv in TR_TO_EN_CINEMA_LEXICON.items():
                if len(tr_root) >= 4 and w.startswith(tr_root):
                    expanded_terms.append(en_equiv)
                    matched_concepts_tr.append(tr_root)
                    found_in_lexicon = True
                    break

        if not found_in_lexicon:
            expanded_terms.append(w)

    translated_sentence = ""
    try:
        url = (
            f"https://translate.googleapis.com/translate_a/single"
            f"?client=gtx&sl=auto&tl=en&dt=t&q={quote(clean_query)}"
        )
        resp = requests.get(url, timeout=1.5)
        if resp.status_code == 200:
            data = resp.json()
            translated_sentence = "".join([part[0] for part in data[0] if part[0]]).lower()
    except Exception:
        pass

    final_query = f"{clean_query} {' '.join(expanded_terms)} {translated_sentence}".strip()
    return final_query, list(dict.fromkeys(matched_concepts_tr))


def apply_candidate_filters(
    df: pd.DataFrame,
    selected_genres: List[str],
    min_rating: float,
    year_range: Tuple[int, int],
    exclude_movie_id: Optional[int] = None,
) -> pd.DataFrame:
    mask = (
        (df["vote_average"] >= min_rating)
        & (df["release_year"] >= year_range[0])
        & (df["release_year"] <= year_range[1])
    )

    if exclude_movie_id is not None:
        mask = mask & (df["movie_id"] != exclude_movie_id)

    filtered_df = df[mask].copy()

    if selected_genres:
        genre_set = set(selected_genres)
        filtered_df = filtered_df[
            filtered_df["genres_list"].apply(lambda g_list: bool(genre_set.intersection(g_list)))
        ]

    return filtered_df


def generate_xai_badges(ref_row: pd.Series, target_row: pd.Series) -> List[str]:
    badges: List[str] = []

    if ref_row["director"] and ref_row["director"] == target_row["director"]:
        badges.append(f"🎬 Ortak Yönetmen: {target_row['director']}")

    common_genres = set(ref_row["genres_list"]).intersection(set(target_row["genres_list"]))
    if common_genres:
        genres_str = ", ".join(list(common_genres)[:2])
        badges.append(f"🎭 Ortak Tür: {genres_str}")

    common_cast = set(ref_row["cast_list"]).intersection(set(target_row["cast_list"]))
    if common_cast:
        cast_str = ", ".join(list(common_cast)[:2])
        badges.append(f"⭐ Ortak Oyuncu: {cast_str}")

    common_kw = set(ref_row["keywords_list"]).intersection(set(target_row["keywords_list"]))
    if common_kw:
        kw_str = ", ".join(list(common_kw)[:2])
        badges.append(f"🔑 Ortak Tema: {kw_str}")

    if not badges:
        badges.append("📝 Genel metin benzerliği")

    return badges


def recommend_by_reference_movie(
    df: pd.DataFrame,
    similarity_matrix: np.ndarray,
    reference_title: str,
    selected_genres: List[str],
    min_rating: float,
    year_range: Tuple[int, int],
    top_n: int = 5,
) -> List[Dict[str, Any]]:
    matches = df[df["title"] == reference_title]
    if matches.empty:
        return []

    ref_idx = int(matches.index[0])
    ref_row = df.loc[ref_idx]

    candidate_df = apply_candidate_filters(
        df=df,
        selected_genres=selected_genres,
        min_rating=min_rating,
        year_range=year_range,
        exclude_movie_id=int(ref_row["movie_id"]),
    )

    if candidate_df.empty:
        return []

    candidate_indices = candidate_df.index.to_numpy()
    sim_scores = similarity_matrix[ref_idx, candidate_indices]

    sorted_order = np.argsort(sim_scores)[::-1][:top_n]
    top_indices = candidate_indices[sorted_order]
    top_scores = sim_scores[sorted_order]

    results: List[Dict[str, Any]] = []
    for idx, score in zip(top_indices, top_scores):
        target_row = df.loc[idx]
        badges = generate_xai_badges(ref_row, target_row)
        raw_pct = int(round(float(score) * 100))
        scaled_pct = min(99, max(raw_pct, int(round(float(score) * 160)))) if score > 0 else 0

        results.append(
            {
                "movie_id": int(target_row["movie_id"]),
                "title": str(target_row["title"]),
                "release_year": int(target_row["release_year"]),
                "vote_average": float(target_row["vote_average"]),
                "genres_list": list(target_row["genres_list"]),
                "overview": str(target_row["overview"]),
                "director": str(target_row["director"]),
                "similarity_pct": scaled_pct,
                "xai_badges": badges,
            }
        )

    return results


def recommend_by_nlp_query(
    df: pd.DataFrame,
    nlp_vectorizer: Any,
    nlp_tfidf_matrix: Any,
    query_text: str,
    selected_genres: List[str],
    min_rating: float,
    year_range: Tuple[int, int],
    top_n: int = 5,
) -> List[Dict[str, Any]]:
    expanded_query, matched_tr = translate_and_expand_query(query_text)
    if not expanded_query:
        return []

    candidate_df = apply_candidate_filters(
        df=df,
        selected_genres=selected_genres,
        min_rating=min_rating,
        year_range=year_range,
    )

    if candidate_df.empty:
        return []

    query_vec = nlp_vectorizer.transform([expanded_query])
    candidate_indices = candidate_df.index.to_numpy()
    candidate_matrix = nlp_tfidf_matrix[candidate_indices]

    sim_scores = cosine_similarity(query_vec, candidate_matrix).flatten()

    sorted_order = np.argsort(sim_scores)[::-1][:top_n]
    top_indices = candidate_indices[sorted_order]
    top_scores = sim_scores[sorted_order]

    en_tokens = [w for w in re.findall(r"\w+", expanded_query.lower()) if len(w) > 3]

    results: List[Dict[str, Any]] = []
    for idx, score in zip(top_indices, top_scores):
        target_row = df.loc[idx]
        movie_blob = (
            str(target_row["overview"]).lower()
            + " "
            + " ".join(target_row["keywords_list"]).lower()
            + " "
            + " ".join(target_row["genres_list"]).lower()
        )

        badges: List[str] = []
        if matched_tr:
            badges.append(f"🇹🇷 Konsept: {', '.join(matched_tr[:3])}")

        matched_en = list(dict.fromkeys([w for w in en_tokens if w in movie_blob]))
        if matched_en:
            badges.append(f"🔍 Eşleşen: {', '.join(matched_en[:3])}")

        if not badges:
            badges.append("📝 Genel metin benzerliği")

        scaled_pct = min(98, int(round(float(score) * 180))) if score > 0 else 15

        results.append(
            {
                "movie_id": int(target_row["movie_id"]),
                "title": str(target_row["title"]),
                "release_year": int(target_row["release_year"]),
                "vote_average": float(target_row["vote_average"]),
                "genres_list": list(target_row["genres_list"]),
                "overview": str(target_row["overview"]),
                "director": str(target_row["director"]),
                "similarity_pct": scaled_pct,
                "xai_badges": badges,
            }
        )

    return results