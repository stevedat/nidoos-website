#!/usr/bin/env python3
"""Static multilingual site generator for https://nidoos.nido-holdings.com.

Generates:
  - Homepage (Feel first, then touch — ultra-minimal calm showcase):
      /index.html (English default, x-default)
      /{vi,ja,ko,zh,de,fr,es}/index.html
  - Hardware & Downloads subpage:
      /hardware/index.html (English default, x-default)
      /{vi,ja,ko,zh,de,fr,es}/hardware/index.html
  - /sitemap.xml with complete hreflang alternates for both routes

Media language rule:
  - Vietnamese (`vi`) uses Vietnamese NidoOS videos & screenshots (`mediaLang = "vi"`).
  - English (`en`) and all other locales use English NidoOS videos & screenshots (`mediaLang = "en"`).
"""

from __future__ import annotations

import html
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALES_DIR = ROOT / "locales"
HARDWARE_DATA_PATH = ROOT / "data" / "hardware.json"
HELP_DATA_PATH = ROOT / "data" / "help.json"

REPO_URL = "https://github.com/stevedat/Nido_OS"
SITE_URL = "https://nidoos.nido-holdings.com"
PRESS_KIT_VI_URL = "https://downloads.nido-holdings.com/press/NidoOS-MediaKit-v1.0.0-VI.zip"
PRESS_KIT_EN_URL = "https://downloads.nido-holdings.com/press/NidoOS-MediaKit-v1.0.0-EN.zip"
PRESS_KIT_URL = "https://downloads.nido-holdings.com/press/NidoOS-PressKit-v1.0.0.zip"

LANG_ORDER = ("en", "vi", "ja", "ko", "zh", "de", "fr", "es")
FILTER_ORDER = ("laptop", "macbook", "desktop-intel", "ryzen")

# Live promoted v1.0.1 Stable LTS dual-arch fallback metadata (hydrated live from latest.json at runtime on /hardware).
RELEASE = {
    "version": "1.0.1",
    "ubuntu_version": "26.04",
    "release_id": "v1.0.1",
    "date": "2026-12-28",
    "cdn_base": "https://downloads.nido-holdings.com",
    "amd64": {
        "url": "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-amd64.iso",
        "size_label": "4.38 GiB",
        "sha256": "52d087209487a5539fdb7ca3c03e6585a1fe8ceccd1ba5ce83afe5cdb87ed2a8",
        "manifest_url": "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-amd64.manifest",
    },
    "arm64": {
        "url": "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-arm64.iso",
        "size_label": "2.88 GiB",
        "sha256": "594db76c8e54642fe69a7b252b9ee8ee988a8c4bf4a1e7d92feb152bae3b312d",
        "manifest_url": "https://downloads.nido-holdings.com/releases/v1.0.1/NidoOS-desktop-arm64.manifest",
    },
    "checksums_url": "https://downloads.nido-holdings.com/releases/v1.0.1/SHA256SUMS.txt",
    "release_manifest_url": "https://downloads.nido-holdings.com/releases/v1.0.1/release-manifest.json",
    "video_base": "https://downloads.nido-holdings.com/web-media/v2",
}


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def norm_search(raw: str) -> str:
    decomposed = unicodedata.normalize("NFD", str(raw or "").lower())
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return stripped.replace("đ", "d").strip()


def load_locales() -> list[dict]:
    items = []
    for code in LANG_ORDER:
        data = json.loads((LOCALES_DIR / f"{code}.json").read_text(encoding="utf-8"))
        expected_media = "vi" if code == "vi" else "en"
        if data.get("mediaLang") != expected_media:
            raise ValueError(f"locales/{code}.json must set mediaLang={expected_media!r}")
        items.append(data)
    return items


def load_hardware() -> dict:
    data = json.loads(HARDWARE_DATA_PATH.read_text(encoding="utf-8"))
    if not data.get("devices"):
        raise ValueError("data/hardware.json must contain a non-empty devices array")
    return data


def load_help() -> dict:
    data = json.loads(HELP_DATA_PATH.read_text(encoding="utf-8"))
    if not data.get("articles"):
        raise ValueError("data/help.json must contain a non-empty articles array")
    return data


def help_path_for(lang: str) -> str:
    return "/help" if lang == "en" else f"/{lang}/help"


def help_canonical_for(lang: str) -> str:
    return f"{SITE_URL}{help_path_for(lang)}"


def pick_help_text(obj: dict, lang: str) -> str:
    if not isinstance(obj, dict):
        return str(obj or "")
    return str(obj.get(lang) or obj.get("en") or "")


def build_logo_svg(grad_suffix: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" aria-hidden="true">
          <defs>
            <linearGradient id="nidoBg{grad_suffix}" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#1E293B" />
              <stop offset="100%" stop-color="#0B1120" />
            </linearGradient>
            <linearGradient id="nidoAmber{grad_suffix}" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#FBBF24" />
              <stop offset="100%" stop-color="#EA580C" />
            </linearGradient>
            <linearGradient id="nidoEmerald{grad_suffix}" x1="0%" y1="100%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="#059669" />
              <stop offset="100%" stop-color="#34D399" />
            </linearGradient>
          </defs>
          <rect x="12" y="12" width="232" height="232" rx="54" fill="url(#nidoBg{grad_suffix})" stroke="#334155" stroke-width="4" />
          <rect x="64" y="64" width="28" height="128" rx="14" fill="url(#nidoEmerald{grad_suffix})" />
          <rect x="164" y="64" width="28" height="128" rx="14" fill="#E2E8F0" />
          <path d="M78 78 L178 178" stroke="url(#nidoAmber{grad_suffix})" stroke-width="30" stroke-linecap="round" />
          <circle cx="178" cy="78" r="11" fill="#FBBF24" />
        </svg>"""


def build_head(
    loc: dict,
    all_locales: list[dict],
    *,
    page_kind: str,
    title: str,
    description: str,
    canonical: str,
    json_ld: str = "",
) -> str:
    lang = loc["lang"]
    if page_kind == "hardware":
        x_default_url = f"{SITE_URL}/hardware"
        hreflang_links = "\n".join(
            f'  <link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["hardwareCanonical"])}" />'
            for item in all_locales
        )
    elif page_kind == "help":
        x_default_url = f"{SITE_URL}/help"
        hreflang_links = "\n".join(
            f'  <link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(help_canonical_for(item["lang"]))}" />'
            for item in all_locales
        )
    else:
        x_default_url = f"{SITE_URL}/"
        hreflang_links = "\n".join(
            f'  <link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["canonical"])}" />'
            for item in all_locales
        )
    hreflang_links += f'\n  <link rel="alternate" hreflang="x-default" href="{esc(x_default_url)}" />'

    og_alternates = "\n".join(
        f'  <meta property="og:locale:alternate" content="{esc(item["locale"])}" />'
        for item in all_locales
        if item["lang"] != lang
    )

    turnstile_head = (
        '\n  <link rel="preconnect" href="https://challenges.cloudflare.com" />'
        '\n  <script>window.onNidoHelpTurnstileLoad=function(){window.__nidoTurnstileLoaded=true;if(typeof window.__nidoMountTurnstile==="function"){window.__nidoMountTurnstile();}};</script>'
        '\n  <script src="https://challenges.cloudflare.com/turnstile/v0/api.js?onload=onNidoHelpTurnstileLoad&render=explicit" async defer></script>'
        if page_kind == "help"
        else ""
    )

    return f"""<!doctype html>
<html lang="{esc(lang)}" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#F6F7F5" />
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <link rel="canonical" href="{esc(canonical)}" />
{hreflang_links}
  <link rel="alternate" type="application/rss+xml" title="NidoOS Releases (English)" href="{SITE_URL}/en/rss.xml" />
  <link rel="alternate" type="application/rss+xml" title="NidoOS Releases (Vietnamese)" href="{SITE_URL}/vi/rss.xml" />

  <meta property="og:site_name" content="NidoOS" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{esc(canonical)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:image" content="{esc(loc['ogImage'])}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:locale" content="{esc(loc['locale'])}" />
{og_alternates}
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/styles.css" />{turnstile_head}{json_ld}
</head>"""


def build_header(loc: dict, all_locales: list[dict], *, page_kind: str, help_data: dict | None = None) -> str:
    lang = loc["lang"]
    hw_active_attr = ' aria-current="page" class="nav-link active"' if page_kind == "hardware" else ' class="nav-link"'
    help_active_attr = ' aria-current="page" class="nav-link active"' if page_kind == "help" else ' class="nav-link"'
    help_nav_label = (help_data or {}).get("navLabel", {}).get(lang) or (help_data or {}).get("navLabel", {}).get("en") or "Help"
    help_href = help_path_for(lang)

    def _lang_href(item: dict) -> str:
        if page_kind == "hardware":
            return item["hardwarePath"]
        if page_kind == "help":
            return help_path_for(item["lang"])
        return item["path"]

    lang_dropdown_items = "\n".join(
        (
            f'              <li><a href="{esc(_lang_href(item))}" lang="{esc(item["lang"])}"'
            + (' aria-current="page" class="active"' if item["lang"] == lang else "")
            + f'><span>{esc(item["nativeName"])}</span><span class="lang-code">{esc(item["shortLabel"])}</span></a></li>'
        )
        for item in all_locales
    )

    logo_suffix = lang.upper() + ("Hw" if page_kind == "hardware" else ("Help" if page_kind == "help" else ""))
    return f"""  <header class="nav">
    <div class="wrap nav-inner">
      <a class="brand" href="{esc(loc['path'])}" aria-label="{esc(loc['nav']['homeLabel'])}">
        {build_logo_svg(logo_suffix)}
        <span>NidoOS</span>
      </a>

      <div class="nav-controls">
        <a href="{esc(loc['hardwarePath'])}"{hw_active_attr}>{esc(loc['nav']['hardware'])}</a>
        <a href="{esc(help_href)}"{help_active_attr}>{esc(help_nav_label)}</a>

        <a class="icon-btn" href="{REPO_URL}" target="_blank" rel="noopener noreferrer" aria-label="GitHub" title="GitHub">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2Z" />
          </svg>
        </a>

        <button type="button" class="icon-btn" data-theme-toggle aria-label="{esc(loc['nav']['themeLabel'])}" title="{esc(loc['nav']['themeLabel'])}">
          <svg data-icon-moon width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
          </svg>
          <svg data-icon-sun width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" hidden>
            <circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
          </svg>
        </button>

        <details class="lang-menu" data-lang-menu>
          <summary aria-label="{esc(loc['nav']['langLabel'])}">
            <span>{esc(loc['shortLabel'])}</span>
          </summary>
          <ul class="lang-list" role="menu">
{lang_dropdown_items}
          </ul>
        </details>
      </div>
    </div>
  </header>"""


def build_footer(loc: dict, *, page_kind: str, help_data: dict | None = None) -> str:
    ft = loc["footer"]
    lang = loc["lang"]
    help_nav_label = (help_data or {}).get("navLabel", {}).get(lang) or (help_data or {}).get("navLabel", {}).get("en") or "Help"
    hw_link = (
        ""
        if page_kind == "hardware"
        else f'          <a href="{esc(loc["hardwarePath"])}">{esc(ft["hardware"])}</a>\n'
    )
    help_link = (
        ""
        if page_kind == "help"
        else f'          <a href="{esc(help_path_for(lang))}">{esc(help_nav_label)}</a>\n'
    )
    press_href = PRESS_KIT_VI_URL if lang == "vi" else PRESS_KIT_EN_URL
    return f"""  <footer class="footer">
    <div class="wrap">
      <div class="footer-row">
        <span class="footer-version">NidoOS <span data-release-version>{RELEASE['version']}</span></span>
        <nav class="footer-links" aria-label="Footer">
{hw_link}{help_link}          <a href="{REPO_URL}/discussions" target="_blank" rel="noopener noreferrer">Discussions</a>
          <a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub</a>
          <a href="{press_href}">Press Kit</a>
          <a href="/llms.txt">llms.txt</a>
          <a href="{REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">{esc(ft['license'])}</a>
        </nav>
      </div>
      <p class="footer-legal">Nido Holdings &mdash; {esc(ft['legal'])}</p>
    </div>
  </footer>"""


def render_home_page(loc: dict, all_locales: list[dict], help_data: dict) -> str:
    lang = loc["lang"]
    media_lang = loc["mediaLang"]
    shot_base = f"/assets/screenshots/{media_lang}"
    video_base = f"{RELEASE['video_base']}/{media_lang}"

    touch = loc["touch"]
    touch_items = touch["items"]
    first_item = touch_items[0]
    # NidoAI & NidoHub tabs showcase the latest Jade 0.3.46 / Airbnb Clean UI posters directly
    # without falling back to older v1 R2 recordings.
    static_poster_tabs = {"ai", "hub"}

    capsule_buttons_html = "\n".join(
        f"""            <button
              type="button"
              class="capsule-tab"
              role="tab"
              aria-selected="{'true' if idx == 0 else 'false'}"
              tabindex="{'0' if idx == 0 else '-1'}"
              data-feature-btn
              data-clip="{esc('' if item['id'] in static_poster_tabs else item['id'])}"
              data-poster="{esc(item['poster'])}"
              data-desc="{esc(item['desc'])}"
              data-alt="{esc(item['alt'])}"
            >{esc(item['label'])}</button>"""
        for idx, item in enumerate(touch_items)
    )

    everyday = loc["everyday"]
    everyday_items_html = "\n".join(
        f"""          <li class="everyday-item">
            <h3>{esc(item['title'])}</h3>
            <p>{esc(item['desc'])}</p>
          </li>"""
        for item in everyday["items"]
    )

    proof = loc["proof"]
    proof_metrics_html = "\n".join(
        f"""          <div class="proof-card">
            <div class="proof-num">{esc(m['value'])}</div>
            <div class="proof-label">{esc(m['label'])}</div>
            <div class="proof-detail">{esc(m['detail'])}</div>
          </div>"""
        for m in proof["metrics"]
    )
    proof_specs_html = "\n".join(
        f"""          <div class="spec-row">
            <dt class="spec-key">{esc(s['key'])}</dt>
            <dd class="spec-val">{esc(s['val'])}</dd>
          </div>"""
        for s in proof["specs"]
    )

    json_ld = ""
    if lang == "en":
        json_ld = f"""
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "NidoOS",
    "applicationCategory": "OperatingSystem",
    "operatingSystem": "Linux (Ubuntu {RELEASE['ubuntu_version']} LTS base)",
    "softwareVersion": "{RELEASE['version']}",
    "url": "{SITE_URL}/",
    "license": "{REPO_URL}/blob/main/LICENSE",
    "offers": {{
      "@type": "Offer",
      "price": "0",
      "priceCurrency": "USD"
    }},
    "publisher": {{
      "@type": "Organization",
      "name": "Nido Holdings",
      "url": "https://nido-holdings.com"
    }}
  }}
  </script>"""

    head = build_head(
        loc,
        all_locales,
        page_kind="home",
        title=loc["metaTitle"],
        description=loc["metaDescription"],
        canonical=loc["canonical"],
        json_ld=json_ld,
    )
    header = build_header(loc, all_locales, page_kind="home", help_data=help_data)
    footer = build_footer(loc, page_kind="home", help_data=help_data)

    return f"""{head}
<body
  data-page-lang="{esc(lang)}"
  data-media-lang="{esc(media_lang)}"
  data-shot-base="{esc(shot_base)}"
  data-video-base="{esc(video_base)}"
>
{header}

  <main>
    <section class="hero" id="overview">
      <div class="wrap hero-wrap">
        <div class="hero-copy">
          <h1>{esc(loc['hero']['title'])}</h1>
          <p class="hero-sub">{esc(loc['hero']['sub'])}</p>
        </div>

        <div class="stage-wrap">
          <div class="media-stage" data-media-stage="feature" data-clip="{esc(first_item['id'])}">
            <img
              class="stage-poster"
              data-feature-poster
              src="{esc(shot_base)}/{esc(first_item['poster'])}.webp"
              width="1280"
              height="800"
              fetchpriority="high"
              alt="{esc(first_item['alt'])}"
            />
            <video
              class="stage-video"
              data-feature-video
              muted
              loop
              playsinline
              preload="none"
              poster="{esc(shot_base)}/{esc(first_item['poster'])}.webp"
              aria-hidden="true"
            ></video>
            <button
              type="button"
              class="stage-playback-btn"
              data-playback-toggle
              data-pause-label="{esc(touch['pauseVideo'])}"
              data-play-label="{esc(touch['playVideo'])}"
              aria-label="{esc(touch['pauseVideo'])}"
              hidden
            >
              <svg data-icon-pause width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1" /><rect x="14" y="4" width="4" height="16" rx="1" /></svg>
              <svg data-icon-play width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" hidden><polygon points="6,4 20,12 6,20" /></svg>
            </button>
          </div>

          <div class="touch-dock-wrap" id="touch">
            <div class="capsule-dock" role="tablist" aria-label="{esc(touch['listLabel'])}">
{capsule_buttons_html}
            </div>
            <p class="touch-caption" data-feature-caption aria-live="polite">{esc(first_item['desc'])}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="everyday-section" id="everyday">
      <div class="wrap everyday-inner">
        <h2 class="quiet-heading">{esc(everyday['title'])}</h2>
        <ul class="everyday-grid">
{everyday_items_html}
        </ul>
      </div>
    </section>

    <section class="proof-section" id="proof">
      <div class="wrap proof-inner">
        <h2 class="quiet-heading">{esc(proof['title'])}</h2>
        <p class="proof-lead">{esc(proof['lead'])}</p>

        <div class="proof-strip">
{proof_metrics_html}
        </div>

        <dl class="spec-list">
{proof_specs_html}
        </dl>
      </div>
    </section>

    <section class="ready-section" id="ready">
      <div class="wrap ready-inner">
        <h2 class="quiet-heading">{esc(loc['ready']['title'])}</h2>
        <p class="ready-sub">{esc(loc['ready']['sub'])}</p>
        <a class="btn-primary" href="{esc(loc['hardwarePath'])}">{esc(loc['ready']['cta'])}</a>
      </div>
    </section>
  </main>

{footer}

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def render_hardware_page(loc: dict, all_locales: list[dict], hardware: dict, help_data: dict) -> str:
    lang = loc["lang"]
    hw = loc["hardwarePage"]
    devices = hardware["devices"]
    default_cat = FILTER_ORDER[0]

    counts: dict[str, int] = {
        fk: sum(1 for d in devices if fk in d["categories"]) for fk in FILTER_ORDER
    }

    filter_buttons_html = "\n".join(
        f"""            <button
              type="button"
              class="hw-filter-btn"
              data-hw-filter="{esc(fk)}"
              aria-pressed="{'true' if fk == default_cat else 'false'}"
            >
              <span>{esc(hw['filters'][fk])}</span>
              <span class="hw-filter-count">{counts[fk]}</span>
            </button>"""
        for fk in FILTER_ORDER
    )

    items_html = []
    for dev in devices:
        model_name = dev["model"].get(lang) or dev["model"]["en"]
        note_text = dev["note"].get(lang) or dev["note"]["en"]
        arch = dev["arch"]
        status_key = dev["status"]
        method_key = dev["method"]
        status_label = hw["statuses"][status_key]
        method_label = hw["methods"][method_key]
        cats = dev["categories"]
        cats_attr = " ".join(cats)
        is_hidden = default_cat not in cats
        btn_label = hw["useArchBtn"].replace("{arch}", arch)
        ram_text = f"{dev['ramMin']}–{dev['ramRec']}" if dev["ramMin"] != dev["ramRec"] else dev["ramMin"]
        haystack = norm_search(
            " ".join(
                [
                    model_name,
                    dev["model"]["en"],
                    dev["chip"],
                    note_text,
                    arch,
                    status_label,
                    method_label,
                    cats_attr,
                    dev["ramMin"],
                    dev["ramRec"],
                ]
            )
        )

        items_html.append(
            f"""          <details
            class="hw-item"
            data-hw-row
            data-categories="{esc(cats_attr)}"
            data-arch="{esc(arch)}"
            data-device-id="{esc(dev['id'])}"
            data-device-name="{esc(model_name)}"
            data-method-label="{esc(method_label)}"
            data-search-haystack="{esc(haystack)}"
            {'hidden' if is_hidden else ''}
          >
            <summary class="hw-item-summary">
              <span class="hw-item-name">{esc(model_name)}</span>
              <span class="hw-item-right">
                <span class="hw-status hw-status-{esc(status_key)}">{esc(status_label)}</span>
                <svg class="hw-chevron" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6" /></svg>
              </span>
            </summary>
            <div class="hw-item-body">
              <p class="hw-item-spec">{esc(dev['chip'])} &middot; {esc(ram_text)} &middot; {esc(method_label)}</p>
              <p class="hw-item-note">{esc(note_text)}</p>
              <button
                type="button"
                class="hw-select-btn"
                data-select-device
                data-arch="{esc(arch)}"
                data-default-label="{esc(btn_label)}"
                data-selected-label="{esc(hw['usingArchBtn'])}"
              >{esc(btn_label)}</button>
            </div>
          </details>"""
        )

    steps_html = "\n".join(
        f"""          <li class="hw-step">
            <span class="step-idx">0{i + 1}</span>
            <strong>{esc(step['title'])}</strong>
            <span>{esc(step['desc'])}</span>
          </li>"""
        for i, step in enumerate(hw["steps"])
    )

    notes_html = "\n".join(
        f"""            <div class="hw-note-item">
              <strong>{esc(item['title'])}</strong>
              <span>{esc(item['desc'])}</span>
            </div>"""
        for item in hw["notes"]
    )

    default_hint_raw = hw["selectedHintDefault"].replace("{version}", RELEASE["version"])
    default_hint_html = hw["selectedHintDefault"].replace(
        "{version}", f'<span data-release-version>{RELEASE["version"]}</span>'
    )
    lab_note = hardware["labVerifiedNote"].get(lang) or hardware["labVerifiedNote"]["en"]

    presets = hw["presets"]
    presets_html = "\n".join(
        f"""            <button
              type="button"
              class="choice-card arch-btn"
              data-device-preset="{esc(p['id'])}"
              data-arch="{esc(p['arch'])}"
              data-hint="{esc(p['hint'])}"
              aria-pressed="{'true' if idx == 0 else 'false'}"
            >
              <span class="choice-title">{esc(p['label'])}</span>
              <span class="choice-sub">{esc(p['sub'])}</span>
            </button>"""
        for idx, p in enumerate(presets)
    )
    first_preset = presets[0]

    json_ld = ""
    if lang == "en":
        dl_urls = [
            RELEASE[a]["url"]
            for a in ("amd64", "arm64")
            if isinstance(RELEASE.get(a), dict) and RELEASE[a].get("url")
        ]
        dl_urls_json = ",\n      ".join(f'"{u}"' for u in dl_urls)
        json_ld = f"""
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "NidoOS",
    "applicationCategory": "OperatingSystem",
    "operatingSystem": "Linux (Ubuntu {RELEASE['ubuntu_version']} LTS base)",
    "softwareVersion": "{RELEASE['version']}",
    "url": "{SITE_URL}/hardware",
    "downloadUrl": [
      {dl_urls_json}
    ],
    "memoryRequirements": "6 GB RAM minimum",
    "storageRequirements": "25 GB SSD minimum",
    "license": "{REPO_URL}/blob/main/LICENSE",
    "offers": {{
      "@type": "Offer",
      "price": "0",
      "priceCurrency": "USD"
    }}
  }}
  </script>"""

    head = build_head(
        loc,
        all_locales,
        page_kind="hardware",
        title=hw["metaTitle"],
        description=hw["metaDescription"],
        canonical=loc["hardwareCanonical"],
        json_ld=json_ld,
    )
    header = build_header(loc, all_locales, page_kind="hardware", help_data=help_data)
    footer = build_footer(loc, page_kind="hardware", help_data=help_data)

    return f"""{head}
<body data-page-lang="{esc(lang)}" data-page-kind="hardware">
{header}

  <main>
    <section class="hw-hero" id="get-iso">
      <div class="wrap hw-narrow">
        <div class="hw-hero-head">
          <h1>{esc(hw['title'])}</h1>
          <p class="hw-hero-lead">{esc(hw['lead'])}</p>
        </div>

        <div class="hw-stage" role="region" aria-label="{esc(hw['downloadBtn'])}">
          <div class="choice-grid" role="group" aria-label="{esc(hw['choiceGroupLabel'])}">
{presets_html}
          </div>

          <a
            class="btn-download"
            data-primary-download
            data-available-label="{esc(hw['downloadBtn'])}"
            data-coming-soon-label="{esc(hw['comingSoonBtn'])}"
            href="{RELEASE['amd64']['url']}"
          >{esc(hw['downloadBtn'])}</a>

          <p
            class="hw-selected-hint"
            data-selected-hint
            data-default-hint="{esc(default_hint_raw)}"
            data-hint-template="{esc(hw['selectedHintActive'])}"
          >{esc(first_preset['hint'])}</p>

          <p
            class="hw-dl-meta"
            data-dl-meta
            data-coming-soon-meta="{esc(hw['comingSoonMeta'])}"
          >NidoOS <span data-release-version>{RELEASE['version']}</span> &middot; <span data-primary-size>{RELEASE['amd64']['size_label']}</span></p>
        </div>

        <ol class="hw-steps" aria-label="{esc(hw['stepsTitle'])}">
{steps_html}
        </ol>
      </div>
    </section>

    <section class="tech-band" id="details">
      <div class="wrap hw-narrow">
        <details class="tech-drawer" data-tech-drawer>
          <summary class="tech-drawer-summary">
            <span>{esc(hw['techSummary'])}</span>
            <svg class="hw-chevron" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6" /></svg>
          </summary>

          <div class="tech-drawer-body">
            <div class="verify-panel tech-verify-panel">
              <p class="tech-subhead">{esc(hw['verifySummary'])}</p>
              <p class="tech-base-note">{default_hint_html}</p>
              <div class="verify-row">
                <span class="mono" data-active-sha>{RELEASE['amd64']['sha256']}</span>
                <button type="button" class="copy-btn" data-copy-active-sha data-copy-value="{RELEASE['amd64']['sha256']}" data-copied-label="{esc(hw['copied'])}">{esc(hw['copySha'])}</button>
              </div>
              <div class="verify-row">
                <span class="mono">sha256sum --ignore-missing -c SHA256SUMS.txt</span>
                <button type="button" class="copy-btn" data-copy-value="sha256sum --ignore-missing -c SHA256SUMS.txt" data-copied-label="{esc(hw['copied'])}">{esc(hw['copyCmd'])}</button>
              </div>
              <div class="verify-links">
                <a data-checksums-link href="{RELEASE['checksums_url']}">SHA256SUMS.txt</a>
                <a data-active-pkg-manifest href="{RELEASE['amd64']['manifest_url']}">{esc(hw['pkgManifestLabel'])}</a>
              </div>
            </div>

            <div class="hw-matrix-inner" id="matrix" data-hw-matrix data-default-cat="{esc(default_cat)}">
              <div class="hw-matrix-head">
                <h2>{esc(hw['matrixTitle'])}</h2>
                <input
                  type="search"
                  class="hw-search-input"
                  data-hw-search
                  placeholder="{esc(hw['searchPlaceholder'])}"
                  aria-label="{esc(hw['searchPlaceholder'])}"
                  autocomplete="off"
                />
              </div>

              <div class="hw-filters" role="group" aria-label="{esc(hw['matrixTitle'])}">
{filter_buttons_html}
              </div>

              <div class="hw-list">
{chr(10).join(items_html)}
                <p class="hw-empty" data-hw-empty hidden>{esc(hw['emptyState'])}</p>
              </div>
            </div>

            <div class="hw-notes-block">
              <p class="tech-subhead">{esc(hw['notesSummary'])}</p>
              <div class="hw-notes-grid">
{notes_html}
              </div>
              <div class="hw-meta-foot">
                <p class="hw-lab-note">{esc(lab_note)}</p>
                <a class="hw-report-link" href="{REPO_URL}/issues/new?template=hardware_report.yml" target="_blank" rel="noopener noreferrer">{esc(hw['reportCta'])}</a>
              </div>
            </div>
          </div>
        </details>
      </div>
    </section>
  </main>

{footer}

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def render_help_page(loc: dict, all_locales: list[dict], help_data: dict) -> str:
    lang = loc["lang"]
    content_lang = "vi" if lang == "vi" else "en"
    meta = help_data["meta"].get(lang) or help_data["meta"]["en"]
    ui = help_data["ui"].get(content_lang) or help_data["ui"]["en"]
    categories = help_data["categories"]
    articles = help_data["articles"]
    cat_label = {c["id"]: (c.get(content_lang) or c["en"]) for c in categories}

    cat_pills = [
        f'          <button type="button" class="hw-filter-btn active" data-help-cat="all" aria-pressed="true">{esc(ui["allCategories"])} <span class="hw-count">{len(articles)}</span></button>'
    ]
    for c in categories:
        cnt = sum(1 for a in articles if a["category"] == c["id"])
        cat_pills.append(
            f'          <button type="button" class="hw-filter-btn" data-help-cat="{esc(c["id"])}" aria-pressed="false">{esc(c.get(content_lang) or c["en"])} <span class="hw-count">{cnt}</span></button>'
        )
    cat_pills_html = "\n".join(cat_pills)

    symptom_opts = "\n".join(
        f'                <option value="{esc(s["id"])}">{esc(s.get(content_lang) or s["en"])}</option>'
        for s in help_data["symptoms"]
    )
    machine_opts = "\n".join(
        f'                <option value="{esc(m["id"])}">{esc(m.get(content_lang) or m["en"])}</option>'
        for m in help_data["machines"]
    )

    article_cards = []
    for idx, art in enumerate(articles):
        title_txt = pick_help_text(art["title"], content_lang)
        summary_txt = pick_help_text(art["summary"], content_lang)
        steps_list = art["steps"].get(content_lang) or art["steps"]["en"]
        note_txt = pick_help_text(art.get("note") or {}, content_lang) if art.get("note") else ""
        cmds = art.get("commands") or []
        search_blob = norm_search(
            " ".join(
                [
                    art["id"],
                    art["category"],
                    title_txt,
                    summary_txt,
                    " ".join(art.get("tags") or []),
                    " ".join(steps_list),
                    " ".join(cmds),
                ]
            )
        )
        steps_html = "\n".join(f"                <li>{esc(st)}</li>" for st in steps_list)
        cmd_blocks = []
        for cmd in cmds:
            cmd_blocks.append(
                f"""              <div class="help-cmd">
                <code>{esc(cmd)}</code>
                <button type="button" class="help-copy-btn" data-copy-text="{esc(cmd)}" data-copy-label="{esc(ui['copyBtn'])}" data-copied-label="{esc(ui['copiedBtn'])}">{esc(ui['copyBtn'])}</button>
              </div>"""
            )
        cmds_html = f'\n            <div class="help-cmds">\n' + "\n".join(cmd_blocks) + "\n            </div>" if cmd_blocks else ""
        note_html = f'\n            <p class="help-note">{esc(note_txt)}</p>' if note_txt else ""
        open_attr = " open" if idx < 2 else ""

        article_cards.append(
            f"""          <article class="help-card" id="{esc(art['id'])}" data-help-article data-cat="{esc(art['category'])}" data-search="{esc(search_blob)}">
            <details class="help-details"{open_attr}>
              <summary class="help-summary">
                <div class="help-summary-copy">
                  <span class="help-cat-pill">{esc(cat_label.get(art['category'], art['category']))}</span>
                  <h3>{esc(title_txt)}</h3>
                  <p>{esc(summary_txt)}</p>
                </div>
                <span class="hw-chevron" aria-hidden="true"></span>
              </summary>
              <div class="help-body">
                <ol class="help-steps">
{steps_html}
                </ol>{cmds_html}{note_html}
              </div>
            </details>
          </article>"""
        )
    articles_html = "\n".join(article_cards)

    tier_cards = []
    for t in help_data["tiers"]:
        ext_attrs = ' target="_blank" rel="noopener noreferrer"' if t.get("external") else ""
        tier_pick = f' data-pick-tier="{esc(t["tierValue"])}"' if t.get("tierValue") else ""
        btn_cls = "btn-primary" if t["id"] == "fleet" else "help-tier-btn"
        tier_cards.append(
            f"""          <div class="help-tier-card">
            <span class="help-tier-badge">{esc(pick_help_text(t['badge'], content_lang))}</span>
            <h3>{esc(pick_help_text(t['title'], content_lang))}</h3>
            <p>{esc(pick_help_text(t['desc'], content_lang))}</p>
            <a class="{btn_cls}" href="{esc(t['href'])}"{ext_attrs}{tier_pick}>{esc(pick_help_text(t['cta'], content_lang))}</a>
          </div>"""
        )
    tiers_html = "\n".join(tier_cards)

    routes_json = esc(json.dumps(help_data["troubleshooterRoutes"], ensure_ascii=False))

    json_ld = f"""
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "name": "{esc(meta['title'])}",
    "url": "{esc(help_canonical_for(lang))}",
    "mainEntity": [
      {", ".join(
        json.dumps(
            {
                "@type": "Question",
                "name": pick_help_text(a["title"], content_lang),
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": pick_help_text(a["summary"], content_lang) + " " + " ".join(a["steps"].get(content_lang) or a["steps"]["en"]),
                },
            },
            ensure_ascii=False,
        )
        for a in articles[:8]
      )}
    ]
  }}
  </script>"""

    head = build_head(
        loc,
        all_locales,
        page_kind="help",
        title=meta["title"],
        description=meta["description"],
        canonical=help_canonical_for(lang),
        json_ld=json_ld,
    )
    header = build_header(loc, all_locales, page_kind="help", help_data=help_data)
    footer = build_footer(loc, page_kind="help", help_data=help_data)

    return f"""{head}
<body data-page-lang="{esc(lang)}" data-page-kind="help" data-help-routes="{routes_json}">
{header}

  <main class="help-main">
    <section class="help-hero">
      <div class="wrap">
        <p class="help-eyebrow">{esc(ui['eyebrow'])}</p>
        <h1 class="help-title">{esc(ui['title'])}</h1>
        <p class="help-sub">{esc(ui['sub'])}</p>

        <div class="help-search-wrap">
          <input type="search" class="help-search-input" data-help-search placeholder="{esc(ui['searchPlaceholder'])}" aria-label="{esc(ui['searchPlaceholder'])}" autocomplete="off" />
          <kbd class="help-kbd" aria-hidden="true">/</kbd>
        </div>

        <div class="hw-filters help-filters" role="group" aria-label="{esc(ui.get('guidesHeading', 'Help categories'))}">
{cat_pills_html}
        </div>

        <div class="help-ai-banner">
          <div class="help-ai-copy">
            <span class="help-ai-icon" aria-hidden="true">✦</span>
            <span>{esc(ui['aiNote'])}</span>
          </div>
          <a class="help-ai-action" href="#nidoai-local-cloud-off">{esc(ui.get('aiCtaLabel') or ui['llmsLabel'])} &rarr;</a>
        </div>
      </div>
    </section>

    <section class="help-tools-band">
      <div class="wrap help-tools-grid">
        <div class="help-tool-card">
          <h2>{esc(ui['troubleshooterTitle'])}</h2>
          <p class="help-tool-sub">{esc(ui['troubleshooterSub'])}</p>
          <div class="help-form-grid">
            <label class="help-field">
              <span>{esc(ui['symptomLabel'])}</span>
              <select data-ts-symptom>
{symptom_opts}
              </select>
            </label>
            <label class="help-field">
              <span>{esc(ui['machineLabel'])}</span>
              <select data-ts-machine>
{machine_opts}
              </select>
            </label>
          </div>
          <div class="help-tool-actions">
            <button type="button" class="btn-primary" data-ts-go>{esc(ui['troubleshooterCta'])}</button>
          </div>
          <div class="help-ts-result" data-ts-result hidden></div>
        </div>

        <div class="help-tool-card" data-bundle-dropzone>
          <h2>{esc(ui['bundleTitle'])}</h2>
          <p class="help-tool-sub">{esc(ui['bundleSub'])}</p>
          <div class="help-tool-actions">
            <label class="help-file-btn">
              <input type="file" accept=".txt,.log,text/plain" data-bundle-input hidden />
              <span>{esc(ui['bundlePick'])}</span>
            </label>
            <button type="button" class="help-tier-btn" data-bundle-attach hidden>{esc(ui['bundleAttach'])}</button>
          </div>
          <div class="help-bundle-out" data-bundle-out data-clean-msg="{esc(ui['bundleClean'])}" hidden></div>
        </div>
      </div>
    </section>

    <section class="help-guides-band" id="guides">
      <div class="wrap">
        <div class="help-sec-head">
          <h2>{esc(ui['guidesHeading'])}</h2>
          <p>{esc(ui['guidesSub'])}</p>
        </div>

        <div class="help-list" data-help-list>
{articles_html}
        </div>
        <p class="help-empty" data-help-empty hidden>{esc(ui['emptySearch'])}</p>
      </div>
    </section>

    <section class="help-tiers-band" id="support-tiers">
      <div class="wrap">
        <div class="help-sec-head">
          <h2>{esc(ui['tiersHeading'])}</h2>
          <p>{esc(ui['tiersSub'])}</p>
        </div>
        <div class="help-tiers-grid">
{tiers_html}
        </div>
      </div>
    </section>

    <section class="help-ticket-band" id="support-ticket">
      <div class="wrap">
        <div class="help-ticket-card">
          <div class="help-sec-head">
            <h2>{esc(ui['ticketHeading'])}</h2>
            <p>{esc(ui['ticketSub'])}</p>
          </div>

          <form class="help-ticket-form" data-support-ticket-form data-sending="{esc(ui['ticketSending'])}" data-submit-label="{esc(ui['ticketSubmit'])}" data-success-label="{esc(ui['ticketSuccess'])}" data-turnstile-sitekey="0x4AAAAAAHFNnD56WE4Cqqj7" data-turnstile-action="nidoos_support_ticket" data-turnstile-required="{esc(ui.get('ticketTurnstileRequired', 'Please complete the security check before submitting.'))}">
            <div class="help-hp-field" aria-hidden="true">
              <label>
                <span>Website</span>
                <input type="text" name="website" tabindex="-1" autocomplete="off" />
              </label>
            </div>
            <div class="help-form-grid">
              <label class="help-field">
                <span>{esc(ui['ticketTier'])}</span>
                <select name="supportTier" data-ticket-tier>
                  <option value="community">{esc(ui['ticketTierCommunity'])}</option>
                  <option value="pro">{esc(ui['ticketTierPro'])}</option>
                  <option value="fleet">{esc(ui['ticketTierFleet'])}</option>
                </select>
              </label>
              <label class="help-field">
                <span>{esc(ui['ticketCategory'])}</span>
                <select name="category">
                  <option value="bug">{esc(ui['ticketCatBug'])}</option>
                  <option value="hardware">{esc(ui['ticketCatHardware'])}</option>
                  <option value="install">{esc(ui['ticketCatInstall'])}</option>
                  <option value="fleet">{esc(ui['ticketCatFleet'])}</option>
                  <option value="feature">{esc(ui['ticketCatFeature'])}</option>
                </select>
              </label>
            </div>

            <div class="help-form-grid">
              <label class="help-field">
                <span>{esc(ui['ticketEmail'])}</span>
                <input type="email" name="contactEmail" placeholder="name@example.com" autocomplete="email" />
              </label>
              <label class="help-field">
                <span>{esc(ui['ticketOrgCode'])}</span>
                <input type="text" name="orgCode" placeholder="{esc('VD: SCHOOL-LAB-01' if lang == 'vi' else 'e.g. SCHOOL-LAB-01')}" maxlength="64" />
              </label>
            </div>

            <label class="help-field">
              <span>{esc(ui['ticketSubject'])}</span>
              <input type="text" name="subject" required minlength="2" maxlength="160" />
            </label>

            <label class="help-field">
              <span>{esc(ui['ticketMessage'])}</span>
              <textarea name="message" rows="4" required minlength="10" maxlength="4000"></textarea>
            </label>

            <label class="help-field">
              <span>{esc(ui['ticketDiagLabel'])}</span>
              <textarea name="diagnostics" rows="3" data-ticket-diagnostics placeholder="{esc('Dán hoặc đính kèm tệp support-bundle.txt từ mục trên...' if lang == 'vi' else 'Paste or attach support-bundle.txt from above...')}"></textarea>
            </label>

            <div class="help-turnstile-wrap">
              <div id="help-turnstile-widget" data-turnstile-mount></div>
            </div>

            <div class="help-ticket-footer">
              <p class="help-privacy-note">{esc(ui['ticketPrivacy'])}</p>
              <button type="submit" class="btn-primary" data-ticket-submit>{esc(ui['ticketSubmit'])}</button>
            </div>
            <div class="help-ticket-status" data-ticket-status hidden></div>
          </form>
        </div>
      </div>
    </section>
  </main>

{footer}

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def render_llms_txt(help_data: dict, hardware: dict) -> str:
    lines = [
        "# NidoOS",
        "",
        f"> NidoOS {RELEASE['version']} LTS is a calm, ad-free, AI-native desktop Linux distribution built on Ubuntu {RELEASE['ubuntu_version']} LTS (`resolute`) with GNOME Wayland (`Nido Calm Shell`), NidoOffice, NidoBox (LocalSend v2.1 LAN sharing & offline OCR), SenBoard 8-language input, and optional NidoAI (1-click OFF).",
        "",
        "## Core Links",
        f"- Website: {SITE_URL}/",
        f"- Hardware Compatibility & Downloads: {SITE_URL}/hardware",
        f"- Help Center (EN): {SITE_URL}/help",
        f"- Help Center (VI): {SITE_URL}/vi/help",
        f"- Official ISO Metadata (JSON): https://downloads.nido-holdings.com/latest.json",
        f"- Official ISO (amd64, {RELEASE['amd64']['size_label']}): {RELEASE['amd64']['url']}",
        f"- Official ISO (arm64, {RELEASE['arm64']['size_label']}): {RELEASE['arm64']['url']}",
        f"- SHA-256 Checksums: {RELEASE['checksums_url']}",
        "- Signed APT Repository: https://apt.nido-holdings.com",
        f"- Public ISO Builder & Issue Tracker: {REPO_URL}",
        f"- Community Forum (GitHub Discussions): {REPO_URL}/discussions",
        f"- Media Kit — English (logos, wallpapers, screenshots, videos, infographics, fact sheet): {PRESS_KIT_EN_URL}",
        f"- Media Kit — Tiếng Việt (logo, hình nền, ảnh, video, infographic, tờ thông tin): {PRESS_KIT_VI_URL}",
        f"- Combined Bilingual Press Kit: {PRESS_KIT_URL}",
        "- Privacy-First Telemetry Stats (Aggregate Zero-PII): https://telemetry.nido-holdings.com/v1/os/stats",
        "",
        "## Hardware Highlights",
        f"- Minimum RAM: 6 GB (8 GB+ recommended); runs smoothly on older Windows laptops, desktop PCs, and Intel MacBooks (MacBook Air 2015 tested live).",
        f"- Listed Hardware Profiles ({len(hardware['devices'])}): " + ", ".join(d["model"]["en"] for d in hardware["devices"]),
        "",
        "## Help Center Guides",
    ]
    for art in help_data["articles"]:
        lines.append(f"### {art['title']['en']} ({SITE_URL}/help#{art['id']})")
        lines.append(art["summary"]["en"])
        for i, st in enumerate(art["steps"]["en"], 1):
            lines.append(f"{i}. {st}")
        for cmd in art.get("commands") or []:
            lines.append(f"Command: `{cmd}`")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_help_index_json(help_data: dict) -> str:
    payload = {
        "schemaVersion": 1,
        "osVersion": RELEASE["version"],
        "helpUrl": f"{SITE_URL}/help",
        "helpUrlVi": f"{SITE_URL}/vi/help",
        "discussionsUrl": f"{REPO_URL}/discussions",
        "articles": [
            {
                "id": a["id"],
                "category": a["category"],
                "urlEn": f"{SITE_URL}/help#{a['id']}",
                "urlVi": f"{SITE_URL}/vi/help#{a['id']}",
                "title": a["title"],
                "summary": a["summary"],
                "tags": a.get("tags") or [],
                "commands": a.get("commands") or [],
            }
            for a in help_data["articles"]
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def render_sitemap(all_locales: list[dict]) -> str:
    home_alts = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["canonical"])}" />'
        for item in all_locales
    )
    home_alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/" />'

    hw_alts = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["hardwareCanonical"])}" />'
        for item in all_locales
    )
    hw_alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/hardware" />'

    help_alts = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(help_canonical_for(item["lang"]))}" />'
        for item in all_locales
    )
    help_alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/help" />'

    urls = []
    for item in all_locales:
        priority = "1.0" if item["lang"] == "en" else "0.9"
        urls.append(
            f"""  <url>
    <loc>{esc(item['canonical'])}</loc>
    <lastmod>{RELEASE['date']}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{priority}</priority>
{home_alts}
  </url>"""
        )
    for item in all_locales:
        priority = "0.9" if item["lang"] == "en" else "0.8"
        urls.append(
            f"""  <url>
    <loc>{esc(item['hardwareCanonical'])}</loc>
    <lastmod>{RELEASE['date']}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{priority}</priority>
{hw_alts}
  </url>"""
        )
    for item in all_locales:
        priority = "0.9" if item["lang"] == "en" else "0.8"
        urls.append(
            f"""  <url>
    <loc>{esc(help_canonical_for(item['lang']))}</loc>
    <lastmod>{RELEASE['date']}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{priority}</priority>
{help_alts}
  </url>"""
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def main() -> None:
    all_locales = load_locales()
    hardware = load_hardware()
    help_data = load_help()
    for loc in all_locales:
        home_html = render_home_page(loc, all_locales, help_data)
        hw_html = render_hardware_page(loc, all_locales, hardware, help_data)
        help_html = render_help_page(loc, all_locales, help_data)
        if loc["lang"] == "en":
            home_path = ROOT / "index.html"
            hw_dir = ROOT / "hardware"
            help_dir = ROOT / "help"
        else:
            home_dir = ROOT / loc["lang"]
            home_dir.mkdir(parents=True, exist_ok=True)
            home_path = home_dir / "index.html"
            hw_dir = home_dir / "hardware"
            help_dir = home_dir / "help"
        hw_dir.mkdir(parents=True, exist_ok=True)
        help_dir.mkdir(parents=True, exist_ok=True)
        hw_path = hw_dir / "index.html"
        help_path = help_dir / "index.html"

        home_path.write_text(home_html, encoding="utf-8")
        hw_path.write_text(hw_html, encoding="utf-8")
        help_path.write_text(help_html, encoding="utf-8")
        print(
            f"Generated {home_path.relative_to(ROOT)} + {hw_path.relative_to(ROOT)} + {help_path.relative_to(ROOT)} "
            f"(lang={loc['lang']}, mediaLang={loc['mediaLang']}, devices={len(hardware['devices'])}, guides={len(help_data['articles'])})"
        )

    (ROOT / "llms.txt").write_text(render_llms_txt(help_data, hardware), encoding="utf-8")
    (ROOT / "help" / "index.json").write_text(render_help_index_json(help_data), encoding="utf-8")
    sitemap_path = ROOT / "sitemap.xml"
    sitemap_path.write_text(render_sitemap(all_locales), encoding="utf-8")
    print(f"Generated llms.txt + help/index.json + {sitemap_path.relative_to(ROOT)} ({len(all_locales) * 3} URLs across {len(all_locales)} locales)")


if __name__ == "__main__":
    main()
