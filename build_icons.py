"""Embute no index.html os ícones Lucide usados (sem depender de CDN).

Fonte: lucide-react do projeto da ferramenta de vendas (node_modules). Uso: python build_icons.py
"""
import io
import re
from pathlib import Path

HERE = Path(__file__).parent
ICONS_DIR = Path("D:/Cobli 2025/Materiais Vendas/Ferramenta Demo/ferramenta-demo/node_modules/lucide-react/dist/esm/icons")
page = HERE / "index.html"
html = page.read_text(encoding="utf-8")

names = set(re.findall(r'data-lucide="([a-z0-9-]+)"', html))
names |= set(re.findall(r'ico\("([a-z0-9-]+)"\)', html))
names |= set(re.findall(r'\bi: "([a-z0-9-]+)"', html))
names |= {"check", "plus"}

out, missing = {}, []
for n in sorted(names):
    f = ICONS_DIR / f"{n}.js"
    if not f.exists():
        missing.append(n)
        continue
    js = f.read_text(encoding="utf-8")
    hops = 0
    while "__iconNode = " not in js and hops < 3:
        m = re.search(r"from '\./([a-z0-9-]+)\.js'", js)
        if not m:
            break
        js = (ICONS_DIR / f"{m.group(1)}.js").read_text(encoding="utf-8")
        hops += 1
    if "__iconNode = " not in js:
        missing.append(n)
        continue
    node = js.split("__iconNode = ", 1)[1].split("];\n", 1)[0]
    parts = []
    for tag, attrs in re.findall(r'\[\s*"(\w+)",\s*\{(.*?)\}\s*\]', node, flags=re.S):
        kv = [(k, v) for k, v in re.findall(r'(\w+):\s*"([^"]*)"', attrs) if k != "key"]
        parts.append("<%s %s/>" % (tag, " ".join('%s="%s"' % (k, v) for k, v in kv)))
    out[n] = "".join(parts)

js_obj = "var ICONS={" + ",".join('"%s":\'%s\'' % (k, v) for k, v in out.items()) + "};"
html = re.sub(r"/\*ICONS\*/.*?/\*END ICONS\*/", lambda m: "/*ICONS*/" + js_obj + "/*END ICONS*/", html, flags=re.S)
page.write_text(html, encoding="utf-8")
print(len(out), "ícones;", "faltando:", missing)
