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
og = (
    f'<meta name="description" content="Vitor Augusto · Marketing AI & Automation. AI agents, content pipelines and generative AI for B2B marketing.">\n'
    f'<meta property="og:title" content="Vitor Augusto · Marketing AI & Automation">\n'
    f'<meta property="og:description" content="AI agents, content pipelines and generative AI for B2B marketing. Videos, live demos and case studies.">\n'
    f'<meta property="og:image" content="{SITE}/thumb.jpg">\n'
    f'<meta property="og:url" content="{SITE}/">\n'
    f'<meta name="twitter:card" content="summary_large_image">\n'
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

(OUT / "netlify.toml").write_text('[build]\n  publish = "."\n  command = ""\n', encoding="utf-8")

# cache longo para vídeo e imagem; o HTML sempre revalida
(OUT / "_headers").write_text(
    "/v/*\n  Cache-Control: public, max-age=604800\n/*.html\n  Cache-Control: public, max-age=0, must-revalidate\n",
    encoding="utf-8")

total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print("ok", len(list(OUT.rglob("*"))), "arquivos,", round(total / 1e6), "MB")
