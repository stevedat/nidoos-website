(function () {
  "use strict";

  const LATEST_JSON_URL = "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/latest.json";

  const state = {
    arch: "amd64",
    releaseId: "v0.2.1",
    version: "0.2.1",
    ubuntuVersion: "26.04",
    checksumsUrl: "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/SHA256SUMS.txt",
    manifestUrl: "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/release-manifest.json",
    artifacts: {
      amd64: {
        url: "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-amd64.iso",
        sizeBytes: 5637007360,
        sha256: "0fc91cbfbd7305d29fb2905239d01cad6c73226af3b3124e93ba283c1bf2aed5",
        pkgManifestUrl: "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-amd64.manifest",
      },
      arm64: {
        url: "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-arm64.iso",
        sizeBytes: 3760787456,
        sha256: "e6bd9d59e65cdc18527332b039cabd8f47b551cfc5301687c65094f0508638cc",
        pkgManifestUrl: "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-arm64.manifest",
      },
    },
  };

  function resolveMediaLang() {
    const raw = (document.body.getAttribute("data-media-lang") || document.documentElement.lang || "en").toLowerCase();
    return raw === "vi" ? "vi" : "en";
  }

  function prefersReducedMotion() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function formatGiB(bytes) {
    return bytes ? (bytes / 1024 ** 3).toFixed(2) + " GiB" : "";
  }

  function renderDownloadState() {
    const art = state.artifacts[state.arch] || state.artifacts.amd64;
    const dl = document.querySelector("[data-primary-download]");
    const sizeEl = document.querySelector("[data-primary-size]");
    const shaEl = document.querySelector("[data-active-sha]");
    const copyShaBtn = document.querySelector("[data-copy-active-sha]");
    const pkgMfLink = document.querySelector("[data-active-pkg-manifest]");

    document.querySelectorAll("[data-release-version]").forEach((el) => {
      el.textContent = state.version;
    });
    document.querySelectorAll("[data-checksums-link]").forEach((el) => {
      el.setAttribute("href", state.checksumsUrl);
    });
    document.querySelectorAll("[data-release-manifest-link]").forEach((el) => {
      el.setAttribute("href", state.manifestUrl);
    });

    if (dl && art.url) dl.setAttribute("href", art.url);
    if (sizeEl && art.sizeBytes) sizeEl.textContent = formatGiB(art.sizeBytes);
    if (shaEl && art.sha256) shaEl.textContent = art.sha256;
    if (copyShaBtn && art.sha256) copyShaBtn.setAttribute("data-copy-value", art.sha256);

    if (pkgMfLink) {
      if (art.pkgManifestUrl) {
        pkgMfLink.setAttribute("href", art.pkgManifestUrl);
        pkgMfLink.removeAttribute("hidden");
      } else {
        pkgMfLink.setAttribute("hidden", "");
      }
    }
  }

  function normalizeQuery(raw) {
    return String(raw || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/đ/g, "d")
      .trim();
  }

  function setActiveArch(arch) {
    state.arch = arch === "arm64" ? "arm64" : "amd64";
    document.querySelectorAll(".arch-btn[data-arch]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-arch") === state.arch));
    });
    renderDownloadState();
  }

  function initArchSwitch() {
    document.querySelectorAll(".arch-btn[data-arch]").forEach((btn) => {
      btn.addEventListener("click", () => {
        setActiveArch(btn.getAttribute("data-arch") || "amd64");
        const hintEl = document.querySelector("[data-selected-hint]");
        if (hintEl && hintEl.hasAttribute("data-default-hint")) {
          hintEl.textContent = hintEl.getAttribute("data-default-hint") || "";
          hintEl.classList.remove("is-active");
        }
        document.querySelectorAll("[data-hw-row].is-selected").forEach((r) => r.classList.remove("is-selected"));
        document.querySelectorAll("[data-select-device]").forEach((sb) => {
          sb.textContent = sb.getAttribute("data-default-label") || sb.textContent;
          sb.setAttribute("aria-pressed", "false");
        });
      });
    });
  }

  function initHardwareMatrix() {
    const matrix = document.querySelector("[data-hw-matrix]");
    if (!matrix) return;

    const filterBtns = Array.from(matrix.querySelectorAll("[data-hw-filter]"));
    const searchInput = matrix.querySelector("[data-hw-search]");
    const rows = Array.from(matrix.querySelectorAll("[data-hw-row]"));
    const emptyEl = matrix.querySelector("[data-hw-empty]");
    const hintEl = document.querySelector("[data-selected-hint]");
    const downloadSection = document.getElementById("get-iso");

    let activeCat = matrix.getAttribute("data-default-cat") || "laptop";

    function applyFilters() {
      const q = normalizeQuery(searchInput ? searchInput.value : "");
      let visibleCount = 0;
      rows.forEach((row) => {
        const cats = (row.getAttribute("data-categories") || "").split(/\s+/).filter(Boolean);
        const hay = row.getAttribute("data-search-haystack") || "";
        // When typing a search query, search across ALL devices effortlessly
        const show = q ? hay.includes(q) : cats.includes(activeCat);
        row.hidden = !show;
        if (!show) row.open = false;
        if (show) visibleCount += 1;
      });
      if (emptyEl) emptyEl.hidden = visibleCount > 0;
    }

    function setCategory(cat) {
      activeCat = filterBtns.some((b) => b.getAttribute("data-hw-filter") === cat)
        ? cat
        : matrix.getAttribute("data-default-cat") || "laptop";
      filterBtns.forEach((b) => {
        b.setAttribute("aria-pressed", String(b.getAttribute("data-hw-filter") === activeCat));
      });
      if (searchInput && searchInput.value) searchInput.value = "";
      applyFilters();
    }

    function selectRow(row) {
      if (!row) return;
      const btn = row.querySelector("[data-select-device]");
      const arch = row.getAttribute("data-arch") || "amd64";
      setActiveArch(arch);

      rows.forEach((r) => r.classList.toggle("is-selected", r === row));
      matrix.querySelectorAll("[data-select-device]").forEach((sb) => {
        const isThis = sb === btn;
        sb.textContent = isThis
          ? sb.getAttribute("data-selected-label") || sb.textContent
          : sb.getAttribute("data-default-label") || sb.textContent;
        sb.setAttribute("aria-pressed", String(isThis));
      });

      if (hintEl) {
        const tpl = hintEl.getAttribute("data-hint-template") || "";
        const name = row.getAttribute("data-device-name") || "";
        const method = row.getAttribute("data-method-label") || "";
        if (tpl) {
          hintEl.textContent = tpl
            .replace("{device}", name)
            .replace("{arch}", arch)
            .replace("{method}", method);
          hintEl.classList.add("is-active");
        }
      }

      if (downloadSection) {
        downloadSection.scrollIntoView({
          behavior: prefersReducedMotion() ? "auto" : "smooth",
          block: "start",
        });
      }
    }

    filterBtns.forEach((btn) => {
      btn.addEventListener("click", () => setCategory(btn.getAttribute("data-hw-filter") || activeCat));
    });

    if (searchInput) {
      searchInput.addEventListener("input", applyFilters);
    }

    // Single-focus calm accordion: opening one device gently closes others
    rows.forEach((row) => {
      row.addEventListener("toggle", () => {
        if (!row.open) return;
        rows.forEach((other) => {
          if (other !== row && other.open) other.open = false;
        });
      });
    });

    matrix.querySelectorAll("[data-select-device]").forEach((btn) => {
      btn.addEventListener("click", (evt) => {
        evt.stopPropagation();
        selectRow(btn.closest("[data-hw-row]"));
      });
    });

    try {
      const params = new URLSearchParams(window.location.search);
      const qCat = params.get("cat");
      const qArch = params.get("arch");
      if (qCat) setCategory(qCat);
      if (qArch === "amd64" || qArch === "arm64") setActiveArch(qArch);
    } catch {
      // Ignore malformed query
    }
  }

  function initThemeToggle() {
    const root = document.documentElement;
    const btn = document.querySelector("[data-theme-toggle]");
    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (!btn) return;

    const saved = window.localStorage.getItem("nidoos-theme");
    if (saved === "light" || saved === "dark") {
      root.setAttribute("data-theme", saved);
    }

    function syncThemeChrome() {
      const isDark = root.getAttribute("data-theme") === "dark";
      btn.setAttribute("aria-pressed", String(isDark));
      if (metaTheme) metaTheme.setAttribute("content", isDark ? "#0D1211" : "#F6F7F5");
      const moon = btn.querySelector("[data-icon-moon]");
      const sun = btn.querySelector("[data-icon-sun]");
      if (moon && sun) {
        moon.hidden = isDark;
        sun.hidden = !isDark;
      }
    }

    syncThemeChrome();
    btn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      window.localStorage.setItem("nidoos-theme", next);
      syncThemeChrome();
    });
  }

  function initLangMenu() {
    const menu = document.querySelector("[data-lang-menu]");
    if (!menu) return;

    document.addEventListener("click", (evt) => {
      if (menu.open && !menu.contains(evt.target)) menu.open = false;
    });

    document.addEventListener("keydown", (evt) => {
      if (evt.key === "Escape" && menu.open) menu.open = false;
    });
  }

  const videoAvailabilityCache = new Map();

  function getVideoBase() {
    const attr = document.body.getAttribute("data-video-base");
    if (attr) return attr.replace(/\/$/, "");
    return `https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/web-media/v1/${resolveMediaLang()}`;
  }

  function updatePlaybackButton(stage, isPlaying) {
    const btn = stage.querySelector("[data-playback-toggle]");
    if (!btn) return;
    const pauseIcon = btn.querySelector("[data-icon-pause]");
    const playIcon = btn.querySelector("[data-icon-play]");
    if (pauseIcon && playIcon) {
      pauseIcon.hidden = !isPlaying;
      playIcon.hidden = isPlaying;
    }
    btn.classList.toggle("is-paused", !isPlaying);
    btn.setAttribute(
      "aria-label",
      isPlaying ? btn.getAttribute("data-pause-label") || "Pause" : btn.getAttribute("data-play-label") || "Play"
    );
  }

  function attachClipToStage(stage, clipName, posterUrl) {
    const video = stage.querySelector("video");
    const playbackBtn = stage.querySelector("[data-playback-toggle]");
    if (!video) return;

    video.pause();
    video.classList.remove("is-playing");
    video.setAttribute("poster", posterUrl);
    if (playbackBtn) playbackBtn.hidden = true;

    if (!clipName) return;

    const base = getVideoBase();
    const cacheKey = `${base}/${clipName}`;
    const reqId = (stage._clipReqId || 0) + 1;
    stage._clipReqId = reqId;
    if (videoAvailabilityCache.get(cacheKey) === false) return;

    video.innerHTML = "";
    const webm = document.createElement("source");
    webm.src = `${base}/${clipName}.webm`;
    webm.type = "video/webm";
    const mp4 = document.createElement("source");
    mp4.src = `${base}/${clipName}.mp4`;
    mp4.type = "video/mp4";
    video.appendChild(webm);
    video.appendChild(mp4);

    let settled = false;
    const onPlayable = () => {
      if (settled || stage._clipReqId !== reqId) return;
      settled = true;
      videoAvailabilityCache.set(cacheKey, true);
      const p = video.play();
      if (p && typeof p.then === "function") {
        p.then(() => {
          if (stage._clipReqId !== reqId) return;
          video.classList.add("is-playing");
          if (playbackBtn) {
            playbackBtn.hidden = false;
            updatePlaybackButton(stage, true);
          }
        }).catch(() => {
          video.classList.remove("is-playing");
        });
      } else {
        video.classList.add("is-playing");
        if (playbackBtn) {
          playbackBtn.hidden = false;
          updatePlaybackButton(stage, true);
        }
      }
    };

    const onUnavailable = () => {
      if (settled || stage._clipReqId !== reqId) return;
      settled = true;
      videoAvailabilityCache.set(cacheKey, false);
      video.classList.remove("is-playing");
      if (playbackBtn) playbackBtn.hidden = true;
    };

    video.addEventListener("canplay", onPlayable, { once: true });
    mp4.addEventListener("error", onUnavailable, { once: true });
    video.load();
  }

  function wirePlaybackToggle(stage) {
    const playbackBtn = stage.querySelector("[data-playback-toggle]");
    const video = stage.querySelector("video");
    if (!playbackBtn || !video) return;
    playbackBtn.addEventListener("click", () => {
      if (video.paused) {
        video.play().then(() => updatePlaybackButton(stage, true)).catch(() => {});
      } else {
        video.pause();
        updatePlaybackButton(stage, false);
      }
    });
  }

  function initMediaStages() {
    const mediaLang = resolveMediaLang();
    const shotBase = document.body.getAttribute("data-shot-base") || `/assets/screenshots/${mediaLang}`;

    const heroStage = document.querySelector('[data-media-stage="hero"]');
    if (heroStage) {
      wirePlaybackToggle(heroStage);
      const heroClip = heroStage.getAttribute("data-clip") || "hero";
      attachClipToStage(heroStage, heroClip, `${shotBase}/desktop.webp`);
    }

    const featureStage = document.querySelector('[data-media-stage="feature"]');
    const featurePoster = document.querySelector("[data-feature-poster]");
    const featureCaption = document.querySelector("[data-feature-caption]");
    const featureButtons = Array.from(document.querySelectorAll("[data-feature-btn]"));

    if (featureStage && featurePoster && featureButtons.length) {
      wirePlaybackToggle(featureStage);

      const activateFeature = (btn, loadVideo) => {
        const clip = btn.getAttribute("data-clip") || "";
        const posterName = btn.getAttribute("data-poster") || "desktop";
        const desc = btn.getAttribute("data-desc") || "";
        const alt = btn.getAttribute("data-alt") || "";
        const posterUrl = `${shotBase}/${posterName}.webp`;

        featureButtons.forEach((b) => {
          const active = b === btn;
          b.setAttribute("aria-selected", String(active));
          b.setAttribute("tabindex", active ? "0" : "-1");
        });

        featurePoster.setAttribute("src", posterUrl);
        if (alt) featurePoster.setAttribute("alt", alt);
        if (featureCaption && desc) featureCaption.textContent = desc;
        featureStage.setAttribute("data-clip", clip);

        if (loadVideo) {
          attachClipToStage(featureStage, clip, posterUrl);
        }
      };

      featureButtons.forEach((btn, idx) => {
        btn.addEventListener("click", () => activateFeature(btn, true));
        btn.addEventListener("keydown", (evt) => {
          if (evt.key !== "ArrowRight" && evt.key !== "ArrowLeft") return;
          evt.preventDefault();
          const nextIdx =
            evt.key === "ArrowRight"
              ? (idx + 1) % featureButtons.length
              : (idx - 1 + featureButtons.length) % featureButtons.length;
          featureButtons[nextIdx].focus();
          activateFeature(featureButtons[nextIdx], true);
        });
      });

      const activeBtn =
        document.querySelector('[data-feature-btn][aria-selected="true"]') || featureButtons[0];
      activateFeature(activeBtn, true);
    }
  }

  function initCopyButtons() {
    document.querySelectorAll("[data-copy-value]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const val = btn.getAttribute("data-copy-value") || "";
        const orig = btn.getAttribute("data-orig") || btn.textContent;
        btn.setAttribute("data-orig", orig);
        const done = btn.getAttribute("data-copied-label") || "Copied";
        try {
          await navigator.clipboard.writeText(val);
          btn.textContent = done;
          window.setTimeout(() => {
            btn.textContent = orig;
          }, 1600);
        } catch {
          // Clipboard unavailable
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initThemeToggle();
    initLangMenu();
    initArchSwitch();
    initHardwareMatrix();
    initMediaStages();
    initCopyButtons();
    renderDownloadState();

    if (!document.querySelector("[data-primary-download]")) return;

    fetch(LATEST_JSON_URL, { cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null))
      .then((ptr) => {
        if (!ptr || !ptr.artifacts) return;
        state.version = ptr.version || state.version;
        state.ubuntuVersion = ptr.ubuntu_version || state.ubuntuVersion;
        state.releaseId = ptr.release_id || state.releaseId;
        state.checksumsUrl = ptr.checksums_url || state.checksumsUrl;
        state.manifestUrl = ptr.manifest_url || state.manifestUrl;
        ["amd64", "arm64"].forEach((arch) => {
          const a = ptr.artifacts[arch];
          if (!a) return;
          state.artifacts[arch] = {
            url: a.url || state.artifacts[arch].url,
            sizeBytes: a.size_bytes || state.artifacts[arch].sizeBytes,
            sha256: a.sha256 || state.artifacts[arch].sha256,
            pkgManifestUrl: a.package_manifest_url || state.artifacts[arch].pkgManifestUrl,
          };
        });
        renderDownloadState();
      })
      .catch(() => {
        // Fallback baked metadata stays valid
      });
  });
})();
