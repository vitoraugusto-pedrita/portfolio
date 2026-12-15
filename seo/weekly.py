"""Rodada semanal do agente de SEO: build, auditoria, Lighthouse e uma linha nova no histórico.

Uso:  python seo/weekly.py [--label "texto"]
Grava:
  seo/history.json     uma linha por rodada (os números do painel)
  seo/findings.json    os problemas da rodada atual, com o "por quê" de cada um
O painel lê esses dois arquivos. A tarefa semanal roda este script, propõe as correções
num PR e explica cada uma.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit  # noqa: E402

ROOT = audit.ROOT
OUT = ROOT / "_netlify"
HIST = ROOT / "seo" / "history.json"
FIND = ROOT / "seo" / "findings.json"
CHROME = "/opt/pw-browsers/chromium"  # o Chromium da sessão na nuvem


def lighthouse(folder):
    """Roda o Lighthouse no build servido localmente. Devolve None se não houver como rodar."""
    lh = shutil.which("lighthouse") or (Path("/tmp/node_modules/.bin/lighthouse") if Path("/tmp/node_modules/.bin/lighthouse").exists() else None)
    if not lh:
        r = subprocess.run(["npm", "i", "-s", "--prefix", "/tmp", "lighthouse@12"], capture_output=True)
        lh = Path("/tmp/node_modules/.bin/lighthouse")
        if r.returncode or not lh.exists():
            print("lighthouse indisponível, seguindo sem ele", file=sys.stderr)
            return None
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    srv = ThreadingHTTPServer(("127.0.0.1", port), partial(SimpleHTTPRequestHandler, directory=str(folder)))
    srv.RequestHandlerClass.log_message = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = Path("/tmp/seo-lh.json")
    env = {"CHROME_PATH": CHROME} if Path(CHROME).exists() else {}
    try:
        subprocess.run([str(lh), f"http://127.0.0.1:{port}/", "--quiet", "--output=json", f"--output-path={out}",
                        "--chrome-flags=--headless --no-sandbox",
                        "--only-categories=seo,performance,accessibility,best-practices"],
                       env={**os.environ, **env}, check=True, timeout=300)
    finally:
        srv.shutdown()
    d = json.loads(out.read_text())
    cat = {k: round(v["score"] * 100) for k, v in d["categories"].items()}
    ms = lambda k: round(d["audits"][k]["numericValue"] / 1000, 2)
    return {"lh_seo": cat["seo"], "lh_performance": cat["performance"], "lh_acessibilidade": cat["accessibility"],
            "lh_boas_praticas": cat["best-practices"], "lcp_s": ms("largest-contentful-paint"),
            "fcp_s": ms("first-contentful-paint")}


def run(label=None, build=True):
    if build:
        subprocess.run([sys.executable, str(ROOT / "build_netlify.py")], check=True, cwd=ROOT)
    findings, pages = audit.audit_site(OUT)
    sm = (OUT / "sitemap.xml")
    urls_sitemap = sm.read_text().count("<loc>") if sm.exists() else 0
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    row = {
        "data": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "rodada": label or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "commit": commit,
        "problemas_alta": sum(f["severity"] == "alta" for f in findings),
        "problemas_media": sum(f["severity"] == "media" for f in findings),
        "problemas_baixa": sum(f["severity"] == "baixa" for f in findings),
        "paginas_indexaveis": len(pages),
        "urls_no_sitemap": urls_sitemap,
    }
    row["problemas_total"] = row["problemas_alta"] + row["problemas_media"] + row["problemas_baixa"]
    row.update(lighthouse(OUT) or {})
    # Search Console (só com a conta de serviço configurada; ver seo/gsc.py)
    if os.environ.get("GSC_SERVICE_ACCOUNT_JSON"):
        try:
            import gsc
            g = gsc.summary(7)
            row.update({k: v for k, v in g.items() if k.startswith("gsc_")})
            (ROOT / "seo" / "gsc.json").write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n")
        except Exception as e:  # sem dados não trava a rodada
            print(f"Search Console indisponível: {e}", file=sys.stderr)
    hist = json.loads(HIST.read_text()) if HIST.exists() else []
    hist.append(row)
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=2) + "\n")
    order = {"alta": 0, "media": 1, "baixa": 2}
    FIND.write_text(json.dumps(
        [{"severidade": f["severity"], "item": f["check"], "pagina": f["page"], "problema": f["message"], "por_que": f["why"]}
         for f in sorted(findings, key=lambda f: order[f["severity"]])], ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(row, ensure_ascii=False, indent=2))
    return row


if __name__ == "__main__":
    a = sys.argv[1:]
    run(a[a.index("--label") + 1] if "--label" in a else None)
