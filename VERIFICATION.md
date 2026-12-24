# Verification record — Clothsy Style (2026-12-23, local only)

Environment: Python 3.12.3, no network, **no Clothsy key (not applied for),
no login**. Code: `~/workspace/bounty/hackthefashion/` — 686 lines total
(package 533 + tests 153), stdlib only.

## Test suite — PASS

`python3 -m unittest discover -s tests -v` → **Ran 18 tests in 0.864s — OK**
(catalogue ×1, colour ×2, recommend ×8, wardrobe ×2, adapter ×2, web HTTP ×3).

## CLI — PASS (real output)

- `recommend --occasion work --season spring --style formal --budget 300 --top 2`
  → Outfit 1 score 22.55, $213 (White Oxford Shirt / Black Slim Trousers /
  Black Leather Loafers / Brown Leather Belt), breakdown
  `{occasion_season_style_fit: 18.0, colour_harmony: 2.55, shared_style: 1.0,
  budget: 1.0}` with plain-English explanation. Outfit 2 score 22.55, $206.
- `wardrobe --own t01,b01 --occasion work --season spring` → outfits reusing
  the owned shirt+trousers; missing piece correctly named as shoes
  (White Minimal Sneakers, $65).
- `catalog` → 29 items, `mode=mock`.

## Web UI / API — PASS (real HTTP on 127.0.0.1:18766, then shut down)

- `GET /api/health` → `{"status": "ok", "mode": "mock", "catalog_items": 29}`
- `POST /api/recommend {"occasion":"date","season":"autumn","style":"elegant",
  "budget":400,"top":1}` → outfit headed by Red Silk Blouse + Black Pleated
  Skirt + Brown Suede Boots, `source: "mock"` on items, within budget.

## Not verified / not done (by design)

- Clothsy API: no key applied for, no login, no live calls; base URL/auth/
  endpoints intentionally not guessed — adapter is an interface point only
  (`clothsy_style/clothsy_client.py` docstring has the go-live steps).
- Prize ($10k), deadline (2026-12-31), ~100 free calls: from task brief,
  not re-checked online in this local-only pass.
- No deployment, no Devpost submission, no screenshots/video captured yet
  (lists in VIDEO-SCRIPT.md).
