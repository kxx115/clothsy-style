# Demo video script — 2 minutes (Clothsy Style, HackTheFashion)

Screen recording, terminal + browser, voiceover, captions on. Be explicit
on camera that this is mock mode pending the Clothsy key — honesty is part
of the pitch.

| Time | Screen | Voiceover |
|---|---|---|
| 0:00–0:12 | Title card: "Clothsy Style — outfits that explain themselves" | "Clothsy Style is a wardrobe stylist that shows its working: complete outfits for your occasion, season, style, and budget — every pick explained." |
| 0:12–0:40 | Terminal: `python3 -m clothsy_style recommend --occasion work --season spring --style formal --budget 300` | "Work, spring, formal, under three hundred. Top outfit: white Oxford shirt, black slim trousers, loafers, belt — $213. And here's why: colours harmonise, one shared formal style, every piece fits the occasion, inside budget. The score breakdown is right there — no black box." |
| 0:40–1:05 | Terminal: `python3 -m clothsy_style wardrobe --own t01,b01 --occasion work --season spring` | "Already own the shirt and trousers? Wardrobe mode builds around your clothes and names the one missing piece — here, shoes — that unlocks the most outfits. Buy less, wear more." |
| 1:05–1:30 | Browser: `python3 -m clothsy_style serve --port 8766`; change occasion/season/style/budget, click Recommend | "Same engine in the web UI. Date night, autumn, elegant — watch the outfits, prices, and explanations update. There's a JSON API underneath for other apps." |
| 1:30–1:48 | Code: `clothsy_client.py` docstring + `python3 -m unittest discover -s tests` (18 tests OK) | "Today it runs offline on a mock catalogue — no key, no account. The Clothsy API plugs into this one adapter file once our key is issued; scoring and UI don't change. Eighteen tests pin all of it down." |
| 1:48–2:00 | Closing card: repo URL + "mock mode today, Clothsy-powered next" | "Clothsy Style: buy less, dress better, and always know why. Thank you." |

## Screenshot list (capture manually, 1600×1000+, PNG)

1. Web UI with 3 outfit cards (hero/thumbnail) — caption: "Ranked outfits
   with prices, score breakdowns, and plain-English reasons."
2. CLI recommend output — caption: "CLI: occasion + season + style + budget
   in, explained outfits out."
3. Wardrobe mode output with missing piece — caption: "Starts from clothes
   you own; names the one piece to add."
4. Tests green (Ran 18 tests … OK) — caption: "18 offline tests, stdlib only."
5. Adapter docstring — caption: "Clothsy API interface point; mock mode
   until the key is issued."

## Recording checklist

- [ ] Fresh clone, exact commands on camera, font ≥16pt, captions exported.
- [ ] Say "mock mode" out loud and show the badge; don't imply live API data.
- [ ] Upload manually per event rules; paste link into Devpost (not done here).
