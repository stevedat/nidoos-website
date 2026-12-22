# NidoOS Official Website

Static multilingual website for **NidoOS** deployed at [https://nidoos.nido-holdings.com](https://nidoos.nido-holdings.com).

- **Default (English):** `/` (`hreflang="x-default"`) · RSS: `/en/rss.xml`
- **Supported Locales:** `/` (`en`), `/vi` (`vi`), `/ja` (`ja`), `/ko` (`ko`), `/zh` (`zh`), `/de` (`de`), `/fr` (`fr`), `/es` (`es`)
- **Video & Media Language Rule:** `/vi` serves Vietnamese NidoOS clips & screenshots (`web-media/v1/vi/`); English and all other locales serve English NidoOS clips & screenshots (`web-media/v1/en/`), gracefully falling back to `.webp` screenshots when clips are unavailable or reduced motion is active.
- **OS Source & Issue Tracker:** [github.com/stevedat/Nido_OS](https://github.com/stevedat/Nido_OS)

## Regenerating Pages

Edit any dictionary under `locales/<lang>.json` and regenerate all HTML pages + `sitemap.xml`:

```sh
python3 scripts/build_site.py
```

## Deployment

Connected to Vercel (`stevedats-projects/nidoos`) as a pure static site (`vercel.json` defines routing and security headers).

## License

Licensed under the [Apache License 2.0](LICENSE). NidoOS brand marks and screenshots remain copyright Nido Holdings.
