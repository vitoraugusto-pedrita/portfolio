# Vitor Augusto · portfolio

Live at **https://vitor-augusto.netlify.app** (AI Builder & Automation).

Static site: `index.html` (EN/PT), the case videos in `v/`, the sales demo copilot build in `copiloto/` and the Na Pista demo.

| Script | What it builds |
|---|---|
| `build_netlify.py` | `_netlify/`, the folder deployed to Netlify |
| `curriculo/build_cv.py` | resume in EN and PT (HTML + one-page A4 PDF) |
| `banners/build_banners.py` | portfolio cover (1920x1080) and LinkedIn banner (1584x396) |
| `build_videos.py`, `build_icons.py`, `build_copiloto.py`, `build_napista_demo.py` | videos, icons and the two embedded demos |

The scripts render with headless Chrome and use Python (Pillow).

SEO: the agent lives in its own repo, [`seo-agent`](https://github.com/vitoraugusto-pedrita/seo-agent). This repo keeps its config (`seo/site.json`) and its data (see `seo/README.md`).
