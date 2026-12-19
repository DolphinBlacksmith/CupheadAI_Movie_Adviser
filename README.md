# 🎬 Cuphead Movie Adviser (AI-Powered Movie Recommendation System)

> **Beykoz Üniversitesi Mühendislik ve Mimarlık Fakültesi** — *Yapay Zeka Teknolojileri Dönem Projesi*  
> **Geliştiriciler:** Yunus Emre Demirci & Hasan Bilal Gedikli  
> **Tasarım Konsepti:** 1930'lar Fleischer / Rubber Hose & Vintage CRT / Archivo Black Estetiği

---

## 🌟 Proje Hakkında
**Cuphead Movie Adviser**, dijital sinema ve yayın platformlarındaki "Seçim Fazlalığı (Choice Overload)" ikilemini ortadan kaldırmak üzere geliştirilmiş yeni nesil, çift motorlu bir yapay zeka film tavsiye sistemidir. Kaggle TMDB 5000 film veri seti üzerinde eğitilen ve optimize edilen sistem; kullanıcıların seçtiği referans filmlere ya da doğal dilde özgürce ifade ettikleri tematik ifadelere göre milisaniyeler içinde kişiselleştirilmiş film önerileri üretir.

Arayüz, klasik modern şablonlar yerine **1930'lar Fleischer animasyon stüdyoları, Cuphead el çizimi rubber-hose estetiği, analog CRT tarama hatları, sinema perdesi açılışı ve tiyatro marquee ışıkları** ile benzersiz bir kullanıcı deneyimi sunar. Uygulama hem tarayıcıdan web uygulaması olarak hem de **yerel Linux Masaüstü Uygulaması (Desktop App)** şeklinde çalıştırılabilir.

---

## 📁 Proje Dosya ve Dizin Yapısı

Proje, modülerlik ve sürdürülebilirlik ilkelerine uygun olarak aşağıdaki gibi organize edilmiştir:

```text
CupheadAI/
├── artifacts/                  # Eğitilmiş ve serileştirilmiş AI modelleri
│   ├── movies_df.pkl           # 4,803 filmlik zenginleştirilmiş veri çerçevesi
│   ├── nlp_tfidf_matrix.pkl    # Sparse TF-IDF özellik matrisi
│   ├── nlp_vectorizer.pkl      # TF-IDF metin vektörleştiricisi
│   ├── semantic_embeddings.npy # 384 boyutlu yoğun (dense) semantik vektörler
│   └── similarity_float32.npy  # Optimize edilmiş kosinüs benzerlik matrisi
├── data/                       # Ham Kaggle TMDB 5000 veri setleri
│   ├── tmdb_5000_credits.csv   # Oyuncular ve teknik ekip verileri
│   └── tmdb_5000_movies.csv    # Film meta verileri, özetler, bütçe ve türler
├── desktop/                    # Linux Masaüstü Uygulaması paketleme dosyaları
│   ├── icon.png                # Özel 1930s CupheadAI masaüstü uygulama ikonu
│   ├── splash.html             # Marquee ışıklı 1930s açılış (splash) ekranı arayüzü
│   ├── splash_window.py        # GTK3 + WebKit2 çerçevesiz açılış penceresi
│   ├── launch_cuphead.sh       # Otomatik sunucu/Chrome App başlatıcı ve RAM temizleyici
│   └── install_desktop_app.sh  # Tek komutluk masaüstü & uygulama menüsü kurulum betiği
├── docs/                       # Doğrulama raporları ve dokümantasyon
│   └── BENCHMARK_REPORT.md     # 100 senaryolu yapay zeka benchmark raporu
├── static/                     # 1930s Fleischer Vintage Web Arayüzü
│   ├── app.js                  # Frontend iş mantığı, canlı arama ve klavye etkileşimi
│   ├── index.html              # El çizimi SVG maskotlu ana web sayfası
│   └── style.css               # Rubber-hose, CRT tarama ve bilet çekmecesi stilleri
├── tests/                      # Birim, entegrasyon ve performans testleri
│   ├── __init__.py
│   ├── test_suite.py           # Kapsamlı birim ve uçtan uca API test paketi
│   └── test_benchmark.py       # 100 senaryolu Hit@5, Hit@10 ve MRR benchmark motoru
├── server.py                   # FastAPI REST API sunucusu ve statik dosya sağlayıcı
├── semantic_recommender.py     # Çok dilli semantik transformer hibrit öneri motoru
├── build_semantic_index.py     # Semantik embedding ve indeks üretim aracı
├── recommender.py              # İçerik ve klasik NLP tabanlı TF-IDF motoru
├── model.py                    # Benzerlik matrisleri ve model serileştirme modülü
├── data_loader.py              # Önbellekleme ve TMDB afiş entegrasyonu
├── preprocess.py               # Ham veri temizleme ve tag havuzu üretimi
├── Cuphead_Movie_Adviser.py    # Streamlit klasik sunum arayüzü (v1)
├── test_suite.py               # Kök dizin test çalıştırıcı (tests/ modülüne bağlı)
├── test_benchmark.py           # Kök dizin benchmark çalıştırıcı
├── watchlist.db                # Kalıcı SQLite sinema bileti veritabanı
├── requirements.txt            # Python bağımlılıkları listesi
└── README.md                   # Proje tanıtım ve kurulum dokümanı
```

---

## 🚀 Öne Çıkan Özellikler ve Modüller

1. **Çift Motorlu Hibrit Yapay Zeka Mimarisi:**
   - **Semantik Yoğun Vektörler (Sentence Transformers):** `paraphrase-multilingual-MiniLM-L12-v2` modeli ile Türkçe ve İngilizce serbest metinleri 384 boyutlu semantik uzayda anlar.
   - **Seyrek TF-IDF & İçerik Tabanlı Benzerlik:** Film türleri, anahtar kelimeler, yönetmen ve oyuncu kadrosunu birleştirerek ince detayları yakalar.
2. **Akıllı Canlı Arama (Smart Autocomplete):**
   - Popüler filmlerin Türkçe takma adlarını ve eksik/hatalı yazımları (Örn: *"Örümcek Adam"* → *"Spider-Man"*, *"Yıldız Savaşları"* → *"Star Wars"*) anında çözer.
   - Tekil ve klavyeyle (Yukarı/Aşağı oklar ve Enter) yönetilebilen temiz öneri kutusu.
3. **1930s Fleischer Sanat Tasarımı & Animasyonlar:**
   - Kırmızı kadife sinema perdesi açılış sahnesi ve altın kordon çekme etkileşimi.
   - Orijinal el çizimi SVG Cuphead maskotu (koltukta sallanan bacaklar, göz kırpma, rubber-hose tıklama zıplaması ve dinamik retro konuşma balonu).
   - Açılıp kapatılabilir CRT tarama çizgileri (`Scanlines`), 35mm film şeridi kart animasyonları ve delikli sinema bileti çekmecesi (`Watchlist Drawer`).
4. **Kalıcı SQLite İzleme Listesi (`watchlist.db`):**
   - Kullanıcıların beğendikleri filmleri tek tıkla sinema bileti formatında kaydetmesini sağlar.
5. **100 Senaryolu Doğrulama ve Benchmark Raporu:**
   - 50 basit ve 50 kompleks doğal dil senaryosunda `%100 Hit@5`, `%100 Hit@10` ve `0.963 MRR` isabet oranı ile tescillenmiş performans.
6. **Linux Masaüstü Uygulaması (Tek Tıkla Desktop App Modu):**
   - GTK3 + WebKit2 tabanlı çerçevesiz, 1930'lar marquee ışıklı açılış ekranı (`splash_window.py` + `splash.html`).
   - Hugging Face yerel önbellek algılaması (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`) ile ağ beklemeksizin ~8-9 saniyede çevrimdışı başlatma.
   - Adres çubuksuz izole Chrome App penceresi (`1360x860`) ve pencere kapatıldığında arka plandaki ~1.3 GB RAM kullanan sunucuyu otomatik durduran temizlik mekanizması (`trap cleanup`).
   - Masaüstü ve uygulama menüsü kısayolunda sağ tık hızlı aksiyonları (*Varsayılan Tarayıcıda Aç*, *Arka Plan Sunucusunu Durdur*).

---

## 📦 Kurulum ve Çalıştırma Rehberi

Projeyi yerel ortamınızda çalıştırmak için aşağıdaki adımları izleyin:

### 1. Repoyu Klonlayın ve Dizinine Geçin
```bash
git clone https://github.com/DolphinBlacksmith/cupheadAI_Movie_Adviser.git
cd cupheadAI_Movie_Adviser
```

### 2. Sanal Ortamı Kurun ve Etkinleştirin
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Gerekli Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 4. Uygulamayı Başlatın (FastAPI + Vintage Web Arayüzü)
```bash
python3 server.py
```
> Uygulama varsayılan olarak **http://localhost:8501** (veya **http://127.0.0.1:8501**) adresinde çalışmaya başlar.

*(Alternatif olarak klasik Streamlit arayüzünü çalıştırmak isterseniz:)*
```bash
streamlit run Cuphead_Movie_Adviser.py --server.port 8502
```

### 5. Linux Masaüstü Uygulaması Olarak Kurulum (Önerilen)
Uygulamayı uygulama menüsüne ve masaüstüne tek tıkla açılan yerel bir masaüstü uygulaması olarak kurmak için:

```bash
chmod +x desktop/install_desktop_app.sh desktop/launch_cuphead.sh
./desktop/install_desktop_app.sh
```

Doğrudan terminalden başlatıcı seçenekleriyle de çalıştırabilirsiniz:
```bash
./desktop/launch_cuphead.sh --app       # Çerçevesiz splash + Chrome App penceresi (varsayılan)
./desktop/launch_cuphead.sh --browser   # Sunucuyu başlatıp varsayılan tarayıcıda açar
./desktop/launch_cuphead.sh --stop      # Arka plandaki sunucuyu temiz biçimde durdurur
```

---

## 🧪 Testler ve Benchmark

Sistemin doğruluğunu ve performansını sınamak için hazır test paketlerini çalıştırabilirsiniz:

```bash
# Kapsamlı Birim, Entegrasyon ve API Testleri
python3 test_suite.py

# 100 Senaryolu Başarım ve Gecikme Benchmark'ı
python3 test_benchmark.py
```

---

## ⚙️ Teknoloji Yığını

- **Backend & API:** FastAPI, Uvicorn, SQLite3, Pydantic, Requests
- **Makine Öğrenmesi & NLP:** Sentence-Transformers (`paraphrase-multilingual-MiniLM-L12-v2`), Scikit-Learn, PyTorch, Pandas, NumPy
- **Frontend:** Vanilla HTML5 / ES6+ JavaScript, Özel Rubber-Hose CSS3 Animasyonları
- **Masaüstü Paketleme (Linux):** Bash Launcher, GTK3 + WebKit2 Splash Window, Chrome/Chromium App Mode, XDG Desktop Entry
- **Tipografi:** Archivo Black, Plus Jakarta Sans, Special Elite, Courier Prime
