"""Monta _netlify/: o portfólio como site estático (Netlify), com os vídeos servidos da pasta v/.

Uso: python build_netlify.py   (depois publicar a pasta _netlify na Netlify)
Fora do claude.ai o index.html já busca os vídeos em v/ (ver vSrc), então só copia os arquivos
e acrescenta as tags de prévia de link (og:image precisa de endereço absoluto).
"""
import shutil
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "_netlify"
SITE = "https://vitor-augusto.netlify.app"

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()

s = (HERE / "index.html").read_text(encoding="utf-8")
# SEO: o index.html já traz title, description, og:title e og:description (fonte única desses textos).
# Aqui só entra o que precisa do endereço absoluto do site: canonical, og:image, og:url e dados estruturados.
# Antes este script injetava uma segunda description e um segundo og:title, e o Google escolhia um dos dois.
import json
for tag in ('name="description"', 'property="og:title"', 'property="og:description"'):
    assert s.count(tag) == 1, f"esperava exatamente um {tag} no index.html"
person = {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": "Vitor Augusto",
    "jobTitle": "Senior Designer · Marketing AI & Automation",
    "worksFor": {"@type": "Organization", "name": "Cobli"},
    "url": f"{SITE}/",
    "image": f"{SITE}/img/vitor.webp",
    "sameAs": ["https://www.linkedin.com/in/vitor-augusto-7a34b2143/"],
    "knowsAbout": ["Marketing automation", "AI agents", "Generative AI", "Motion design", "B2B marketing"],
}
og = (
    # verificação de propriedade do Google Search Console (código público, não é segredo)
    '<meta name="google-site-verification" content="8c4Nw3GEdIR9G8TBUxp1qzmlmuu54AMVBip7gYqNIR0">\n'
    f'<link rel="canonical" href="{SITE}/">\n'
    f'<meta property="og:type" content="website">\n'
    f'<meta property="og:image" content="{SITE}/thumb.jpg">\n'
    f'<meta property="og:url" content="{SITE}/">\n'
    f'<meta name="twitter:card" content="summary_large_image">\n'
    f'<script type="application/ld+json">{json.dumps(person, ensure_ascii=False)}</script>\n'
)
assert s.count("</title>") == 1
s = s.replace("</title>", "</title>\n" + og, 1)
(OUT / "index.html").write_text(s, encoding="utf-8")

shutil.copy(HERE / "na-pista-demo.html", OUT / "na-pista-demo.html")
# prévia de link: o banner EN atual (o site abre em inglês)
from PIL import Image
Image.open(HERE / "banners" / "banner_portfolio_en.png").convert("RGB").resize((1200, 675), Image.LANCZOS).save(OUT / "thumb.jpg", quality=88)
shutil.copytree(HERE / "copiloto", OUT / "copiloto")
shutil.copytree(HERE / "img", OUT / "img")
(OUT / "v").mkdir()
for f in (HERE / "v").iterdir():
    if f.suffix in (".mp4", ".jpg"):
        shutil.copy(f, OUT / "v" / f.name)

# SEO: robots.txt e sitemap.xml precisam ficar na raiz do site.
# /copiloto/ e o Na Pista são demos embutidos nas páginas dos cases (o copiloto já vinha marcado como "não indexar").
(OUT / "robots.txt").write_text(
    f"User-agent: *\nDisallow: /copiloto/\nDisallow: /na-pista-demo.html\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
from datetime import date
(OUT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f'  <url><loc>{SITE}/</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n'
    '</urlset>\n', encoding="utf-8")

(OUT / "netlify.toml").write_text('[build]\n  publish = "."\n  command = ""\n', encoding="utf-8")

# cache longo para vídeo e imagem; o HTML sempre revalida
(OUT / "_headers").write_text(
    "/v/*\n  Cache-Control: public, max-age=604800\n/*.html\n  Cache-Control: public, max-age=0, must-revalidate\n",
    encoding="utf-8")

total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print("ok", len(list(OUT.rglob("*"))), "arquivos,", round(total / 1e6), "MB")
