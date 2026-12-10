"""Gera _artifact/index.html (cópia para o Artifact do claude.ai: sem doctype/html/head/body). Uso: python build_artifact.py"""
import io, re
from pathlib import Path
HERE = Path(__file__).parent
s = (HERE / "index.html").read_text(encoding="utf-8")
s = re.sub(r'<!doctype html>\s*<html[^>]*>\s*<head>\s*', '', s, flags=re.I)
s = re.sub(r'<meta charset="utf-8">\s*<meta name="viewport"[^>]*>\s*', '', s)
s = s.replace('</title>', '</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="artifact-thumbnail" href="thumb.jpg">', 1)
s = s.replace('</head>\n<body>\n', '').replace('</body>\n</html>', '')
(HERE / "_artifact").mkdir(exist_ok=True)
(HERE / "_artifact" / "index.html").write_text(s, encoding="utf-8")
# capa do card e das prévias de link: o banner 16:9 em 1200x675
from PIL import Image
Image.open(HERE / "banners" / "banner_portfolio_pt.png").convert("RGB").resize((1200, 675), Image.LANCZOS).save(HERE / "_artifact" / "thumb.jpg", quality=88)
print("ok", len(s))
