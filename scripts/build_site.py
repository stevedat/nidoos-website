#!/usr/bin/env python3
"""Static multilingual site generator for https://nidoos.nido-holdings.com.

Generates:
  - Homepage (pure product showcase, no direct ISO downloads):
      /index.html (English default, x-default)
      /{vi,ja,ko,zh,de,fr,es}/index.html
  - Hardware Compatibility & Downloads subpage:
      /hardware/index.html (English default, x-default)
      /{vi,ja,ko,zh,de,fr,es}/hardware/index.html
  - /sitemap.xml with complete hreflang alternates for both routes

Media language rule:
  - Vietnamese (`vi`) uses Vietnamese NidoOS videos & screenshots (`mediaLang = "vi"`).
  - English (`en`) and all other languages (`ja`, `ko`, `zh`, `de`, `fr`, `es`, ...)
    use English NidoOS videos & screenshots (`mediaLang = "en"`).
"""

from __future__ import annotations

import html
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALES_DIR = ROOT / "locales"
HARDWARE_DATA_PATH = ROOT / "data" / "hardware.json"

LANG_ORDER = ("en", "vi", "ja", "ko", "zh", "de", "fr", "es")
FILTER_ORDER = ("all", "macbook", "laptop", "desktop-intel", "ryzen")

# Live promoted v0.2.1 fallback metadata (hydrated live from latest.json at runtime on /hardware)
RELEASE = {
    "version": "0.2.1",
    "ubuntu_version": "26.04",
    "release_id": "v0.2.1",
    "date": "2026-12-21",
    "cdn_base": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev",
    "amd64": {
        "url": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-amd64.iso",
        "size_label": "5.25 GiB",
        "sha256": "0fc91cbfbd7305d29fb2905239d01cad6c73226af3b3124e93ba283c1bf2aed5",
        "manifest_url": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-amd64.manifest",
    },
    "arm64": {
        "url": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-arm64.iso",
        "size_label": "3.50 GiB",
        "sha256": "e6bd9d59e65cdc18527332b039cabd8f47b551cfc5301687c65094f0508638cc",
        "manifest_url": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/NidoOS-desktop-arm64.manifest",
    },
    "checksums_url": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/SHA256SUMS.txt",
    "release_manifest_url": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/releases/v0.2.1/release-manifest.json",
    "video_base": "https://pub-1972d169061247c2aec05aa7ba69026f.r2.dev/web-media/v1",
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
    canon_key = "hardwareCanonical" if page_kind == "hardware" else "canonical"
    x_default_url = (
        "https://nidoos.nido-holdings.com/hardware"
        if page_kind == "hardware"
        else "https://nidoos.nido-holdings.com/"
    )

    hreflang_links = "\n".join(
        f'  <link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item[canon_key])}" />'
        for item in all_locales
    )
    hreflang_links += f'\n  <link rel="alternate" hreflang="x-default" href="{esc(x_default_url)}" />'

    og_alternates = "\n".join(
        f'  <meta property="og:locale:alternate" content="{esc(item["locale"])}" />'
        for item in all_locales
        if item["lang"] != lang
    )

    return f"""<!doctype html>
<html lang="{esc(lang)}" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#F3F5F2" />
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <link rel="canonical" href="{esc(canonical)}" />
{hreflang_links}
  <link rel="alternate" type="application/rss+xml" title="NidoOS Releases (English)" href="https://nidoos.nido-holdings.com/en/rss.xml" />
  <link rel="alternate" type="application/rss+xml" title="NidoOS Releases (Vietnamese)" href="https://nidoos.nido-holdings.com/vi/rss.xml" />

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
  <link rel="stylesheet" href="/assets/styles.css" />{json_ld}
</head>"""


def build_header(loc: dict, all_locales: list[dict], *, page_kind: str) -> str:
    lang = loc["lang"]
    path_key = "hardwarePath" if page_kind == "hardware" else "path"
    home_prefix = "" if loc["path"] == "/" else loc["path"]
    features_href = "#features" if page_kind == "home" else f"{home_prefix}/#features"
    releases_href = "#releases" if page_kind == "home" else f"{home_prefix}/#releases"
    hardware_href = loc["hardwarePath"]
    cta_href = "#get-iso" if page_kind == "hardware" else loc["hardwarePath"]
    cta_label = loc["hero"]["downloadBtn"] if page_kind == "hardware" else loc["nav"]["cta"]

    lang_dropdown_items = "\n".join(
        (
            f'              <li><a href="{esc(item[path_key])}" lang="{esc(item["lang"])}"'
            + (' aria-current="page" class="active"' if item["lang"] == lang else "")
            + f'><span>{esc(item["nativeName"])}</span><span class="lang-code">{esc(item["shortLabel"])}</span></a></li>'
        )
        for item in all_locales
    )

    hw_active_attr = ' aria-current="page" class="active"' if page_kind == "hardware" else ""

    return f"""  <header class="nav">
    <div class="wrap nav-inner">
      <a class="brand" href="{esc(loc['path'])}" aria-label="{esc(loc['nav']['homeLabel'])}">
        {build_logo_svg(lang.upper() + ('Hw' if page_kind == 'hardware' else ''))}
        <span>NidoOS</span>
      </a>

      <nav class="nav-links" aria-label="Primary">
        <a href="{esc(features_href)}">{esc(loc['nav']['features'])}</a>
        <a href="{esc(hardware_href)}"{hw_active_attr}>{esc(loc['nav']['hardware'])}</a>
        <a href="{esc(releases_href)}">{esc(loc['nav']['releases'])}</a>
      </nav>

      <div class="nav-controls">
        <a class="icon-btn" href="https://github.com/stevedat/NidoOS" target="_blank" rel="noopener noreferrer" aria-label="GitHub" title="GitHub">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2Z" />
          </svg>
        </a>

        <button type="button" class="icon-btn" data-theme-toggle aria-label="{esc(loc['nav']['themeLabel'])}" title="{esc(loc['nav']['themeLabel'])}">
          <svg data-icon-moon width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
          </svg>
          <svg data-icon-sun width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" hidden>
            <circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
          </svg>
        </button>

        <details class="lang-menu" data-lang-menu>
          <summary aria-label="{esc(loc['nav']['langLabel'])}">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <circle cx="12" cy="12" r="10" /><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" />
            </svg>
            <span>{esc(loc['shortLabel'])}</span>
          </summary>
          <ul class="lang-list" role="menu">
{lang_dropdown_items}
          </ul>
        </details>

        <a class="nav-cta" href="{esc(cta_href)}">{esc(cta_label)}</a>
      </div>
    </div>
  </header>"""


def build_footer(loc: dict, all_locales: list[dict], *, page_kind: str) -> str:
    lang = loc["lang"]
    path_key = "hardwarePath" if page_kind == "hardware" else "path"
    home_prefix = "" if loc["path"] == "/" else loc["path"]
    features_href = "#features" if page_kind == "home" else f"{home_prefix}/#features"
    releases_href = "#releases" if page_kind == "home" else f"{home_prefix}/#releases"
    footer_cta_href = "#get-iso" if page_kind == "hardware" else loc["hardwarePath"]

    footer_lang_links = "\n".join(
        (
            f'          <a href="{esc(item[path_key])}" lang="{esc(item["lang"])}"'
            + (' aria-current="page" class="active"' if item["lang"] == lang else "")
            + f'>{esc(item["nativeName"])}</a>'
        )
        for item in all_locales
    )

    return f"""  <footer class="footer">
    <div class="wrap">
      <div class="footer-grid">
        <div class="footer-brand">
          <a class="brand footer-brand-link" href="{esc(loc['path'])}">
            {build_logo_svg(lang.upper() + ('HwFooter' if page_kind == 'hardware' else 'Footer'))}
            <span>NidoOS</span>
          </a>
          <p>{esc(loc['footer']['tagline'])}</p>
          <a class="footer-cta" href="{esc(footer_cta_href)}">{esc(loc['footer']['downloadCta'])}</a>
        </div>

        <div class="footer-col">
          <h3>{esc(loc['footer']['colProduct'])}</h3>
          <a href="{esc(features_href)}">{esc(loc['nav']['features'])}</a>
          <a href="{esc(loc['hardwarePath'])}">{esc(loc['nav']['hardware'])}</a>
          <a href="{esc(releases_href)}">{esc(loc['nav']['releases'])}</a>
          <a href="https://apt.nido-holdings.com/">{esc(loc['footer']['apt'])}</a>
        </div>

        <div class="footer-col">
          <h3>{esc(loc['footer']['colResources'])}</h3>
          <a href="https://github.com/stevedat/NidoOS">GitHub</a>
          <a href="https://github.com/stevedat/NidoOS/issues">{esc(loc['footer']['issues'])}</a>
          <a href="https://github.com/stevedat/NidoOS/discussions">{esc(loc['footer']['discussions'])}</a>
          <a href="{esc(loc['rssPath'])}">RSS</a>
          <a href="mailto:contact@nido-holdings.com">contact@nido-holdings.com</a>
        </div>

        <div class="footer-col footer-langs">
          <h3>{esc(loc['footer']['colLanguages'])}</h3>
          <div class="footer-lang-grid">
{footer_lang_links}
          </div>
        </div>
      </div>

      <div class="footer-legal">
        <span>Nido Holdings &middot; <a href="https://nido-holdings.com">nido-holdings.com</a></span>
        <span>{esc(loc['footer']['legal'])}</span>
      </div>
    </div>
  </footer>"""


def render_home_page(loc: dict, all_locales: list[dict]) -> str:
    lang = loc["lang"]
    media_lang = loc["mediaLang"]
    shot_base = f"/assets/screenshots/{media_lang}"
    video_base = f"{RELEASE['video_base']}/{media_lang}"

    feature_items = loc["features"]["items"]
    first_feat = feature_items[0]

    feature_buttons_html = []
    for idx, feat in enumerate(feature_items):
        is_first = idx == 0
        feature_buttons_html.append(
            f"""            <button
              type="button"
              class="feature-item"
              role="tab"
              aria-selected="{'true' if is_first else 'false'}"
              data-feature-btn
              data-clip="{esc(feat['id'])}"
              data-poster="{esc(feat['poster'])}"
              data-alt="{esc(feat['alt'])}"
            >
              <span class="feature-item-title">{esc(feat['title'])}</span>
              <span class="feature-item-desc">{esc(feat['desc'])}</span>
            </button>"""
        )

    family_rows_html = "\n".join(
        f"""            <div class="compat-row">
              <h3>{esc(fam['title'])}</h3>
              <p>{esc(fam['desc'])}</p>
            </div>"""
        for fam in loc["compatTeaser"]["families"]
    )

    release_bullets_html = "\n".join(
        f"            <li>{bullet}</li>" for bullet in loc["releases"]["bullets"]
    )

    meta_line = loc["hero"]["meta"].replace(
        "{version}", f'<strong data-release-version>{RELEASE["version"]}</strong>'
    )

    caption_html = (
        f'\n          <figcaption class="stage-caption">{esc(loc["hero"]["heroCaption"])}</figcaption>'
        if loc["hero"].get("heroCaption")
        else ""
    )
    feat_sub_html = (
        f'\n          <p>{esc(loc["features"]["sub"])}</p>'
        if loc["features"].get("sub")
        else ""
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
    "url": "https://nidoos.nido-holdings.com/",
    "releaseNotes": "https://nidoos.nido-holdings.com/#releases",
    "license": "https://github.com/stevedat/NidoOS/blob/main/LICENSE",
    "offers": {{
      "@type": "Offer",
      "price": "0",
      "priceCurrency": "USD"
    }},
    "publisher": {{
      "@type": "Organization",
      "name": "Nido Holdings",
      "url": "https://nido-holdings.com",
      "email": "contact@nido-holdings.com"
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
    header = build_header(loc, all_locales, page_kind="home")
    footer = build_footer(loc, all_locales, page_kind="home")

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
      <div class="wrap">
        <div class="hero-copy">
          <p class="hero-meta">{meta_line}</p>
          <h1>{esc(loc['hero']['title'])}</h1>
          <p class="hero-sub">{esc(loc['hero']['sub'])}</p>

          <div class="hero-actions">
            <a class="btn-primary" href="{esc(loc['hardwarePath'])}">{esc(loc['hero']['primaryCta'])}</a>
            <a class="btn-secondary" href="#features">{esc(loc['hero']['secondaryCta'])}</a>
          </div>
        </div>

        <figure class="hero-stage">
          <div class="media-stage" data-media-stage="hero" data-clip="hero">
            <img
              class="stage-poster"
              src="{esc(shot_base)}/desktop.webp"
              width="1280"
              height="800"
              fetchpriority="high"
              alt="{esc(loc['hero']['heroVideoAlt'])}"
            />
            <video
              class="stage-video"
              muted
              loop
              playsinline
              preload="none"
              poster="{esc(shot_base)}/desktop.webp"
              aria-hidden="true"
            ></video>
            <button
              type="button"
              class="stage-playback-btn"
              data-playback-toggle
              data-pause-label="{esc(loc['features']['pauseVideo'])}"
              data-play-label="{esc(loc['features']['playVideo'])}"
              aria-label="{esc(loc['features']['pauseVideo'])}"
              hidden
            >
              <svg data-icon-pause width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1" /><rect x="14" y="4" width="4" height="16" rx="1" /></svg>
              <svg data-icon-play width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" hidden><polygon points="6,4 20,12 6,20" /></svg>
            </button>
          </div>{caption_html}
        </figure>
      </div>
    </section>

    <section class="band" id="features">
      <div class="wrap">
        <div class="section-head">
          <h2>{esc(loc['features']['title'])}</h2>{feat_sub_html}
        </div>

        <div class="feature-showcase">
          <div class="feature-list" role="tablist" aria-label="{esc(loc['features']['listLabel'])}">
{chr(10).join(feature_buttons_html)}
          </div>

          <div class="feature-stage-col">
            <div class="media-stage feature-stage" data-media-stage="feature" data-clip="{esc(first_feat['id'])}">
              <img
                class="stage-poster"
                data-feature-poster
                src="{esc(shot_base)}/{esc(first_feat['poster'])}.webp"
                width="1280"
                height="800"
                loading="lazy"
                alt="{esc(first_feat['alt'])}"
              />
              <video
                class="stage-video"
                data-feature-video
                muted
                loop
                playsinline
                preload="none"
                poster="{esc(shot_base)}/{esc(first_feat['poster'])}.webp"
                aria-hidden="true"
              ></video>
              <button
                type="button"
                class="stage-playback-btn"
                data-playback-toggle
                data-pause-label="{esc(loc['features']['pauseVideo'])}"
                data-play-label="{esc(loc['features']['playVideo'])}"
                aria-label="{esc(loc['features']['pauseVideo'])}"
                hidden
              >
                <svg data-icon-pause width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1" /><rect x="14" y="4" width="4" height="16" rx="1" /></svg>
                <svg data-icon-play width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" hidden><polygon points="6,4 20,12 6,20" /></svg>
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="compatibility">
      <div class="wrap split compat-teaser">
        <div class="compat-teaser-lead">
          <h2>{esc(loc['compatTeaser']['title'])}</h2>
          <p class="prose">{esc(loc['compatTeaser']['sub'])}</p>
          <a class="btn-primary compat-cta" href="{esc(loc['hardwarePath'])}">{esc(loc['compatTeaser']['cta'])}</a>
        </div>

        <div class="compat-rows">
{family_rows_html}
        </div>
      </div>
    </section>

    <section class="band" id="releases">
      <div class="wrap split">
        <div>
          <h2>{esc(loc['releases']['title'])}</h2>
          <ul class="release-bullets">
{release_bullets_html}
          </ul>
          <div class="inline-links">
            <a href="https://github.com/stevedat/NidoOS/blob/main/CHANGELOG.md">{esc(loc['releases']['changelog'])}</a>
            <a href="{esc(loc['rssPath'])}">{esc(loc['releases']['rss'])}</a>
            <a href="https://github.com/stevedat/NidoOS/releases">{esc(loc['releases']['ghReleases'])}</a>
          </div>
        </div>

        <div>
          <h2>{esc(loc['releases']['licenseTitle'])}</h2>
          <p class="prose">{esc(loc['releases']['licenseP1'])}</p>
          <p class="prose">{loc['releases']['licenseP2']}</p>
          <div class="inline-links">
            <a href="https://github.com/stevedat/NidoOS/blob/main/LICENSE">{esc(loc['releases']['licenseLink'])}</a>
            <a href="https://github.com/stevedat/NidoOS/blob/main/THIRD_PARTY_PROVENANCE.md">{esc(loc['releases']['provenanceLink'])}</a>
            <a href="https://github.com/stevedat/NidoOS/blob/main/docs/SECURITY.md">{esc(loc['releases']['securityLink'])}</a>
            <a href="https://github.com/stevedat/NidoOS/blob/main/CONTRIBUTING.md">{esc(loc['releases']['contributingLink'])}</a>
          </div>
        </div>
      </div>
    </section>
  </main>

{footer}

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def render_hardware_page(loc: dict, all_locales: list[dict], hardware: dict) -> str:
    lang = loc["lang"]
    hw = loc["hardwarePage"]
    devices = hardware["devices"]

    # Compute exact counts per filter pill
    counts: dict[str, int] = {"all": len(devices)}
    for fk in FILTER_ORDER[1:]:
        counts[fk] = sum(1 for d in devices if fk in d["categories"])

    filter_buttons_html = "\n".join(
        f"""            <button
              type="button"
              class="hw-filter-btn"
              data-hw-filter="{esc(fk)}"
              aria-pressed="{'true' if fk == 'all' else 'false'}"
            >
              <span>{esc(hw['filters'][fk])}</span>
              <span class="hw-filter-count">{counts[fk]}</span>
            </button>"""
        for fk in FILTER_ORDER
    )

    tiers_html = "\n".join(
        f"""          <div class="hw-tier">
            <div class="hw-tier-name">{esc(tier['name'])}</div>
            <div class="hw-tier-mem mono">{esc(tier['mem'])}</div>
            <div class="hw-tier-cpu">{esc(tier['cpu'])}</div>
            <p class="hw-tier-note">{esc(tier['note'])}</p>
          </div>"""
        for tier in hw["tiers"]
    )

    cols = hw["columns"]
    rows_html = []
    for dev in devices:
        model_name = dev["model"].get(lang) or dev["model"]["en"]
        note_text = dev["note"].get(lang) or dev["note"]["en"]
        arch = dev["arch"]
        status_key = dev["status"]
        method_key = dev["method"]
        status_label = hw["statuses"][status_key]
        method_label = hw["methods"][method_key]
        cats_attr = " ".join(dev["categories"])
        btn_label = hw["useArchBtn"].replace("{arch}", arch)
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
        if dev["ramMin"] != dev["ramRec"]:
            ram_html = (
                f'<span class="hw-mem-main">{esc(dev["ramMin"])}</span>'
                f'<span class="hw-mem-sub">→ {esc(dev["ramRec"])}</span>'
            )
        else:
            ram_html = f'<span class="hw-mem-main">{esc(dev["ramMin"])}</span>'

        rows_html.append(
            f"""            <tr
              class="hw-row"
              data-hw-row
              data-categories="{esc(cats_attr)}"
              data-arch="{esc(arch)}"
              data-device-id="{esc(dev['id'])}"
              data-device-name="{esc(model_name)}"
              data-method-label="{esc(method_label)}"
              data-search-haystack="{esc(haystack)}"
            >
              <td class="hw-cell-device" data-label="{esc(cols['device'])}">
                <div class="hw-device-name">{esc(model_name)}</div>
                <p class="hw-device-note">{esc(note_text)}</p>
              </td>
              <td class="hw-cell-platform" data-label="{esc(cols['platform'])}">
                <span>{esc(dev['chip'])}</span>
              </td>
              <td class="hw-cell-mem" data-label="{esc(cols['memory'])}">
                {ram_html}
              </td>
              <td class="hw-cell-build" data-label="{esc(cols['build'])}">
                <code class="hw-arch-tag">{esc(arch)}</code>
                <span class="hw-method-text">{esc(method_label)}</span>
              </td>
              <td class="hw-cell-status" data-label="{esc(cols['status'])}">
                <span class="hw-status hw-status-{esc(status_key)}">{esc(status_label)}</span>
              </td>
              <td class="hw-cell-action" data-label="{esc(cols['action'])}">
                <button
                  type="button"
                  class="hw-select-btn"
                  data-select-device
                  data-arch="{esc(arch)}"
                  data-default-label="{esc(btn_label)}"
                  data-selected-label="{esc(hw['usingArchBtn'])}"
                >{esc(btn_label)}</button>
              </td>
            </tr>"""
        )

    steps_html = "\n".join(
        f"""            <li>
              <span class="step-idx">0{i + 1}</span>
              <div>
                <strong>{esc(step['title'])}</strong>
                <span>{esc(step['desc'])}</span>
              </div>
            </li>"""
        for i, step in enumerate(loc["install"]["steps"])
    )

    preflight_html = "\n".join(
        f"""            <div class="preflight-item">
              <h3>{esc(item['title'])}</h3>
              <p>{esc(item['desc'])}</p>
            </div>"""
        for item in hw["preflightItems"]
    )

    download_title = hw["downloadTitle"].replace(
        "{version}", f'<span data-release-version>{RELEASE["version"]}</span>'
    )
    lab_note = hardware["labVerifiedNote"].get(lang) or hardware["labVerifiedNote"]["en"]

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
    "url": "https://nidoos.nido-holdings.com/hardware",
    "downloadUrl": [
      "{RELEASE['amd64']['url']}",
      "{RELEASE['arm64']['url']}"
    ],
    "memoryRequirements": "6 GB RAM minimum (8–16 GB recommended, 16 GB+ for offline local AI)",
    "storageRequirements": "25 GB SSD minimum",
    "processorRequirements": "Intel Core Gen 6+, AMD Ryzen 1000+, or ARM64 UEFI",
    "license": "https://github.com/stevedat/NidoOS/blob/main/LICENSE",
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
    header = build_header(loc, all_locales, page_kind="hardware")
    footer = build_footer(loc, all_locales, page_kind="hardware")

    return f"""{head}
<body data-page-lang="{esc(lang)}" data-page-kind="hardware">
{header}

  <main>
    <section class="hw-hero" id="get-iso">
      <div class="wrap">
        <div class="hw-hero-head">
          <h1>{esc(hw['title'])}</h1>
          <p class="hw-hero-lead">{esc(hw['lead'])}</p>
        </div>

        <div class="hw-tiers" aria-label="Requirements">
{tiers_html}
        </div>

        <div class="hw-download-panel" role="region" aria-label="{esc(loc['hero']['downloadBtn'])}">
          <div class="hw-download-top">
            <div>
              <h2 class="hw-download-title">{download_title}</h2>
              <p
                class="hw-selected-hint"
                data-selected-hint
                data-default-hint="{esc(hw['selectedHintDefault'])}"
                data-hint-template="{esc(hw['selectedHintActive'])}"
              >{esc(hw['selectedHintDefault'])}</p>
            </div>

            <div class="download-dock hw-dock">
              <div class="arch-toggle" role="group" aria-label="Architecture">
                <button type="button" class="arch-btn" data-arch="amd64" aria-pressed="true">{esc(loc['hero']['archAmd64'])}</button>
                <button type="button" class="arch-btn" data-arch="arm64" aria-pressed="false">{esc(loc['hero']['archArm64'])}</button>
              </div>
              <a class="btn-download" data-primary-download href="{RELEASE['amd64']['url']}">
                <span>{esc(loc['hero']['downloadBtn'])}</span>
                <span class="btn-size" data-primary-size>{RELEASE['amd64']['size_label']}</span>
              </a>
            </div>
          </div>

          <details class="verify-drawer hw-verify">
            <summary>{esc(loc['hero']['verifySummary'])}</summary>
            <div class="verify-panel">
              <div class="verify-row">
                <span class="mono" data-active-sha>{RELEASE['amd64']['sha256']}</span>
                <button type="button" class="copy-btn" data-copy-active-sha data-copy-value="{RELEASE['amd64']['sha256']}" data-copied-label="{esc(loc['hero']['copied'])}">{esc(loc['hero']['copySha'])}</button>
              </div>
              <div class="verify-row">
                <span class="mono">sha256sum --ignore-missing -c SHA256SUMS.txt</span>
                <button type="button" class="copy-btn" data-copy-value="sha256sum --ignore-missing -c SHA256SUMS.txt" data-copied-label="{esc(loc['hero']['copied'])}">{esc(loc['hero']['copyCmd'])}</button>
              </div>
              <div class="verify-links">
                <a data-checksums-link href="{RELEASE['checksums_url']}">SHA256SUMS.txt</a>
                <a data-release-manifest-link href="{RELEASE['release_manifest_url']}">release-manifest.json</a>
                <a data-active-pkg-manifest href="{RELEASE['amd64']['manifest_url']}">{esc(loc['hero']['pkgManifestLabel'])}</a>
                <a href="{RELEASE['cdn_base']}/latest.json">latest.json</a>
                <a href="https://apt.nido-holdings.com/">{esc(loc['hero']['aptLabel'])}</a>
              </div>
            </div>
          </details>
        </div>
      </div>
    </section>

    <section class="band hw-matrix-band" id="matrix" data-hw-matrix>
      <div class="wrap">
        <div class="hw-matrix-head">
          <h2>{esc(hw['matrixTitle'])}</h2>
          <div class="hw-lab-note">
            <p>{esc(lab_note)}</p>
            <a href="https://github.com/stevedat/NidoOS/discussions" target="_blank" rel="noopener noreferrer">{esc(hw['reportCta'])}</a>
          </div>
        </div>

        <div class="hw-toolbar">
          <div class="hw-filters" role="group" aria-label="{esc(hw['matrixTitle'])}">
{filter_buttons_html}
          </div>

          <div class="hw-search-wrap">
            <input
              type="search"
              class="hw-search-input"
              data-hw-search
              placeholder="{esc(hw['searchPlaceholder'])}"
              aria-label="{esc(hw['searchPlaceholder'])}"
              autocomplete="off"
            />
          </div>
        </div>

        <div class="hw-table-wrap">
          <table class="hw-table">
            <thead>
              <tr>
                <th scope="col">{esc(cols['device'])}</th>
                <th scope="col">{esc(cols['platform'])}</th>
                <th scope="col">{esc(cols['memory'])}</th>
                <th scope="col">{esc(cols['build'])}</th>
                <th scope="col">{esc(cols['status'])}</th>
                <th scope="col">{esc(cols['action'])}</th>
              </tr>
            </thead>
            <tbody>
{chr(10).join(rows_html)}
            </tbody>
          </table>
          <p class="hw-empty" data-hw-empty hidden>{esc(hw['emptyState'])}</p>
        </div>
      </div>
    </section>

    <section class="band" id="guide">
      <div class="wrap split">
        <div>
          <h2>{esc(loc['install']['stepsTitle'])}</h2>
          <ol class="step-list">
{steps_html}
          </ol>
        </div>

        <div>
          <h2>{esc(hw['preflightTitle'])}</h2>
          <div class="preflight-list">
{preflight_html}
          </div>
        </div>
      </div>
    </section>
  </main>

{footer}

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def render_sitemap(all_locales: list[dict]) -> str:
    home_alts = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["canonical"])}" />'
        for item in all_locales
    )
    home_alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="https://nidoos.nido-holdings.com/" />'

    hw_alts = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["hardwareCanonical"])}" />'
        for item in all_locales
    )
    hw_alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="https://nidoos.nido-holdings.com/hardware" />'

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
    for loc in all_locales:
        home_html = render_home_page(loc, all_locales)
        hw_html = render_hardware_page(loc, all_locales, hardware)
        if loc["lang"] == "en":
            home_path = ROOT / "index.html"
            hw_dir = ROOT / "hardware"
        else:
            home_dir = ROOT / loc["lang"]
            home_dir.mkdir(parents=True, exist_ok=True)
            home_path = home_dir / "index.html"
            hw_dir = home_dir / "hardware"
        hw_dir.mkdir(parents=True, exist_ok=True)
        hw_path = hw_dir / "index.html"

        home_path.write_text(home_html, encoding="utf-8")
        hw_path.write_text(hw_html, encoding="utf-8")
        print(
            f"Generated {home_path.relative_to(ROOT)} + {hw_path.relative_to(ROOT)} "
            f"(lang={loc['lang']}, mediaLang={loc['mediaLang']}, devices={len(hardware['devices'])})"
        )

    sitemap_path = ROOT / "sitemap.xml"
    sitemap_path.write_text(render_sitemap(all_locales), encoding="utf-8")
    print(f"Generated {sitemap_path.relative_to(ROOT)} ({len(all_locales) * 2} URLs across {len(all_locales)} locales)")


if __name__ == "__main__":
    main()
