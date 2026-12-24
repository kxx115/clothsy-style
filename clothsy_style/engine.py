"""Outfit recommendation engine (deterministic, offline, mock data).

Scoring is transparent on purpose: every outfit carries a breakdown so the
UI/CLI can explain *why* it was recommended instead of a black-box score.
"""
from __future__ import annotations

import itertools
import random
from dataclasses import asdict, dataclass, field

from .catalog import CATALOG, HARMONY, NEUTRALS, Item

SEASON_WARMTH = {"spring": (1, 3), "summer": (1, 2), "autumn": (1, 4), "winter": (2, 5)}


@dataclass
class Outfit:
    items: list
    score: float
    breakdown: dict = field(default_factory=dict)
    total_price: int = 0

    def to_dict(self):
        return {
            "items": [asdict(i) | {"styles": list(i.styles),
                                   "occasions": list(i.occasions),
                                   "seasons": list(i.seasons)} for i in self.items],
            "score": round(self.score, 3),
            "breakdown": {k: round(v, 3) for k, v in self.breakdown.items()},
            "total_price": self.total_price,
            "explanation": explain(self),
        }


def color_score(a: str, b: str) -> float:
    if a == b:
        return 0.6
    if a in NEUTRALS and b in NEUTRALS:
        return 0.9
    if a in NEUTRALS or b in NEUTRALS:
        return 0.85
    if frozenset((a, b)) in HARMONY:
        return 1.0
    return 0.25  # two clashing accent colours


def _item_fit(item: Item, occasion, season, style) -> float:
    s = 0.0
    if occasion:
        s += 2.0 if occasion in item.occasions else -1.5
    if style:
        s += 1.5 if style in item.styles else -0.5
    if season:
        s += 1.0 if season in item.seasons else -1.0
        lo, hi = SEASON_WARMTH.get(season, (1, 5))
        if not (lo <= item.warmth <= hi):
            s -= 0.75
    return s


def score_outfit(items, occasion=None, season=None, style=None, budget=None):
    fit = sum(_item_fit(i, occasion, season, style) for i in items)
    pairs = [color_score(a.color, b.color) for a, b in itertools.combinations(items, 2)]
    colour = (sum(pairs) / len(pairs) * 3.0) if pairs else 0.0
    styles = set.intersection(*[set(i.styles) for i in items]) if items else set()
    coherence = 1.0 if styles else 0.0
    total = sum(i.price for i in items)
    budget_term = 0.0
    if budget:
        budget_term = 1.0 if total <= budget else -min(3.0, (total - budget) / 50.0)
    breakdown = {"occasion_season_style_fit": fit, "colour_harmony": colour,
                 "shared_style": coherence, "budget": budget_term}
    return fit + colour + coherence + budget_term, breakdown


def recommend(occasion="daily", season="spring", style=None, budget=None,
              top_n=3, seed=7, catalog=None, include_outer=None, include_accessory=True):
    """Return up to top_n outfits (top+bottom+shoes [+outer] [+accessory]).

    Deterministic for a given seed: ties are broken by a seeded shuffle of
    equally-scored candidates, never by dict order or wall clock.
    """
    catalog = list(catalog if catalog is not None else CATALOG)
    by_cat = {c: [i for i in catalog if i.category == c]
              for c in ("top", "bottom", "shoes", "outer", "accessory")}
    if not all(by_cat[c] for c in ("top", "bottom", "shoes")):
        return []
    if include_outer is None:
        include_outer = season in ("autumn", "winter")
    outer_opts = by_cat["outer"] + [None] if include_outer else [None]
    acc_opts = by_cat["accessory"] + [None] if include_accessory else [None]

    scored = []
    for combo in itertools.product(by_cat["top"], by_cat["bottom"], by_cat["shoes"],
                                   outer_opts, acc_opts):
        items = [i for i in combo if i is not None]
        total = sum(i.price for i in items)
        if budget and total > budget:
            continue  # hard budget filter; budget_term still rewards headroom
        score, breakdown = score_outfit(items, occasion, season, style, budget)
        scored.append(Outfit(items, score, breakdown, total))
    rng = random.Random(seed)
    rng.shuffle(scored)
    scored.sort(key=lambda o: o.score, reverse=True)

    # Diversify: don't return three outfits that differ only by accessory.
    picked, seen_cores = [], set()
    for outfit in scored:
        core = tuple(sorted(i.id for i in outfit.items if i.category != "accessory"))
        if core in seen_cores:
            continue
        seen_cores.add(core)
        picked.append(outfit)
        if len(picked) >= top_n:
            break
    return picked


def complete_wardrobe(owned_ids, occasion="daily", season="spring", style=None,
                      budget=None, top_n=3, seed=7, catalog=None):
    """Given items the user already owns, suggest outfits that reuse them and
    name the single missing piece that would unlock the most combinations."""
    catalog = list(catalog if catalog is not None else CATALOG)
    owned = [i for i in catalog if i.id in set(owned_ids)]
    if not owned:
        return {"outfits": [], "missing_piece": None,
                "note": "No owned items matched the catalogue ids."}
    outfits = recommend(occasion, season, style, budget, top_n=max(top_n * 4, top_n),
                        seed=seed, catalog=catalog)
    outfits.sort(key=lambda o: (sum(1 for i in o.items if i in owned), o.score),
                 reverse=True)
    outfits = outfits[:top_n]
    owned_cats = {i.category for i in owned}
    missing = None
    for cat in ("shoes", "bottom", "top", "outer", "accessory"):
        if cat not in owned_cats:
            best = max((i for i in catalog if i.category == cat),
                       key=lambda i: _item_fit(i, occasion, season, style), default=None)
            if best:
                missing = {"category": cat, "suggestion": best.name, "id": best.id,
                           "price": best.price,
                           "reason": f"You own no {cat}; this one fits the most of your pieces."}
            break
    return {"outfits": [o.to_dict() for o in outfits], "missing_piece": missing,
            "owned": [i.name for i in owned]}


def explain(outfit: Outfit) -> str:
    b = outfit.breakdown
    bits = []
    if b.get("colour_harmony", 0) >= 2.4:
        bits.append("colours harmonise (neutrals anchor the accents)")
    elif b.get("colour_harmony", 0) >= 1.8:
        bits.append("colours mostly work together")
    if b.get("shared_style"):
        shared = set.intersection(*[set(i.styles) for i in outfit.items])
        bits.append(f"one shared style across all pieces: {sorted(shared)[0]}")
    if b.get("occasion_season_style_fit", 0) >= 8:
        bits.append("every piece fits the occasion and season")
    if b.get("budget", 0) > 0:
        bits.append(f"inside budget at ${outfit.total_price}")
    return "; ".join(bits) if bits else "best available combination for these constraints"
