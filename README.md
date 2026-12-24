# 👗 Clothsy Style — outfit recommendations (HackTheFashion prototype)

**Your wardrobe stylist: complete outfits from occasion, season, style, and
budget — with a transparent score breakdown explaining every pick.**
Pure Python 3.10+ stdlib, zero dependencies, runs fully offline in **mock
mode: no API key, no login, no paid services.**

> Clothsy API status: the API reportedly offers ~100 free calls, but the key
> is issued via a manual form. We have **not** applied for a key or logged in.
> The prototype therefore ships a local mock catalogue plus a clearly marked
> adapter (`clothsy_style/clothsy_client.py`) where the real API plugs in
> once a key exists — see "Wiring the real Clothsy API" below.

## Quick start

```bash
# Recommend outfits
python3 -m clothsy_style recommend --occasion work --season spring --style formal --budget 300

# Machine-readable
python3 -m clothsy_style recommend --occasion date --season autumn --style elegant --json

# Complete outfits from clothes you already own (+ the one missing piece)
python3 -m clothsy_style wardrobe --own t01,b01 --occasion work --season spring

# Browse the mock catalogue (29 items)
python3 -m clothsy_style catalog

# Web UI + JSON API
python3 -m clothsy_style serve --port 8766   # http://127.0.0.1:8766
```

Example output (real run, 2026-12-23):

```text
Mode: mock (no API key needed) | occasion=work season=spring style=formal budget=300

Outfit 1  score=22.55  total=$213
  top        White Oxford Shirt (white)  $45
  bottom     Black Slim Trousers (black)  $55
  shoes      Black Leather Loafers (black)  $85
  accessory  Brown Leather Belt (brown)  $28
  Why: colours harmonise (neutrals anchor the accents); one shared style
       across all pieces: formal; every piece fits the occasion and season;
       inside budget at $213
  Breakdown: {'occasion_season_style_fit': 18.0, 'colour_harmony': 2.55,
              'shared_style': 1.0, 'budget': 1.0}
```

## How it works

- **Catalogue** (`catalog.py`): 29 mock items across top / bottom / shoes /
  outer / accessory, each tagged with colour, styles, occasions, seasons,
  warmth (1–5), and a mock price for budget filtering.
- **Engine** (`engine.py`): enumerates outfit combinations and scores them
  transparently — occasion/season/style fit, pairwise colour harmony
  (neutrals anchor accents; clashing accent pairs are penalised), shared-style
  coherence, and budget (hard cap + headroom bonus). Results are diversified
  (no three outfits differing only by accessory) and deterministic per seed.
  Every outfit carries its breakdown and a plain-English explanation.
- **Wardrobe mode**: given owned item ids, ranks outfits that reuse them and
  names the single missing piece that unlocks the most combinations.
- **Web UI** (`web.py`): single-file stdlib `http.server`, embedded page.
  `GET /`, `GET /api/health`, `GET /api/catalog`, `POST /api/recommend`.

## Wiring the real Clothsy API (after manually obtaining a key)

Interface point: `clothsy_style/clothsy_client.py` — read its docstring.
Summary: apply via the official form → confirm base URL / auth header /
endpoints from the official docs (deliberately **not guessed** in code) →
`export CLOTHSY_API_KEY=... CLOTHSY_BASE_URL=...` (never commit the key) →
implement `search_products()` / `get_recommendations()` mapping responses
onto `catalog.Item(source="clothsy")` → pass that catalogue to
`engine.recommend(catalog=...)`. Scoring, CLI, and UI need no changes.
Cache API responses locally to conserve the ~100 free calls; keep mock mode
as the default for demos and tests. Until then, requesting the real API
raises a clear `ClothsyNotConfigured` and the app stays in mock mode.

## Tests

```bash
python3 -m unittest discover -s tests -v
# Ran 18 tests in 0.864s — OK (2026-12-23)
```

Coverage: catalogue shape/unique ids, colour harmony ordering, complete
outfits, score ordering + diversification, hard budget cap, impossible
budget, winter outerwear, seed determinism, breakdown/explanation/JSON,
wardrobe missing-piece, adapter not-configured behaviour, mock fallback,
and the web UI over real HTTP (health, page, recommend, 400 on bad input).

## Honest limitations

- Mock catalogue and mock prices; recommendations are only as good as the
  tags until real Clothsy product data is wired in.
- Colour/style rules are hand-written heuristics, not learned taste; no
  sizing, fit, body-type, or image input yet.
- No accounts, no persistence, no shopping/checkout — by design for now.

## Layout

```text
hackthefashion/
├── clothsy_style/
│   ├── catalog.py         # 29-item mock catalogue + colour harmony rules
│   ├── engine.py          # transparent scoring, recommend, wardrobe mode
│   ├── clothsy_client.py  # Clothsy API adapter stub (interface point only)
│   ├── cli.py             # recommend / catalog / wardrobe / serve
│   └── web.py             # single-file web UI + JSON API
├── tests/test_clothsy_style.py   # 18 tests
├── DEVPOST.md             # HackTheFashion submission copy
├── VIDEO-SCRIPT.md        # 2-minute demo script
└── VERIFICATION.md        # dated local test/run record
```

MIT licensed — see LICENSE.
