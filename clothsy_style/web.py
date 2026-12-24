"""Single-file web UI (stdlib http.server, embedded page, offline).

Endpoints: GET /  ·  GET /api/health  ·  GET /api/catalog
           POST /api/recommend {"occasion","season","style","budget","top"}
"""
from __future__ import annotations

import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .catalog import CATALOG, OCCASIONS, SEASONS, STYLES
from .clothsy_client import get_catalog
from .engine import recommend

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clothsy Style — outfit recommendations (mock mode)</title>
<style>body{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem}
.card{border:1px solid #ddd;border-radius:12px;padding:1rem;margin:1rem 0}
label{margin-right:1rem}button{padding:.5rem 1.2rem;border-radius:8px;cursor:pointer}
.why{color:#555}.badge{background:#eef;border-radius:6px;padding:.1rem .5rem}</style></head>
<body><h1>👗 Clothsy Style</h1>
<p>Outfit recommendations with a transparent score breakdown.
<span class="badge">mock mode — no API key needed</span></p>
<label>Occasion <select id="occasion">__OCC__</select></label>
<label>Season <select id="season">__SEA__</select></label>
<label>Style <select id="style"><option value="">any</option>__STY__</select></label>
<label>Budget $ <input id="budget" type="number" min="0" placeholder="none" style="width:6rem"></label>
<button onclick="go()">Recommend</button>
<div id="out"></div>
<script>
async function go(){
  const body={occasion:occasion.value,season:season.value,
    style:style.value||null,budget:budget.value?+budget.value:null,top:3};
  const r=await fetch('/api/recommend',{method:'POST',
    headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const d=await r.json();
  out.innerHTML=d.outfits.length?d.outfits.map((o,n)=>
    `<div class="card"><h3>Outfit ${n+1} · score ${o.score} · $${o.total_price}</h3>`+
    o.items.map(i=>`<div>${i.category}: <b>${i.name}</b> (${i.color}) $${i.price}</div>`).join('')+
    `<p class="why">Why: ${o.explanation}</p>`+
    `<p class="why">Breakdown: ${JSON.stringify(o.breakdown)}</p></div>`).join('')
    :'<p>No outfit fits — try a larger budget.</p>';
}
go();
</script></body></html>"""


def _page():
    opts = lambda xs: "".join(f'<option value="{x}">{x}</option>' for x in xs)
    return (PAGE.replace("__OCC__", opts(OCCASIONS))
                .replace("__SEA__", opts(SEASONS))
                .replace("__STY__", opts(STYLES)))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, _page(), "text/html; charset=utf-8")
        elif self.path == "/api/health":
            _, mode = get_catalog()
            self._send(200, json.dumps({"status": "ok", "mode": mode,
                                        "catalog_items": len(CATALOG)}))
        elif self.path == "/api/catalog":
            self._send(200, json.dumps([asdict(i) for i in CATALOG], default=list))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        if self.path != "/api/recommend":
            return self._send(404, json.dumps({"error": "not found"}))
        try:
            n = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(n) or b"{}")
            occasion = req.get("occasion", "daily")
            season = req.get("season", "spring")
            style = req.get("style") or None
            if occasion not in OCCASIONS or season not in SEASONS or (style and style not in STYLES):
                raise ValueError("invalid occasion/season/style")
            budget = req.get("budget")
            budget = int(budget) if budget else None
            top = max(1, min(10, int(req.get("top", 3))))
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            return self._send(400, json.dumps({"error": str(e)}))
        catalog, mode = get_catalog()
        outfits = recommend(occasion, season, style, budget, top_n=top, catalog=catalog)
        self._send(200, json.dumps({"mode": mode,
                                    "outfits": [o.to_dict() for o in outfits]}))


def make_server(host="127.0.0.1", port=8766):
    return ThreadingHTTPServer((host, port), Handler)


def serve(host="127.0.0.1", port=8766):
    srv = make_server(host, port)
    print(f"Clothsy Style (mock mode) at http://{host}:{port}  — Ctrl+C to stop")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
