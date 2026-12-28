(function () {
  "use strict";

  const LATEST_JSON_URL = "https://downloads.nido-holdings.com/latest.json";

  const state = {
    arch: "amd64",
    releaseId: "v1.0.1",
    version: "1.0.1",
    ubuntuVersion: "26.04",
    checksumsUrl: "https://downloads.nido-holdings.com/releases/v1.0.1/SHA256SUMS.txt",
    manifestUrl: "https://downloads.nido-holdings.com/releases/v1.0.1/release-manifest.json",
    artifacts: {
      amd64: {
        url: "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-amd64.iso",
        sizeBytes: 4706732032,
        sha256: "52d087209487a5539fdb7ca3c03e6585a1fe8ceccd1ba5ce83afe5cdb87ed2a8",
        pkgManifestUrl: "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-amd64.manifest",
      },
      arm64: {
        url: "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-arm64.iso",
        sizeBytes: 3091099648,
        sha256: "594db76c8e54642fe69a7b252b9ee8ee988a8c4bf4a1e7d92feb152bae3b312d",
        pkgManifestUrl: "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-arm64.manifest",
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
    const art = state.artifacts[state.arch] || null;
    const isAvailable = Boolean(art && art.url);
    const dl = document.querySelector("[data-primary-download]");
    const dlMeta = document.querySelector("[data-dl-meta]");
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

    if (dl) {
      if (isAvailable) {
        dl.setAttribute("href", art.url);
        dl.removeAttribute("aria-disabled");
        dl.removeAttribute("tabindex");
        dl.classList.remove("is-disabled");
        if (dl.hasAttribute("data-available-label")) {
          dl.textContent = dl.getAttribute("data-available-label") || "";
        }
      } else {
        dl.removeAttribute("href");
        dl.setAttribute("aria-disabled", "true");
        dl.setAttribute("tabindex", "-1");
        dl.classList.add("is-disabled");
        if (dl.hasAttribute("data-coming-soon-label")) {
          dl.textContent = dl.getAttribute("data-coming-soon-label") || "";
        }
      }
    }

    if (dlMeta) {
      if (isAvailable) {
        const sizeLabel = art.sizeBytes ? formatGiB(art.sizeBytes) : "";
        dlMeta.textContent = sizeLabel ? `NidoOS ${state.version} · ${sizeLabel}` : `NidoOS ${state.version}`;
      } else {
        dlMeta.textContent = dlMeta.getAttribute("data-coming-soon-meta") || "";
      }
    }

    if (shaEl) shaEl.textContent = isAvailable && art.sha256 ? art.sha256 : "—";
    if (copyShaBtn) {
      if (isAvailable && art.sha256) {
        copyShaBtn.setAttribute("data-copy-value", art.sha256);
        copyShaBtn.disabled = false;
      } else {
        copyShaBtn.setAttribute("data-copy-value", "");
        copyShaBtn.disabled = true;
      }
    }

    if (pkgMfLink) {
      if (isAvailable && art.pkgManifestUrl) {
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

  function setActiveArch(arch, preferredPresetId) {
    state.arch = arch === "arm64" ? "arm64" : "amd64";
    const presetBtns = Array.from(document.querySelectorAll("[data-device-preset]"));
    if (presetBtns.length) {
      let chosen = null;
      if (preferredPresetId) {
        chosen = presetBtns.find((b) => b.getAttribute("data-device-preset") === preferredPresetId) || null;
      }
      if (!chosen) {
        chosen = presetBtns.find((b) => b.getAttribute("data-arch") === state.arch) || presetBtns[0];
      }
      presetBtns.forEach((b) => {
        b.setAttribute("aria-pressed", String(b === chosen));
      });
      const hintEl = document.querySelector("[data-selected-hint]");
      if (hintEl && chosen && chosen.hasAttribute("data-hint")) {
        hintEl.textContent = chosen.getAttribute("data-hint") || "";
        hintEl.classList.remove("is-active");
      }
    } else {
      document.querySelectorAll(".arch-btn[data-arch]").forEach((b) => {
        b.setAttribute("aria-pressed", String(b.getAttribute("data-arch") === state.arch));
      });
    }
    renderDownloadState();
  }

  function initArchSwitch() {
    document.querySelectorAll(".arch-btn[data-arch]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const presetId = btn.getAttribute("data-device-preset") || "";
        setActiveArch(btn.getAttribute("data-arch") || "amd64", presetId);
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
      const cats = (row.getAttribute("data-categories") || "").split(/\s+/).filter(Boolean);
      const mappedPreset =
        arch === "arm64"
          ? "apple-silicon"
          : cats.includes("macbook")
            ? "intel-mac"
            : "windows-pc";
      setActiveArch(arch, mappedPreset);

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
      const techDrawer = document.querySelector("[data-tech-drawer]");
      if (qCat) {
        setCategory(qCat);
        if (techDrawer) techDrawer.open = true;
      }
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
        moon.toggleAttribute("hidden", isDark);
        sun.toggleAttribute("hidden", !isDark);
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
    return `https://downloads.nido-holdings.com/web-media/v2/${resolveMediaLang()}`;
  }

  function updatePlaybackButton(stage, isPlaying) {
    const btn = stage.querySelector("[data-playback-toggle]");
    if (!btn) return;
    const pauseIcon = btn.querySelector("[data-icon-pause]");
    const playIcon = btn.querySelector("[data-icon-play]");
    if (pauseIcon && playIcon) {
      pauseIcon.toggleAttribute("hidden", !isPlaying);
      playIcon.toggleAttribute("hidden", isPlaying);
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

    const reqId = (stage._clipReqId || 0) + 1;
    stage._clipReqId = reqId;

    video.pause();
    video.classList.remove("is-playing");
    video.setAttribute("poster", posterUrl);
    if (playbackBtn) playbackBtn.hidden = true;

    if (!clipName) {
      video.innerHTML = "";
      video.removeAttribute("src");
      video.load();
      return;
    }

    const base = getVideoBase();
    const cacheKey = `${base}/${clipName}`;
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

      // Sliding active capsule indicator (works on both desktop row & mobile 2x2 grid)
      const dock = document.querySelector(".capsule-dock");
      let indicator = null;
      if (dock) {
        indicator = document.createElement("span");
        indicator.className = "capsule-indicator";
        indicator.setAttribute("aria-hidden", "true");
        dock.insertBefore(indicator, dock.firstChild);
        dock.classList.add("has-indicator");
      }

      const syncIndicator = (targetBtn, instant) => {
        if (!indicator || !targetBtn) return;
        const prevTrans = indicator.style.transition;
        if (instant) indicator.style.transition = "none";
        indicator.style.width = `${targetBtn.offsetWidth}px`;
        indicator.style.height = `${targetBtn.offsetHeight}px`;
        indicator.style.transform = `translate3d(${targetBtn.offsetLeft}px, ${targetBtn.offsetTop}px, 0)`;
        if (instant) {
          void indicator.offsetWidth;
          indicator.style.transition = prevTrans;
        }
        indicator.classList.add("is-ready");
      };

      // Preload remaining screenshots cleanly during browser idle time for zero-flash switches
      const idlePreload = () => {
        featureButtons.forEach((b) => {
          const pName = b.getAttribute("data-poster");
          if (!pName) return;
          const img = new Image();
          img.decoding = "async";
          img.src = `${shotBase}/${pName}.webp`;
        });
      };
      if (typeof window.requestIdleCallback === "function") {
        window.requestIdleCallback(idlePreload, { timeout: 1500 });
      } else {
        window.setTimeout(idlePreload, 400);
      }

      let posterReqId = 0;
      const swapPosterSmooth = (posterUrl, alt) => {
        const currentSrc = featurePoster.getAttribute("src") || "";
        if (currentSrc === posterUrl) {
          if (alt) featurePoster.setAttribute("alt", alt);
          return;
        }
        if (prefersReducedMotion()) {
          featurePoster.setAttribute("src", posterUrl);
          if (alt) featurePoster.setAttribute("alt", alt);
          return;
        }
        const myReq = ++posterReqId;
        const pre = new Image();
        pre.decoding = "async";
        pre.src = posterUrl;
        const applySwap = () => {
          if (myReq !== posterReqId) return;
          const ghost = featurePoster.cloneNode(false);
          ghost.removeAttribute("data-feature-poster");
          ghost.removeAttribute("fetchpriority");
          ghost.setAttribute("aria-hidden", "true");
          ghost.className = "stage-poster-ghost";
          featureStage.appendChild(ghost);

          featurePoster.classList.add("is-entering");
          featurePoster.setAttribute("src", posterUrl);
          if (alt) featurePoster.setAttribute("alt", alt);

          window.requestAnimationFrame(() => {
            window.requestAnimationFrame(() => {
              featurePoster.classList.remove("is-entering");
              ghost.classList.add("is-fading");
            });
          });
          window.setTimeout(() => ghost.remove(), 340);
        };
        if (typeof pre.decode === "function") {
          pre.decode().then(applySwap).catch(applySwap);
        } else {
          pre.addEventListener("load", applySwap, { once: true });
          pre.addEventListener("error", applySwap, { once: true });
        }
      };

      let captionTimer = 0;
      const swapCaptionSmooth = (desc) => {
        if (!featureCaption || !desc || featureCaption.textContent === desc) return;
        if (prefersReducedMotion()) {
          featureCaption.textContent = desc;
          return;
        }
        window.clearTimeout(captionTimer);
        featureCaption.classList.add("is-swapping");
        captionTimer = window.setTimeout(() => {
          featureCaption.textContent = desc;
          featureCaption.classList.remove("is-swapping");
        }, 140);
      };

      const activateFeature = (btn, loadVideo, instantIndicator) => {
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

        syncIndicator(btn, Boolean(instantIndicator));
        swapPosterSmooth(posterUrl, alt);
        swapCaptionSmooth(desc);
        featureStage.setAttribute("data-clip", clip);

        if (loadVideo) {
          attachClipToStage(featureStage, clip, posterUrl);
        }
      };

      featureButtons.forEach((btn, idx) => {
        btn.addEventListener("click", () => activateFeature(btn, true, false));
        btn.addEventListener("keydown", (evt) => {
          if (evt.key !== "ArrowRight" && evt.key !== "ArrowLeft") return;
          evt.preventDefault();
          const nextIdx =
            evt.key === "ArrowRight"
              ? (idx + 1) % featureButtons.length
              : (idx - 1 + featureButtons.length) % featureButtons.length;
          featureButtons[nextIdx].focus();
          activateFeature(featureButtons[nextIdx], true, false);
        });
      });

      const activeBtn =
        document.querySelector('[data-feature-btn][aria-selected="true"]') || featureButtons[0];
      activateFeature(activeBtn, true, true);

      const resync = () => {
        const cur = document.querySelector('[data-feature-btn][aria-selected="true"]') || featureButtons[0];
        syncIndicator(cur, true);
      };
      window.addEventListener("resize", resync, { passive: true });
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(resync).catch(() => {});
      }
      if (dock && typeof window.ResizeObserver === "function") {
        const ro = new ResizeObserver(resync);
        ro.observe(dock);
      }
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

  function initCalmChromeAndMotion() {
    const nav = document.querySelector(".nav");
    const heroSection = document.querySelector(".hero");
    const heroStage = document.querySelector('[data-media-stage="feature"]');
    const reduced = prefersReducedMotion();

    // 1. Hairline + surface depth on sticky header once scrolled
    if (nav) {
      const syncNav = () => {
        nav.classList.toggle("is-scrolled", window.scrollY > 12);
      };
      syncNav();
      window.addEventListener("scroll", syncNav, { passive: true });
    }

    // 2. Micro-depth settle on Hero screen canvas (desktop only, rAF-throttled)
    if (heroSection && heroStage && !reduced) {
      let ticking = false;
      const updateDepth = () => {
        ticking = false;
        if (window.innerWidth <= 720) {
          heroStage.style.removeProperty("--hero-shift");
          heroStage.style.removeProperty("--hero-scale");
          return;
        }
        const rect = heroSection.getBoundingClientRect();
        if (rect.bottom < -120 || rect.top > window.innerHeight + 120) return;
        const progress = Math.max(0, Math.min(1, -rect.top / Math.max(1, rect.height * 0.85)));
        heroStage.style.setProperty("--hero-shift", `${(progress * 18).toFixed(2)}px`);
        heroStage.style.setProperty("--hero-scale", (1 - progress * 0.016).toFixed(4));
      };
      const onScroll = () => {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(updateDepth);
        }
      };
      updateDepth();
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll, { passive: true });
    }

    // 3. One-shot gentle scroll reveal (progressive: HTML stays visible without JS)
    if (!reduced && typeof window.IntersectionObserver === "function") {
      const targets = [
        { el: document.querySelector(".everyday-inner > .quiet-heading"), delay: 0 },
        ...Array.from(document.querySelectorAll(".everyday-item")).map((el, i) => ({
          el,
          delay: i * 65,
        })),
        { el: document.querySelector(".proof-inner > .quiet-heading"), delay: 0 },
        ...Array.from(document.querySelectorAll(".proof-card")).map((el, i) => ({
          el,
          delay: i * 65,
        })),
        ...Array.from(document.querySelectorAll(".spec-row")).map((el, i) => ({
          el,
          delay: i * 55,
        })),
        { el: document.querySelector(".ready-inner"), delay: 0 },
        { el: document.querySelector(".hw-stage"), delay: 0 },
        ...Array.from(document.querySelectorAll(".hw-step")).map((el, i) => ({
          el,
          delay: i * 60,
        })),
      ].filter((item) => Boolean(item.el));

      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          });
        },
        { threshold: 0.12, rootMargin: "0px 0px -36px 0px" }
      );

      targets.forEach(({ el, delay }) => {
        const rect = el.getBoundingClientRect();
        el.style.setProperty("--reveal-delay", `${delay}ms`);
        el.classList.add("reveal-init");
        if (rect.top < window.innerHeight * 0.96) {
          window.requestAnimationFrame(() => el.classList.add("is-visible"));
        } else {
          io.observe(el);
        }
      });
    }
  }

  function initHelpCenter() {
    if (document.body.getAttribute("data-page-kind") !== "help") return;

    const searchInput = document.querySelector("[data-help-search]");
    const catBtns = Array.from(document.querySelectorAll("[data-help-cat]"));
    const cards = Array.from(document.querySelectorAll("[data-help-article]"));
    const emptyEl = document.querySelector("[data-help-empty]");
    let activeCat = "all";

    const norm = (s) =>
      String(s || "")
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .replace(/đ/g, "d")
        .trim();

    function applyFilter() {
      const q = norm(searchInput ? searchInput.value : "");
      let visible = 0;
      cards.forEach((card) => {
        const matchCat = activeCat === "all" || card.getAttribute("data-cat") === activeCat;
        const hay = card.getAttribute("data-search") || "";
        const matchQ = !q || hay.includes(q);
        const show = matchCat && matchQ;
        card.hidden = !show;
        if (show) visible += 1;
      });
      if (emptyEl) emptyEl.hidden = visible > 0;
    }

    function openArticle(articleId) {
      if (!articleId) return;
      activeCat = "all";
      catBtns.forEach((b) => {
        const isAll = b.getAttribute("data-help-cat") === "all";
        b.classList.toggle("active", isAll);
        b.setAttribute("aria-pressed", isAll ? "true" : "false");
      });
      if (searchInput) searchInput.value = "";
      applyFilter();
      cards.forEach((c) => c.classList.remove("is-highlight"));
      const target = document.getElementById(articleId);
      if (!target) return;
      const details = target.querySelector("details");
      if (details) details.open = true;
      target.classList.add("is-highlight");
      target.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "start" });
      window.setTimeout(() => target.classList.remove("is-highlight"), 3600);
    }

    catBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCat = btn.getAttribute("data-help-cat") || "all";
        catBtns.forEach((b) => {
          const on = b === btn;
          b.classList.toggle("active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        applyFilter();
      });
    });

    if (searchInput) {
      searchInput.addEventListener("input", applyFilter);
      document.addEventListener("keydown", (ev) => {
        const tag = (ev.target && ev.target.tagName) || "";
        const editing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
        if ((ev.key === "/" && !editing) || ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k")) {
          ev.preventDefault();
          searchInput.focus();
          searchInput.select();
        }
      });
    }

    // Copy buttons inside Help articles
    document.querySelectorAll("[data-copy-text]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const txt = btn.getAttribute("data-copy-text") || "";
        const orig = btn.getAttribute("data-copy-label") || "Copy";
        const done = btn.getAttribute("data-copied-label") || "Copied";
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(txt).then(() => {
            btn.textContent = done;
            window.setTimeout(() => {
              btn.textContent = orig;
            }, 1600);
          });
        }
      });
    });

    // 3-step Troubleshooter
    const tsBtn = document.querySelector("[data-ts-go]");
    const tsSym = document.querySelector("[data-ts-symptom]");
    const tsMac = document.querySelector("[data-ts-machine]");
    const tsRes = document.querySelector("[data-ts-result]");
    let routes = {};
    try {
      routes = JSON.parse(document.body.getAttribute("data-help-routes") || "{}");
    } catch {
      routes = {};
    }
    if (tsBtn && tsSym && tsRes) {
      tsBtn.addEventListener("click", () => {
        const sym = tsSym.value;
        const mac = tsMac ? tsMac.value : "";
        let route = routes[sym] || { article: "offline-support-bundle", cmd: "nido-doctor" };
        if (sym === "wifi" && mac === "macbook-intel") {
          route = { article: "wifi-macbook-broadcom", cmd: "sudo modprobe -r b43 b43legacy brcmsmac bcma_hcd bcma ssb wl 2>/dev/null; sudo modprobe wl" };
        }
        const target = document.getElementById(route.article);
        const heading = target ? target.querySelector("h3")?.textContent || route.article : route.article;
        tsRes.innerHTML = "";
        const link = document.createElement("a");
        link.href = `#${route.article}`;
        link.textContent = `→ ${heading}`;
        link.addEventListener("click", (e) => {
          e.preventDefault();
          openArticle(route.article);
        });
        tsRes.appendChild(link);
        if (route.cmd) {
          const code = document.createElement("div");
          code.style.marginTop = "8px";
          code.style.fontFamily = "var(--font-mono)";
          code.style.fontSize = "0.8rem";
          code.textContent = `$ ${route.cmd}`;
          tsRes.appendChild(code);
        }
        tsRes.hidden = false;
        openArticle(route.article);
      });
    }

    // 100% Client-Side support-bundle.txt Analyzer
    const dropzone = document.querySelector("[data-bundle-dropzone]");
    const fileInput = document.querySelector("[data-bundle-input]");
    const outEl = document.querySelector("[data-bundle-out]");
    const attachBtn = document.querySelector("[data-bundle-attach]");
    const ticketDiag = document.querySelector("[data-ticket-diagnostics]");
    let lastBundleText = "";

    const matchGuideForLine = (line) => {
      const low = line.toLowerCase();
      if (/wifi|wi-fi|broadcom|network|bluetooth|wl/.test(low)) return "wifi-macbook-broadcom";
      if (/grub|boot|luks|os-prober|secure boot|mok/.test(low)) return "dualboot-windows";
      if (/nvidia|gpu|graphics|wayland|vaapi|vulkan|sleep|power/.test(low)) return "gpu-nvidia-intel-amd";
      if (/printer|cups|audio|pipewire/.test(low)) return "printers-audio-bluetooth";
      if (/apt|package|integrity|disk|snapshot|btrfs|recovery|systemd/.test(low)) return "updates-btrfs-rollback";
      if (/nidoai|gateway|ollama|mcp/.test(low)) return "nidoai-local-cloud-off";
      if (/nidooffice|nidobox|nidocast|senboard|ime/.test(low)) return "nidooffice-nidobox-senboard";
      return "offline-support-bundle";
    };

    function analyzeBundleText(rawText) {
      if (!outEl) return;
      const text = String(rawText || "").slice(0, 60000);
      lastBundleText = text;
      const lines = text.split(/\r?\n/);
      const metaChips = [];
      const issues = [];
      let passCount = 0;

      lines.forEach((ln) => {
        const mVer = ln.match(/^NidoOS Version\s*:\s*(.+)$/i);
        if (mVer) metaChips.push(`NidoOS ${mVer[1].trim()}`);
        const mKernel = ln.match(/^Kernel\s*:\s*(.+)$/i);
        if (mKernel) metaChips.push(`Kernel ${mKernel[1].trim()}`);
        const mHw = ln.match(/^Hardware Tier\s*:\s*(.+)$/i);
        if (mHw) metaChips.push(mHw[1].trim());
        if (/^\[PASS\]/.test(ln)) passCount += 1;
        if (/^\[(FAIL|WARN)\]/.test(ln)) {
          issues.push({ line: ln.trim(), guideId: matchGuideForLine(ln) });
        }
      });

      outEl.innerHTML = "";
      const metaDiv = document.createElement("div");
      metaDiv.className = "help-bundle-meta";
      if (metaChips.length) {
        metaChips.forEach((chip) => {
          const sp = document.createElement("span");
          sp.className = "help-bundle-chip";
          sp.textContent = chip;
          metaDiv.appendChild(sp);
        });
      }
      const statChip = document.createElement("span");
      statChip.className = "help-bundle-chip " + (issues.length ? "is-warn" : "is-ok");
      statChip.textContent = `${passCount} PASS · ${issues.length} WARN/FAIL`;
      metaDiv.appendChild(statChip);
      outEl.appendChild(metaDiv);

      if (!issues.length) {
        const p = document.createElement("div");
        p.textContent = outEl.getAttribute("data-clean-msg") || "All checks look healthy (0 FAIL / 0 WARN found).";
        outEl.appendChild(p);
      } else {
        const ul = document.createElement("ul");
        ul.className = "help-bundle-issues";
        issues.slice(0, 10).forEach((item) => {
          const li = document.createElement("li");
          const code = document.createElement("span");
          code.textContent = item.line + " ";
          const a = document.createElement("a");
          a.href = `#${item.guideId}`;
          a.textContent = "→ Fix guide";
          a.addEventListener("click", (e) => {
            e.preventDefault();
            openArticle(item.guideId);
          });
          li.appendChild(code);
          li.appendChild(a);
          ul.appendChild(li);
        });
        outEl.appendChild(ul);
      }

      outEl.hidden = false;
      if (attachBtn) attachBtn.hidden = false;
    }

    function readBundleFile(file) {
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => analyzeBundleText(String(reader.result || ""));
      reader.readAsText(file.slice(0, 128 * 1024));
    }

    if (fileInput) {
      fileInput.addEventListener("change", () => {
        if (fileInput.files && fileInput.files[0]) readBundleFile(fileInput.files[0]);
      });
    }
    if (dropzone) {
      ["dragenter", "dragover"].forEach((evName) => {
        dropzone.addEventListener(evName, (ev) => {
          ev.preventDefault();
          dropzone.classList.add("is-dragover");
        });
      });
      ["dragleave", "drop"].forEach((evName) => {
        dropzone.addEventListener(evName, (ev) => {
          ev.preventDefault();
          dropzone.classList.remove("is-dragover");
        });
      });
      dropzone.addEventListener("drop", (ev) => {
        const file = ev.dataTransfer && ev.dataTransfer.files && ev.dataTransfer.files[0];
        if (file) readBundleFile(file);
      });
    }
    if (attachBtn && ticketDiag) {
      attachBtn.addEventListener("click", () => {
        ticketDiag.value = lastBundleText.slice(0, 22000);
        const sec = document.getElementById("support-ticket");
        if (sec) sec.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "start" });
      });
    }

    // Tier cards pre-select ticket tier
    const tierSelect = document.querySelector("[data-ticket-tier]");
    document.querySelectorAll("[data-pick-tier]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = btn.getAttribute("data-pick-tier");
        if (tierSelect && val) tierSelect.value = val;
      });
    });

    // Direct Support Ticket POST to telemetry.nido-holdings.com/v1/os/feedback
    const ticketForm = document.querySelector("[data-support-ticket-form]");
    const ticketStatus = document.querySelector("[data-ticket-status]");
    const ticketSubmit = document.querySelector("[data-ticket-submit]");
    const turnstileMount = document.querySelector("[data-turnstile-mount]");
    if (ticketForm && ticketStatus && ticketSubmit) {
      const formLoadedAt = Date.now();
      const sitekey = ticketForm.getAttribute("data-turnstile-sitekey") || "";
      const turnstileAction = ticketForm.getAttribute("data-turnstile-action") || "nidoos_support_ticket";
      const turnstileRequiredMsg =
        ticketForm.getAttribute("data-turnstile-required") ||
        "Please complete the Cloudflare security check before submitting.";
      let turnstileWidgetId;
      let turnstileToken = "";
      let lastRenderedTheme = "";

      const currentTurnstileTheme = () =>
        document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";

      const mountTurnstile = (forceRerender = false) => {
        if (!turnstileMount || !sitekey || !window.turnstile || typeof window.turnstile.render !== "function") {
          return;
        }
        const nextTheme = currentTurnstileTheme();
        if (turnstileWidgetId !== undefined && !forceRerender && nextTheme === lastRenderedTheme) {
          return;
        }
        if (turnstileWidgetId !== undefined && typeof window.turnstile.remove === "function") {
          try {
            window.turnstile.remove(turnstileWidgetId);
          } catch (_) {
            // ignore stale widget cleanup error
          }
          turnstileWidgetId = undefined;
          turnstileToken = "";
        }
        const pageLang = (document.body.getAttribute("data-page-lang") || "auto").toLowerCase();
        const langMap = { zh: "zh-CN", en: "en", vi: "vi", ja: "ja", ko: "ko", de: "de", fr: "fr", es: "es" };
        lastRenderedTheme = nextTheme;
        turnstileWidgetId = window.turnstile.render(turnstileMount, {
          sitekey,
          action: turnstileAction,
          theme: nextTheme,
          language: langMap[pageLang] || "auto",
          callback: (token) => {
            turnstileToken = typeof token === "string" ? token : "";
          },
          "expired-callback": () => {
            turnstileToken = "";
          },
          "error-callback": () => {
            turnstileToken = "";
          },
        });
      };

      window.__nidoMountTurnstile = () => mountTurnstile(false);
      if (window.__nidoTurnstileLoaded || (window.turnstile && typeof window.turnstile.render === "function")) {
        mountTurnstile(false);
      }

      if (typeof MutationObserver === "function") {
        const themeObs = new MutationObserver(() => {
          if (turnstileWidgetId !== undefined && currentTurnstileTheme() !== lastRenderedTheme) {
            mountTurnstile(true);
          }
        });
        themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
      }

      ticketForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const fd = new FormData(ticketForm);
        const sendingTxt = ticketForm.getAttribute("data-sending") || "Sending...";
        const origTxt = ticketForm.getAttribute("data-submit-label") || "Submit";
        const okPrefix = ticketForm.getAttribute("data-success-label") || "Ticket received";

        let liveToken = turnstileToken;
        if (!liveToken && window.turnstile && turnstileWidgetId !== undefined && typeof window.turnstile.getResponse === "function") {
          liveToken = window.turnstile.getResponse(turnstileWidgetId) || "";
        }
        if (!liveToken) {
          liveToken = String(fd.get("cf-turnstile-response") || "").trim();
        }
        if (sitekey && !liveToken) {
          ticketStatus.className = "help-ticket-status is-err";
          ticketStatus.textContent = turnstileRequiredMsg;
          ticketStatus.hidden = false;
          if (turnstileMount && typeof turnstileMount.scrollIntoView === "function") {
            turnstileMount.scrollIntoView({ behavior: "smooth", block: "center" });
          }
          return;
        }

        ticketSubmit.disabled = true;
        ticketSubmit.textContent = sendingTxt;
        ticketStatus.hidden = true;
        try {
          const payload = {
            category: String(fd.get("category") || "bug"),
            supportTier: String(fd.get("supportTier") || "community"),
            orgCode: String(fd.get("orgCode") || "").trim(),
            contactEmail: String(fd.get("contactEmail") || "").trim(),
            subject: String(fd.get("subject") || "").trim(),
            message: String(fd.get("message") || "").trim(),
            diagnostics: String(fd.get("diagnostics") || "").trim().slice(0, 24000),
            osVersion: state.version || "1.0.1",
            desktopVersion: "web-help",
            arch: state.arch || "amd64",
            uiLang: document.body.getAttribute("data-page-lang") || "en",
            website: String(fd.get("website") || ""),
            formDwellMs: Math.max(0, Date.now() - formLoadedAt),
            "cf-turnstile-response": liveToken,
          };
          const resp = await fetch("https://telemetry.nido-holdings.com/v1/os/feedback", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          const data = await resp.json().catch(() => ({}));
          if (!resp.ok || !data.ok) {
            throw new Error(data.error || `HTTP ${resp.status}`);
          }
          ticketStatus.className = "help-ticket-status is-ok";
          ticketStatus.textContent = `${okPrefix}: #${data.feedbackId}`;
          ticketStatus.hidden = false;
          ticketForm.reset();
        } catch (err) {
          ticketStatus.className = "help-ticket-status is-err";
          ticketStatus.textContent = String(err && err.message ? err.message : err);
          ticketStatus.hidden = false;
        } finally {
          ticketSubmit.disabled = false;
          ticketSubmit.textContent = origTxt;
          turnstileToken = "";
          if (window.turnstile && turnstileWidgetId !== undefined && typeof window.turnstile.reset === "function") {
            window.turnstile.reset(turnstileWidgetId);
          }
        }
      });
    }

    if (window.location.hash && window.location.hash.length > 1) {
      openArticle(window.location.hash.slice(1));
    }
    window.addEventListener("hashchange", () => {
      if (window.location.hash && window.location.hash.length > 1) {
        openArticle(window.location.hash.slice(1));
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initThemeToggle();
    initLangMenu();
    initArchSwitch();
    initHardwareMatrix();
    initHelpCenter();
    initMediaStages();
    initCalmChromeAndMotion();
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
        const nextArtifacts = { amd64: null, arm64: null };
        ["amd64", "arm64"].forEach((arch) => {
          const a = ptr.artifacts[arch];
          if (!a || !a.url) return;
          nextArtifacts[arch] = {
            url: a.url,
            sizeBytes: a.size_bytes || 0,
            sha256: a.sha256 || "",
            pkgManifestUrl: a.package_manifest_url || "",
          };
        });
        state.artifacts = nextArtifacts;
        renderDownloadState();
      })
      .catch(() => {
        // Fallback baked metadata stays valid
      });
  });
})();
