# 🎬 Cuphead Movie Adviser (AI-Powered Movie Recommendation System)

> **Beykoz Üniversitesi Mühendislik ve Mimarlık Fakültesi** — *Yapay Zeka Teknolojileri Dönem Projesi*  
> **Geliştiriciler:** Yunus Emre Demirci & Hasan Bilal Gedikli  
> **Tasarım Konsepti:** 1930'lar Fleischer / Rubber Hose & Retro CRT / Archivo Black Estetiği

---

## 🌟 Proje Hakkında
**Cuphead Movie Adviser**, dijital yayın platformlarındaki "Seçim Fazlalığı (Choice Overload)" problemine çözüm sunmak amacıyla geliştirilmiş akıllı bir film öneri sistemidir. Kaggle TMDB 5000 veri seti üzerinde çalışan sistem; kullanıcıların seçtiği referans filmlere ya da doğal dilde yazdıkları tematik serbest metinlere dayanarak kosinüs benzerliği hesaplar ve milisaniyeler içinde en uygun film önerilerini listeler.

Projeyi diğerlerinden ayıran en büyük özellik, klasik modern arayüzler yerine otantik bir **1930'lar Cuphead ve Arcade CRT TV** sanat tasarımıyla (koyu mürekkep sepia tonları, krem parşömen kartlar ve Archivo Black tipografisi) harmanlanmış olmasıdır.

---

## 🚀 Öne Çıkan Özellikler ve Modüller

1. **İçerik Tabanlı Filtreleme (Content-Based Filtering):** Film özetleri, türler, anahtar kelimeler, yönetmen ve başrol oyuncuları birleştirilerek çok boyutlu tag havuzları ve TF-IDF / Kosinüs Benzerliği matrisleri oluşturulur.
2. **Doğal Dil ile Tematik Arama (NLP):** Kullanıcı film adı girmeksizin *"rainy night detective murder"* veya *"space travel psychological thriller"* gibi serbest metinler girerek konsept bazlı arama yapabilir.
3. **Kalıcı İzleme Listesi (SQLite Altyapısı):** Geçici oturum state'lerinden bağımsız olarak, seçilen filmleri kalıcı olarak saklayan yerleşik **`watchlist.db` (SQLite)** veritabanı entegrasyonu.
4. **Açıklanabilir Yapay Zeka (XAI) Rozetleri:** Önerilen filmlerin neden listelendiğini şeffaf bir şekilde gösteren benzerlik yüzdesi (%88) ve ortak öznitelik (Ortak Yönetmen/Tür) rozetleri.
5. **Gelişmiş Çok Kriterli Filtreleme:** Sidebar üzerinden tür ("VEYA" mantığı), minimum TMDB oy puanı ve yayın yılı aralığı filtreleme imkanı.
6. **1930s Cuphead & Archivo Black UI/UX:** Özel CSS entegrasyonu ile el yapımı çizgi film mürekkep hatları, parşömen kartlar ve retro buton animasyonları.

---

## 🛠️ Modüler Proje Mimarisi

Proje, PEP-8 standartlarına tam uyumlu ve temiz bir 5'li modül yapısıyla tasarlanmıştır:
- `preprocess.py`: Veri ön işleme, eksik veri ayıklama ve tag birleştirme işlemleri.
- `model.py`: Kosinüs benzerliği ve TF-IDF matrislerinin hesaplanması.
- `data_loader.py`: Verilerin ve afişlerin önbelleğe alınması (`@st.cache_resource`).
- `recommender.py`: İçerik ve NLP tabanlı öneri iş mantığı ve filtreler.
- `Cuphead_Movie_Adviser.py`: Streamlit sunum arayüzü, SQLite veritabanı yönetimi ve CSS tasarımı.

---

## 📦 Kurulum ve Çalıştırma Rehberi

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları takip edebilirsiniz:

1. **Repoyu Klonlayın ve Dizinine Geçin:**
   ```bash
   git clone https://github.com/DolphinBlacksmith/cupheadAI_Movie_Adviser.git
   cd cupheadAI_Movie_Adviser
   ```

2. **Sanal Ortamı Kurun ve Etkinleştirin (Önerilen):**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Gerekli Paketleri Yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Uygulamayı Başlatın:**
   ```bash
   streamlit run Cuphead_Movie_Adviser.py
   ```

---

## ⚙️ Gereksinimler ve Teknoloji Yığını

- **Dil:** Python 3.10+
- **Arayüz:** Streamlit Web Framework
- **Veri Bilimi & NLP:** Scikit-Learn, Pandas, NumPy
- **Veritabanı:** SQLite3
- **Performans & İzleme:** Psutil (Anlık RAM Takibi), Time Perf Counter
- **Görsel Tasarım:** Özel CSS (Archivo Black & Special Elite fontları)

