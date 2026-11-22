"""
semantic_recommender.py
Gelişmiş Çok Dilli (TR/EN) Semantik ve Hibrit Film Öneri Motoru.
Dense Vector Search (MiniLM-L12-v2) + Sparse TF-IDF + Türkçe Film Adı Eşleme + XAI Rozetleri.
"""

import os
import re
import difflib
import pickle
import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# Popüler Türkçe Film Adları / Takma Adlar Sözlüğü
TR_MOVIE_ALIASES: Dict[str, str] = {
    "örümcek adam": "Spider-Man",
    "orumcek adam": "Spider-Man",
    "örümcek adam 2": "Spider-Man 2",
    "örümcek adam 3": "Spider-Man 3",
    "inanılmaz örümcek adam": "The Amazing Spider-Man",
    "matrix": "The Matrix",
    "matriks": "The Matrix",
    "matrix reloaded": "The Matrix Reloaded",
    "matrix revolutions": "The Matrix Revolutions",
    "yüzüklerin efendisi": "The Lord of the Rings: The Fellowship of the Ring",
    "yuzuklerin efendisi": "The Lord of the Rings: The Fellowship of the Ring",
    "yıldız savaşları": "Star Wars",
    "yildiz savaslari": "Star Wars",
    "kara şövalye": "The Dark Knight",
    "kara sovalye": "The Dark Knight",
    "kara şövalye yükseliyor": "The Dark Knight Rises",
    "batman": "Batman Begins",
    "karayip korsanları": "Pirates of the Caribbean: The Curse of the Black Pearl",
    "karayip korsanlari": "Pirates of the Caribbean: The Curse of the Black Pearl",
    "hızlı ve öfkeli": "The Fast and the Furious",
    "hizli ve ofkeli": "The Fast and the Furious",
    "başlangıç": "Inception",
    "baslangic": "Inception",
    "yıldızlararası": "Interstellar",
    "yildizlararasi": "Interstellar",
    "esaretin bedeli": "The Shawshank Redemption",
    "baba": "The Godfather",
    "dövüş kulübü": "Fight Club",
    "dovus kulubu": "Fight Club",
    "geleceğe dönüş": "Back to the Future",
    "gelecege donus": "Back to the Future",
    "oyuncak hikayesi": "Toy Story",
    "aslan kral": "The Lion King",
    "kuzuların sessizliği": "The Silence of the Lambs",
    "kuzularin sessizligi": "The Silence of the Lambs",
    "yeşil yol": "The Green Mile",
    "yesil yol": "The Green Mile",
    "titanik": "Titanic",
    "piyanist": "The Pianist",
    "gladyatör": "Gladiator",
    "gladyator": "Gladiator",
    "avengers": "The Avengers",
    "yenilmezler": "The Avengers",
    "demir adam": "Iron Man",
    "kaptan amerika": "Captain America: The First Avenger",
    "galaksinin koruyucuları": "Guardians of the Galaxy",
    "galaksinin koruyuculari": "Guardians of the Galaxy",
    "terminatör": "The Terminator",
    "terminator": "The Terminator",
    "ölümcül deney": "Resident Evil",
    "olumcul deney": "Resident Evil",
    "alacakaranlık": "Twilight",
    "alacakaranlik": "Twilight",
    "jura parkı": "Jurassic Park",
    "jura parki": "Jurassic Park",
    "can dostum": "Good Will Hunting",
    "akıl oyunları": "A Beautiful Mind",
    "akil oyunlari": "A Beautiful Mind",
    "prestij": "The Prestige",
    "köstebek": "The Departed",
    "kostebek": "The Departed",
    "olağan şüpheliler": "The Usual Suspects",
    "olagan supheliler": "The Usual Suspects",
    "kurtlar vadisi": "The Godfather",
    "şrek": "Shrek",
    "srek": "Shrek",
    "sevginin gücü": "Leon: The Professional",
    "leon": "Leon: The Professional"
}

# Genişletilmiş Türkçe/İngilizce Sinema Kavram Sözlüğü ve Kök Haritası
EXTENDED_CINEMA_LEXICON: Dict[str, str] = {
    # Ortaçağ / Büyü / Fantastik
    "büyücü": "wizard sorcerer magician merlin magic spell warlock",
    "büyücüler": "wizards sorcerers magicians magic",
    "büyü": "magic spell wizard sorcerer supernatural",
    "sihir": "magic sorcery illusion wizard",
    "sihirbaz": "magician illusionist magic trick",
    "ortaçağ": "medieval middle ages knight castle sword king arthur",
    "ortaçağda": "medieval middle ages knight castle sword king arthur",
    "şövalye": "knight medieval sword chivalry castle",
    "şövalyeler": "knights medieval swords castle",
    "ejderha": "dragon fantasy mythical creature beast fire",
    "ejderhalar": "dragons fantasy mythical beasts",
    "fantastik": "fantasy mythical magic adventure kingdom",
    "krallık": "kingdom royalty empire king queen throne",
    "merlin": "merlin arthur king camelot wizard excalibur",
    "arthur": "arthur king camelot excalibur round table",

    # Bilim Kurgu / Yapay Zeka / Uzay
    "yapay zeka": "artificial intelligence ai android robot machine synthetic consciousness",
    "yapay": "artificial cyber synthetic",
    "zeka": "intelligence mind brain",
    "robot": "robot android cyborg machine artificial",
    "robotlar": "robots androids machines",
    "aşık": "falling in love romance relationship romantic love",
    "sevgi": "love romance affection emotional",
    "yalnız": "lonely solitude solitary isolated alienated depressed",
    "yalnızlık": "loneliness solitude isolation alienated",
    "uzay": "space astronauts cosmos interstellar galaxy astronaut",
    "uzayda": "space astronauts interstellar zero gravity cosmic",
    "mahsur": "stranded trapped isolated marooned survivor survival",
    "astronot": "astronaut space exploration voyager nasa",
    "astronotlar": "astronauts cosmonauts space crew",
    "hayatta": "survival survive living alive survivor",
    "kalma": "survival escape fighting to survive",
    "mars": "mars red planet alien astronaut rover",
    "zaman yolculuğu": "time travel paradox timeline future past butterfly effect",
    "zaman": "time temporal timeline chronological",
    "yolculuk": "journey travel expedition quest voyage",
    "distopya": "dystopia totalitarian oppressive future cyberpunk surveillance",
    "distopik": "dystopian bleak future authoritarian",
    "siberpunk": "cyberpunk neon high tech low life hacker cyborg",

    # Dedektif / Suç / Noir
    "dedektif": "detective investigator noir murder mystery crime police private eye",
    "cinayet": "murder homicide killing crime dead body",
    "katil": "killer murderer serial assassin psycho",
    "seri katil": "serial killer psychotic murders investigation fbi profiler",
    "yağmur": "rain rainy dark wet neo-noir moody atmosphere",
    "yağmurlu": "rainy gloomy dark melancholic wet night",
    "gece": "night midnight darkness dark shadow noir",
    "noir": "neo-noir noir gritty cynical corrupt femme fatale detective",
    "gizem": "mystery enigmatic puzzle secret unsolved thriller",
    "gizemli": "mysterious eerie secret enigmatic",
    "ters köşe": "plot twist shocking ending unpredictable revelation twist",
    "psikolojik": "psychological mind sanity paranoia hallucination mental",
    "gerilim": "thriller suspense tense intense anxiety danger",

    # Korku / Doğaüstü
    "korku": "horror terror terrifying scary nightmare scream",
    "zombi": "zombie undead walkers infected flesh outbreak apocalypse",
    "zombiler": "zombies undead horde viral apocalypse",
    "salgın": "pandemic virus outbreak contagion infection quarantine",
    "kıyamet": "apocalypse post-apocalyptic end of the world wasteland",
    "hayalet": "ghost haunted spirit paranormal demon haunting",
    "lanet": "curse cursed occult evil haunted witchcraft",
    "vampir": "vampire dracula blood immortal gothic night creature",

    # Savaş / Tarih
    "savaş": "war warfare battle military combat soldier frontline",
    "asker": "soldier army infantry warrior troop military",
    "ikinci dünya savaşı": "world war ii nazi hitler normandy d-day holocaust pacific",
    "tarih": "history historical based on true story ancient empire",
    "gladyatör": "gladiator roman empire arena colosseum ancient rome",
    "antik roma": "ancient rome emperor caesar senate legion",

    # Duygu / Komedi / Aile
    "hüzünlü": "melancholic sad emotional heartbreak tears sorrow depressing",
    "umut": "hope inspiring heartwarming redemption uplifting uplifting",
    "komedi": "comedy hilarious funny laughs humor satire parody",
    "eğlenceli": "fun entertaining joyful lighthearted comedy",
    "animasyon": "animation animated pixar disney cartoon",
    "çocuk": "child children kid family friendly youth",
}

class SemanticMovieRecommender:
    """Tekil olarak bellekte yaşayan, ultra hızlı semantik öneri sistemi."""
    _instance = None

    def __init__(self):
        self.movies_df: pd.DataFrame = None
        self.semantic_embeddings: np.ndarray = None
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.reference_similarity_matrix: np.ndarray = None
        self.encoder: SentenceTransformer = None
        self._all_titles: List[str] = []
        self._load_all_resources()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = SemanticMovieRecommender()
        return cls._instance

    def _load_all_resources(self):
        logging.info("Tüm modeller ve film veritabanı belleğe yükleniyor...")
        df_path = os.path.join(ARTIFACTS_DIR, "movies_df.pkl")
        emb_path = os.path.join(ARTIFACTS_DIR, "semantic_embeddings.npy")
        sim_path = os.path.join(ARTIFACTS_DIR, "similarity_float32.npy")
        vec_path = os.path.join(ARTIFACTS_DIR, "nlp_vectorizer.pkl")
        mat_path = os.path.join(ARTIFACTS_DIR, "nlp_tfidf_matrix.pkl")

        if not os.path.exists(df_path) or not os.path.exists(emb_path):
            raise FileNotFoundError("Gerekli artifaktlar bulunamadı! Lütfen önce build_semantic_index.py çalıştırın.")

        self.movies_df = pd.read_pickle(df_path)
        self.semantic_embeddings = np.load(emb_path)
        self._all_titles = self.movies_df["title"].dropna().tolist()

        if os.path.exists(sim_path):
            self.reference_similarity_matrix = np.load(sim_path)

        if os.path.exists(vec_path) and os.path.exists(mat_path):
            with open(vec_path, "rb") as f:
                self.tfidf_vectorizer = pickle.load(f)
            with open(mat_path, "rb") as f:
                self.tfidf_matrix = pickle.load(f)

        logging.info("SentenceTransformer '%s' yükleniyor...", MODEL_NAME)
        self.encoder = SentenceTransformer(MODEL_NAME)
        logging.info("Semantik Öneri Motoru hazır! (%d film indekslendi)", len(self.movies_df))

    def resolve_movie_title(self, query: str) -> Optional[str]:
        """
        Kullanıcının girdiği film adını akıllıca çözer:
        1. Türkçe takma ad / çeviri kontrolü ('örümcek adam' -> 'Spider-Man')
        2. Birebir eşleşme (büyük/küçük harf duyarsız)
        3. 'The ' ön eki toleransı ('matrix' -> 'The Matrix')
        4. Alt metin (substring) eşleşmesi ('dark knight' -> 'The Dark Knight')
        5. Fuzzy (yaklaşık) karakter benzerliği
        """
        if not query or not query.strip():
            return None

        q = query.strip().lower()

        # 1. Türkçe Alias Eşleşmesi
        if q in TR_MOVIE_ALIASES:
            return TR_MOVIE_ALIASES[q]

        for alias, target in TR_MOVIE_ALIASES.items():
            if alias in q:
                return target

        # 2. Birebir Case-Insensitive Eşleşme
        for t in self._all_titles:
            if t.lower() == q:
                return t

        # 3. 'The ' öneki toleransı
        for t in self._all_titles:
            t_clean = t.lower()
            if t_clean.startswith("the "):
                t_clean = t_clean[4:]
            if t_clean == q:
                return t

        # 4. Alt metin (Substring) eşleşmesi
        matches = [t for t in self._all_titles if q in t.lower()]
        if matches:
            # En kısa olanı (en doğrudan başlığı) tercih et
            matches.sort(key=len)
            return matches[0]

        # 5. Fuzzy Matching (difflib)
        close_matches = difflib.get_close_matches(q, self._all_titles, n=1, cutoff=0.55)
        if close_matches:
            return close_matches[0]

        return None

    def search_movie_suggestions(self, query: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Arama çubuğu için canlı anlık tamamlama ve arama önerileri döner."""
        if not query or len(query.strip()) < 2:
            return []

        q = query.strip().lower()
        results = []

        # Türkçe alias kontrolü
        alias_target = None
        for alias, target in TR_MOVIE_ALIASES.items():
            if q in alias:
                alias_target = target
                break

        if alias_target:
            matches_df = self.movies_df[self.movies_df["title"] == alias_target]
            for _, r in matches_df.iterrows():
                results.append({
                    "movie_id": int(r["movie_id"]),
                    "title": r["title"],
                    "year": int(r.get("release_year", 0)),
                    "matched_alias": f"Türkçe: {alias_target}"
                })

        # İngilizce başlık araması
        sub_matches = self.movies_df[self.movies_df["title"].str.lower().str.contains(q, na=False)]
        for _, r in sub_matches.head(limit).iterrows():
            if not any(res["movie_id"] == int(r["movie_id"]) for res in results):
                results.append({
                    "movie_id": int(r["movie_id"]),
                    "title": r["title"],
                    "year": int(r.get("release_year", 0)),
                    "matched_alias": None
                })

        return results[:limit]

    def _expand_query_intent(self, query: str) -> Tuple[str, List[str]]:
        """Sorgudaki sinematik kavramları ve kökleri bulur, İngilizce anahtar kavramlarla zenginleştirir."""
        clean = query.lower().strip()
        matched_concepts = []
        expanded_keywords = []

        for phrase, expansion in EXTENDED_CINEMA_LEXICON.items():
            if " " in phrase and phrase in clean:
                matched_concepts.append(phrase)
                expanded_keywords.append(expansion)

        words = re.findall(r"\w+", clean)
        for w in words:
            if w in EXTENDED_CINEMA_LEXICON and w not in matched_concepts:
                matched_concepts.append(w)
                expanded_keywords.append(EXTENDED_CINEMA_LEXICON[w])

        expanded_str = " ".join(expanded_keywords)
        return expanded_str, matched_concepts

    def recommend_by_prompt(
        self,
        prompt: str,
        top_n: int = 10,
        selected_genres: Optional[List[str]] = None,
        min_rating: float = 0.0,
        year_range: Optional[Tuple[int, int]] = None
    ) -> List[Dict[str, Any]]:
        """Gelişmiş Doğal Dil / Prompt Tabanlı Hibrit Öneri."""
        if not prompt or not prompt.strip():
            return []

        clean_prompt = prompt.strip()
        q_emb = self.encoder.encode([clean_prompt], normalize_embeddings=True)[0]
        dense_sim = np.dot(self.semantic_embeddings, q_emb)

        expanded_keywords, matched_concepts = self._expand_query_intent(clean_prompt)
        combined_text = (clean_prompt + " " + expanded_keywords).strip()

        if self.tfidf_vectorizer and self.tfidf_matrix is not None:
            sparse_vec = self.tfidf_vectorizer.transform([combined_text])
            sparse_sim = cosine_similarity(sparse_vec, self.tfidf_matrix).flatten()
            combined_scores = 0.58 * dense_sim + 0.42 * sparse_sim
        else:
            combined_scores = dense_sim

        mask = np.ones(len(self.movies_df), dtype=bool)

        if min_rating > 0.0:
            mask &= (self.movies_df["vote_average"] >= min_rating)

        if year_range:
            min_y, max_y = year_range
            mask &= (self.movies_df["release_year"] >= min_y) & (self.movies_df["release_year"] <= max_y)

        if selected_genres:
            genre_set = set(g.lower() for g in selected_genres)
            genre_mask = self.movies_df["genres_list"].apply(
                lambda glist: any(str(g).lower() in genre_set for g in glist)
            )
            mask &= genre_mask.values

        valid_indices = np.where(mask)[0]
        if len(valid_indices) == 0:
            return []

        filtered_scores = combined_scores[valid_indices]
        top_k_sub_idx = np.argsort(filtered_scores)[::-1][:top_n]
        best_indices = valid_indices[top_k_sub_idx]

        results = []
        for rank, idx in enumerate(best_indices, 1):
            row = self.movies_df.iloc[idx]
            raw_score = float(combined_scores[idx])
            pct = int(min(99, max(45, (raw_score - 0.15) / 0.45 * 100)))

            reasons = self._generate_xai_reasons(row, matched_concepts, clean_prompt)

            results.append({
                "rank": rank,
                "movie_id": int(row.get("movie_id", idx)),
                "title": row.get("title", "Bilinmeyen"),
                "release_year": int(row.get("release_year", 0)),
                "vote_average": float(row.get("vote_average", 0.0)),
                "genres": row.get("genres_list", []),
                "director": row.get("director", ""),
                "cast": row.get("cast_list", [])[:4],
                "overview": row.get("overview", ""),
                "keywords": row.get("keywords_list", [])[:6],
                "similarity_score": round(raw_score, 4),
                "similarity_percentage": pct,
                "reasons": reasons
            })

        return results

    def recommend_by_reference_movie(
        self,
        movie_title: str,
        top_n: int = 10,
        selected_genres: Optional[List[str]] = None,
        min_rating: float = 0.0,
        year_range: Optional[Tuple[int, int]] = None
    ) -> List[Dict[str, Any]]:
        """Referans filme göre benzerlik önerisi (Akıllı Türkçe ve fuzzy isim çözümlemeli)."""
        resolved_title = self.resolve_movie_title(movie_title)
        if not resolved_title:
            return []

        matches = self.movies_df[self.movies_df["title"].str.lower() == resolved_title.lower()]
        if matches.empty:
            return []

        ref_idx = matches.index[0]
        ref_movie = self.movies_df.iloc[ref_idx]

        if self.reference_similarity_matrix is not None:
            sim_scores = self.reference_similarity_matrix[ref_idx].copy()
        else:
            ref_emb = self.semantic_embeddings[ref_idx]
            sim_scores = np.dot(self.semantic_embeddings, ref_emb)

        sim_scores[ref_idx] = -1.0  # Kendisini çıkar

        mask = np.ones(len(self.movies_df), dtype=bool)
        mask[ref_idx] = False

        if min_rating > 0.0:
            mask &= (self.movies_df["vote_average"] >= min_rating)

        if year_range:
            min_y, max_y = year_range
            mask &= (self.movies_df["release_year"] >= min_y) & (self.movies_df["release_year"] <= max_y)

        if selected_genres:
            genre_set = set(g.lower() for g in selected_genres)
            genre_mask = self.movies_df["genres_list"].apply(
                lambda glist: any(str(g).lower() in genre_set for g in glist)
            )
            mask &= genre_mask.values

        valid_indices = np.where(mask)[0]
        if len(valid_indices) == 0:
            return []

        filtered_scores = sim_scores[valid_indices]
        top_k_sub_idx = np.argsort(filtered_scores)[::-1][:top_n]
        best_indices = valid_indices[top_k_sub_idx]

        results = []
        for rank, idx in enumerate(best_indices, 1):
            row = self.movies_df.iloc[idx]
            raw_score = float(sim_scores[idx])
            pct = int(min(99, max(50, raw_score * 100)))

            reasons = []
            common_genres = set(ref_movie.get("genres_list", [])) & set(row.get("genres_list", []))
            if common_genres:
                reasons.append(f"Ortak Tür: {', '.join(list(common_genres)[:2])}")

            if ref_movie.get("director") and ref_movie.get("director") == row.get("director"):
                reasons.append(f"Aynı Yönetmen: {row.get('director')}")

            common_cast = set(ref_movie.get("cast_list", [])) & set(row.get("cast_list", []))
            if common_cast:
                reasons.append(f"Ortak Oyuncu: {', '.join(list(common_cast)[:2])}")

            common_kw = set(ref_movie.get("keywords_list", [])) & set(row.get("keywords_list", []))
            if common_kw:
                reasons.append(f"Benzer Tema: {', '.join(list(common_kw)[:2])}")

            if not reasons:
                reasons.append(f"Referans: {ref_movie.get('title')}")

            results.append({
                "rank": rank,
                "reference_matched": resolved_title,
                "movie_id": int(row.get("movie_id", idx)),
                "title": row.get("title", "Bilinmeyen"),
                "release_year": int(row.get("release_year", 0)),
                "vote_average": float(row.get("vote_average", 0.0)),
                "genres": row.get("genres_list", []),
                "director": row.get("director", ""),
                "cast": row.get("cast_list", [])[:4],
                "overview": row.get("overview", ""),
                "keywords": row.get("keywords_list", [])[:6],
                "similarity_score": round(raw_score, 4),
                "similarity_percentage": pct,
                "reasons": reasons
            })

        return results

    def _generate_xai_reasons(self, row: pd.Series, concepts: List[str], prompt: str) -> List[str]:
        """Kullanıcının sorgusuna göre Açıklanabilir Yapay Zeka (XAI) rozetleri üretir."""
        reasons = []
        genres = row.get("genres_list", [])

        if concepts:
            matched_themes = [c.capitalize() for c in concepts[:3]]
            if matched_themes:
                reasons.append(f"Tema: {', '.join(matched_themes)}")

        if genres:
            reasons.append(f"Tür: {', '.join(genres[:2])}")

        if row.get("vote_average", 0) >= 7.5:
            reasons.append(f"⭐ Yüksek Puan: {row.get('vote_average')}")

        if not reasons:
            reasons.append("Semantik Uyum")

        return reasons[:3]
