"""
test_suite.py
Kapsamlı Birim, Fonksiyonel, Uçtan Uca ve Görünüm Test Paketi.
Cuphead AI Film Öneri Sistemi.
"""

import sys
import os
import unittest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from server import app
from semantic_recommender import SemanticMovieRecommender

class TestCupheadRecommender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recommender = SemanticMovieRecommender.get_instance()
        cls.client = TestClient(app)

    # 1. BİRİM TESTLER: Film Adı Çözümleme (Title Resolution)
    def test_turkish_and_fuzzy_title_resolution(self):
        """Türkçe takma adlar, eksik 'The' öneki ve fuzzy eşleme testi."""
        cases = [
            ("örümcek adam", "Spider-Man"),
            ("matrix", "The Matrix"),
            ("The Matrix", "The Matrix"),
            ("kara şövalye", "The Dark Knight"),
            ("yüzüklerin efendisi", "The Lord of the Rings: The Fellowship of the Ring"),
            ("inception", "Inception"),
            ("başlangıç", "Inception"),
            ("yıldız savaşları", "Star Wars"),
        ]
        for query, expected in cases:
            resolved = self.recommender.resolve_movie_title(query)
            self.assertEqual(resolved, expected, f"'{query}' sorgusu '{expected}' yerine '{resolved}' olarak çözüldü!")

    # 2. BİRİM TESTLER: Canlı Arama Önerileri
    def test_search_movie_suggestions(self):
        """Arama kutusu için anlık tamamlama testi."""
        sug_matrix = self.recommender.search_movie_suggestions("matr", limit=5)
        self.assertTrue(any("Matrix" in s["title"] for s in sug_matrix))

        sug_spider = self.recommender.search_movie_suggestions("örümcek", limit=5)
        self.assertTrue(len(sug_spider) > 0)
        self.assertEqual(sug_spider[0]["title"], "Spider-Man")

    # 3. FONKSİYONEL TEST: Referans Film ile Öneri (Matrix ve Örümcek Adam)
    def test_recommend_by_reference_spider_and_matrix(self):
        """Örümcek Adam ve Matrix için benzer filmler doğru geliyor mu?"""
        # Matrix
        recs_matrix = self.recommender.recommend_by_reference_movie("matrix", top_n=5)
        self.assertGreaterEqual(len(recs_matrix), 1)
        matrix_titles = [m["title"] for m in recs_matrix]
        self.assertTrue(any("Matrix" in t or "Terminator" in t or "Alien" in t or "Dark City" in t for t in matrix_titles))

        # Örümcek Adam
        recs_spider = self.recommender.recommend_by_reference_movie("örümcek adam", top_n=5)
        self.assertGreaterEqual(len(recs_spider), 1)
        spider_titles = [m["title"] for m in recs_spider]
        self.assertTrue(any("Spider-Man" in t or "Batman" in t or "Iron Man" in t or "Superman" in t for t in spider_titles))

    # 4. FONKSİYONEL TEST: Zeki Prompt Arama
    def test_recommend_by_smart_prompt(self):
        """Doğal dilde 'ortaçağ büyücü' sorgusu doğru filmleri buluyor mu?"""
        recs = self.recommender.recommend_by_prompt("ortaçağda geçen büyücü filmi izlemek istiyorum", top_n=5)
        self.assertGreaterEqual(len(recs), 3)
        self.assertTrue(any("Fantasy" in m["genres"] for m in recs))
        self.assertTrue(any(m["similarity_percentage"] >= 50 for m in recs))

    # 5. API TESTLERİ (FastAPI Endpoints)
    def test_api_static_and_mascot(self):
        """Web arayüzü ve maskot resmi 200 dönüyor mu?"""
        res_index = self.client.get("/")
        self.assertEqual(res_index.status_code, 200)
        self.assertIn("cuphead_mascot.jpg", res_index.text)
        self.assertIn("CUPHEAD MOVIE ADVISER", res_index.text)

        res_mascot = self.client.get("/static/cuphead_mascot.jpg")
        self.assertEqual(res_mascot.status_code, 200)
        self.assertEqual(res_mascot.headers.get("content-type"), "image/jpeg")

    def test_api_titles_count(self):
        """Benzersiz film başlıkları listeleniyor mu?"""
        res = self.client.get("/api/movies/titles")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["count"], 4800)


    def test_api_search_movies(self):
        """Canlı arama API'si Türkçe ve İngilizce aramalara yanıt veriyor mu?"""
        res_spider = self.client.get("/api/movies/search?q=örümcek")
        self.assertEqual(res_spider.status_code, 200)
        self.assertGreater(len(res_spider.json()["suggestions"]), 0)

        res_matr = self.client.get("/api/movies/search?q=matr")
        self.assertEqual(res_matr.status_code, 200)
        self.assertTrue(any("Matrix" in s["title"] for s in res_matr.json()["suggestions"]))

    def test_api_recommend_movie_endpoint(self):
        """POST /api/recommend/movie 'örümcek adam' ve 'matrix' için çalışıyor mu?"""
        res1 = self.client.post("/api/recommend/movie", json={"title": "örümcek adam", "top_n": 5})
        self.assertEqual(res1.status_code, 200)
        self.assertGreater(res1.json()["count"], 0)

        res2 = self.client.post("/api/recommend/movie", json={"title": "matrix", "top_n": 5})
        self.assertEqual(res2.status_code, 200)
        self.assertGreater(res2.json()["count"], 0)

    def test_api_watchlist_crud(self):
        """İzleme listesi ekleme, getirme ve silme döngüsü."""
        test_item = {
            "movie_id": 999999,
            "title": "Cuphead Test Movie",
            "release_year": 1930,
            "vote_average": 9.9,
            "genres": ["Animation", "Comedy"],
            "overview": "Test movie overview for unit test.",
            "director": "Chad Moldenhauer",
            "similarity_percentage": 99,
            "reasons": ["Test Badge"]
        }
        # Ekle
        add_res = self.client.post("/api/watchlist", json=test_item)
        self.assertEqual(add_res.status_code, 200)

        # Kontrol Et
        get_res = self.client.get("/api/watchlist")
        self.assertEqual(get_res.status_code, 200)
        items = get_res.json()["items"]
        self.assertTrue(any(it["movie_id"] == 999999 for it in items))

        # Sil
        del_res = self.client.delete("/api/watchlist/999999")
        self.assertEqual(del_res.status_code, 200)

        # Tekrar kontrol
        get_res_after = self.client.get("/api/watchlist")
        items_after = get_res_after.json()["items"]
        self.assertFalse(any(it["movie_id"] == 999999 for it in items_after))

    def test_api_benchmark_summary(self):
        """Benchmark raporu endpointi."""
        res = self.client.get("/api/benchmark/summary")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["hit_at_5_rate"], 100.0)
        self.assertEqual(data["total_cases"], 100)

if __name__ == "__main__":
    unittest.main()
