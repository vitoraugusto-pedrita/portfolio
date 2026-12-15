"""Lê o Google Search Console com a conta de serviço (variável GSC_SERVICE_ACCOUNT_JSON).

Uso:  python seo/gsc.py [dias]        imprime o resumo e as principais páginas e termos
      import gsc; gsc.summary(7)      devolve o dict usado pelo weekly.py

Métricas: cliques (quantas vezes clicaram no site na busca), impressões (quantas vezes o site
apareceu num resultado), CTR (cliques ÷ impressões) e posição média (1 = primeiro resultado).
Os dados do Search Console chegam com uns 2 a 3 dias de atraso.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta

import jwt  # PyJWT

SITE = "https://vitor-augusto.netlify.app/"
SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"


def _token():
    raw = os.environ.get("GSC_SERVICE_ACCOUNT_JSON")
    if not raw:
        raise RuntimeError("GSC_SERVICE_ACCOUNT_JSON não está definida")
    raw = raw.strip()
    if not raw.startswith("{"):  # o campo de variáveis do ambiente pode deslocar a chave de abertura
        raw = "{" + re.sub(r'^("type"\s*:\s*)\{', r"\1", raw)
    key = json.loads(raw, strict=False)
    now = int(time.time())
    assertion = jwt.encode({"iss": key["client_email"], "scope": SCOPE, "aud": key["token_uri"],
                            "iat": now, "exp": now + 3600}, key["private_key"], algorithm="RS256")
    body = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                   "assertion": assertion}).encode()
    with urllib.request.urlopen(urllib.request.Request(key["token_uri"], data=body), timeout=30) as r:
        return json.load(r)["access_token"]


def query(token, start, end, dimensions=(), limit=25):
    url = ("https://searchconsole.googleapis.com/webmasters/v3/sites/"
           + urllib.parse.quote(SITE, safe="") + "/searchAnalytics/query")
    body = json.dumps({"startDate": start.isoformat(), "endDate": end.isoformat(),
                       "dimensions": list(dimensions), "rowLimit": limit}).encode()
    req = urllib.request.Request(url, data=body, headers={"Authorization": f"Bearer {token}",
                                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("rows", [])


def summary(days=7):
    end = date.today() - timedelta(days=3)  # o Search Console fecha os dias com atraso
    start = end - timedelta(days=days - 1)
    t = _token()
    tot = query(t, start, end)
    row = tot[0] if tot else {"clicks": 0, "impressions": 0, "ctr": 0, "position": None}
    fmt = lambda r: {"chave": r["keys"][0], "cliques": r["clicks"], "impressoes": r["impressions"],
                     "ctr": round(r["ctr"] * 100, 1), "posicao": round(r["position"], 1)}
    return {
        "periodo": f"{start.isoformat()} a {end.isoformat()}",
        "gsc_cliques": row["clicks"], "gsc_impressoes": row["impressions"],
        "gsc_ctr": round(row["ctr"] * 100, 1),
        "gsc_posicao": round(row["position"], 1) if row.get("position") else None,
        "paginas": [fmt(r) for r in query(t, start, end, ["page"])],
        "termos": [fmt(r) for r in query(t, start, end, ["query"])],
    }


if __name__ == "__main__":
    print(json.dumps(summary(int(sys.argv[1]) if len(sys.argv) > 1 else 7), ensure_ascii=False, indent=2))
