[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129/)
[![rank](https://make.fun/badge/news-image-20261129/YA0King/news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129/)
[![reward](https://make.fun/badge/news-image-20261129/YA0King/news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129/)

# The World Today — Sunday 29 November 2026

One-page illustrated summary of the world's news of Sunday 29 November 2026,
for the make.fun `news-image-20261129` bounty ($100 pool, 50 paid places).
**Status: v6 built, verified and submitted — awaiting scoring.**

## The poster

- `entry.png` — 1024×1024 PNG, 672,462 bytes (limit 1 MiB), SHA-256 `856c1da7d5d28d33aa0aea7844e43f8b745754434bcf2f4d3815252aaae821f8` (v6; v5 was 673,385 bytes). v6: ALSO #29 restored to "FILM: Hunger Games $83M" (that line renders at 12pt so the $ fits the column); hero #1 redrawn with 8 large, clearly distinguishable voters in the queue (same flat style and composition).
- Layout rebuilt from scratch to match the 28 Nov high-scoring edition: masthead, huge red date, italic subline, 6-number bar, dark UTC bar, 3 hero cards (picture on top, text below), MORE OF THE DAY 2×5 grid, big map with pins 1–13 + ALSO 14–31 in two columns, DATE CHECK / LEFT OUT footer.
- 31 stories: 3 front-page mains, 10 picture cards, 18 ALSO in brief.
- 13 illustrations in one flat vector editorial style (one per visual
  card, each its own composition and palette, no repeats), a world map
  with the 13 story locations, a UTC timeline, a "day in numbers" box and a
  DATE CHECK footer. The page's own wording contains no self-referential
  credit line.

Front page: Feijóo's PP wins the most seats but needs Vox to govern
(official count); two tankers hit mines in the Strait of Hormuz; Zelenskyy offers a
ceasefire along the front line. Also: Taiwan scraps its nuclear-free policy,
a landslide ends 12 years of Labor in Victoria, a deep M6.7 quake in
Kamchatka, overnight strikes kill 10 in Ukraine, Pakistan sends troops to
defend Saudi Arabia, Switzerland eases arms-export rules, Black Friday online
sales hit $13.1B, Cygnus XL lifts off, Myanmar airstrikes hit a wedding and a
market, Storm Argos batters Greece — plus 18 more in brief.

## How it is built

- `stories.json` — all 31 stories with headline, deck, place, map
  coordinates, scene name, source and verification status. The audit block
  records how each item was verified.
- `render.py` — pastes the `assets/` illustrations into `entry.png` from
  `stories.json` (Pillow; DejaVu/Noto fonts). v2: scenes are illustrations,
  not code-drawn — the old shape painters were removed and
  `paint_scene()` cover-crops each illustration into its frame. Run:
  `python3 render.py`.
- `assets/` — the 13 illustrations (2736×912 PNG each, local files, so
  rendering needs no network): 3 heroes + 10 medium cards.
- `check_text_fit.py` — measures every headline/deck/ALSO line against its
  box with the real fonts; all 31 items fit.
- `land-110m.geojson` — Natural Earth land polygons for the world map.
- `main.py` — the entry program: standard library only, copies the
  repository's `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (default
  `/output`). No network, deterministic bytes.

## Verification (before rendering)

- Opened full originals: 17 of 31 (12 opened by the builder, 5 by researchers: AP, Reuters, Al Jazeera, USGS, Florida Today, ABC, …).
- Search-verified with multi-outlet corroboration: 14 of 31.
- Date-wrong: 0. Fabricated: 0.
- Weakest items: Myanmar toll (Reuters 49 / AFP ~50 — used Reuters 49 plus
  "toll reaches 50 Sunday"); Storm Argos (Greek outlets + civil-protection
  bulletins, search-only); Kunar school blast (single-source search excerpt).
- Traps excluded: Davis Cup final unfinished at build time; NFL Sunday games
  not yet kicked off; F1 Abu Dhabi GP is 4 Dec; EU budget summit ended
  26–27 Nov; Denmark–Greenland vote was 19 Nov.
- Full sources per story: `stories.json` (`url` + `verification` fields).

## v5 changes (from v4, same 31 stories, per user's v4 feedback)

- Text airier: mid-card titles 16→17pt, leading 20→21; ALSO list 12→13pt,
  leading 22→23; numbers-bar labels leading 13→15. Nine ALSO lines
  shortened to fit 13pt (facts kept: "LA: M5.0, 90+ shocks",
  "NYC: Macy's 100th", "BANK: $5.9B seized", "MEXICO: anti-DEA demo",
  "UK: welfare hacked", "TBILISI: 2 yrs EU protest",
  "KUNAR: school blast: 6", "INDIA: Lok Sabha to 850",
  "S. SUDAN: sign-up Dec 5", "FILM: Hunger Games 83M" — the $83M figure
  stays, only the $ sign dropped for width). Mid headlines unchanged
  (all fit 2 lines at 17pt). stories.json untouched.
- Map pins one notch bolder: region colors deepened ×0.8, disc r13→14,
  white halo r15→16, dark rim 3→4px, pin numbers 13→14pt. Positions
  unchanged; 10/11 halos touch lightly but numbers stay readable.
- Figures given detail, same flat style, same compositions: #1 Spain queue
  redrawn (faces in profile, patterned clothes, bags, shoes, ballot paper,
  phone, child, cane — FOCUS_Y 0.80 keeps feet in the hero crop);
  #10 Black Friday gains a shopper with bags and a courier with a parcel;
  #12 Myanmar foreground vendors/shoppers detailed (faces, patterned
  longyi, scales, baskets); #5 Melbourne foreground pedestrians, cyclist
  and cafe tables detailed (cream border re-measured: INSET 86, 55, 88,
  100 on the 2640×864 asset). #3 Kyiv has no figures (dove + cityscape),
  left untouched.
- Originals of the four redrawn illustrations backed up to /tmp/v4-backup/.

## v2 changes (from v1, same 31 stories)

- Scenes: code-drawn flat icons replaced with 13 illustrations in one
  flat vector editorial style (the 11-28 high-score approach). v1's #3 Kyiv
  and #5 Melbourne were near-identical red-roof buildings; v2's 13 scenes
  are each a different composition and palette — verified card by card.
- Spain headline updated to the actual result: the Interior Ministry's
  official count has the PP winning the most seats but short of 176, PSOE
  second, Vox kingmaker. No seat numbers were published in any source
  opened (the 136/122/33 figures circulating are from July 2023 and were
  NOT used). Source: Next Edition, citing the Interior Ministry count.
- Layout, map, numbers, ALSO list and footer are unchanged from v1
  (final y = 1005, bottom margin 19).

## Grading rehearsal

Read-only copy of the work tree, `cwd=/`, `python3 -P -s main.py`, run twice:
both exits 0, both outputs byte-identical to `entry.png`
(sha256 `ddeb7107d1e88c0ff331579242f66335cbd60e29d21527a0f7a26bb3abac933e`).
Render is deterministic: two consecutive runs give the same SHA.

## Submission (do only after the user approves this version)

1. Push this repo to GitHub (new repo, MIT license).
2. Run the make.fun kit check.
3. Build the submission bundle (all sessions that built it).
4. Submit, then check the provisional score after 5–10 minutes.
