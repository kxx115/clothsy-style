"""CLI: recommend / catalog / wardrobe / serve. Mock mode, no key needed."""
from __future__ import annotations

import argparse
import json
import sys

from .catalog import CATALOG, OCCASIONS, SEASONS, STYLES
from .clothsy_client import get_catalog
from .engine import complete_wardrobe, explain, recommend


def _print_outfits(outfits):
    if not outfits:
        print("No outfit fits those constraints (try a larger budget).")
        return
    for n, o in enumerate(outfits, 1):
        print(f"\nOutfit {n}  score={o.score:.2f}  total=${o.total_price}")
        for i in o.items:
            print(f"  {i.category:<10} {i.name} ({i.color})  ${i.price}")
        print(f"  Why: {explain(o)}")
        print(f"  Breakdown: { {k: round(v, 2) for k, v in o.breakdown.items()} }")


def main(argv=None):
    p = argparse.ArgumentParser(prog="clothsy-style",
                                description="Outfit recommendations (mock mode, offline).")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("recommend", help="Recommend complete outfits")
    r.add_argument("--occasion", choices=OCCASIONS, default="daily")
    r.add_argument("--season", choices=SEASONS, default="spring")
    r.add_argument("--style", choices=STYLES, default=None)
    r.add_argument("--budget", type=int, default=None, help="Hard cap in USD (mock prices)")
    r.add_argument("--top", type=int, default=3)
    r.add_argument("--seed", type=int, default=7)
    r.add_argument("--json", action="store_true")

    sub.add_parser("catalog", help="List the mock catalogue")

    w = sub.add_parser("wardrobe", help="Complete outfits from items you own")
    w.add_argument("--own", required=True, help="Comma-separated catalogue ids, e.g. t01,b02")
    w.add_argument("--occasion", choices=OCCASIONS, default="daily")
    w.add_argument("--season", choices=SEASONS, default="spring")
    w.add_argument("--style", choices=STYLES, default=None)
    w.add_argument("--budget", type=int, default=None)
    w.add_argument("--json", action="store_true")

    s = sub.add_parser("serve", help="Run the web UI")
    s.add_argument("--port", type=int, default=8766)
    s.add_argument("--host", default="127.0.0.1")

    args = p.parse_args(argv)
    catalog, mode = get_catalog()

    if args.cmd == "catalog":
        for i in CATALOG:
            print(f"{i.id}  {i.category:<10} {i.name:<26} {i.color:<7} ${i.price}")
        print(f"\n{len(CATALOG)} items, mode={mode}")
    elif args.cmd == "recommend":
        outfits = recommend(args.occasion, args.season, args.style, args.budget,
                            top_n=args.top, seed=args.seed, catalog=catalog)
        if args.json:
            print(json.dumps({"mode": mode, "outfits": [o.to_dict() for o in outfits]},
                             indent=2))
        else:
            print(f"Mode: {mode} (no API key needed) | occasion={args.occasion} "
                  f"season={args.season} style={args.style} budget={args.budget}")
            _print_outfits(outfits)
    elif args.cmd == "wardrobe":
        result = complete_wardrobe([x.strip() for x in args.own.split(",") if x.strip()],
                                   args.occasion, args.season, args.style, args.budget,
                                   catalog=catalog)
        if args.json:
            print(json.dumps({"mode": mode, **result}, indent=2))
        else:
            print(f"Mode: {mode} | You own: {', '.join(result.get('owned', [])) or '—'}")
            for n, o in enumerate(result["outfits"], 1):
                names = ", ".join(i["name"] for i in o["items"])
                print(f"\nOutfit {n}  score={o['score']}  total=${o['total_price']}\n  {names}\n  Why: {o['explanation']}")
            if result.get("missing_piece"):
                m = result["missing_piece"]
                print(f"\nMissing piece: {m['suggestion']} ({m['category']}, ${m['price']}) — {m['reason']}")
            if result.get("note"):
                print(result["note"])
    elif args.cmd == "serve":
        from .web import serve
        serve(args.host, args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
