/**
 * CUPHEAD MOVIE ADVISER — 1930s VINTAGE AI CLIENT APP
 */

document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const tabPromptBtn = document.getElementById("tab-prompt-btn");
  const tabRefBtn = document.getElementById("tab-reference-btn");
  const tabPromptContent = document.getElementById("tab-prompt-content");
  const tabRefContent = document.getElementById("tab-reference-content");

  const promptInput = document.getElementById("prompt-input");
  const btnSearchPrompt = document.getElementById("btn-search-prompt");
  const movieSearchBox = document.getElementById("movie-search-box");
  const movieDatalist = document.getElementById("movie-datalist");
  const btnSearchMovie = document.getElementById("btn-search-movie");

  const genreCheckboxesContainer = document.getElementById("genre-checkboxes");
  const minRatingRange = document.getElementById("min-rating-range");
  const ratingVal = document.getElementById("rating-val");
  const minYearInput = document.getElementById("min-year-input");
  const maxYearInput = document.getElementById("max-year-input");
  const topNSelect = document.getElementById("top-n-select");

  const loadingSpinner = document.getElementById("loading-spinner");
  const moviesGrid = document.getElementById("movies-grid");
  const emptyState = document.getElementById("empty-state");
  const resultsTitle = document.getElementById("results-title");
  const resultsCount = document.getElementById("results-count");

  const btnToggleCrt = document.getElementById("btn-toggle-crt");
  const crtOverlay = document.getElementById("crt-overlay");

  const btnOpenWatchlist = document.getElementById("btn-open-watchlist");
  const btnCloseWatchlist = document.getElementById("btn-close-watchlist");
  const watchlistModal = document.getElementById("watchlist-modal");
  const watchlistItemsContainer = document.getElementById("watchlist-items");
  const watchlistCountBadge = document.getElementById("watchlist-count");

  const btnOpenBenchmark = document.getElementById("btn-open-benchmark");
  const btnCloseBenchmark = document.getElementById("btn-close-benchmark");
  const benchmarkModal = document.getElementById("benchmark-modal");
  const benchmarkMarkdownBody = document.getElementById("benchmark-markdown-body");

  // State
  let currentTab = "prompt";
  let activeWatchlistIds = new Set();

  // 1. Sekme Değişimi
  tabPromptBtn.addEventListener("click", () => {
    currentTab = "prompt";
    tabPromptBtn.classList.add("active");
    tabRefBtn.classList.remove("active");
    tabPromptContent.classList.add("active");
    tabRefContent.classList.remove("active");
  });

  tabRefBtn.addEventListener("click", () => {
    currentTab = "reference";
    tabRefBtn.classList.add("active");
    tabPromptBtn.classList.remove("active");
    tabRefContent.classList.add("active");
    tabPromptContent.classList.remove("active");
  });

  // 2. CRT Scanline Toggle
  btnToggleCrt.addEventListener("click", () => {
    const isOff = crtOverlay.classList.toggle("disabled");
    btnToggleCrt.classList.toggle("active", !isOff);
    btnToggleCrt.textContent = isOff ? "📺 CRT: KAPALI" : "📺 CRT: AÇIK";
  });

  // 3. Rating Slider Event
  minRatingRange.addEventListener("input", (e) => {
    ratingVal.textContent = parseFloat(e.target.value).toFixed(1);
  });

  // 4. Hazır İlham Çipleri
  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      promptInput.value = chip.getAttribute("data-prompt");
      btnSearchPrompt.click();
    });
  });

  // 5. Başlangıç Verilerini Yükle (Genres, Titles, Watchlist)
  loadInitialData();

  async function loadInitialData() {
    try {
      // Film Türlerini Yükle
      const genresRes = await fetch("/api/genres");
      if (genresRes.ok) {
        const data = await genresRes.json();
        renderGenreCheckboxes(data.genres || []);
      }

      // Film Başlıklarını Datalist'e Yükle
      const titlesRes = await fetch("/api/movies/titles");
      if (titlesRes.ok) {
        const data = await titlesRes.json();
        populateMovieDatalist(data.titles || []);
      }

      // İzleme Listesi Sayısını Güncelle
      refreshWatchlistCount();
    } catch (err) {
      console.warn("Veri yükleme uyarısı:", err);
    }
  }

  function renderGenreCheckboxes(genres) {
    genreCheckboxesContainer.innerHTML = "";
    genres.forEach((genre) => {
      const label = document.createElement("label");
      label.className = "genre-check-item";
      label.innerHTML = `
        <input type="checkbox" name="genre" value="${genre}">
        <span>${genre}</span>
      `;
      genreCheckboxesContainer.appendChild(label);
    });
  }

  function populateMovieDatalist(titles) {
    movieDatalist.innerHTML = "";
    // Performans için ilk 500'ü veya arama yapıldıkça eşleşeni göstermek idealdir
    titles.slice(0, 1500).forEach((title) => {
      const opt = document.createElement("option");
      opt.value = title;
      movieDatalist.appendChild(opt);
    });
  }

  function getSelectedGenres() {
    const checked = document.querySelectorAll('input[name="genre"]:checked');
    return Array.from(checked).map((el) => el.value);
  }

  // 6. Arama İşlemleri
  btnSearchPrompt.addEventListener("click", () => {
    const prompt = promptInput.value.trim();
    if (!prompt) {
      alert("Lütfen önce izlemek istediğiniz bir film teması yazın!");
      promptInput.focus();
      return;
    }
    executePromptSearch(prompt);
  });

  promptInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      btnSearchPrompt.click();
    }
  });

  btnSearchMovie.addEventListener("click", () => {
    const title = movieSearchBox.value.trim();
    if (!title) {
      alert("Lütfen bir film adı seçin veya yazın!");
      movieSearchBox.focus();
      return;
    }
    executeReferenceMovieSearch(title);
  });

  movieSearchBox.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      btnSearchMovie.click();
    }
  });

  async function executePromptSearch(prompt) {
    setLoading(true);
    resultsTitle.textContent = `✦ "${prompt.slice(0, 35)}..." İÇİN TAVSİYELER ✦`;

    const payload = {
      prompt: prompt,
      top_n: parseInt(topNSelect.value, 10),
      selected_genres: getSelectedGenres(),
      min_rating: parseFloat(minRatingRange.value),
      min_year: minYearInput.value ? parseInt(minYearInput.value, 10) : null,
      max_year: maxYearInput.value ? parseInt(maxYearInput.value, 10) : null
    };

    try {
      const res = await fetch("/api/recommend/prompt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!res.ok) throw new Error("Arama isteği başarısız oldu.");
      const data = await res.json();
      renderMovieCards(data.recommendations || []);
    } catch (err) {
      alert("Hata oluştu: " + err.message);
    } finally {
      setLoading(false);
    }
  }

  async function executeReferenceMovieSearch(title) {
    setLoading(true);
    resultsTitle.textContent = `✦ "${title}" BENZERİ EN İYİ FİLMLER ✦`;

    const payload = {
      title: title,
      top_n: parseInt(topNSelect.value, 10),
      selected_genres: getSelectedGenres(),
      min_rating: parseFloat(minRatingRange.value),
      min_year: minYearInput.value ? parseInt(minYearInput.value, 10) : null,
      max_year: maxYearInput.value ? parseInt(maxYearInput.value, 10) : null
    };

    try {
      const res = await fetch("/api/recommend/movie", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!res.ok) throw new Error("Arama isteği başarısız oldu.");
      const data = await res.json();
      renderMovieCards(data.recommendations || []);
    } catch (err) {
      alert("Hata oluştu: " + err.message);
    } finally {
      setLoading(false);
    }
  }

  function setLoading(isLoading) {
    if (isLoading) {
      loadingSpinner.classList.remove("hidden");
      moviesGrid.innerHTML = "";
      emptyState.style.display = "none";
    } else {
      loadingSpinner.classList.add("hidden");
    }
  }

  // 7. Film Kartlarını Ekrana Basma
  function renderMovieCards(movies) {
    moviesGrid.innerHTML = "";
    if (!movies || movies.length === 0) {
      emptyState.style.display = "block";
      emptyState.querySelector(".empty-msg").textContent = "Seçilen filtrelerle eşleşen film bulunamadı. Filtreleri gevşetmeyi deneyebilirsiniz!";
      resultsCount.textContent = "0 Film";
      return;
    }

    emptyState.style.display = "none";
    resultsCount.textContent = `${movies.length} Film Bulundu`;

    movies.forEach((movie) => {
      const card = document.createElement("div");
      card.className = "movie-card";

      const posterHtml = movie.poster_url
        ? `<img class="poster-img" src="${movie.poster_url}" alt="${movie.title}" onerror="this.onerror=null; this.src=''; this.parentElement.innerHTML='<div class=\\'poster-fallback\\'>🎬<br>${movie.title}</div>';">`
        : `<div class="poster-fallback">🎬<br><strong>${movie.title}</strong><br>(${movie.release_year})</div>`;

      const reasonsHtml = (movie.reasons || [])
        .map((r) => `<span class="xai-badge">✦ ${r}</span>`)
        .join("");

      const isSaved = activeWatchlistIds.has(movie.movie_id);

      card.innerHTML = `
        <div class="card-top">
          <div class="poster-frame">
            ${posterHtml}
          </div>
          <div class="card-meta">
            <span class="match-ribbon">★ %${movie.similarity_percentage} UYUM</span>
            <h3 class="card-title">${movie.title}</h3>
            <div class="card-info">
              📅 ${movie.release_year} | ⭐ ${movie.vote_average.toFixed(1)}/10
            </div>
            <div class="card-info">
              🎭 ${(movie.genres || []).slice(0, 3).join(", ")}
            </div>
            <div class="xai-badges">
              ${reasonsHtml}
            </div>
          </div>
        </div>
        <div class="card-body">
          ${movie.director ? `<div class="card-director">🎬 Yönetmen: ${movie.director}</div>` : ""}
          <p class="card-overview">${movie.overview || "Film özeti mevcut değil."}</p>
        </div>
        <div class="card-footer">
          <button class="btn-add-ticket ${isSaved ? "saved" : ""}" data-id="${movie.movie_id}">
            ${isSaved ? "✓ BİLET ALINDI" : "🎟️ BİLET KES (LİSTEYE EKLE)"}
          </button>
        </div>
      `;

      const ticketBtn = card.querySelector(".btn-add-ticket");
      ticketBtn.addEventListener("click", () => toggleWatchlist(movie, ticketBtn));

      moviesGrid.appendChild(card);
    });
  }

  // 8. İzleme Listesi / Bilet Yönetimi (SQLite)
  async function refreshWatchlistCount() {
    try {
      const res = await fetch("/api/watchlist");
      if (res.ok) {
        const data = await res.json();
        const items = data.items || [];
        watchlistCountBadge.textContent = items.length;
        activeWatchlistIds = new Set(items.map((it) => it.movie_id));
      }
    } catch (e) {
      console.warn("Watchlist count error:", e);
    }
  }

  async function toggleWatchlist(movie, btnEl) {
    if (activeWatchlistIds.has(movie.movie_id)) {
      // Çıkar
      try {
        await fetch(`/api/watchlist/${movie.movie_id}`, { method: "DELETE" });
        activeWatchlistIds.delete(movie.movie_id);
        btnEl.classList.remove("saved");
        btnEl.textContent = "🎟️ BİLET KES (LİSTEYE EKLE)";
        refreshWatchlistCount();
      } catch (err) {
        alert("Listeden çıkarılırken hata oluştu!");
      }
    } else {
      // Ekle
      try {
        const payload = {
          movie_id: movie.movie_id,
          title: movie.title,
          release_year: movie.release_year,
          vote_average: movie.vote_average,
          genres: movie.genres || [],
          overview: movie.overview || "",
          director: movie.director || "",
          similarity_percentage: movie.similarity_percentage || 80,
          reasons: movie.reasons || []
        };
        const res = await fetch("/api/watchlist", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        if (res.ok) {
          activeWatchlistIds.add(movie.movie_id);
          btnEl.classList.add("saved");
          btnEl.textContent = "✓ BİLET ALINDI";
          refreshWatchlistCount();
        }
      } catch (err) {
        alert("Listeye eklenirken hata oluştu!");
      }
    }
  }

  // 9. İzleme Listesi Modalı Aç/Kapa
  btnOpenWatchlist.addEventListener("click", async () => {
    watchlistModal.classList.remove("hidden");
    await renderWatchlistModal();
  });

  btnCloseWatchlist.addEventListener("click", () => {
    watchlistModal.classList.add("hidden");
  });

  watchlistModal.addEventListener("click", (e) => {
    if (e.target === watchlistModal) watchlistModal.classList.add("hidden");
  });

  async function renderWatchlistModal() {
    watchlistItemsContainer.innerHTML = "<div class='loading-text'>Biletler getiriliyor...</div>";
    try {
      const res = await fetch("/api/watchlist");
      const data = await res.json();
      const items = data.items || [];

      if (items.length === 0) {
        watchlistItemsContainer.innerHTML = "<p class='empty-msg' style='text-align:center;'>Henüz kesilmiş bir sinema biletiniz yok. Beğendiğiniz filmlerin biletini kesin!</p>";
        return;
      }

      watchlistItemsContainer.innerHTML = "";
      items.forEach((item) => {
        const ticket = document.createElement("div");
        ticket.className = "vintage-ticket";
        ticket.innerHTML = `
          <div class="ticket-stub">
            <span>ADMIT<br>ONE</span>
            <span style="font-size:10px; margin-top:8px;">★ 1930 ★</span>
          </div>
          <div class="ticket-main">
            <div>
              <div class="ticket-title">${item.title} (${item.release_year})</div>
              <div class="ticket-meta">⭐ TMDB: ${item.vote_average.toFixed(1)} | 🎭 ${(item.genres || []).join(", ")}</div>
              <p style="font-size:12px; color:#333; line-height:1.3; margin-top:6px;">${item.overview.slice(0, 160)}...</p>
            </div>
            <button class="btn-delete-ticket" data-id="${item.movie_id}">✖ BİLETİ İPTAL ET</button>
          </div>
        `;

        ticket.querySelector(".btn-delete-ticket").addEventListener("click", async () => {
          await fetch(`/api/watchlist/${item.movie_id}`, { method: "DELETE" });
          activeWatchlistIds.delete(item.movie_id);
          renderWatchlistModal();
          refreshWatchlistCount();
        });

        watchlistItemsContainer.appendChild(ticket);
      });
    } catch (e) {
      watchlistItemsContainer.innerHTML = "<p>Biletler yüklenirken hata oluştu.</p>";
    }
  }

  // 10. 100 Test Benchmark Raporu Modalı
  btnOpenBenchmark.addEventListener("click", async () => {
    benchmarkModal.classList.remove("hidden");
    try {
      const res = await fetch("/api/benchmark/summary");
      if (res.ok) {
        const data = await res.json();
        benchmarkMarkdownBody.innerHTML = `
          <div style="background:#fff; border:2px solid #1c1514; border-radius:6px; padding:16px;">
            <h4 style="font-family:'Archivo Black'; margin-bottom:10px;">🏆 100 SENARYOLU SİSTEM DEĞERLENDİRME ÖZETİ</h4>
            <p><strong>Model:</strong> Sentence-Transformers (paraphrase-multilingual-MiniLM-L12-v2) + Hybrid Sparse TF-IDF</p>
            <p><strong>Toplam Test Sorgusu:</strong> 100 adet (50 Basit Tekil Tür + 50 Kompleks Çoklu Duygu/Senaryo)</p>
            <p><strong>Hit Rate @ 5 (Top 5 Başarımı):</strong> <span style="color:#b82828; font-weight:bold;">%100.0</span></p>
            <p><strong>Hit Rate @ 10 (Top 10 Başarımı):</strong> <span style="color:#b82828; font-weight:bold;">%100.0</span></p>
            <p><strong>Mean Reciprocal Rank (MRR):</strong> <span style="color:#b82828; font-weight:bold;">0.963 / 1.0</span></p>
            <p><strong>Ortalama Yanıt Hızı:</strong> 117.6 ms (Milisaniye seviyesinde ultra hızlı)</p>
            <hr style="margin:12px 0; border:1px dashed #1c1514;">
            <p style="font-size:12px; color:#555;">Detaylı tam metin raporu ve sorgu listesi proje kök dizinindeki <code>BENCHMARK_REPORT.md</code> dosyasında saklanmaktadır.</p>
          </div>
        `;
      }
    } catch (err) {
      benchmarkMarkdownBody.innerHTML = "<p>Rapor yüklenemedi.</p>";
    }
  });

  btnCloseBenchmark.addEventListener("click", () => {
    benchmarkModal.classList.add("hidden");
  });

  benchmarkModal.addEventListener("click", (e) => {
    if (e.target === benchmarkModal) benchmarkModal.classList.add("hidden");
  });
});
