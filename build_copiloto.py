"""Gera copiloto/: cópia da ferramenta de vendas real para rodar dentro do portfólio.

Fonte: o projeto da ferramenta (não é alterado). A cópia é montada numa pasta de trabalho no C:, recebe os ajustes
do portfólio abaixo e é compilada com caminhos relativos. Rodar de novo quando a ferramenta mudar.

Ajustes do portfólio:
- sem o botão de WhatsApp (ele é só da ferramenta de verdade);
- início sem a abertura e a busca: abre direto em "Escolha a dor do cliente", com os 4 pilares e as perguntas;
- sem o Clarity (as visitas do portfólio não entram nas métricas da ferramenta).

Versão em inglês (copiloto/index-en.html, aberta quando o portfólio está em EN): a mesma cópia passa pelo
copiloto_i18n.cjs com o dicionário copiloto_en.json ({"pt": "en"}) e é compilada de novo; entram só o index-en.html e os
JS novos (a mídia é a mesma). Texto novo na ferramenta fica em português até entrar no dicionário: o copiloto_i18n.cjs lista os que faltam.

Uso: python build_copiloto.py
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
SRC = Path(r"D:\Cobli 2025\Materiais Vendas\Ferramenta Demo\ferramenta-demo")
# caminho fixo no C: (o LOCALAPPDATA do app é virtualizado e confunde o vite)
WORK = Path.home() / ".cache" / "portfolio-vitor" / "copiloto-build"
OUT = HERE / "copiloto"


def patch(rel: str, old: str, new: str, regex: bool = False) -> None:
    p = WORK / rel
    s = p.read_text(encoding="utf-8")
    if regex:
        s2, n = re.subn(old, new, s, count=1, flags=re.S)
    else:
        n = s.count(old)
        s2 = s.replace(old, new, 1)
    assert n == 1, f"ajuste não encaixou em {rel}: {old[:60]!r}"
    p.write_text(s2, encoding="utf-8")


# 1) cópia do código (mantém node_modules da pasta de trabalho entre rodadas)
WORK.mkdir(parents=True, exist_ok=True)
for item in WORK.iterdir():
    if item.name != "node_modules":
        shutil.rmtree(item) if item.is_dir() else item.unlink()
for item in SRC.iterdir():
    if item.name in ("node_modules", ".git", "dist"):
        continue
    (shutil.copytree if item.is_dir() else shutil.copy2)(item, WORK / item.name)

# 2) ajustes do portfólio
patch("App.tsx", "{!presenting && <WhatsAppWidget />}", "{/* portfólio: sem WhatsApp */}")
patch("components/HomeView.tsx", r"\{/\* Abertura \+ busca pela dor \*/\}.*?</section>\s*", "", regex=True)
patch("components/HomeView.tsx", "Onde está a dor do cliente?", "Escolha a dor do cliente")

# 3) build
npm = shutil.which("npm") or "npm"
if not (WORK / "node_modules" / "vite").exists():
    subprocess.run([npm, "ci", "--no-audit", "--no-fund"], cwd=WORK, check=True, shell=os.name == "nt")
subprocess.run(["node", "node_modules/vite/bin/vite.js", "build", "--base", "./", "--outDir", "dist", "--emptyOutDir"], cwd=WORK, check=True)

# 4) sem Clarity e copia para o portfólio
CLARITY = re.compile(r"\s*if \(!window\.location\.hostname\.includes\('run\.app'\).*?\"clarity\", \"script\", \"wphx7ja0f8\"\);\s*\}", re.S)


def sem_clarity(idx: Path) -> None:
    s = idx.read_text(encoding="utf-8")
    s, n = CLARITY.subn("\n        // cópia do portfólio: sem Clarity", s)
    assert n == 1, "trecho do Clarity não encontrado"
    idx.write_text(s, encoding="utf-8")


sem_clarity(WORK / "dist" / "index.html")
if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(WORK / "dist", OUT)

# 5) versão em inglês: traduz a cópia de trabalho, compila em dist-en e junta index-en.html + JS novos
subprocess.run(["node", str(HERE / "copiloto_i18n.cjs"), str(WORK), str(HERE / "copiloto_en.json")], check=True)
subprocess.run(["node", "node_modules/vite/bin/vite.js", "build", "--base", "./", "--outDir", "dist-en", "--emptyOutDir"], cwd=WORK, check=True)
sem_clarity(WORK / "dist-en" / "index.html")
shutil.copy2(WORK / "dist-en" / "index.html", OUT / "index-en.html")
for f in (WORK / "dist-en" / "assets").iterdir():
    if not (OUT / "assets" / f.name).exists():
        shutil.copy2(f, OUT / "assets" / f.name)
files = [p for p in OUT.rglob("*") if p.is_file()]
print(f"copiloto/: {len(files)} arquivos, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB")
