"""Gera o currículo em PT e EN (HTML + PDF A4 de 1 página) com a identidade do portfólio.

Fonte Figtree e as quatro cores do funil (laranja, verde, azul, violeta), como no site.
Uso: python build_cv.py   (precisa do Chrome instalado; busca a Figtree no Google Fonts)
"""
import re
import subprocess
import tempfile
from pathlib import Path
import shutil

HERE = Path(__file__).parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORTFOLIO = "https://vitor-augusto.netlify.app"
LINKEDIN = "https://www.linkedin.com/in/vitor-augusto-7a34b2143/"

C = {
    "pt": {
        "file": "Curriculo - Vitor Augusto",
        "lang": "pt-BR",
        "role": "AI Builder & Automation · agentes de IA, pipelines de conteúdo, IA generativa",
        "portfolio": "Portfólio",
        "city": "São Carlos, SP",
        "lang_h": "Idiomas",
        "langs": [("Português", "nativo"), ("Inglês", "fluente")],
        "summary_h": "Resumo",
        "summary": "Crio ferramentas e agentes de IA que tiram o trabalho manual do marketing B2B: produção de vídeo, webinars e demos de vendas. "
                   "6 anos entre design, motion e growth, 5 deles na Cobli (SaaS B2B de frotas), no time que fez a empresa crescer mais de 10 vezes.",
        "pf_note": "vídeos, demos ao vivo e cases",
        "exp_h": "Experiência",
        "jobs": [
            ("Cobli", "SaaS B2B de gestão de frotas · remoto", "ago. 2021 – atual", [
                ("Designer Sênior", "out. 2025 – atual", [
                    "**Copiloto de demo para vendas:** app em React/TypeScript, com API do Notion (OAuth) via Google Apps Script; um agente revisa pedidos e uso toda semana. Resultado: 1.611 sessões desde maio de 2026, 55% recorrentes.",
                    "**Pipeline de vídeo com IA:** do pedido no Notion, com imagem e vídeo gerados por IA e um motor de edição em Python, até o Drive. Resultado: primeira versão de 3 dias para 38 minutos; 20+ projetos em 6 semanas.",
                    "**Relatório de funil com agente:** defini métricas e lógica; o agente liga mídia a MQL, SQL e vendas (Databricks, HubSpot) e lê o Slack. Resultado: insights e próximos passos a cada sprint.",
                    "**Agente de webinars:** um playbook que o agente executa no Notion e no HubSpot, com 7 times e UTM por criativo. Resultado: 20 de 28 tarefas começam com rascunho da IA.",
                    "Escrevi as regras e checagens que os agentes de IA seguem, para a entrega sair dentro da marca.",
                ]),
                ("Motion Designer Pleno", "jan. 2023 – nov. 2025", [
                    "Anúncios em vídeo para Meta e Google, vídeos de produto e cases de clientes, do storyboard à entrega.",
                    "Criei templates e scripts que reduziram o tempo de produção de criativos.",
                ]),
                ("Motion Designer Júnior", "ago. 2021 – jan. 2023", []),
            ]),
            ("Performma Online", "Marketing digital · São Carlos, SP", "jul. 2020 – ago. 2021", [
                ("Analista Júnior de Design Gráfico", "abr. 2021 – ago. 2021", [
                    "Anúncios, landing pages e key visuals de lançamento, otimizados com dados de campanha.",
                ]),
                ("Estagiário de Design Gráfico", "jul. 2020 – abr. 2021", []),
            ]),
        ],
        "nums_h": "Em números",
        "nums": [
            ("38 min", "do pedido à primeira versão de um vídeo (antes: 3 dias)", "orange"),
            ("20+", "projetos de vídeo em 6 semanas", "green"),
            ("1.611", "sessões do copiloto de vendas desde maio de 2026, 55% recorrentes", "blue"),
            ("10x+", "crescimento da Cobli desde 2021, como parte do time", "violet"),
        ],
        "skills_h": "Competências",
        "skills": [
            ("IA e automação", "blue", ["Agentes de IA", "Avaliação de LLM (evals)", "Human-in-the-loop", "Automação de processos", "Integrações de API", "Ferramentas internas", "Engenharia de prompt"]),
            ("Growth", "green", ["Criativos de performance", "Landing pages", "Testes A/B", "Nutrição por e-mail", "Funil até MQL"]),
            ("Design", "orange", ["Motion design", "Animação 2D", "Edição de vídeo", "Direção de arte"]),
        ],
        "tools_h": "Ferramentas",
        "tools": "Claude Code · MCP · Python · TypeScript · React · Google Apps Script · Notion API · OAuth · HubSpot · Databricks · Slack · Kling · Gemini · ElevenLabs · HeyGen · After Effects · Premiere · Figma",
        "edu_h": "Formação",
        "edu": ("Bacharelado em Design Gráfico", "Unesp, Bauru", "2018 – 2023"),
    },
    "en": {
        "file": "Resume - Vitor Augusto",
        "lang": "en",
        "role": "AI Builder & Automation · AI agents, content pipelines, generative AI",
        "portfolio": "Portfolio",
        "city": "São Carlos, Brazil",
        "lang_h": "Languages",
        "langs": [("Portuguese", "native"), ("English", "fluent")],
        "summary_h": "Summary",
        "summary": "I build AI tools and agents that take the manual work out of B2B marketing: video production, webinars and sales demos. "
                   "6 years in design, motion and growth, 5 of them at Cobli (B2B fleet SaaS), on the team that grew the company more than tenfold.",
        "pf_note": "videos, live demos and case studies",
        "exp_h": "Experience",
        "jobs": [
            ("Cobli", "B2B fleet management SaaS · remote", "Aug 2021 – present", [
                ("Senior Designer", "Oct 2025 – present", [
                    "**Sales demo copilot:** React/TypeScript app with the Notion API (OAuth) through Google Apps Script; an agent reviews requests and usage weekly. Result: 1,611 sessions since May 2026, 55% returning.",
                    "**AI video pipeline:** from a Notion request, through AI image and video generation and a Python editing engine, to Drive. Result: first cut from 3 days to 38 minutes; 20+ projects in 6 weeks.",
                    "**Funnel report agent:** I defined the metrics and logic; it ties ad spend to MQLs, SQLs and deals (Databricks, HubSpot) and reads Slack. Result: insights and next steps every sprint.",
                    "**Webinar agent:** a playbook the agent runs across Notion and HubSpot, with 7 teams and a UTM per creative. Result: 20 of 28 tasks start with an AI draft.",
                    "Wrote the rules and checks the AI agents follow, so output ships on brand.",
                ]),
                ("Motion Designer", "Jan 2023 – Nov 2025", [
                    "Video ads for Meta and Google, product feature videos and customer cases, from storyboard to delivery.",
                    "Built templates and scripts that cut creative production time.",
                ]),
                ("Junior Motion Designer", "Aug 2021 – Jan 2023", []),
            ]),
            ("Performma Online", "Digital marketing agency · São Carlos, Brazil", "Jul 2020 – Aug 2021", [
                ("Junior Graphic Designer", "Apr 2021 – Aug 2021", [
                    "Ads, landing pages and launch key visuals, optimized with campaign data.",
                ]),
                ("Graphic Design Intern", "Jul 2020 – Apr 2021", []),
            ]),
        ],
        "nums_h": "By the numbers",
        "nums": [
            ("38 min", "from request to first cut of a video (was 3 days)", "orange"),
            ("20/28", "webinar tasks that start with an AI draft", "green"),
            ("1,611", "sales copilot sessions since May 2026, 55% returning", "blue"),
            ("10x+", "Cobli's growth since 2021, as part of the team", "violet"),
        ],
        "skills_h": "Skills",
        "skills": [
            ("AI & automation", "blue", ["AI agents", "LLM evals", "Human-in-the-loop", "Workflow automation", "API integrations", "Internal tools", "Prompt engineering", "Generative AI", "Marketing automation"]),
            ("Growth", "green", ["Performance creatives", "Landing pages", "A/B testing", "Email nurturing", "Funnel to MQL"]),
            ("Design", "orange", ["Motion design", "Video editing", "2D animation", "Art direction"]),
        ],
        "tools_h": "Tools",
        "tools": "Claude Code · MCP · Python · TypeScript · React · Google Apps Script · Notion API · OAuth · HubSpot · Databricks · Slack · Kling · Gemini · ElevenLabs · HeyGen · After Effects · Premiere · Figma",
        "edu_h": "Education",
        "edu": ("B.A. in Graphic Design", "São Paulo State University (Unesp), Bauru", "2018 – 2023"),
    },
}

CSS = """
@page { size: A4; margin: 0; }
:root { --ink:#111827; --ink-2:#4B5563; --ink-3:#8A919E; --line:#E8E6E1; --bg:#F6F4F0;
  --orange:#F26A1B; --orange-s:#FFF1E6; --green:#0E9F6E; --green-s:#E7F6EF; --blue:#2E5BFF; --blue-s:#ECF0FF; --violet:#7A5AF8; --violet-s:#F1EDFF; }
* { box-sizing: border-box; }
html, body { margin: 0; }
body { font-family: "Figtree", Arial, sans-serif; color: var(--ink); font-size: 9.6pt; line-height: 1.45; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; display: grid; grid-template-rows: auto 1fr; overflow: hidden; }
header { padding: 13mm 14mm 7mm; position: relative; }
header::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 2.2mm; background: linear-gradient(90deg, var(--orange), var(--green) 38%, var(--blue) 70%, var(--violet)); }
.mark { display: inline-grid; grid-template-columns: repeat(2, 2.4mm); gap: .8mm; vertical-align: middle; margin-right: 3mm; transform: translateY(-1.2mm); }
.mark i { width: 2.4mm; height: 2.4mm; border-radius: 50%; }
h1 { font-size: 27pt; font-weight: 800; letter-spacing: -.03em; line-height: 1; margin: 0; }
.role { font-size: 11.5pt; font-weight: 600; color: var(--ink-2); margin: 2.2mm 0 3.2mm; }
.contact { display: flex; flex-wrap: wrap; gap: 1.2mm 5mm; font-size: 8.6pt; color: var(--ink-2); }
.contact a { color: var(--ink); text-decoration: none; font-weight: 600; }
.contact span b { color: var(--ink-3); font-weight: 600; margin-right: 1.2mm; }
.cols { display: grid; grid-template-columns: 1fr 66mm; min-height: 0; }
main { padding: 7mm 8mm 10mm 14mm; }
aside { background: var(--bg); padding: 7mm 12mm 10mm 7mm; }
h2 { font-size: 8.2pt; font-weight: 800; text-transform: uppercase; letter-spacing: .14em; margin: 0 0 2.6mm; display: flex; align-items: center; gap: 2mm; }
h2::before { content: ""; width: 2.2mm; height: 2.2mm; border-radius: 50%; background: var(--c, var(--ink)); }
section + section { margin-top: 5.2mm; }
.summary { margin: 0; color: var(--ink-2); font-size: 9.9pt; }
.job { position: relative; padding-left: 4.6mm; margin-bottom: 4.2mm; }
.job::before { content: ""; position: absolute; left: .6mm; top: 1.6mm; bottom: 0; width: .45mm; background: var(--line); }
.job::after { content: ""; position: absolute; left: 0; top: 1.1mm; width: 1.7mm; height: 1.7mm; border-radius: 50%; background: var(--c); }
.co { display: flex; justify-content: space-between; align-items: baseline; gap: 3mm; }
.co b { font-size: 11pt; font-weight: 800; }
.co span, .pos span { color: var(--ink-3); font-size: 8.2pt; white-space: nowrap; font-weight: 600; }
.co-sub { color: var(--ink-3); font-size: 8.3pt; margin: .3mm 0 1.6mm; }
.pos { display: flex; justify-content: space-between; align-items: baseline; gap: 3mm; margin-top: 2.2mm; }
.pos b { font-size: 9.4pt; font-weight: 700; }
ul { margin: .8mm 0 0; padding-left: 3.6mm; }
li { margin: 0 0 1.2mm; color: var(--ink-2); }
li::marker { color: var(--ink-3); }
li b { color: var(--ink); font-weight: 700; }
.pf { display: inline-flex; align-items: baseline; gap: 2.4mm; margin: 0 0 3.4mm; padding: 1.6mm 3.2mm; border-radius: 99px; background: var(--ink); color: #fff; text-decoration: none; font-size: 8.8pt; }
.pf b { font-weight: 800; } .pf span { color: #C9CDD4; } .pf u { text-decoration: none; color: #fff; font-weight: 600; }
.num { display: grid; grid-template-columns: 17mm 1fr; gap: 2.5mm; align-items: center; padding: 2.3mm 0; border-top: .3mm solid var(--line); }
.num:first-of-type { border-top: 0; padding-top: 0; }
.num b { font-size: 15pt; font-weight: 800; letter-spacing: -.03em; line-height: 1; color: var(--c); }
.num span { font-size: 8.1pt; color: var(--ink-2); line-height: 1.3; }
.sk { margin-bottom: 3mm; }
.sk h3 { font-size: 8.4pt; font-weight: 700; margin: 0 0 1.4mm; color: var(--c); }
.chips { display: flex; flex-wrap: wrap; gap: 1.2mm; }
.chips span { font-size: 7.8pt; font-weight: 600; padding: .7mm 2.2mm; border-radius: 99px; background: var(--s); color: var(--ink); }
.tools { font-size: 8.2pt; color: var(--ink-2); margin: 0; line-height: 1.55; }
.bottom { display: grid; grid-template-columns: 1.4fr 1fr; gap: 6mm; margin-top: 5.2mm; }
.bottom section + section { margin-top: 0; }
.langs div { display: flex; justify-content: space-between; border-bottom: .3mm solid var(--line); padding: .9mm 0; }
.langs div b { font-weight: 700; font-size: 9pt; } .langs div span { color: var(--ink-2); font-size: 8.4pt; }
.edu b { display: block; font-size: 9.2pt; font-weight: 700; }
.edu span { display: block; color: var(--ink-2); font-size: 8.4pt; }
.edu small { display: block; color: var(--ink-3); font-size: 8.1pt; font-weight: 600; margin-top: .4mm; }
"""

JOB_COLORS = ["orange", "violet"]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rich(s: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))


def build(lang: str) -> str:
    d = C[lang]
    jobs = []
    for i, (co, sub, dates, roles) in enumerate(d["jobs"]):
        r_html = ""
        for title, rd, bullets in roles:
            r_html += f'<div class="pos"><b>{esc(title)}</b><span>{esc(rd)}</span></div>'
            if bullets:
                r_html += "<ul>" + "".join(f"<li>{rich(b)}</li>" for b in bullets) + "</ul>"
        jobs.append(f'<div class="job" style="--c:var(--{JOB_COLORS[i]})"><div class="co"><b>{esc(co)}</b><span>{esc(dates)}</span></div>'
                    f'<div class="co-sub">{esc(sub)}</div>{r_html}</div>')
    nums = "".join(f'<div class="num" style="--c:var(--{c})"><b>{esc(n)}</b><span>{esc(t)}</span></div>' for n, t, c in d["nums"])
    skills = "".join(f'<div class="sk" style="--c:var(--{c});--s:var(--{c}-s)"><h3>{esc(h)}</h3><div class="chips">' +
                     "".join(f"<span>{esc(x)}</span>" for x in items) + "</div></div>" for h, c, items in d["skills"])
    e = d["edu"]
    langs = "".join(f"<div><b>{esc(a)}</b><span>{esc(b)}</span></div>" for a, b in d["langs"])
    return f"""<!doctype html>
<html lang="{d['lang']}"><head><meta charset="utf-8"><title>{esc(d['file'])}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=block">
<style>{CSS}</style></head>
<body><div class="page">
<header>
  <h1><span class="mark"><i style="background:var(--orange)"></i><i style="background:var(--green)"></i><i style="background:var(--blue)"></i><i style="background:var(--violet)"></i></span>Vitor Augusto</h1>
  <p class="role">{esc(d['role'])}</p>
  <a class="pf" href="{PORTFOLIO}"><b>{esc(d['portfolio'])} ↗</b><span>{esc(d['pf_note'])}</span><u>{PORTFOLIO.split('//')[1]}</u></a>
  <div class="contact">
    <span>{esc(d['city'])}</span>
    <a href="mailto:vitorgbs@hotmail.com">vitorgbs@hotmail.com</a>
    <a href="https://wa.me/5516981456737">+55 16 98145-6737</a>
    <a href="{LINKEDIN}">linkedin.com/in/vitor-augusto-7a34b2143</a>
  </div>
</header>
<div class="cols">
  <main>
    <section><h2>{esc(d['summary_h'])}</h2><p class="summary">{esc(d['summary'])}</p></section>
    <section><h2>{esc(d['exp_h'])}</h2>{''.join(jobs)}</section>
    <div class="bottom">
      <section><h2>{esc(d['edu_h'])}</h2><div class="edu"><b>{esc(e[0])}</b><span>{esc(e[1])}</span><small>{esc(e[2])}</small></div></section>
      <section><h2>{esc(d['lang_h'])}</h2><div class="langs">{langs}</div></section>
    </div>
  </main>
  <aside>
    <section style="--c:var(--orange)"><h2>{esc(d['nums_h'])}</h2>{nums}</section>
    <section><h2>{esc(d['skills_h'])}</h2>{skills}</section>
    <section><h2>{esc(d['tools_h'])}</h2><p class="tools">{esc(d['tools'])}</p></section>
  </aside>
</div>
</div></body></html>"""


tmp = Path(tempfile.gettempdir())
for lang in ("pt", "en"):
    html = HERE / f"curriculo_{lang}.html"
    html.write_text(build(lang), encoding="utf-8")
    out = tmp / f"cv_{lang}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={out}", html.resolve().as_uri()], check=True, capture_output=True)
    shutil.copy(out, HERE / f"{C[lang]['file']}.pdf")
    print("ok", lang)


# Versão web do currículo em inglês (artifact do claude.ai; PDF não entra em artifact).
SCREEN_CSS = """
@media screen {
  html { background: #E9E6E0; }
  body { padding: 24px 0 40px; }
  .page { margin: 0 auto; background: #fff; box-shadow: 0 10px 40px rgba(17,24,39,.14); border-radius: 6px; }
}
@media print { .page { box-shadow: none; } }
"""
FIT_JS = """<script>{const p=document.querySelector('.page');const fit=()=>{const w=p.offsetWidth;const s=Math.min(1,(innerWidth-16)/w);
p.style.zoom=s<1?s:'';};addEventListener('resize',fit);fit();}</script>"""
web = build("en").replace("</style>", SCREEN_CSS + "</style>", 1)
web = web.replace("<title>Resume - Vitor Augusto</title>",
                  "<title>Vitor Augusto · Resume</title>\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
                  "<meta name=\"claude:search\" content=\"One-page resume of an AI Builder and Automation professional, laid out like a printed A4 CV "
                  "with a summary, work experience, key numbers, skills and tools. Also called a CV.\">", 1)
web = web.replace("</body>", FIT_JS + "</body>", 1)
art = HERE / "_artifact_en"
art.mkdir(exist_ok=True)
(art / "index.html").write_text("<!DOCTYPE html>\n" + web.split("\n", 1)[1], encoding="utf-8")
print("ok web en")
