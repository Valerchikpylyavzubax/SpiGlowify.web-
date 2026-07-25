// 🎨 Функція для витягування домінантних кольорів з обкладинки
function extractColorsFromImage(imageUrl) {
  return new Promise((resolve) => {
    const img = new Image();
    try {
      const imageUrlObject = new URL(imageUrl, window.location.href);
      if (imageUrlObject.origin !== window.location.origin) {
        img.crossOrigin = "Anonymous";
      }
    } catch (error) {
      // Якщо URL не розпізнається, не вказуємо crossOrigin
    }

    img.onload = function () {
      const canvas = document.createElement("canvas");
      canvas.width = 50;
      canvas.height = 50;
      const ctx = canvas.getContext("2d");

      if (!ctx) {
        resolve({
          primary: "#d529a4",
          secondary: "#ff4b99",
          accent: "#ffc9ea",
        });
        return;
      }

      ctx.drawImage(img, 0, 0, 50, 50);
      const imageData = ctx.getImageData(0, 0, 50, 50).data;

      // Витягуємо найчастіші кольори
      const colors = {};
      for (let i = 0; i < imageData.length; i += 4) {
        const r = imageData[i];
        const g = imageData[i + 1];
        const b = imageData[i + 2];
        const a = imageData[i + 3];

        if (a < 128) continue; // пропускаємо напівпрозорі пікселі

        const hex = `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, "0")}`;
        colors[hex] = (colors[hex] || 0) + 1;
      }

      // Сортуємо за частотою
      const sortedColors = Object.entries(colors)
        .sort((a, b) => b[1] - a[1])
        .map(([color]) => color)
        .slice(0, 10);

      const palette = getDistinctPalette(sortedColors, 6);
      const primary = palette[0] || "#d529a4";
      const secondary = palette[1] || "#ff4b99";
      const accent = palette[2] || "#ffc9ea";

      resolve({ primary, secondary, accent, palette });
    };

    img.onerror = function () {
      resolve({ primary: "#d529a4", secondary: "#ff4b99", accent: "#ffc9ea" });
    };

    img.src = imageUrl;
  });
}

// 🎨 Функція для застосування кольорів до сторінки
function applyTrackColors(primary, secondary, accent, coverUrl, palette = []) {
  const root = document.documentElement;
  const darkPrimary = shadeColor(primary, -40);
  const lightPrimary = shadeColor(primary, 20);
  const accent2 = palette[3] || shadeColor(primary, 12);
  const accent3 = palette[4] || shadeColor(secondary, 18);
  const accent4 = palette[5] || shadeColor(accent, 22);

  const gradient = [
    `radial-gradient(circle at 16% 14%, ${hexToRgba(accent, 0.34)} 0%, transparent 26%)`,
    `radial-gradient(circle at 84% 18%, ${hexToRgba(secondary, 0.22)} 0%, transparent 28%)`,
    `radial-gradient(circle at 52% 72%, ${hexToRgba(accent2, 0.22)} 0%, transparent 30%)`,
    `radial-gradient(circle at 26% 82%, ${hexToRgba(accent3, 0.16)} 0%, transparent 34%)`,
    `radial-gradient(circle at 68% 46%, ${hexToRgba(accent4, 0.14)} 0%, transparent 38%)`,
    `linear-gradient(140deg, ${shadeColor(primary, -18)} 0%, ${primary} 22%, ${secondary} 42%, ${accent} 62%, ${shadeColor(accent4, -6)} 100%)`,
  ].join(", ");
  const hero = `linear-gradient(135deg, ${hexToRgba(primary, 0.18)} 0%, ${hexToRgba(secondary, 0.14)} 45%, ${hexToRgba(accent, 0.12)} 100%)`;
  const glow = `radial-gradient(circle at top left, ${hexToRgba(accent, 0.32)}, transparent 44%)`;

  root.style.setProperty("--track-primary", primary);
  root.style.setProperty("--track-secondary", secondary);
  root.style.setProperty("--track-accent", accent);
  root.style.setProperty("--track-primary-dark", darkPrimary);
  root.style.setProperty("--track-primary-light", lightPrimary);
  root.style.setProperty("--bg-main-gradient", gradient);
  root.style.setProperty("--hero-bg", hero);
  root.style.setProperty("--hero-glow", glow);
  root.style.setProperty("--shooting-color", hexToRgba(accent, 0.95));
  root.style.setProperty("--line-glow", hexToRgba(secondary, 0.28));
  root.style.setProperty("--orb-inner", hexToRgba(primary, 0.24));
  root.style.setProperty("--nebula-a", hexToRgba(primary, 0.16));
  root.style.setProperty("--nebula-b", hexToRgba(secondary, 0.14));
  root.style.setProperty("--dust-color", hexToRgba(accent, 0.72));
  updateLiquidCover(coverUrl);
  document.body.style.background = gradient;
  document.body.style.backgroundRepeat = "no-repeat";
  document.body.style.backgroundAttachment = "fixed";
  document.body.style.backgroundSize = "cover";
  document.body.style.backgroundPosition = "center center";
  randomizeDecorationTimings();
}

function hexToRgba(color, alpha) {
  const normalized = color.replace("#", "");
  const hex =
    normalized.length === 3
      ? normalized
          .split("")
          .map((ch) => ch + ch)
          .join("")
      : normalized;
  const num = parseInt(hex, 16);
  const r = (num >> 16) & 255;
  const g = (num >> 8) & 255;
  const b = num & 255;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function hexToRgb(color) {
  const normalized = color.replace("#", "");
  const hex =
    normalized.length === 3
      ? normalized
          .split("")
          .map((ch) => ch + ch)
          .join("")
      : normalized;
  const num = parseInt(hex, 16);
  return {
    r: (num >> 16) & 255,
    g: (num >> 8) & 255,
    b: num & 255,
  };
}

function colorDistance(colorA, colorB) {
  const a = hexToRgb(colorA);
  const b = hexToRgb(colorB);
  const dr = a.r - b.r;
  const dg = a.g - b.g;
  const db = a.b - b.b;
  return Math.sqrt(dr * dr + dg * dg + db * db);
}

function getDistinctPalette(colors, count = 6) {
  const palette = [];
  colors.forEach((color) => {
    const isTooClose = palette.some(
      (existing) => colorDistance(existing, color) < 32,
    );
    if (!isTooClose) {
      palette.push(color);
    }
  });
  return palette.slice(0, count);
}

function updateLiquidCover(imageUrl) {
  const root = document.documentElement;
  if (!imageUrl) {
    root.style.setProperty("--liquid-cover-image", "none");
    root.style.setProperty("--liquid-cover-opacity", "0");
    return;
  }
  root.style.setProperty("--liquid-cover-image", `url("${imageUrl}")`);
  root.style.setProperty("--liquid-cover-opacity", "0.48");
  root.style.setProperty("--liquid-cover-size", "160% 160%");
  root.style.setProperty("--liquid-cover-position", "center center");
}

function randomizeDecorationTimings() {
  const orbs = document.querySelectorAll(".orb");
  orbs.forEach((orb) => {
    orb.style.animationDuration = `${12 + Math.random() * 10}s`;
    orb.style.animationDelay = `${Math.random() * 3}s`;
  });

  const stars = document.querySelector(".stars");
  if (stars) stars.style.animationDuration = `${26 + Math.random() * 30}s`;

  const nebula = document.querySelector(".nebula-layer");
  if (nebula) nebula.style.animationDuration = `${22 + Math.random() * 18}s`;

  const dust = document.querySelector(".floating-dust");
  if (dust) dust.style.animationDuration = `${20 + Math.random() * 16}s`;
}

// 🎨 Допоміжна функція для змін кольорів
function shadeColor(color, percent) {
  const num = parseInt(color.replace("#", ""), 16);
  const amt = Math.round(2.55 * percent);
  const R = Math.max(0, Math.min(255, (num >> 16) + amt));
  const G = Math.max(0, Math.min(255, ((num >> 8) & 0x00ff) + amt));
  const B = Math.max(0, Math.min(255, (num & 0x0000ff) + amt));
  return `#${(0x1000000 + R * 0x10000 + G * 0x100 + B).toString(16).slice(1)}`;
}

// 🎨 Функція для скидання кольорів до стандартних
function resetTrackColors() {
  const root = document.documentElement;
  root.style.removeProperty("--track-primary");
  root.style.removeProperty("--track-secondary");
  root.style.removeProperty("--track-accent");
  root.style.removeProperty("--track-primary-dark");
  root.style.removeProperty("--track-primary-light");
  root.style.removeProperty("--bg-main-gradient");
  root.style.removeProperty("--hero-bg");
  root.style.removeProperty("--hero-glow");
  root.style.removeProperty("--shooting-color");
  root.style.removeProperty("--line-glow");
  root.style.removeProperty("--orb-inner");
  root.style.removeProperty("--nebula-a");
  root.style.removeProperty("--nebula-b");
  root.style.removeProperty("--dust-color");
}

const colorCache = new Map();
let pendingColorFrame = null;
let lastAppliedCoverUrl = "";

function getCachedColors(imageUrl) {
  if (!imageUrl) return Promise.resolve(null);

  const cached = colorCache.get(imageUrl);
  if (cached) return cached;

  const promise = extractColorsFromImage(imageUrl)
    .then((colors) => {
      colorCache.set(imageUrl, colors);
      return colors;
    })
    .catch(() => {
      const fallback = {
        primary: "#d529a4",
        secondary: "#ff4b99",
        accent: "#ffc9ea",
        palette: [],
      };
      colorCache.set(imageUrl, fallback);
      return fallback;
    });

  colorCache.set(imageUrl, promise);
  return promise;
}

function queueTrackColors(imageUrl, options = {}) {
  if (!imageUrl) return;
  if (!options.force && lastAppliedCoverUrl === imageUrl) return;

  if (pendingColorFrame) cancelAnimationFrame(pendingColorFrame);
  pendingColorFrame = requestAnimationFrame(() => {
    getCachedColors(imageUrl).then((colors) => {
      if (!colors) return;
      lastAppliedCoverUrl = imageUrl;
      applyTrackColors(
        colors.primary,
        colors.secondary,
        colors.accent,
        imageUrl,
        colors.palette || [],
      );
    });
  });
}

document.addEventListener("DOMContentLoaded", function () {
  const root = document.documentElement;
  const toggle = document.getElementById("themeToggle");
  const storedTheme = localStorage.getItem("spicetify-theme");

  function detectTimeTheme() {
    const hour = new Date().getHours();
    if (hour >= 6 && hour < 16) return "light";
    if (hour >= 16 && hour < 22) return "dark";
    return "night";
  }

  function applyTheme(theme) {
    root.dataset.theme = theme;
    localStorage.setItem("spicetify-theme", theme);
    if (toggle) {
      toggle.textContent = theme.toUpperCase();
    }
  }

  applyTheme(storedTheme || detectTimeTheme());
  randomizeDecorationTimings();

  if (toggle) {
    toggle.addEventListener("click", function () {
      const current = root.dataset.theme;
      const next =
        current === "light" ? "dark" : current === "dark" ? "night" : "light";
      applyTheme(next);
    });
  }

  const scoreInput = document.getElementById("id_score");
  const scoreValue = document.getElementById("ratingValue");
  const ratingRing = document.getElementById("ratingRing");
  if (scoreInput && scoreValue && ratingRing) {
    const clampScore = (value) =>
      Math.max(0, Math.min(100, Number(Math.round(value))));
    const updateScoreUI = (value) => {
      const score = clampScore(value);
      scoreInput.value = score;
      scoreValue.textContent = score;
      ratingRing.style.setProperty("--score", score);
      ratingRing.setAttribute("aria-valuenow", score);
    };

    const getScoreFromPointer = (event) => {
      const rect = ratingRing.getBoundingClientRect();
      const cx = rect.left + rect.width / 2;
      const cy = rect.top + rect.height / 2;
      const dx = event.clientX - cx;
      const dy = event.clientY - cy;
      let angle = Math.atan2(dy, dx) + Math.PI / 2;
      if (angle < 0) angle += Math.PI * 2;
      const score = Math.round((angle / (Math.PI * 2)) * 100);
      return score;
    };

    updateScoreUI(scoreInput.value || 0);

    let draggingRating = false;

    ratingRing.addEventListener("pointerdown", (event) => {
      event.preventDefault();
      ratingRing.setPointerCapture(event.pointerId);
      draggingRating = true;
      updateScoreUI(getScoreFromPointer(event));
    });

    ratingRing.addEventListener("pointermove", (event) => {
      if (!draggingRating) return;
      updateScoreUI(getScoreFromPointer(event));
    });

    ratingRing.addEventListener("pointerup", (event) => {
      draggingRating = false;
      ratingRing.releasePointerCapture(event.pointerId);
    });

    ratingRing.addEventListener("pointercancel", () => {
      draggingRating = false;
    });

    ratingRing.addEventListener("wheel", (event) => {
      event.preventDefault();
      const delta = event.deltaY > 0 ? -2 : 2;
      updateScoreUI(Number(scoreInput.value) + delta);
    });

    ratingRing.addEventListener("keydown", (event) => {
      let nextScore = Number(scoreInput.value);
      if (event.key === "ArrowUp" || event.key === "ArrowRight") {
        nextScore += 2;
      } else if (event.key === "ArrowDown" || event.key === "ArrowLeft") {
        nextScore -= 2;
      } else if (event.key === "Home") {
        nextScore = 0;
      } else if (event.key === "End") {
        nextScore = 100;
      } else {
        return;
      }
      event.preventDefault();
      updateScoreUI(nextScore);
    });

    scoreInput.addEventListener("input", () => {
      updateScoreUI(scoreInput.value);
    });
  }

  const detailAudio = document.getElementById("detailAudio");
  const detailPlayer = document.querySelector("[data-audio-player]");
  if (detailAudio && detailPlayer) {
    // 🎨 Витягування і застосування кольорів з обкладинки
    const trackCover = document.querySelector(".track-cover");
    if (trackCover) {
      const backgroundImage = getComputedStyle(trackCover).backgroundImage;
      const imageUrl = backgroundImage.match(/url\(['"]?(.*?)['"]?\)/)?.[1];
      if (imageUrl) {
        extractColorsFromImage(imageUrl).then((colors) => {
          applyTrackColors(
            colors.primary,
            colors.secondary,
            colors.accent,
            imageUrl,
          );
        });
      }
    }

    const playButton = detailPlayer.querySelector("[data-audio-action='play']");
    const currentTimeNode = detailPlayer.querySelector("[data-audio-current]");
    const totalTimeNode = detailPlayer.querySelector("[data-audio-total]");
    const progressNode = detailPlayer.querySelector("[data-audio-progress]");
    const seekNode = detailPlayer.querySelector("[data-audio-seek]");
    const volumeNode = detailPlayer.querySelector("[data-audio-volume]");
    const highlightForm = detailPlayer.querySelector("[data-highlight-form]");
    const hiddenTimestamp = highlightForm
      ? highlightForm.querySelector("#id_timestamp")
      : null;
    const reelLeft = detailPlayer.querySelector("[data-reel-left]");
    const reelRight = detailPlayer.querySelector("[data-reel-right]");
    const tapeRibbon = detailPlayer.querySelector("[data-tape-ribbon]");
    const ledMeter = detailPlayer.querySelector("[data-led-meter]");
    const ledBars = ledMeter
      ? Array.from(ledMeter.querySelectorAll("span"))
      : [];
    const cassetteWaveBars = Array.from(
      detailPlayer.querySelectorAll("[data-cassette-wave] i"),
    );
    let ledAnimation = null;

    const formatTime = (seconds) => {
      if (!Number.isFinite(seconds)) return "0:00";
      const minutes = Math.floor(seconds / 60);
      const secs = Math.floor(seconds % 60);
      return `${minutes}:${String(secs).padStart(2, "0")}`;
    };

    playButton?.addEventListener("click", function () {
      if (detailAudio.paused) {
        detailAudio.play();
        playButton.textContent = "PAUSE";
        reelLeft?.classList.add("is-playing");
        reelRight?.classList.add("is-playing");
      } else {
        detailAudio.pause();
        playButton.textContent = "PLAY";
        reelLeft?.classList.remove("is-playing");
        reelRight?.classList.remove("is-playing");
      }
    });

    detailAudio.addEventListener("loadedmetadata", function () {
      totalTimeNode.textContent = formatTime(detailAudio.duration);
    });

    detailAudio.addEventListener("timeupdate", function () {
      currentTimeNode.textContent = formatTime(detailAudio.currentTime);
      if (detailAudio.duration > 0) {
        const ratio = detailAudio.currentTime / detailAudio.duration;
        progressNode.style.width = `${ratio * 100}%`;
        const leftSize = 56 - ratio * 20;
        const rightSize = 36 + ratio * 20;
        if (reelLeft)
          reelLeft.style.boxShadow = `inset 0 0 0 ${Math.max(leftSize, 16)}px rgba(27,27,30,0.26)`;
        if (reelRight)
          reelRight.style.boxShadow = `inset 0 0 0 ${Math.max(rightSize, 16)}px rgba(27,27,30,0.26)`;
        if (tapeRibbon) tapeRibbon.style.opacity = `${0.85 - ratio * 0.25}`;
      }
      if (hiddenTimestamp) {
        hiddenTimestamp.value = formatTime(detailAudio.currentTime);
      }
    });

    // Функція для перематування аудіо
    const seek = (event) => {
      const rect = seekNode.getBoundingClientRect();
      const clientX = event.touches ? event.touches[0].clientX : event.clientX;
      const ratio = (clientX - rect.left) / rect.width;
      if (detailAudio.duration > 0) {
        detailAudio.currentTime =
          detailAudio.duration * Math.max(0, Math.min(1, ratio));
      }
    };

    // Клік на прогресбарі (одиничний клік)
    seekNode?.addEventListener("click", seek);

    // Перетягування по прогресбарі (mousedown + mousemove + mouseup)
    let isDragging = false;
    seekNode?.addEventListener("mousedown", function () {
      isDragging = true;
    });
    document.addEventListener("mousemove", function (event) {
      if (isDragging && seekNode) {
        seek(event);
      }
    });
    document.addEventListener("mouseup", function () {
      isDragging = false;
    });

    // Сенсорне управління (touchstart + touchmove + touchend)
    seekNode?.addEventListener("touchstart", function () {
      isDragging = true;
    });
    document.addEventListener("touchmove", function (event) {
      if (isDragging && seekNode) {
        seek(event);
      }
    });
    document.addEventListener("touchend", function () {
      isDragging = false;
    });

    volumeNode?.addEventListener("input", function () {
      detailAudio.volume = Number(volumeNode.value);
    });

    detailAudio.addEventListener("play", function () {
      reelLeft?.classList.add("is-playing");
      reelRight?.classList.add("is-playing");
    });

    detailAudio.addEventListener("pause", function () {
      reelLeft?.classList.remove("is-playing");
      reelRight?.classList.remove("is-playing");
    });

    detailAudio.addEventListener("ended", function () {
      reelLeft?.classList.remove("is-playing");
      reelRight?.classList.remove("is-playing");
      playButton.textContent = "PLAY";
    });

    if (ledBars.length || cassetteWaveBars.length) {
      const paintLed = () => {
        const energy = detailAudio.paused
          ? 0
          : Math.min(1, detailAudio.volume * 0.55 + Math.random() * 0.55);
        const activeCount = Math.floor(energy * ledBars.length);
        ledBars.forEach((bar, index) => {
          bar.classList.remove("active-low", "active-mid", "active-high");
          if (index < activeCount) {
            if (index < 9) bar.classList.add("active-low");
            else if (index < 13) bar.classList.add("active-mid");
            else bar.classList.add("active-high");
          }
        });

        cassetteWaveBars.forEach((bar) => {
          if (detailAudio.paused) {
            bar.style.height = "12%";
            bar.classList.remove("active");
            return;
          }
          const local = Math.max(
            8,
            Math.min(95, Math.round(Math.random() * 70 + energy * 35)),
          );
          bar.style.height = `${local}%`;
          bar.classList.add("active");
        });

        ledAnimation = requestAnimationFrame(paintLed);
      };
      ledAnimation = requestAnimationFrame(paintLed);
      window.addEventListener("beforeunload", () => {
        if (ledAnimation) cancelAnimationFrame(ledAnimation);
      });
    }
  }

  const dataNode = document.getElementById("trackData");
  const homeAudio = document.getElementById("homeAudio");
  if (!dataNode || !homeAudio) return;

  let tracks = [];
  try {
    tracks = JSON.parse(dataNode.textContent);
  } catch {
    tracks = [];
  }
  if (!tracks.length) return;

  const titleNode = document.getElementById("trackerTitle");
  const artistNode = document.getElementById("trackerArtist");
  const genreNode = document.getElementById("trackerGenre");
  const coverNode = document.getElementById("trackerCover");
  const nowPlayingCover = document.getElementById("nowPlayingCover");
  const nowPlayingTitle = document.getElementById("nowPlayingTitle");
  const nowPlayingArtist = document.getElementById("nowPlayingArtist");
  const nowPlayingLink = document.getElementById("nowPlayingLink");
  const playPause = document.getElementById("playPause");
  const prevTrack = document.getElementById("prevTrack");
  const nextTrack = document.getElementById("nextTrack");
  const modeMusic = document.getElementById("modeMusic");
  const modeSynth = document.getElementById("modeSynth");
  const timeCurrent = document.getElementById("timeCurrent");
  const timeTotal = document.getElementById("timeTotal");
  const progressFill = document.getElementById("progressFill");
  const trackRows = document.querySelectorAll("[data-track-index]");

  let index = 0;
  const fmt = (seconds) => {
    if (!Number.isFinite(seconds)) return "0:00";
    const minutes = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${minutes}:${String(secs).padStart(2, "0")}`;
  };

  function renderTrack() {
    const track = tracks[index];
    titleNode.textContent = track.title;
    artistNode.textContent = track.artist;
    genreNode.textContent = (track.genre || "No genre").toUpperCase();
    if (track.cover) {
      coverNode.style.backgroundImage = `url('${track.cover}')`;
      queueTrackColors(track.cover, { force: true });
    }
    if (track.cover && nowPlayingCover)
      nowPlayingCover.style.backgroundImage = `url('${track.cover}')`;
    if (nowPlayingTitle) nowPlayingTitle.textContent = track.title;
    if (nowPlayingArtist) nowPlayingArtist.textContent = track.artist;
    if (nowPlayingLink && track.url) nowPlayingLink.href = track.url;
    homeAudio.src = track.audio;
    homeAudio.load();
    playPause.textContent = "PLAY";
    progressFill.style.width = "0%";
    timeCurrent.textContent = "0:00";
  }

  playPause?.addEventListener("click", function () {
    if (homeAudio.paused) {
      homeAudio.play();
      playPause.textContent = "PAUSE";
    } else {
      homeAudio.pause();
      playPause.textContent = "PLAY";
    }
  });

  prevTrack?.addEventListener("click", function () {
    index = (index - 1 + tracks.length) % tracks.length;
    renderTrack();
    homeAudio.play();
    playPause.textContent = "PAUSE";
  });

  nextTrack?.addEventListener("click", function () {
    index = (index + 1) % tracks.length;
    renderTrack();
    homeAudio.play();
    playPause.textContent = "PAUSE";
  });

  modeMusic?.addEventListener("click", function () {
    modeMusic.classList.add("mode-btn--active");
    modeSynth.classList.remove("mode-btn--active");
    homeAudio.muted = false;
  });

  modeSynth?.addEventListener("click", function () {
    modeSynth.classList.add("mode-btn--active");
    modeMusic.classList.remove("mode-btn--active");
    homeAudio.muted = true;
  });

  homeAudio.addEventListener("timeupdate", function () {
    timeCurrent.textContent = fmt(homeAudio.currentTime);
    if (homeAudio.duration > 0) {
      progressFill.style.width = `${(homeAudio.currentTime / homeAudio.duration) * 100}%`;
    }
  });

  homeAudio.addEventListener("loadedmetadata", function () {
    timeTotal.textContent = fmt(homeAudio.duration);
  });

  homeAudio.addEventListener("ended", function () {
    nextTrack?.click();
  });

  function restoreActiveTrackColors() {
    const activeTrack = tracks[index];
    if (activeTrack && activeTrack.cover) {
      queueTrackColors(activeTrack.cover, { force: true });
    }
  }

  trackRows.forEach((node) => {
    // Ефект наведення - показуємо попередній перегляд кольорів
    node.addEventListener("mouseenter", function () {
      const track = tracks[Number(node.getAttribute("data-track-index"))];
      if (track && track.cover) {
        queueTrackColors(track.cover);
      }
    });

    node.addEventListener("mouseleave", function () {
      restoreActiveTrackColors();
    });

    // Клік на пісню
    node.addEventListener("click", function () {
      const picked = Number(node.getAttribute("data-track-index"));
      if (Number.isFinite(picked)) {
        index = picked;
        renderTrack();
        homeAudio.play();
        playPause.textContent = "PAUSE";
      }
    });
  });

  // Скидання кольорів при переході на іншу сторінку
  window.addEventListener("beforeunload", resetTrackColors);
});
