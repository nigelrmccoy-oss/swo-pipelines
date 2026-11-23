---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tests/v06_qa.mjs tools/shoot_qa.py docs/v06-qa.md js/main.js css/style.css index.html
read: queue/v06-na/README.md docs/v06.md js/main.js tests/shots_v04.mjs tests/deeplink.mjs tools/shoot_tour.py queue/v06-na/09-continent-lod-perf.md
title: SWO v06 10b: visual and data QA polish pass
---
# SWO v06 10b · Visual and data QA polish pass

Depends on: prompts 01–10, including 08b and 08c (use whatever has landed; note gaps instead of inventing layers). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Run **after** prompt 10 and **before** the manual gate 11. This is the pack's polish/QA sweep: find issues, **fix** what you can, and leave a written report for the gate.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`. This file is `10b` and must be enqueued so it sorts after `10-gameplay-incidents-na` and **before** the manual gate `11-v060-final-gate` (which is not copied to pending).

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
A full visual and data QA pass against the pack polish spec in `queue/v06-na/README.md`. Capture a fixed set of screenshots, check sources and ESTIMATE labels, exercise every legend toggle, collect console errors, inspect label clutter and z-fighting, measure frame rate on nigian, **fix the defects you find** (symbology, panels, toggles, missing ESTIMATE, obvious data holes that already have a public source in-repo, performance regressions you can reasonably fix), and write `docs/v06-qa.md`. Do not add new geographic scope. Do not copy NPMS/CER-map/AER geometries. Do not touch `data/private/`.

## Set views (screenshots)

Use `?nohome`. Reuse existing `#view=` / `#views` buttons where they exist (`na`, `sarnia`, `mtl`, …). Add a small helper or button for any missing view (Dawn, Gulf Coast, Alberta, Cushing) rather than a one-off undocumented camera. Screenshots go under gitignored `shots/` (e.g. `shots/v06-qa-*.png`). Do not commit the PNGs unless Nigel later asks.

| Id | View | Camera (approx, WGS84) | What to inspect |
|---|---|---|---|
| `na` | North America overview | lon −100, lat 45, height 8×10⁶ m | LOD lines, cluster density, legend readable, FPS |
| `sarnia` | Sarnia Chemical Valley | 42.97, −82.40, height ~2×10⁴ m | OSM tanks/traces, labels not piled, 3D, sources on pick |
| `dawn` | Dawn Hub | 42.70, −82.17, height ~2.5×10⁴ m | Storage capacities, named pools only if sourced, crossings |
| `mtl` | Montreal East | 45.63, −73.52, height ~2×10⁴ m | Suncor vs Old refineries, PMPL/Line 9, tanks |
| `gulf` | Gulf Coast corridor | 29.7, −93.5, height ~4×10⁵ m | Crude/products/gas colours, regional LOD, label clutter |
| `alberta` | Alberta corridor (Edmonton–Hardisty) | 53.0, −113.0, height ~5×10⁵ m | Gas/crude colours, no AER shapefile, OSM/EIA only |
| `cushing` | Cushing, Oklahoma | 35.98, −96.77, height ~5×10⁴ m | Hub tanks/terminals, products vs crude colours, faceplate sources |

If a layer for that region has not landed, still shoot the view and write “layer not in this build” in the report. Also shoot **night/dark globe lighting** and **day/sunlit** for `na` and `sarnia` if a lighting control or Cesium sun position can be set without a redesign.

## Checklist (fix what you find)

1. **Sources and ESTIMATE** — Pick at least one pipeline, one station or terminal, one operating refinery, one Old refinery (if present), and one incident (if present) in the set views. Faceplate must show sources[] and ESTIMATE on estimated fields. Record any feature with a claim and no source; fix if the URL is already in `docs/datasets.md` or the fetch metadata, otherwise list it as leftover.
2. **Toggles** — Every legend / filter button shows and hides the intended class. Broken toggles are bugs; fix them.
3. **Console** — No uncaught errors on load, on each set view, or on a missing-layer path. Warnings worth fixing (z-fighting, failed tile storms) should be fixed or explained.
4. **Label clutter** — Chemical Valley, Montreal East, Cushing, and the NA overview must not render unreadable label piles. Tighten `distanceDisplayCondition` / declutter rather than deleting data.
5. **Visual polish** — Locked colours from the README spec; Hydro-Lines chrome intact; dashed ESTIMATE/schematic lines; no z-fighting; smooth LOD as you fly `na` → `sarnia` and `na` → `mtl`.
6. **Performance** — Same budget as the README (GPU: overview and close-zoom average ≥ 30 FPS, 5th percentile ≥ 20; fly hitch ≤ 500 ms). Record renderer (GPU vs SwiftShader), window size, date (America/Toronto). Fix obvious regressions (accidental per-feature entities at continent scale, flow shader left at full cost when off-screen) when you can.
7. **Cache-first** — Reload once offline or with the network blocked for tiles already cached: the globe should still show cached tiles and local layer files; banner if something is missing; no crash.
8. **Privacy and safety** — Re-run `node tests/nohome_check.mjs`. No valve interpolation, no security details, no `data/private` reads.

## Steps
1. Add or extend `tests/v06_qa.mjs` and `tools/shoot_qa.py` (or a thin wrapper around `tools/shoot_tour.py`) to hit the seven views under flock/timeout, save PNGs, and optionally dump console text.
2. Walk the checklist, fix defects in `js/`, `css/`, `index.html`, and in-repo derived data only when the correction is already supported by a public source on file.
3. Write `docs/v06-qa.md` with: date, renderer, FPS table per view, screenshot list, issues found, issues fixed (file + short description), leftovers for prompt 11, confirmation that pending queue was not the job of this prompt.
4. Kill every server you started.

## Acceptance
- `docs/v06-qa.md` exists and covers all seven views, sources/ESTIMATE, toggles, console, labels, FPS, and leftovers.
- Screenshots for the seven views exist under `shots/` on nigian (gitignored).
- Defects you could fix are fixed; the rest are listed, not silently ignored.
- `tests/v06.mjs` and `tests/v06_qa.mjs` (plus `nohome_check`) pass under the flock wrapper.
- Hydro-Lines repo is untouched. `data/private/` is untouched.
- Report ends with `ran on: nigian`.

## Fields, zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` in full — this prompt is the enforcement pass, not a new style. Shared fields must appear in the faceplate on picked features. Zoom bands, locked colours, FPS budget, and cache-first behaviour are the pass/fail standard for the checklist above.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date (`docs/datasets.md` and/or the fetch metadata).
- Use the **highest-resolution public geometry** available (real OSM ways and official public regulator traces). Do not replace them with town-to-town approximations. Keep a full-resolution licence-clean copy; derived LOD is allowed as a second file.
- Keep **every public attribute** (diameter, MAOP or pressure if published, product, capacity, operator, in-service and retired years, station horsepower, and any other published field). Merge multiple datasets and record conflicts with both sources. Do not invent missing values. Mark estimates **ESTIMATE**.
- Public valve / block-valve points only when a public map or dataset already publishes that exact point (OSM `pipeline=valve` or a public regulator dataset). Every such point needs a source URL or OSM id, plus ODbL credit when the geometry is OSM. Do **not** infer, interpolate, or space valves along a line. Do not add facility security details.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference. Local Overpass first: `http://127.0.0.1:12346/api/interpreter`, public mirrors as fallback, © OpenStreetMap contributors.
- Metric units, with bbl or bbl/d (and bbl/cd, bbl/sd) where the industry uses them.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v06-na-expansion`.
- End any report with `ran on: nigian`.

