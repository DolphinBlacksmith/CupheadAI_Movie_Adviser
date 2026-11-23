/**
 * CUPHEAD MOVIE ADVISER — 1930s VINTAGE AI CLIENT APP
 * Ferah Arayüz, Canlı Film Arama ve Düzeltilmiş Bilet Görünümü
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
  const liveSuggestions = document.getElementById("live-suggestions");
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

  // Cuphead Maskot ve CRT TV Yenileme Elemanları
  const cupheadMascotBtn = document.getElementById("cuphead-mascot-btn");
  const cupheadMascotSvg = document.getElementById("cuphead-mascot-svg");
  const cupheadSpeechBubble = document.getElementById("cuphead-speech-bubble");
  const cupheadSpeechText = document.getElementById("cuphead-speech-text");
  const mascotMoodIndicator = document.getElementById("mascot-mood-indicator");
  const vintageScreenFrame = document.querySelector(".vintage-screen-frame");
  const crtRefreshFlash = document.getElementById("crt-refresh-flash");

  // 1930s Tiyatro / Sinema Giriş Kapak Perdesi Elemanları
  const cinemaCurtainOverlay = document.getElementById("cinema-curtain-overlay");
  const btnEnterTheater = document.getElementById("btn-enter-theater");
  const btnShowSplash = document.getElementById("btn-show-splash");
  const theaterCordGroup = document.getElementById("theater-cord-group");

  // State
  let currentTab = "prompt";
  let activeWatchlistIds = new Set();
  let searchDebounceTimer = null;
  let isRefreshingScreen = false;
  let mascotMoodTimer = null;

  // 1930s Karikatür Ses Efektleri (Web Audio API)
  function playVintageAudio(type = "click") {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);

      if (type === "click") {
        osc.type = "triangle";
        osc.frequency.setValueAtTime(480, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(800, ctx.currentTime + 0.05);
        gain.gain.setValueAtTime(0.06, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.06);
        osc.start();
        osc.stop(ctx.currentTime + 0.07);
      } else if (type === "fanfare") {
        osc.type = "sawtooth";
        osc.frequency.setValueAtTime(392, ctx.currentTime);
        osc.frequency.setValueAtTime(523.25, ctx.currentTime + 0.08);
        osc.frequency.setValueAtTime(659.25, ctx.currentTime + 0.16);
        gain.gain.setValueAtTime(0.04, ctx.currentTime);
        gain.gain.setValueAtTime(0.09, ctx.currentTime + 0.16);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.38);
        osc.start();
        osc.stop(ctx.currentTime + 0.4);
      } else if (type === "ticket") {
        osc.type = "sine";
        osc.frequency.setValueAtTime(260, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(520, ctx.currentTime + 0.08);
        gain.gain.setValueAtTime(0.08, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.1);
        osc.start();
        osc.stop(ctx.currentTime + 0.11);
      } else if (type === "filmreel") {
        // 1930s Film Projektörü Makara Tıkırtısı (Hızlı, narin çark sesleri)
        for (let i = 0; i < 6; i++) {
          const tickOsc = ctx.createOscillator();
          const tickGain = ctx.createGain();
          tickOsc.type = "square";
          const t = ctx.currentTime + (i * 0.045);
          tickOsc.frequency.setValueAtTime(280 - (i * 12), t);
          tickGain.gain.setValueAtTime(0.03, t);
          tickGain.gain.exponentialRampToValueAtTime(0.001, t + 0.03);
          tickOsc.connect(tickGain);
          tickGain.connect(ctx.destination);
          tickOsc.start(t);
          tickOsc.stop(t + 0.035);
        }
      } else if (type === "gong") {
        // 1930s Tiyatro / Sinema Açılış Gong Sesi
        osc.type = "triangle";
        osc.frequency.setValueAtTime(164.8, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(110.0, ctx.currentTime + 1.2);
        gain.gain.setValueAtTime(0.12, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.0005, ctx.currentTime + 1.35);
        osc.start();
        osc.stop(ctx.currentTime + 1.4);
      }
    } catch (e) {
      // Audio fallback
    }
  }

  // Maskot Canlı Ruh Hali ve Reaksiyon Yönetimi
  function setMascotMood(mood, speechText = null, durationMs = 0) {
    if (!cupheadMascotBtn) return;
    clearTimeout(mascotMoodTimer);

    cupheadMascotBtn.classList.remove("state-thinking", "state-searching", "state-celebrating");
    if (mood && mood !== "idle") {
      cupheadMascotBtn.classList.add(`state-${mood}`);
    }

    if (mascotMoodIndicator) {
      if (mood === "thinking") mascotMoodIndicator.textContent = "💡";
      else if (mood === "searching") mascotMoodIndicator.textContent = "⚙️";
      else if (mood === "celebrating") mascotMoodIndicator.textContent = "⭐";
      else mascotMoodIndicator.textContent = "✦";
    }

    if (speechText && cupheadSpeechText) {
      cupheadSpeechText.textContent = speechText;
    }

    if (durationMs > 0) {
      mascotMoodTimer = setTimeout(() => {
        setMascotMood("idle");
      }, durationMs);
    }
  }

  // Konuşma Balonuna Tıklanınca Fısıldanan Sinema İpuçları
  const cupheadTips = [
    '"Biliyor muydun? Sadece tür değil, oyuncu ve yönetmen de yazabilirsin!"',
    '"Canın neo-noir mi istiyor? \'yağmurlu gece dedektif cinayet\' yaz!"',
    '"Kafama tıklarsan eski tüplü TV gibi ekranı sıfırlarım, şşşt!"',
    '"Sağ üstteki CRT butonuna basarak retro tarama çizgilerini açıp kapatabilirsin!"',
    '"\'Christopher Nolan zihin bükücü\' yazarsan akıl almaz filmler gelir!"',
    '"Beğendiğin filmleri bilet olarak kaydedebilir, çekmeceden inceleyebilirsin!"',
    '"Tarantino hayranı mısın? \'Quentin Tarantino intikam\' yazmayı dene!"',
    '"Yapay zeka modellerimiz 4,803 filmi semantik vektörlerle anında tarar!"'
  ];
  let tipIndex = 0;
  if (cupheadSpeechBubble) {
    cupheadSpeechBubble.addEventListener("click", (e) => {
      e.stopPropagation();
      playVintageAudio("click");
      tipIndex = (tipIndex + 1) % cupheadTips.length;
      setMascotMood("thinking", cupheadTips[tipIndex], 4500);
      if (cupheadMascotSvg) {
        cupheadMascotSvg.classList.add("squashing");
        setTimeout(() => cupheadMascotSvg.classList.remove("squashing"), 500);
      }
    });
  }

  // 0. Cuphead Maskotuna Tıklayınca CRT TV Yenilenme Efekti (Home Reset)
  function triggerCrtTvRefresh() {
    if (isRefreshingScreen) return;
    isRefreshingScreen = true;

    // 1. Maskot Rubber-Hose sıkışıp zıplama animasyonu
    if (cupheadMascotSvg) {
      cupheadMascotSvg.classList.add("squashing");
      setTimeout(() => cupheadMascotSvg.classList.remove("squashing"), 650);
    }

    // 2. Nostaljik CRT tüp deşarj / statik ses efekti (Web Audio API)
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) {
        const ctx = new AudioCtx();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(150, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(35, ctx.currentTime + 0.16);
        gain.gain.setValueAtTime(0.2, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.005, ctx.currentTime + 0.18);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.stop(ctx.currentTime + 0.2);
      }
    } catch (e) {
      // Ses engeli olsa dahi görsel animasyon sorunsuz çalışır
    }

    // 3. Ekran CRT açılıp-kapanma ve fosfor parlaması
    if (vintageScreenFrame) {
      vintageScreenFrame.classList.add("crt-refreshing");
    }
    if (crtRefreshFlash) {
      crtRefreshFlash.classList.remove("active");
      void crtRefreshFlash.offsetWidth; // Reflow trigger
      crtRefreshFlash.classList.add("active");
    }

    // 4. Ekranın tam kapandığı anda (340ms) sayfayı sıfırla (Home Reset)
    setTimeout(() => {
      // 1. Sekmeye dön
      tabPromptBtn.click();

      // Inputları temizle
      promptInput.value = "";
      movieSearchBox.value = "";
      liveSuggestions.classList.add("hidden");
      liveSuggestions.innerHTML = "";

      // Filtreleri sıfırla
      minRatingRange.value = "0";
      ratingVal.textContent = "0.0";
      minYearInput.value = "";
      maxYearInput.value = "";
      topNSelect.value = "9";
      document.querySelectorAll('input[name="genre"]:checked').forEach(cb => cb.checked = false);

      const filterDetails = document.querySelector(".filters-details");
      if (filterDetails) filterDetails.open = false;

      // Sonuçları temizle ve karşılama ekranını aç
      moviesGrid.innerHTML = "";
      resultsTitle.textContent = "✦ SİZE ÖZEL FİLM TAVSİYELERİ ✦";
      resultsCount.textContent = "";
      emptyState.classList.remove("hidden");
      setLoading(false);

      // Rastgele nostaljik 1930s Cuphead repliği
      const speechPhrases = [
        '"Hop! Bütün salon temizlendi, yeni seans başlıyor!"',
        '"A swell new flick! Ne izlemek istersin bakalım?"',
        '"Hokus pokus! Sinema laboratuvarı sıfırlandı!"',
        '"Perde yeniden açılıyor, gözlerini ayırma!"',
        '"Bütün makaralar başa sarıldı dostum!"',
        '"Gıcır gıcır bir seans için hazırım!"'
      ];
      if (cupheadSpeechText) {
        const pick = speechPhrases[Math.floor(Math.random() * speechPhrases.length)];
        cupheadSpeechText.textContent = pick;
      }

      window.scrollTo({ top: 0, behavior: "smooth" });
    }, 340);

    // 5. Animasyon bitişi (740ms)
    setTimeout(() => {
      if (vintageScreenFrame) {
        vintageScreenFrame.classList.remove("crt-refreshing");
      }
      isRefreshingScreen = false;
    }, 740);
  }

  if (cupheadMascotBtn) {
    cupheadMascotBtn.addEventListener("click", triggerCrtTvRefresh);
    cupheadMascotBtn.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        triggerCrtTvRefresh();
      }
    });
  }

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

  // 4. Hazır İlham Çipleri ve Girdi Odaklanma Reaksiyonları
  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      promptInput.value = chip.getAttribute("data-prompt");
      playVintageAudio("click");
      setMascotMood("celebrating", '"Nefis bir ilham! Hemen hazırlıyorum..."', 2500);
      btnSearchPrompt.click();
    });
  });

  promptInput.addEventListener("focus", () => {
    setMascotMood("thinking", '"Hımm, zihnindeki o şahane atmosferi anlat bana!"');
  });

  movieSearchBox.addEventListener("focus", () => {
    setMascotMood("thinking", '"Örnek: Inception, Matrix ya da Örümcek Adam yazabilirsin!"');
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

  // 6. Canlı Arama ve Öneri Sistemi (Tekil ve Klavyeyle Seçilebilir)
  let activeSuggestionIndex = -1;

  movieSearchBox.addEventListener("input", (e) => {
    const val = e.target.value.trim();
    clearTimeout(searchDebounceTimer);
    activeSuggestionIndex = -1;

    if (val.length < 2) {
      liveSuggestions.classList.add("hidden");
      liveSuggestions.innerHTML = "";
      return;
    }

    searchDebounceTimer = setTimeout(async () => {
      try {
        const res = await fetch(`/api/movies/search?q=${encodeURIComponent(val)}`);
        if (res.ok) {
          const data = await res.json();
          renderLiveSuggestions(data.suggestions || []);
        }
      } catch (err) {
        console.warn("Öneri hatası:", err);
      }
    }, 180);
  });

  function updateActiveSuggestion(items) {
    items.forEach((item, idx) => {
      if (idx === activeSuggestionIndex) {
        item.classList.add("active");
        item.scrollIntoView({ block: "nearest" });
      } else {
        item.classList.remove("active");
      }
    });
  }

  function renderLiveSuggestions(suggestions) {
    activeSuggestionIndex = -1;
    if (!suggestions || suggestions.length === 0) {
      liveSuggestions.classList.add("hidden");
      liveSuggestions.innerHTML = "";
      return;
    }

    liveSuggestions.innerHTML = "";
    suggestions.forEach((item, idx) => {
      const div = document.createElement("div");
      div.className = "suggestion-item";
      div.innerHTML = `
        <span><strong>${item.title}</strong> (${item.year})</span>
        ${item.matched_alias ? `<span class="suggestion-alias">${item.matched_alias}</span>` : ""}
      `;
      div.addEventListener("mouseenter", () => {
        activeSuggestionIndex = idx;
        const allItems = liveSuggestions.querySelectorAll(".suggestion-item");
        updateActiveSuggestion(allItems);
      });
      div.addEventListener("click", () => {
        movieSearchBox.value = item.title;
        liveSuggestions.classList.add("hidden");
        btnSearchMovie.click();
      });
      liveSuggestions.appendChild(div);
    });

    liveSuggestions.classList.remove("hidden");
  }

  document.addEventListener("click", (e) => {
    if (!liveSuggestions.contains(e.target) && e.target !== movieSearchBox) {
      liveSuggestions.classList.add("hidden");
    }
  });

  function getSelectedGenres() {
    const checked = document.querySelectorAll('input[name="genre"]:checked');
    return Array.from(checked).map((el) => el.value);
  }

  // 7. Arama İstekleri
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
    liveSuggestions.classList.add("hidden");
    executeReferenceMovieSearch(title);
  });

  movieSearchBox.addEventListener("keydown", (e) => {
    const items = liveSuggestions.querySelectorAll(".suggestion-item");
    const isVisible = !liveSuggestions.classList.contains("hidden") && items.length > 0;

    if (isVisible) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        activeSuggestionIndex = (activeSuggestionIndex + 1) % items.length;
        updateActiveSuggestion(items);
        return;
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        activeSuggestionIndex = (activeSuggestionIndex - 1 + items.length) % items.length;
        updateActiveSuggestion(items);
        return;
      } else if (e.key === "Enter") {
        if (activeSuggestionIndex >= 0 && activeSuggestionIndex < items.length) {
          e.preventDefault();
          items[activeSuggestionIndex].click();
          return;
        }
      } else if (e.key === "Escape") {
        liveSuggestions.classList.add("hidden");
        return;
      }
    }

    if (e.key === "Enter") {
      e.preventDefault();
      liveSuggestions.classList.add("hidden");
      btnSearchMovie.click();
    }
  });

  async function executePromptSearch(prompt) {
    setLoading(true);
    setMascotMood("searching", '"✦ 4,803 film arasından en leziz kareleri eliyorum dostum!"');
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
      setMascotMood("thinking", '"Ah, bir pürüz çıktı! Tekrar deneyelim mi?"', 3000);
    } finally {
      setLoading(false);
    }
  }

  async function executeReferenceMovieSearch(title) {
    setLoading(true);
    setMascotMood("searching", `✦ "${title}" benzeri filmler için arşiv taranıyor!`);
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
      
      const recs = data.recommendations || [];
      if (recs.length > 0 && recs[0].reference_matched) {
        resultsTitle.textContent = `✦ "${recs[0].reference_matched}" BENZERİ EN İYİ FİLMLER ✦`;
      }
      renderMovieCards(recs);
    } catch (err) {
      alert("Hata oluştu: " + err.message);
      setMascotMood("thinking", '"Ah, bir pürüz çıktı! Tekrar deneyelim mi?"', 3000);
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

  // 8. Film Kartlarını Ekrana Basma
  function renderMovieCards(movies) {
    moviesGrid.innerHTML = "";
    if (!movies || movies.length === 0) {
      emptyState.style.display = "block";
      const emptyMsgEl = emptyState.querySelector(".empty-msg");
      if (emptyMsgEl) emptyMsgEl.textContent = "Seçilen filtrelerle eşleşen film bulunamadı. Filtreleri biraz gevşetmeyi deneyebilirsin!";
      resultsCount.textContent = "0 Film";
      setMascotMood("thinking", '"Kriterlere uygun film bulamadım, filtreleri biraz açalım mı?"', 4000);
      return;
    }

    emptyState.style.display = "none";
    resultsCount.textContent = `${movies.length} Film Bulundu`;
    setMascotMood("celebrating", `✦ Tadaaa! İşte senin için çıkardığım ${movies.length} harika film!`, 5000);
    playVintageAudio("fanfare");
    setTimeout(() => playVintageAudio("filmreel"), 250);

    // Film şeridine yumuşakça kaydır
    const resultsSection = document.querySelector(".results-section");
    if (resultsSection) {
      setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 100);
    }

    movies.forEach((movie, index) => {
      const card = document.createElement("div");
      card.className = "movie-card filmstrip-slide-in";
      card.style.animationDelay = `${index * 80}ms`;

      const posterHtml = movie.poster_url
        ? `<img class="poster-img" src="${movie.poster_url}" alt="${movie.title}" onerror="this.onerror=null; this.src=''; this.parentElement.innerHTML='<div class=\\'poster-fallback\\'>🎬<br><strong>${movie.title}</strong></div>';">`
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
            <div class="card-meta-top-row">
              <span class="match-ribbon">★ %${movie.similarity_percentage} UYUM</span>
              <span class="filmstrip-frame-badge">🎞️ KARE #${String(index + 1).padStart(2, "0")}</span>
            </div>
            <h3 class="card-title">${movie.title}</h3>
            <div class="card-info">
              📅 <strong>${movie.release_year}</strong> &nbsp;|&nbsp; ⭐ <strong>${movie.vote_average.toFixed(1)}/10</strong>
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

  // 9. İzleme Listesi / Bilet Yönetimi (SQLite)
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
      try {
        await fetch(`/api/watchlist/${movie.movie_id}`, { method: "DELETE" });
        activeWatchlistIds.delete(movie.movie_id);
        btnEl.classList.remove("saved");
        btnEl.textContent = "🎟️ BİLET KES (LİSTEYE EKLE)";
        refreshWatchlistCount();
        setMascotMood("thinking", `✦ "${movie.title}" listeden çıkarıldı, yenilerini buluruz!`, 3000);
        playVintageAudio("click");
      } catch (err) {
        alert("Listeden çıkarılırken hata oluştu!");
      }
    } else {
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
          setMascotMood("celebrating", `✦ Harika seçim! "${movie.title}" biletini hemen çekmeceye koydum!`, 3500);
          playVintageAudio("ticket");
        }
      } catch (err) {
        alert("Listeye eklenirken hata oluştu!");
      }
    }
  }

  // 10. İzleme Listesi Modalı (Düzeltilmiş, Ferah ve Okunaklı Bilet Düzeni)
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
      items.forEach((item, idx) => {
        const ticket = document.createElement("div");
        ticket.className = "vintage-ticket";

        const posterImgHtml = item.poster_url 
          ? `<img class="ticket-poster-img" src="${item.poster_url}" alt="${item.title}" onerror="this.src=''; this.parentElement.innerHTML='🎬';">`
          : `🎬`;

        ticket.innerHTML = `
          <div class="ticket-stub">
            <span>ADMIT<br>ONE</span>
            <span class="ticket-stub-number">#CP-${1930 + (idx % 100)}</span>
          </div>

          <div class="ticket-main">
            <div class="ticket-poster-frame">
              ${posterImgHtml}
            </div>
            <div class="ticket-details">
              <h4 class="ticket-title">${item.title} (${item.release_year})</h4>
              <div class="ticket-meta">
                ⭐ TMDB: ${item.vote_average.toFixed(1)} &nbsp;|&nbsp; 🎭 ${(item.genres || []).slice(0, 3).join(", ")}
              </div>
              <p class="ticket-overview">${item.overview || "Özet bulunmuyor."}</p>
            </div>
          </div>

          <div class="ticket-actions">
            <span class="ticket-match-badge">★ %${item.similarity_percentage} Uyum</span>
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

  // 11. 100 Test Benchmark Raporu Modalı
  btnOpenBenchmark.addEventListener("click", async () => {
    benchmarkModal.classList.remove("hidden");
    try {
      const res = await fetch("/api/benchmark/summary");
      if (res.ok) {
        benchmarkMarkdownBody.innerHTML = `
          <div style="background:#fff; border:2.5px solid #1c1514; border-radius:8px; padding:20px;">
            <h4 style="font-family:'Archivo Black'; font-size:18px; margin-bottom:12px; color:#b82828;">🏆 100 SENARYOLU SİSTEM DEĞERLENDİRME ÖZETİ</h4>
            <p style="margin-bottom:6px;"><strong>Model Mimarisi:</strong> Sentence-Transformers (paraphrase-multilingual-MiniLM-L12-v2) + Hybrid Sparse TF-IDF</p>
            <p style="margin-bottom:6px;"><strong>Toplam Test Sorgusu:</strong> 100 adet (50 Basit Tekil Tür + 50 Kompleks Çoklu Duygu/Senaryo)</p>
            <p style="margin-bottom:6px;"><strong>Hit Rate @ 5 (Top 5 Başarımı):</strong> <span style="color:#b82828; font-weight:bold;">%100.0</span> (İlk 5 öneride tam başarı)</p>
            <p style="margin-bottom:6px;"><strong>Hit Rate @ 10 (Top 10 Başarımı):</strong> <span style="color:#b82828; font-weight:bold;">%100.0</span></p>
            <p style="margin-bottom:6px;"><strong>Mean Reciprocal Rank (MRR):</strong> <span style="color:#b82828; font-weight:bold;">0.963 / 1.0</span> (Hedef film neredeyse daima 1. sırada)</p>
            <p style="margin-bottom:6px;"><strong>Ortalama Yanıt Hızı:</strong> 117.6 ms (Milisaniye seviyesinde ultra hızlı)</p>
            <hr style="margin:16px 0; border:1px dashed #1c1514;">
            <p style="font-size:13px; color:#555;">Detaylı tam metin raporu ve 100 sorgunun tek tek analizi proje kök dizinindeki <code>BENCHMARK_REPORT.md</code> dosyasında saklanmaktadır.</p>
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

  // 12. 1930s Tiyatro / Sinema Kapak Sayfası & İpli Perde Etkileşimi
  let isCurtainAnimating = false;

  function openTheaterCurtains() {
    if (!cinemaCurtainOverlay || isCurtainAnimating) return;
    isCurtainAnimating = true;

    // 1. Cuphead ipe asılır ve gong sesi yankılanır
    playVintageAudio("click");
    playVintageAudio("gong");
    cinemaCurtainOverlay.classList.add("cord-pulled");

    // 2. Kısa bir yaylanma sonrasında ağır kadife perdeler iki yana açılır
    setTimeout(() => {
      cinemaCurtainOverlay.classList.add("opening");
      playVintageAudio("filmreel");
    }, 280);

    // 3. Perdeler tamamen açıldığında katman arka plana alınır ve Cuphead coşkuyla karşılar
    setTimeout(() => {
      cinemaCurtainOverlay.classList.remove("opening", "cord-pulled");
      cinemaCurtainOverlay.classList.add("opened");
      isCurtainAnimating = false;

      // Maskot kutlama reaksiyonu ve fanfar
      playVintageAudio("fanfare");
      setMascotMood("celebrating", '"✦ Hoş geldin! Salon kapıları açıldı, perde senin için kalktı!"', 6000);
    }, 1380);
  }

  function closeTheaterCurtains() {
    if (!cinemaCurtainOverlay || isCurtainAnimating) return;
    isCurtainAnimating = true;

    playVintageAudio("click");
    cinemaCurtainOverlay.classList.remove("opened");
    // Perdeler yumuşakça merkeze kapanır
    setTimeout(() => {
      isCurtainAnimating = false;
      playVintageAudio("gong");
      setMascotMood("thinking", '"✦ Kapak sayfasına döndün! İpi çekerek dilediğin an ana salona geçebilirsin."', 4500);
    }, 850);
  }

  if (btnEnterTheater) {
    btnEnterTheater.addEventListener("click", openTheaterCurtains);
  }

  if (theaterCordGroup) {
    theaterCordGroup.addEventListener("click", openTheaterCurtains);
  }

  if (btnShowSplash) {
    btnShowSplash.addEventListener("click", closeTheaterCurtains);
  }
});
