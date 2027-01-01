"""Monta _netlify/: o portfólio como site estático (Netlify), com os vídeos servidos da pasta v/.

Uso: python build_netlify.py   (depois publicar a pasta _netlify na Netlify)
Fora do claude.ai o index.html já busca os vídeos em v/ (ver vSrc). Do index.html saem 16 páginas
(EN e PT, home e um endereço por case, ver seo/pages.py), com as tags de SEO e de prévia de link.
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
# SEO: uma página por idioma e por case (ver seo/pages.py). O index.html continua a fonte única do conteúdo.
import json
import sys
sys.path.insert(0, str(HERE / "seo"))
import pages
for tag in ('name="description"', 'property="og:title"', 'property="og:description"'):
    assert s.count(tag) == 1, f"esperava exatamente um {tag} no index.html"
person = {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": "Vitor Augusto",
    "jobTitle": "AI Builder & Senior Designer",
    "worksFor": {"@type": "Organization", "name": "Cobli"},
    "url": f"{SITE}/",
    "image": f"{SITE}/img/vitor.webp",
    "sameAs": ["https://www.linkedin.com/in/vitor-augusto-7a34b2143/"],
    "knowsAbout": ["Internal tools", "Workflow automation", "API integration", "AI agents", "Generative AI", "Marketing automation", "B2B marketing"],
}
# verificação de propriedade do Google Search Console (códigos públicos, não são segredo):
# o primeiro é da conta Google do dono do site; o segundo é da conta de serviço do agente de SEO,
# que se verifica sozinha porque o Search Console não deixa adicionar conta de serviço como usuário.
VERIFICATION = ["8c4Nw3GEdIR9G8TBUxp1qzmlmuu54AMVBip7gYqNIR0", "iPVR-5QUDugi0nQJ0pAEmmrk9WQJmeUKslPiOMvwYL8"]
for lang in pages.LANGS:
    for view in ["home"] + pages.CASES:
        f = OUT / pages.out_file(lang, view)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(pages.make(s, lang, view, SITE, person, VERIFICATION), encoding="utf-8")

shutil.copy(HERE / "na-pista-demo.html", OUT / "na-pista-demo.html")
# prévia de link: o banner de cada idioma
from PIL import Image
Image.open(HERE / "banners" / "banner_portfolio_en.png").convert("RGB").resize((1200, 675), Image.LANCZOS).save(OUT / "thumb.jpg", quality=88)
Image.open(HERE / "banners" / "banner_portfolio_pt.png").convert("RGB").resize((1200, 675), Image.LANCZOS).save(OUT / "thumb-pt.jpg", quality=88)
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
(OUT / "sitemap.xml").write_text(pages.sitemap(SITE, date.today().isoformat()), encoding="utf-8")

(OUT / "llms.txt").write_text(pages.llms(SITE), encoding="utf-8")

(OUT / "netlify.toml").write_text('[build]\n  publish = "."\n  command = ""\n', encoding="utf-8")

# cache longo para vídeo e imagem; o HTML sempre revalida
(OUT / "_headers").write_text(
    "/v/*\n  Cache-Control: public, max-age=604800\n/*.html\n  Cache-Control: public, max-age=0, must-revalidate\n/*/\n  Cache-Control: public, max-age=0, must-revalidate\n",
    encoding="utf-8")

total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print("ok", len(list(OUT.rglob("*"))), "arquivos,", round(total / 1e6), "MB")
