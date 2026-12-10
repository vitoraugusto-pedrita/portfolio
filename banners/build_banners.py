"""Banners com a identidade do portfólio (Figtree + as quatro cores do funil).

- banner_portfolio_<lang>.png: 1920x1080 (16:9), capa do portfólio
- banner_linkedin_<lang>.png: 1584x396 (tamanho recomendado pelo LinkedIn, 4:1); o texto fica à direita,
  longe da foto de perfil, que cobre o canto inferior esquerdo
Uso: python build_banners.py   (precisa do Chrome; busca a Figtree no Google Fonts)
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

T = {
    "pt": dict(badge="Aberto a vagas remotas", h1a="Design que", h1b="move o funil.",
               sub="Growth Designer e Creative Technologist. Vídeo com IA, dados e ferramentas para marketing, vendas e CS.",
               stages=[("Atrair", "Motor de vídeo com IA"), ("Nutrir", "Webinars com agente"), ("Converter", "Copiloto de vendas"), ("Reter", "Na Pista")],
               li_sub="Growth & Motion Design · vídeo com IA, automação e ferramentas para marketing, vendas e CS",
               li_tag="Portfólio no link do perfil"),
    # EN atualizado em 2026-12-10 para o posicionamento Marketing AI & Automation (frases do site e números do currículo)
    "en": dict(badge="Open to remote roles", h1a="AI tools that do", h1b="the repetitive work.", h1_size=100,
               sub="Marketing AI & Automation. I build agents, content pipelines and tools for B2B marketing and sales.",
               stages=[("Attract", "In-house video engine"), ("Nurture", "Webinars run by an AI agent"),
                       ("Convert", "Sales demo copilot"), ("Retain", "Na Pista training")],
               measure=("Measure", "Creative dashboard, from hook to LTV"),
               stats=[("38 min", "to a first video cut, down from 3 days"), ("20/28", "webinar tasks start from an AI draft"),
                      ("1,611", "sales copilot sessions")],
               url="vitor-augusto.netlify.app",
               li_sub="Marketing AI & Automation · agents, content pipelines and generative AI for B2B marketing",
               li_tag="vitor-augusto.netlify.app"),
}

BASE = """
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=block">
<style>
:root { --bg:#FBFAF8; --ink:#111827; --ink-2:#4B5563; --ink-3:#8A919E; --line:#E8E6E1;
  --orange:#F26A1B; --green:#0E9F6E; --blue:#2E5BFF; --violet:#7A5AF8; }
* { box-sizing: border-box; margin: 0; }
html, body { width: %(w)spx; height: %(h)spx; overflow: hidden; }
body { font-family: Figtree, sans-serif; color: var(--ink); -webkit-font-smoothing: antialiased; }
.hl { background: linear-gradient(90deg, var(--orange), var(--green) 38%%, var(--blue) 70%%, var(--violet)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.mark { display: inline-grid; grid-template-columns: repeat(2, 1fr); }
.mark i { border-radius: 50%%; display: block; }
</style>"""


def mark(size, gap):
    return (f'<span class="mark" style="gap:{gap}px">' + "".join(
        f'<i style="width:{size}px;height:{size}px;background:var(--{c})"></i>' for c in ("orange", "green", "blue", "violet")) + "</span>")


def funnel_v(stages, compact=False):
    """Funil vertical: 4 faixas que estreitam, como as etapas do site (compact: mais baixo, sobra espaço para o Medir)."""
    cols = ["orange", "green", "blue", "violet"]
    w0, w1, h, gap = (640, 330, 140, 12) if compact else (640, 250, 148, 14)
    rows = ""
    for i, (st, proj) in enumerate(stages):
        top = w0 - (w0 - w1) * i / 4
        bot = w0 - (w0 - w1) * (i + 1) / 4
        inset = (top - bot) / 2
        clip = f"polygon(0 0, 100% 0, calc(100% - {inset}px) 100%, {inset}px 100%)"
        rows += (f'<div style="width:{top}px;height:{h}px;margin:0 auto {gap}px;background:var(--{cols[i]});clip-path:{clip};'
                 f'display:flex;flex-direction:column;justify-content:center;align-items:center;color:#fff;text-align:center">'
                 f'<b style="font-size:34px;font-weight:800;letter-spacing:-.01em">{st}</b>'
                 f'<span style="font-size:21px;font-weight:600;opacity:.92;margin-top:2px">{proj}</span></div>')
    return f'<div style="width:{w0}px">{rows}</div>'


def stats_row(stats):
    cols = ["orange", "green", "blue"]
    return ('<div style="display:flex;gap:44px;margin-top:52px">' + "".join(
        f'<div style="max-width:270px"><b style="display:block;font-size:56px;font-weight:800;letter-spacing:-.03em;line-height:1;color:var(--{cols[i]})">{n}</b>'
        f'<span style="display:block;font-size:22px;line-height:1.3;color:var(--ink-2);font-weight:500;margin-top:10px">{d}</span></div>'
        for i, (n, d) in enumerate(stats)) + "</div>")


def portfolio(lang):
    t = T[lang]
    top = 250 if t.get("stats") else 300
    stats = stats_row(t["stats"]) if t.get("stats") else ""
    url = (f'<div style="position:absolute;right:130px;top:124px;font-size:28px;font-weight:700;color:var(--ink-2)">{t["url"]} →</div>'
           if t.get("url") else "")
    measure = ""
    if t.get("measure"):
        st, proj = t["measure"]
        measure = (f'<div style="margin:6px auto 0;width:420px;padding:20px 0;border-radius:99px;background:var(--ink);color:#fff;text-align:center">'
                   f'<b style="font-size:30px;font-weight:800">{st}</b><span style="display:block;font-size:20px;font-weight:600;opacity:.85;margin-top:2px">{proj}</span></div>')
    funnel_top = 190 if measure else 210
    return (BASE % {"w": 1920, "h": 1080}) + f"""
<body style="background:var(--bg)">
<div style="position:absolute;inset:0;background:radial-gradient(900px 600px at 82% 30%, #FFF1E6 0, transparent 60%), radial-gradient(800px 600px at 95% 95%, #F1EDFF 0, transparent 60%)"></div>
<div style="position:absolute;left:0;right:0;bottom:0;height:16px;background:linear-gradient(90deg,var(--orange),var(--green) 38%,var(--blue) 70%,var(--violet))"></div>
<div style="position:absolute;left:130px;top:120px;display:flex;align-items:center;gap:18px;font-size:34px;font-weight:800">{mark(17, 6)}Vitor Augusto</div>
{url}
<div style="position:absolute;left:130px;top:{top}px;width:1000px">
  <span style="display:inline-flex;align-items:center;gap:14px;padding:12px 24px;border-radius:99px;background:#fff;border:2px solid var(--line);font-size:26px;font-weight:600;color:var(--ink-2)"><i style="width:14px;height:14px;border-radius:50%;background:var(--green);display:block"></i>{t['badge']}</span>
  <h1 style="font-size:{t.get('h1_size', 124)}px;line-height:1;letter-spacing:-.04em;font-weight:800;margin:40px 0 36px">{t['h1a']}<br><span class="hl">{t['h1b']}</span></h1>
  <p style="font-size:34px;line-height:1.4;color:var(--ink-2);font-weight:500;max-width:900px">{t['sub']}</p>
  {stats}
</div>
<div style="position:absolute;right:130px;top:{funnel_top}px">{funnel_v(t['stages'], compact=bool(measure))}{measure}</div>
</body>"""


def linkedin(lang):
    t = T[lang]
    cols = ["orange", "green", "blue", "violet"]
    # faixas da estrada que afunila (como o jogo): 4 linhas que convergem da esquerda para a direita
    lanes = "".join(
        f'<path d="M -20 {60 + i * 92} C 260 {60 + i * 92}, 330 {170 + i * 18}, 560 {170 + i * 18}" stroke="var(--{c})" stroke-width="16" fill="none" stroke-linecap="round" opacity=".95"/>'
        for i, c in enumerate(cols))
    return (BASE % {"w": 1584, "h": 396}) + f"""
<body style="background:var(--ink)">
<svg width="1584" height="396" style="position:absolute;inset:0">{lanes}</svg>
<div style="position:absolute;inset:0;background:radial-gradient(500px 300px at 90% 0%, rgba(122,90,248,.28), transparent 70%)"></div>
<div style="position:absolute;left:640px;top:62px;right:70px;color:#fff">
  <div style="display:flex;align-items:center;gap:12px;font-size:22px;font-weight:700;color:#C7CCD6">{mark(10, 4)}Vitor Augusto</div>
  <h1 style="font-size:{70 if t.get('url') else 76}px;line-height:1.02;letter-spacing:-.035em;font-weight:800;margin:20px 0 20px">{t['h1a']}{'<br>' if t.get('url') else ' '}<span class="hl">{t['h1b']}</span></h1>
  <p style="font-size:24px;line-height:1.4;color:#C7CCD6;font-weight:500;max-width:860px">{t['li_sub']}</p>
</div>
<div style="position:absolute;right:70px;bottom:34px;font-size:{22 if t.get('url') else 18}px;font-weight:700;color:{'#fff' if t.get('url') else '#8A919E'}">{t['li_tag']} →</div>
</body>"""


for lang in ("pt", "en"):
    for name, fn, w, h in (("portfolio", portfolio, 1920, 1080), ("linkedin", linkedin, 1584, 396)):
        html = HERE / f"_banner_{name}_{lang}.html"
        html.write_text("<!doctype html><html><head><meta charset='utf-8'>" + fn(lang).replace("<body", "</head><body", 1) + "</html>", encoding="utf-8")
        out = HERE / f"banner_{name}_{lang}.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--window-size={w},{h}", "--virtual-time-budget=8000", f"--screenshot={out}", html.resolve().as_uri()],
                       check=True, capture_output=True)
        print("ok", out.name)
