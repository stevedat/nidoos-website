#!/usr/bin/env python3
"""Static multilingual site generator for https://nidoos.nido-holdings.com.

Generates:
  - /index.html (English default, x-default)
  - /{vi,ja,ko,zh,de,fr,es}/index.html
  - /sitemap.xml with complete hreflang alternates

Media language rule:
  - Vietnamese (`vi`) uses Vietnamese NidoOS videos & screenshots (`mediaLang = "vi"`).
  - English (`en`) and all other languages (`ja`, `ko`, `zh`, `de`, `fr`, `es`, ...)
    use English NidoOS videos & screenshots (`mediaLang = "en"`).
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALES_DIR = ROOT / "locales"

LANG_ORDER = ("en", "vi", "ja", "ko", "zh", "de", "fr", "es")

# Live promoted v0.2.1 fallback metadata (hydrated live from latest.json at runtime)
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


def load_locales() -> list[dict]:
    items = []
    for code in LANG_ORDER:
        data = json.loads((LOCALES_DIR / f"{code}.json").read_text(encoding="utf-8"))
        # Enforce video/media language rule strictly: vi -> vi, every other language -> en
        expected_media = "vi" if code == "vi" else "en"
        if data.get("mediaLang") != expected_media:
            raise ValueError(f"locales/{code}.json must set mediaLang={expected_media!r}")
        items.append(data)
    return items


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


def render_page(loc: dict, all_locales: list[dict]) -> str:
    lang = loc["lang"]
    media_lang = loc["mediaLang"]
    shot_base = f"/assets/screenshots/{media_lang}"
    video_base = f"{RELEASE['video_base']}/{media_lang}"

    hreflang_links = "\n".join(
        f'  <link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["canonical"])}" />'
        for item in all_locales
    )
    hreflang_links += '\n  <link rel="alternate" hreflang="x-default" href="https://nidoos.nido-holdings.com/" />'

    og_alternates = "\n".join(
        f'  <meta property="og:locale:alternate" content="{esc(item["locale"])}" />'
        for item in all_locales
        if item["lang"] != lang
    )

    lang_dropdown_items = "\n".join(
        (
            f'              <li><a href="{esc(item["path"])}" lang="{esc(item["lang"])}"'
            + (' aria-current="page" class="active"' if item["lang"] == lang else "")
            + f'><span>{esc(item["nativeName"])}</span><span class="lang-code">{esc(item["shortLabel"])}</span></a></li>'
        )
        for item in all_locales
    )

    footer_lang_links = "\n".join(
        (
            f'          <a href="{esc(item["path"])}" lang="{esc(item["lang"])}"'
            + (' aria-current="page" class="active"' if item["lang"] == lang else "")
            + f'>{esc(item["nativeName"])}</a>'
        )
        for item in all_locales
    )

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

    specs_html = "\n".join(
        f"""            <div class="spec-row">
              <dt>{esc(spec['dt'])}</dt>
              <dd>{spec['dd']}</dd>
            </div>"""
        for spec in loc["install"]["specs"]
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
    "downloadUrl": [
      "{RELEASE['amd64']['url']}",
      "{RELEASE['arm64']['url']}"
    ],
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

    return f"""<!doctype html>
<html lang="{esc(lang)}" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#F3F5F2" />
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <title>{esc(loc['metaTitle'])}</title>
  <meta name="description" content="{esc(loc['metaDescription'])}" />
  <link rel="canonical" href="{esc(loc['canonical'])}" />
{hreflang_links}
  <link rel="alternate" type="application/rss+xml" title="NidoOS Releases (English)" href="https://nidoos.nido-holdings.com/en/rss.xml" />
  <link rel="alternate" type="application/rss+xml" title="NidoOS Releases (Vietnamese)" href="https://nidoos.nido-holdings.com/vi/rss.xml" />

  <meta property="og:site_name" content="NidoOS" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{esc(loc['canonical'])}" />
  <meta property="og:title" content="{esc(loc['metaTitle'])}" />
  <meta property="og:description" content="{esc(loc['metaDescription'])}" />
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
</head>
<body
  data-page-lang="{esc(lang)}"
  data-media-lang="{esc(media_lang)}"
  data-shot-base="{esc(shot_base)}"
  data-video-base="{esc(video_base)}"
>
  <header class="nav">
    <div class="wrap nav-inner">
      <a class="brand" href="{esc(loc['path'])}" aria-label="{esc(loc['nav']['homeLabel'])}">
        {build_logo_svg(lang.upper())}
        <span>NidoOS</span>
      </a>

      <nav class="nav-links" aria-label="Primary">
        <a href="#features">{esc(loc['nav']['features'])}</a>
        <a href="#install">{esc(loc['nav']['install'])}</a>
        <a href="#releases">{esc(loc['nav']['releases'])}</a>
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

        <a class="nav-cta" href="#download">{esc(loc['nav']['download'])}</a>
      </div>
    </div>
  </header>

  <main>
    <section class="hero" id="download">
      <div class="wrap">
        <div class="hero-copy">
          <p class="hero-meta">{meta_line}</p>
          <h1>{esc(loc['hero']['title'])}</h1>
          <p class="hero-sub">{esc(loc['hero']['sub'])}</p>

          <div class="download-dock" role="region" aria-label="{esc(loc['nav']['download'])}">
            <div class="arch-toggle" role="group" aria-label="Architecture">
              <button type="button" class="arch-btn" data-arch="amd64" aria-pressed="true">{esc(loc['hero']['archAmd64'])}</button>
              <button type="button" class="arch-btn" data-arch="arm64" aria-pressed="false">{esc(loc['hero']['archArm64'])}</button>
            </div>
            <a class="btn-download" data-primary-download href="{RELEASE['amd64']['url']}">
              <span>{esc(loc['hero']['downloadBtn'])}</span>
              <span class="btn-size" data-primary-size>{RELEASE['amd64']['size_label']}</span>
            </a>
          </div>

          <details class="verify-drawer">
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

    <section class="band" id="install">
      <div class="wrap split">
        <div>
          <h2>{esc(loc['install']['stepsTitle'])}</h2>
          <ol class="step-list">
{steps_html}
          </ol>
        </div>

        <div>
          <h2>{esc(loc['install']['specsTitle'])}</h2>
          <dl class="spec-rows">
{specs_html}
          </dl>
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

  <footer class="footer">
    <div class="wrap">
      <div class="footer-grid">
        <div class="footer-brand">
          <a class="brand footer-brand-link" href="{esc(loc['path'])}">
            {build_logo_svg(lang.upper() + 'Footer')}
            <span>NidoOS</span>
          </a>
          <p>{esc(loc['footer']['tagline'])}</p>
          <a class="footer-cta" href="#download">{esc(loc['footer']['downloadCta'])}</a>
        </div>

        <div class="footer-col">
          <h3>{esc(loc['footer']['colProduct'])}</h3>
          <a href="#features">{esc(loc['nav']['features'])}</a>
          <a href="#install">{esc(loc['nav']['install'])}</a>
          <a href="#releases">{esc(loc['nav']['releases'])}</a>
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
  </footer>

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def render_sitemap(all_locales: list[dict]) -> str:
    alt_block = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(item["canonical"])}" />'
        for item in all_locales
    )
    alt_block += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="https://nidoos.nido-holdings.com/" />'

    urls = []
    for item in all_locales:
        priority = "1.0" if item["lang"] == "en" else "0.9"
        urls.append(
            f"""  <url>
    <loc>{esc(item['canonical'])}</loc>
    <lastmod>{RELEASE['date']}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{priority}</priority>
{alt_block}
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
    for loc in all_locales:
        html_out = render_page(loc, all_locales)
        if loc["lang"] == "en":
            out_path = ROOT / "index.html"
        else:
            out_dir = ROOT / loc["lang"]
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / "index.html"
        out_path.write_text(html_out, encoding="utf-8")
        print(f"Generated {out_path.relative_to(ROOT)} (lang={loc['lang']}, mediaLang={loc['mediaLang']})")

    sitemap_path = ROOT / "sitemap.xml"
    sitemap_path.write_text(render_sitemap(all_locales), encoding="utf-8")
    print(f"Generated {sitemap_path.relative_to(ROOT)} ({len(all_locales)} locales)")


if __name__ == "__main__":
    main()
