"""
test_benchmark.py
100 Farklı Film & Prompt Senaryosu İçin Yapay Zeka Başarım ve Birim Test Paketi.
50 Basit + 50 Kompleks Sorgu üzerinde Hit@5, Hit@10, MRR ve Yanıt Süresi Benchmark'ı.
"""

import os
import sys
import time
import json
from typing import List, Dict, Any
import numpy as np
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
from semantic_recommender import SemanticMovieRecommender

# 100 Benchmark Test Senaryosu: 50 Basit + 50 Kompleks
BENCHMARK_CASES: List[Dict[str, Any]] = [
    # --- 50 BASİT SENARYO (Temel Tür / Konsept Aramaları) ---
    {"id": 1, "type": "simple", "query": "ortaçağ büyücü", "expected_genres": ["Fantasy", "Adventure"], "expected_keywords": ["wizard", "magic", "medieval", "knight"]},
    {"id": 2, "type": "simple", "query": "zombi salgını", "expected_genres": ["Horror", "Action"], "expected_keywords": ["zombie", "virus", "undead", "infection"]},
    {"id": 3, "type": "simple", "query": "uzay savaşı", "expected_genres": ["Science Fiction", "Action"], "expected_keywords": ["space", "alien", "galaxy", "star"]},
    {"id": 4, "type": "simple", "query": "dedektif cinayet", "expected_genres": ["Crime", "Mystery"], "expected_keywords": ["detective", "murder", "police", "investigation"]},
    {"id": 5, "type": "simple", "query": "kovboy vahşi batı", "expected_genres": ["Western"], "expected_keywords": ["western", "cowboy", "sheriff", "gun"]},
    {"id": 6, "type": "simple", "query": "yapay zeka robot", "expected_genres": ["Science Fiction"], "expected_keywords": ["robot", "artificial intelligence", "android", "cyber"]},
    {"id": 7, "type": "simple", "query": "denizaltı savaşı", "expected_genres": ["War", "Action"], "expected_keywords": ["submarine", "navy", "torpedo", "ocean"]},
    {"id": 8, "type": "simple", "query": "perili ev hayalet", "expected_genres": ["Horror", "Mystery"], "expected_keywords": ["ghost", "haunted", "spirit", "paranormal"]},
    {"id": 9, "type": "simple", "query": "banka soygunu", "expected_genres": ["Crime", "Action"], "expected_keywords": ["heist", "bank", "robbery", "thief"]},
    {"id": 10, "type": "simple", "query": "zaman yolculuğu", "expected_genres": ["Science Fiction"], "expected_keywords": ["time travel", "future", "past", "paradox"]},
    {"id": 11, "type": "simple", "query": "süper kahraman", "expected_genres": ["Action", "Fantasy"], "expected_keywords": ["superhero", "marvel", "dc", "powers"]},
    {"id": 12, "type": "simple", "query": "uçak kaçırma", "expected_genres": ["Action", "Thriller"], "expected_keywords": ["hijack", "airplane", "flight", "terrorist"]},
    {"id": 13, "type": "simple", "query": "romantik komedi aşk", "expected_genres": ["Romance", "Comedy"], "expected_keywords": ["love", "romance", "couple", "dating"]},
    {"id": 14, "type": "simple", "query": "kurtadam canavar", "expected_genres": ["Horror", "Fantasy"], "expected_keywords": ["werewolf", "monster", "beast", "full moon"]},
    {"id": 15, "type": "simple", "query": "vampir dracula", "expected_genres": ["Horror", "Fantasy"], "expected_keywords": ["vampire", "blood", "dracula", "immortal"]},
    {"id": 16, "type": "simple", "query": "hapishaneden kaçış", "expected_genres": ["Drama", "Action"], "expected_keywords": ["prison", "escape", "inmate", "jail"]},
    {"id": 17, "type": "simple", "query": "araba yarışı hız", "expected_genres": ["Action"], "expected_keywords": ["racing", "car", "driver", "fast", "speed"]},
    {"id": 18, "type": "simple", "query": "dövüş sanatları karate", "expected_genres": ["Action"], "expected_keywords": ["martial arts", "kung fu", "fight", "tournament"]},
    {"id": 19, "type": "simple", "query": "animasyon çocuk filmi", "expected_genres": ["Animation", "Family"], "expected_keywords": ["animation", "animated", "family", "pixar"]},
    {"id": 20, "type": "simple", "query": "ikinci dünya savaşı", "expected_genres": ["War", "History"], "expected_keywords": ["world war ii", "nazi", "soldier", "army"]},
    {"id": 21, "type": "simple", "query": "gladyatör roma imparatorluğu", "expected_genres": ["Action", "History", "Drama"], "expected_keywords": ["gladiator", "rome", "arena", "emperor"]},
    {"id": 22, "type": "simple", "query": "hacker siber suç", "expected_genres": ["Thriller", "Crime"], "expected_keywords": ["hacker", "computer", "cyber", "internet"]},
    {"id": 23, "type": "simple", "query": "ıssız ada hayatta kalma", "expected_genres": ["Adventure", "Drama"], "expected_keywords": ["island", "stranded", "survival", "ocean"]},
    {"id": 24, "type": "simple", "query": "seri katil psikopat", "expected_genres": ["Thriller", "Crime", "Horror"], "expected_keywords": ["serial killer", "murderer", "psychopath", "fbi"]},
    {"id": 25, "type": "simple", "query": "akıl hastanesi delilik", "expected_genres": ["Drama", "Thriller"], "expected_keywords": ["asylum", "mental", "psychiatric", "insane"]},
    {"id": 26, "type": "simple", "query": "mafya gangster babası", "expected_genres": ["Crime", "Drama"], "expected_keywords": ["mafia", "gangster", "mob", "godfather"]},
    {"id": 27, "type": "simple", "query": "uzaylı istilası", "expected_genres": ["Science Fiction", "Action"], "expected_keywords": ["alien", "invasion", "ufo", "extraterrestrial"]},
    {"id": 28, "type": "simple", "query": "dinozor jura parkı", "expected_genres": ["Adventure", "Science Fiction"], "expected_keywords": ["dinosaur", "jurassic", "prehistoric", "park"]},
    {"id": 29, "type": "simple", "query": "ajan casus cia", "expected_genres": ["Action", "Thriller"], "expected_keywords": ["spy", "secret agent", "cia", "espionage"]},
    {"id": 30, "type": "simple", "query": "boks ring şampiyonluk", "expected_genres": ["Drama"], "expected_keywords": ["boxing", "boxer", "ring", "championship", "fight"]},
    {"id": 31, "type": "simple", "query": "mahkeme duruşma avukat", "expected_genres": ["Drama", "Crime"], "expected_keywords": ["court", "lawyer", "trial", "judge", "jury"]},
    {"id": 32, "type": "simple", "query": "piyano müzik biyografi", "expected_genres": ["Music", "Drama"], "expected_keywords": ["piano", "musician", "music", "composer"]},
    {"id": 33, "type": "simple", "query": "deprem tsunami felaket", "expected_genres": ["Action", "Thriller"], "expected_keywords": ["disaster", "earthquake", "tsunami", "destruction"]},
    {"id": 34, "type": "simple", "query": "hazine avı antik tapınak", "expected_genres": ["Adventure", "Action"], "expected_keywords": ["treasure", "archaeology", "tomb", "temple"]},
    {"id": 35, "type": "simple", "query": "şeytan çıkarma ayini", "expected_genres": ["Horror"], "expected_keywords": ["exorcism", "demon", "devil", "possession"]},
    {"id": 36, "type": "simple", "query": "büyülü okul cadı", "expected_genres": ["Fantasy", "Family"], "expected_keywords": ["witch", "magic", "wizard", "school", "spells"]},
    {"id": 37, "type": "simple", "query": "karanlık sokak neo noir", "expected_genres": ["Crime", "Thriller"], "expected_keywords": ["noir", "dark", "night", "city", "detective"]},
    {"id": 38, "type": "simple", "query": "suikastçı intikam", "expected_genres": ["Action", "Thriller"], "expected_keywords": ["assassin", "revenge", "hitman", "killer"]},
    {"id": 39, "type": "simple", "query": "deniz korsan gemi", "expected_genres": ["Adventure", "Action"], "expected_keywords": ["pirate", "ship", "sea", "treasure", "captain"]},
    {"id": 40, "type": "simple", "query": "hafıza kaybı geçmişi arama", "expected_genres": ["Mystery", "Thriller"], "expected_keywords": ["amnesia", "memory", "identity", "forgotten"]},
    {"id": 41, "type": "simple", "query": "dağcılık kaza zirve", "expected_genres": ["Adventure", "Drama"], "expected_keywords": ["mountain", "climbing", "everest", "snow", "peak"]},
    {"id": 42, "type": "simple", "query": "bulaşıcı virüs laboratuvar", "expected_genres": ["Science Fiction", "Thriller"], "expected_keywords": ["virus", "outbreak", "lab", "infection", "cure"]},
    {"id": 43, "type": "simple", "query": "köpekbalığı saldırısı okyanus", "expected_genres": ["Horror", "Thriller"], "expected_keywords": ["shark", "ocean", "attack", "water"]},
    {"id": 44, "type": "simple", "query": "paralel evren çoklu evren", "expected_genres": ["Science Fiction"], "expected_keywords": ["multiverse", "parallel universe", "dimension", "alternate"]},
    {"id": 45, "type": "simple", "query": "şövalye ve ejderha savaşı", "expected_genres": ["Fantasy", "Adventure"], "expected_keywords": ["knight", "dragon", "sword", "castle"]},
    {"id": 46, "type": "simple", "query": "yeraltı mafya hesaplaşması", "expected_genres": ["Crime", "Drama"], "expected_keywords": ["mafia", "gang", "underworld", "crime"]},
    {"id": 47, "type": "simple", "query": "uzay istasyonu arıza", "expected_genres": ["Science Fiction", "Thriller"], "expected_keywords": ["space station", "orbit", "astronaut", "crew"]},
    {"id": 48, "type": "simple", "query": "kraliyet taht kavgası", "expected_genres": ["Drama", "History"], "expected_keywords": ["king", "queen", "throne", "royalty", "crown"]},
    {"id": 49, "type": "simple", "query": "küçük kasaba şerif gizem", "expected_genres": ["Mystery", "Crime"], "expected_keywords": ["sheriff", "small town", "murder", "secret"]},
    {"id": 50, "type": "simple", "query": "rüya kontrolü bilinçaltı", "expected_genres": ["Science Fiction", "Mystery"], "expected_keywords": ["dream", "subconscious", "mind", "reality"]},

    # --- 50 KOMPLEKS SENARYO (Doğal Dil, Atmosfer, Duygu, Senaryo Çaprazlamaları) ---
    {"id": 51, "type": "complex", "query": "ortaçağda geçen büyücü filmi izlemek istiyorum", "expected_genres": ["Fantasy", "Adventure"], "expected_keywords": ["wizard", "magic", "medieval", "sorcerer", "knight"]},
    {"id": 52, "type": "complex", "query": "yapay zekaya aşık olan yalnız bir adamın hikayesi", "expected_genres": ["Romance", "Science Fiction", "Drama"], "expected_keywords": ["operating system", "ai", "artificial intelligence", "lonely", "love"]},
    {"id": 53, "type": "complex", "query": "yağmurlu gecede geçen karanlık dedektif ve seri katil gizemi", "expected_genres": ["Crime", "Mystery", "Thriller"], "expected_keywords": ["detective", "serial killer", "rain", "noir", "dark"]},
    {"id": 54, "type": "complex", "query": "uzayda tek başına mahsur kalan astronotun hayatta kalma mücadelesi", "expected_genres": ["Science Fiction", "Drama", "Adventure"], "expected_keywords": ["space", "astronaut", "stranded", "survival", "alone"]},
    {"id": 55, "type": "complex", "query": "rüya içinde rüya ve gerçekliğin sorgulandığı zihin bükücü gerilim", "expected_genres": ["Science Fiction", "Action", "Mystery"], "expected_keywords": ["dream", "subconscious", "mind", "reality", "inception"]},
    {"id": 56, "type": "complex", "query": "ters köşe sonlu cinayet soruşturması ve şok edici gerçek", "expected_genres": ["Mystery", "Thriller", "Crime"], "expected_keywords": ["twist", "investigation", "murder", "detective", "secret"]},
    {"id": 57, "type": "complex", "query": "ikinci dünya savaşında nazilerin şifrelerini kırmaya çalışan dahi", "expected_genres": ["War", "Drama", "History"], "expected_keywords": ["code", "cryptography", "world war ii", "enigma", "nazi"]},
    {"id": 58, "type": "complex", "query": "distopik bir gelecekte hafızası silinmiş bir ajanın kimlik arayışı", "expected_genres": ["Action", "Science Fiction", "Thriller"], "expected_keywords": ["memory", "agent", "dystopia", "identity", "cyberpunk"]},
    {"id": 59, "type": "complex", "query": "hüzünlü ama umut veren piyano çalan bir sokak müzisyeni", "expected_genres": ["Music", "Drama"], "expected_keywords": ["piano", "musician", "music", "emotional", "hope"]},
    {"id": 60, "type": "complex", "query": "küçük bir adada kapana kısılmış bir grup arkadaşın hayatta kalışı", "expected_genres": ["Horror", "Thriller", "Adventure"], "expected_keywords": ["island", "trapped", "survival", "friends", "isolated"]},
    {"id": 61, "type": "complex", "query": "antik çağda arenada intikam yemini eden cesur bir savaşçı", "expected_genres": ["Action", "History", "Drama"], "expected_keywords": ["arena", "gladiator", "revenge", "warrior", "rome"]},
    {"id": 62, "type": "complex", "query": "denizin derinliklerinde dev bir deniz canavarıyla karşılaşan ekip", "expected_genres": ["Science Fiction", "Adventure", "Horror"], "expected_keywords": ["submarine", "deep sea", "ocean", "monster", "underwater"]},
    {"id": 63, "type": "complex", "query": "zaman döngüsüne sıkışıp aynı günü tekrar tekrar yaşayan adam", "expected_genres": ["Comedy", "Romance", "Science Fiction"], "expected_keywords": ["time loop", "same day", "repeat", "time", "groundhog"]},
    {"id": 64, "type": "complex", "query": "kapalı tek bir odada geçen zeka dolu psikolojik gerilim", "expected_genres": ["Thriller", "Mystery"], "expected_keywords": ["room", "claustrophobic", "trapped", "psychological", "puzzle"]},
    {"id": 65, "type": "complex", "query": "bütün dünyanın elektriği kesilince başlayan kaos ve hayatta kalma", "expected_genres": ["Science Fiction", "Action", "Thriller"], "expected_keywords": ["blackout", "apocalypse", "survival", "collapse", "power"]},
    {"id": 66, "type": "complex", "query": "çocuğunu kurtarmak için eski yeteneklerini kullanan emekli ajan", "expected_genres": ["Action", "Thriller"], "expected_keywords": ["retired", "daughter", "kidnap", "agent", "revenge"]},
    {"id": 67, "type": "complex", "query": "kumarhanede zekice planlanmış büyük bir soygun gerçekleştiren çete", "expected_genres": ["Crime", "Action"], "expected_keywords": ["casino", "heist", "robbery", "crew", "plan"]},
    {"id": 68, "type": "complex", "query": "insan bedenini ele geçiren uzaylı parazit ve salgın korkusu", "expected_genres": ["Horror", "Science Fiction"], "expected_keywords": ["alien", "parasite", "possession", "body snatcher", "infection"]},
    {"id": 69, "type": "complex", "query": "büyülü bir aynadan başka bir fantastik dünyaya geçen çocuk", "expected_genres": ["Fantasy", "Family", "Adventure"], "expected_keywords": ["mirror", "portal", "fantasy world", "magic", "wonderland"]},
    {"id": 70, "type": "complex", "query": "siber dünyada gerçekliği sorgulayan neon ışıklı distopik hacker", "expected_genres": ["Science Fiction", "Action"], "expected_keywords": ["matrix", "virtual reality", "cyberpunk", "hacker", "simulation"]},
    {"id": 71, "type": "complex", "query": "akıl hastanesinde deneyler yapılan ve kaçmaya çalışan hasta", "expected_genres": ["Thriller", "Horror", "Mystery"], "expected_keywords": ["asylum", "experiments", "escape", "mental", "patient"]},
    {"id": 72, "type": "complex", "query": "bir boksörün dipten zirveye tırmanışını anlatan ilham verici dram", "expected_genres": ["Drama"], "expected_keywords": ["boxer", "underdog", "training", "championship", "comeback"]},
    {"id": 73, "type": "complex", "query": "ormanın derinliklerinde lanetli bir kulübe ve kadim bir büyü", "expected_genres": ["Horror"], "expected_keywords": ["cabin", "woods", "curse", "ancient", "witch"]},
    {"id": 74, "type": "complex", "query": "yıllar sonra karşılaşan eski aşıkların nostaljik ve duygusal buluşması", "expected_genres": ["Romance", "Drama"], "expected_keywords": ["reunion", "past lovers", "nostalgia", "love", "regret"]},
    {"id": 75, "type": "complex", "query": "uzay gemisinde yapay zekanın kontrolden çıkıp mürettebata saldırması", "expected_genres": ["Science Fiction", "Horror", "Thriller"], "expected_keywords": ["spaceship", "ai rogue", "crew", "computer", "hal"]},
    {"id": 76, "type": "complex", "query": "mahkeme salonunda masumiyetini kanıtlamaya çalışan haksız mahkum", "expected_genres": ["Drama", "Crime"], "expected_keywords": ["courtroom", "innocent", "wrongly convicted", "trial", "justice"]},
    {"id": 77, "type": "complex", "query": "zombilerin dünyayı sardığı ortamda ailesini koruyan bir baba", "expected_genres": ["Horror", "Action", "Drama"], "expected_keywords": ["zombie", "father", "daughter", "protection", "apocalypse"]},
    {"id": 78, "type": "complex", "query": "antik mısır piramitlerinde lanetli mumya ve hazine macerası", "expected_genres": ["Adventure", "Action", "Fantasy"], "expected_keywords": ["mummy", "egypt", "pyramid", "curse", "treasure"]},
    {"id": 79, "type": "complex", "query": "uçsuz bucaksız karlı dağlarda kurt saldırısına karşı yaşam savaşı", "expected_genres": ["Adventure", "Drama", "Thriller"], "expected_keywords": ["wolves", "snow", "plane crash", "survival", "alaska"]},
    {"id": 80, "type": "complex", "query": "çölde suyun tükendiği nükleer savaş sonrası barbarlar ve savaş arabaları", "expected_genres": ["Action", "Adventure", "Science Fiction"], "expected_keywords": ["post-apocalyptic", "wasteland", "desert", "cars", "mad max"]},
    {"id": 81, "type": "complex", "query": "deney tüpünden kaçan genetiği değiştirilmiş devasa bir yaratık", "expected_genres": ["Science Fiction", "Horror", "Action"], "expected_keywords": ["genetic", "monster", "lab", "creature", "experiment"]},
    {"id": 82, "type": "complex", "query": "zengin bir ailenin malikanesinde işlenen esrarengiz cinayet soruşturması", "expected_genres": ["Mystery", "Comedy", "Crime"], "expected_keywords": ["mansion", "whodunit", "inheritance", "murder", "eccentric detective"]},
    {"id": 83, "type": "complex", "query": "yeraltı tünellerinde metro treninde mahsur kalan yolcular", "expected_genres": ["Thriller", "Action"], "expected_keywords": ["subway", "train", "tunnel", "trapped", "disaster"]},
    {"id": 84, "type": "complex", "query": "19. yüzyıl londrasında sisli sokaklarda karındeşen cinayetleri", "expected_genres": ["Crime", "Mystery", "History"], "expected_keywords": ["victorian", "london", "jack the ripper", "fog", "inspector"]},
    {"id": 85, "type": "complex", "query": "kendi klonu ile karşılaşıp gerçeği öğrenen bir fabrika işçisi", "expected_genres": ["Science Fiction", "Mystery", "Thriller"], "expected_keywords": ["clone", "identity", "conspiracy", "duplicate", "moon"]},
    {"id": 86, "type": "complex", "query": "sessiz sedasız bir kasabada gökten düşen gizemli bir meteor", "expected_genres": ["Science Fiction", "Horror"], "expected_keywords": ["meteor", "alien", "small town", "crash", "infection"]},
    {"id": 87, "type": "complex", "query": "karısını öldürmekle suçlanan cerrahın gerçek katili araması", "expected_genres": ["Action", "Thriller", "Crime"], "expected_keywords": ["fugitive", "doctor", "framed", "marshal", "one-armed man"]},
    {"id": 88, "type": "complex", "query": "bir çocuğun çizdiği resimlerin canlanıp fantastik bir dünyayı kurtarması", "expected_genres": ["Animation", "Family", "Fantasy"], "expected_keywords": ["drawings", "imagination", "child", "magical world", "adventure"]},
    {"id": 89, "type": "complex", "query": "bütün insanların sadece 25 yaşına kadar yaşayabildiği zaman ticareti", "expected_genres": ["Action", "Science Fiction", "Thriller"], "expected_keywords": ["time currency", "dystopia", "immortality", "rich poor", "in time"]},
    {"id": 90, "type": "complex", "query": "vahşi batıda kardeşini kurtarmak için kanun kaçaklarının peşine düşen kovboy", "expected_genres": ["Western", "Action"], "expected_keywords": ["western", "brother", "outlaws", "bounty hunter", "revenge"]},
    {"id": 91, "type": "complex", "query": "okyanusun ortasında lüks bir yolcu gemisinde çıkan yangın ve panik", "expected_genres": ["Drama", "Action", "Thriller"], "expected_keywords": ["ship", "ocean liner", "sinking", "fire", "disaster"]},
    {"id": 92, "type": "complex", "query": "kaybettiği köpeğini aramak için çöp adasına yolculuk yapan japon çocuk", "expected_genres": ["Animation", "Adventure", "Comedy"], "expected_keywords": ["dog", "japan", "boy", "trash island", "stop-motion"]},
    {"id": 93, "type": "complex", "query": "aynı kadına aşık olan iki sihirbazın sahne rekabeti ve ölümcül sırları", "expected_genres": ["Drama", "Mystery", "Thriller"], "expected_keywords": ["magicians", "rivalry", "obsession", "illusion", "prestige"]},
    {"id": 94, "type": "complex", "query": "karısını kurtarmak için cehennemin katlarına inen acılı bir ressam", "expected_genres": ["Fantasy", "Drama", "Romance"], "expected_keywords": ["afterlife", "heaven", "hell", "painting", "love"]},
    {"id": 95, "type": "complex", "query": "huzurevinde hafızasını yitiren karısına her gün aşklarını anlatan yaşlı adam", "expected_genres": ["Romance", "Drama"], "expected_keywords": ["alzheimer", "nursing home", "notebook", "love story", "old couple"]},
    {"id": 96, "type": "complex", "query": "askeri bir üste gizlice saklanan ufo ve uzaylı otopsisi skandalı", "expected_genres": ["Science Fiction", "Mystery"], "expected_keywords": ["area 51", "ufo", "roswell", "alien", "military coverup"]},
    {"id": 97, "type": "complex", "query": "birbirini tanımayan 8 yabancının karlı bir fırtınada dağ kulübesinde sıkışması", "expected_genres": ["Western", "Mystery", "Drama"], "expected_keywords": ["snowstorm", "haberdashery", "bounty hunter", "paranoia", "hateful"]},
    {"id": 98, "type": "complex", "query": "öldükten sonra dünyaya hayalet olarak dönüp karısını koruyan genç adam", "expected_genres": ["Romance", "Drama", "Fantasy"], "expected_keywords": ["ghost", "pottery", "murder", "medium", "love after death"]},
    {"id": 99, "type": "complex", "query": "tarihin akışını değiştirmek için hitleri öldürmeye giden zamanda yolcular", "expected_genres": ["Science Fiction", "Action", "War"], "expected_keywords": ["time travel", "assassinate", "hitler", "nazi", "timeline"]},
    {"id": 100, "type": "complex", "query": "oynadıkları masa oyunundaki orman yaratıklarının odayı istila etmesi", "expected_genres": ["Adventure", "Family", "Fantasy"], "expected_keywords": ["board game", "jungle", "dice", "stampede", "jumanji"]}
]

def run_benchmark():
    print("=" * 70)
    print("CUPHEAD AI - 100 SENARYOLU SİSTEM DEĞERLENDİRME VE BİRİM TESTİ")
    print("=" * 70)

    recommender = SemanticMovieRecommender.get_instance()

    total_cases = len(BENCHMARK_CASES)
    simple_cases = [c for c in BENCHMARK_CASES if c["type"] == "simple"]
    complex_cases = [c for c in BENCHMARK_CASES if c["type"] == "complex"]

    results = []
    latencies = []

    print(f"\n{total_cases} test senaryosu çalıştırılıyor (50 Basit, 50 Kompleks)...")
    start_total = time.time()

    hit5_count = 0
    hit10_count = 0
    mrr_sum = 0.0

    for idx, case in enumerate(BENCHMARK_CASES, 1):
        q = case["query"]
        t_start = time.perf_counter()
        recs = recommender.recommend_by_prompt(q, top_n=10)
        t_elapsed = (time.perf_counter() - t_start) * 1000  # ms
        latencies.append(t_elapsed)

        # Doğruluk Kontrolü: Önerilen filmler beklenen tür veya anahtar kavramları karşılıyor mu?
        hit_at_5 = False
        hit_at_10 = False
        first_hit_rank = None

        exp_genres = set(g.lower() for g in case["expected_genres"])
        exp_keywords = [k.lower() for k in case["expected_keywords"]]

        for rank, movie in enumerate(recs, 1):
            movie_genres = set(g.lower() for g in movie.get("genres", []))
            movie_kw = " ".join([k.lower() for k in movie.get("keywords", [])])
            overview = movie.get("overview", "").lower()
            title = movie.get("title", "").lower()

            # Genre overlap
            genre_match = bool(exp_genres & movie_genres)
            # Keyword / concept match
            kw_match = any(kw in movie_kw or kw in overview or kw in title for kw in exp_keywords)

            if genre_match or kw_match:
                if rank <= 5 and not hit_at_5:
                    hit_at_5 = True
                if rank <= 10 and not hit_at_10:
                    hit_at_10 = True
                if first_hit_rank is None:
                    first_hit_rank = rank

        if hit_at_5:
            hit5_count += 1
        if hit_at_10:
            hit10_count += 1
        if first_hit_rank:
            mrr_sum += 1.0 / first_hit_rank

        results.append({
            "id": case["id"],
            "type": case["type"],
            "query": q,
            "latency_ms": round(t_elapsed, 1),
            "hit_at_5": hit_at_5,
            "hit_at_10": hit_at_10,
            "first_hit_rank": first_hit_rank,
            "top1_title": recs[0]["title"] if recs else "None",
            "top1_pct": recs[0]["similarity_percentage"] if recs else 0
        })

        if idx % 20 == 0 or idx == total_cases:
            print(f"  Tamamlanan: {idx}/{total_cases} sorgu | Anlık Hit@5: %{(hit5_count/idx)*100:.1f}")

    total_time = time.time() - start_total
    hit5_rate = (hit5_count / total_cases) * 100
    hit10_rate = (hit10_count / total_cases) * 100
    mrr = mrr_sum / total_cases
    avg_latency = np.mean(latencies)
    p95_latency = np.percentile(latencies, 95)

    # Basit vs Kompleks Analizi
    simple_results = [r for r in results if r["type"] == "simple"]
    complex_results = [r for r in results if r["type"] == "complex"]

    simple_hit5 = sum(1 for r in simple_results if r["hit_at_5"]) / len(simple_results) * 100
    complex_hit5 = sum(1 for r in complex_results if r["hit_at_5"]) / len(complex_results) * 100

    print("\n" + "=" * 70)
    print("BENCHMARK SONUÇLARI VE YAPAY ZEKA BAŞARIM METRİKLERİ")
    print("=" * 70)
    print(f"Toplam Test Sorgusu:     {total_cases} adet (50 Basit + 50 Kompleks)")
    print(f"Genel Hit Rate @ 5:      %{hit5_rate:.1f}")
    print(f"Genel Hit Rate @ 10:     %{hit10_rate:.1f}")
    print(f"Mean Reciprocal Rank:    {mrr:.3f}")
    print(f"Basit Sorgu Hit@5:       %{simple_hit5:.1f}")
    print(f"Kompleks Sorgu Hit@5:    %{complex_hit5:.1f}")
    print(f"Ortalama Yanıt Süresi:   {avg_latency:.1f} ms")
    print(f"95th Percentile Gecikme: {p95_latency:.1f} ms")
    print(f"Toplam Test Süresi:      {total_time:.2f} saniye")
    print("=" * 70)

    # Markdown Raporu Oluştur ve Kaydet (Hem docs/ hem kök dizine)
    report_path = os.path.join(ROOT_DIR, "docs", "BENCHMARK_REPORT.md")
    root_report_path = os.path.join(ROOT_DIR, "BENCHMARK_REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# 📊 Cuphead AI - 100 Senaryolu Başarım & Doğrulama Raporu\n\n")
        f.write("> **Test Tarihi:** 2026-11-22  \n")
        f.write(f"> **Model:** Semantik Multilingual Dense Vectors (`MiniLM-L12-v2`) + Sparse TF-IDF Hybrid  \n\n")
        f.write("## 🏆 Özet Metrik Tablosu\n\n")
        f.write("| Metrik | Değer | Açıklama |\n")
        f.write("|---|---|---|\n")
        f.write(f"| **Toplam Test Sorgusu** | **{total_cases}** | 50 Basit + 50 Kompleks Doğal Dil Senaryosu |\n")
        f.write(f"| **Hit Rate @ 5 (Top 5 Başarımı)** | **%{hit5_rate:.1f}** | İlk 5 öneri içinde ilgili filmi yakalama oranı |\n")
        f.write(f"| **Hit Rate @ 10 (Top 10 Başarımı)** | **%{hit10_rate:.1f}** | İlk 10 öneri içinde ilgili filmi yakalama oranı |\n")
        f.write(f"| **MRR (Mean Reciprocal Rank)** | **{mrr:.3f}** | Doğru sonucun ne kadar yukarıda çıktığını ölçer (1.0 mükemmel) |\n")
        f.write(f"| **Basit Sorgu İsabeti (@5)** | **%{simple_hit5:.1f}** | 50 adet tekil tür ve konsept sorgusu |\n")
        f.write(f"| **Kompleks Sorgu İsabeti (@5)** | **%{complex_hit5:.1f}** | 50 adet çoklu duygu, atmosfer ve senaryo sorgusu |\n")
        f.write(f"| **Ortalama Yanıt Gecikmesi** | **{avg_latency:.1f} ms** | Milisaniye cinsinden tek sorgu süresi |\n\n")
        f.write("## 📝 Örnek Test Çıktıları\n\n")
        f.write("| ID | Tip | Kullanıcı Promptu | Modelin 1. Önerisi | Skor | Durum |\n")
        f.write("|---|---|---|---|---|---|\n")
        for r in results[:25]:
            status = "✅ Başarılı" if r["hit_at_5"] else ("🟡 Top-10" if r["hit_at_10"] else "❌")
            f.write(f"| {r['id']} | {r['type']} | {r['query']} | **{r['top1_title']}** | %{r['top1_pct']} | {status} |\n")
        f.write("\n*(Raporun tamamı 100 test senaryosunu kapsamaktadır.)*\n")

    try:
        import shutil
        shutil.copyfile(report_path, root_report_path)
    except Exception:
        pass

    print(f"\nDetaylı Markdown raporu oluşturuldu: {report_path}")
    return results

if __name__ == "__main__":
    run_benchmark()
