"""Gera na-pista-demo.html: o protótipo Na Pista SEM marca (cliente e empresa) para o portfólio.

Fonte: prototipos/na-pista/template.html (não é alterado). Troca nomes, logos e as cenas que mostram marca.
Uso: python build_napista_demo.py
"""
import base64
import io
import re
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).parent
SRC = HERE.parent / "prototipos" / "na-pista"
ASSETS = SRC / "assets"

# cenas com logo visível -> cena neutra
SWAP = {
    "C2S1_v2.jpg": "C4S1_v1.jpg",
    "C3S1_v1.jpg": "C3S3_v1.jpg",
    "C3S2_v2.jpg": "C3S3_v1.jpg",
    "C6S1_v1.jpg": "C5S1_v5.jpg",
}
# C1S1: logo na porta da pickup -> borra a área
BLUR = {"C1S1_v15.jpg": [(470, 230, 600, 320)]}

ACCENT = "#7A5AF8"


def jpg_uri(name: str) -> str:
    name = SWAP.get(name, name)
    im = Image.open(ASSETS / name).convert("RGB")
    for box in BLUR.get(name, []):
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(14)), box[:2])
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def svg_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


LOGO_CLIENTE = svg_uri(
    '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="96" viewBox="0 0 360 96">'
    f'<rect x="4" y="18" width="60" height="60" rx="16" fill="{ACCENT}"/>'
    '<path d="M20 60 L34 34 L48 60 Z" fill="#fff"/>'
    '<text x="80" y="58" font-family="Arial,Helvetica,sans-serif" font-size="30" font-weight="700" fill="#1D1B2E">Transportadora</text>'
    '<text x="80" y="84" font-family="Arial,Helvetica,sans-serif" font-size="20" fill="#6B6880">Exemplo</text></svg>'
)
LOGO_PRODUTO = svg_uri(
    '<svg xmlns="http://www.w3.org/2000/svg" width="420" height="80" viewBox="0 0 420 80">'
    '<circle cx="34" cy="40" r="16" fill="#fff"/>'
    '<text x="64" y="52" font-family="Arial,Helvetica,sans-serif" font-size="34" font-weight="700" fill="#fff">Na Pista</text>'
    '<text x="236" y="52" font-family="Arial,Helvetica,sans-serif" font-size="18" fill="#ffffffb3">treino de motorista</text></svg>'
)


def asset(m: re.Match) -> str:
    name = m.group(1)
    if name == "logo_via_cristais.png":
        return LOGO_CLIENTE
    if name.startswith("logo"):
        return LOGO_PRODUTO
    if name.endswith(".jpg"):
        return jpg_uri(name)
    p = ASSETS / name
    return "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode()


html = (SRC / "template.html").read_text(encoding="utf-8")
html = re.sub(r"\{\{asset:([^}]+)\}\}", asset, html)

TROCAS = [
    ("Cobli Cam Fadiga", "Câmera de fadiga"),
    ("Cobli Cam frontal", "Câmera frontal"),
    ("eventos da Cobli Cam", "eventos da câmera"),
    ("Cobli Cam", "Câmera com IA"),
    ("Cobli, para quem faz o mundo rodar", "Na Pista"),
    ("napista.cobli.co", "napista.app"),
    ("Via Cristais", "Transportadora Exemplo"),
    ("via-cristais", "exemplo"),
    ("#F6C200", ACCENT),
    ("marca Cobli", "marca do produto"),
    ("a BR-040 rodar", "a rodovia rodar"),
    ("'SAU 1','SAU 2','SAU 3','SAU 4'", "'Base 1','Base 2','Base 3','Base 4'"),
    ("base:'SAU ", "base:'Base "),
    # portfólio: sem tela de nome e base, o jogo abre direto no início
    ("tela:'entrada', nome:'', base:''", "tela:'inicio', nome:'Motorista', base:'Base 1'"),
    (">não é você?</button>", ">recomeçar</button>"),
    ("go('entrada'); toast('Progresso deste aparelho apagado. Entre com o seu nome')", "go('inicio'); toast('Progresso apagado')"),
]
for a, b in TROCAS:
    html = html.replace(a, b)

sobra = sorted(set(re.findall(r".{0,40}(?:Cobli|cobli|Cristais).{0,40}", html)))
out = HERE / "na-pista-demo.html"
out.write_text(html, encoding="utf-8")
print(f"{out.name}: {out.stat().st_size / 1024:.0f} KB")
for s in sobra:
    print("SOBROU:", s)
