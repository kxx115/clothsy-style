# HackTheFashion Devpost — Submission Copy (Clothsy Style)

> Target: HackTheFashion Devpost, $10k, deadline 2026-12-31, Clothsy API
> (per task brief; **prize/deadline/rules and the ~100-free-calls key terms
> were not re-verified online in this local-only pass — confirm on the
> official pages before submitting**). No key was applied for, nothing was
> logged into or submitted.

## Title

**Clothsy Style**

## Tagline

Your wardrobe stylist: complete, explainable outfits for any occasion,
season, style, and budget — running today in mock mode, ready for the
Clothsy API.

## Inspiration

Outfit advice is usually a black box: a feed of looks with no idea why they
work, what they cost together, or whether they fit the clothes you already
own. We wanted the opposite — a stylist that shows its working. Every
recommendation carries a score breakdown (occasion/season/style fit, colour
harmony, shared style, budget) and a plain-English "why", so users learn the
rules instead of just copying a look.

## What it does

Pick an occasion (daily / work / date / party / sport / travel), a season, an
optional style (casual / formal / street / minimal / sporty / elegant), and a
budget. Clothsy Style returns ranked complete outfits — top, bottom, shoes,
plus outerwear in cold seasons and an accessory — each with total price,
score breakdown, and explanation. A **wardrobe mode** starts from clothes you
already own, builds outfits around them, and names the single missing piece
that would unlock the most combinations. Interfaces: CLI
(`recommend` / `catalog` / `wardrobe` / `serve`), a single-file web UI, and a
JSON API (`/api/health`, `/api/catalog`, `/api/recommend`).

## How we built it

Pure Python 3.10+ standard library — zero dependencies, fully offline.
A 29-item mock catalogue (colour, styles, occasions, seasons, warmth, mock
price) feeds a deterministic scoring engine: pairwise colour harmony
(neutrals anchor accents, clashing accents penalised), occasion/season/style
fit, shared-style coherence, and a hard budget cap. Results are diversified
so the top three aren't the same outfit with different earrings.

**Clothsy API integration:** the free key is issued via a manual form, so
this build deliberately runs in mock mode and ships the adapter as a marked
interface point (`clothsy_client.py`): env-based key/base-URL config, a clear
`ClothsyNotConfigured` error until configured, and `search_products()` /
`get_recommendations()` stubs that map real products onto the same `Item`
type the engine already consumes. Wiring the live API is a contained change —
scoring, CLI, and UI don't move — and responses will be cached locally to
conserve the free-call quota.

## Challenges we ran into

- Explainability vs. quality: a single opaque score is easy; a breakdown
  that stays honest (and sums to the ranking) took careful term design.
- Diversity: naive top-N returns near-duplicates; we deduplicate on the
  outfit core (everything except the accessory).
- Building against an API we can't call yet: solved by making the mock
  catalogue and the real client interchangeable behind one `Item` contract,
  with tests pinning the not-configured behaviour.

## Accomplishments that we're proud of

- 18 tests pass offline in under a second, including the web UI over real
  HTTP and budget/determinism guarantees.
- Every outfit explains itself; no recommendation is a mystery.
- Zero-setup demo: clone, run, styled — no key, no account, no install.

## What we learned

Transparent heuristics beat a fake "AI" label: users trust a stylist that
shows colour, occasion, and budget reasoning. Designing the data contract
first made the not-yet-available API a non-blocker.

## What's next for Clothsy Style

- Obtain the Clothsy key and wire live product search + recommendations
  behind the existing adapter, with local caching for the free quota.
- Photo-based wardrobe import and colour extraction from item images.
- Sizing/fit preferences, weather-aware warmth, and calendar-aware occasions.
- Save/share outfits; "wear it again" rotation that avoids repeats.

## Built with

`python` · `python-stdlib-only` · `http.server` · `unittest` ·
`clothsy-api` (adapter ready; mock mode until key is issued)

## Try it (fill in after manual steps)

- Code: `<public GitHub repo URL — TODO, push manually>`
- Live demo: `<deployed URL — TODO; or run locally>` —
  `python3 -m clothsy_style serve --port 8766`
- CLI: `python3 -m clothsy_style recommend --occasion work --season spring --style formal --budget 300`

## Honest limitations

Mock catalogue/prices until the Clothsy key lands; hand-written colour/style
heuristics, not learned taste; no sizing, images, accounts, or checkout yet.
