---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_eia.py tools/fetch_na_osm.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md tests/v06.mjs
read: research/na-expansion-sources.md js/na-layers.js docs/datasets.md
title: SWO v06 03: North America crude and products pipelines
---
# SWO v06 03 · North America crude and products pipelines

Depends on: prompt 01 (and 02's `js/na-layers.js` if it exists). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Extend the NA layer module, legend, tests and `docs/datasets.md`. Do not add NGL/CO2, valves, or refineries here.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
Toggleable **crude oil trunk** and **petroleum products** layers for CA / US / MX, same accuracy bar as the gas layer. Keep crude and products visually distinct from each other and from gas.

## Data
- EIA / NETL layer 2 crude (236 features) and layer 1 products (329). Public domain. Fields include `opername` / `pipename` and length — keep them all. Full resolution.
- OSM ways for oil, crude, fuel, petroleum, gasoline, diesel, jet fuel, and similar public `substance` values, tiled via local Overpass first. ODbL. Keep all public tags.
- NACEI liquids border crossings (52 points) for published diameter / MaxOP / volume.
- CER attributes CSV joined by name. No CER map centerlines.
- Optional GEM oil tracker, CC BY 4.0, no-login only.
- Reuse existing curated corridors already in `data/swo.json` / `data/routes_raw.json` where they are more carefully sourced; do not drop Line 5 or other v0.4 research-grade routes. Conflict-note if EIA/OSM differs.

## Steps
1. Fetch and merge as in prompt 02, with separate product classes (crude vs products). One feature, one sources[] list. Conflict notes when operator, name, diameter or alignment disagree.
2. Legend + layer toggles. Pick UI shows capacity in bbl/d when published, diameter in mm (inches may be shown in parentheses if that is how the source published it), pressure/MAOP only if published.
3. Extend `tests/v06.mjs` with fixtures for each product class.
4. Update `docs/datasets.md`.

## Acceptance
- Separate toggleable **crude** (`#e04040`) and **products** (`#2ecc71`) layers, each with a legend swatch and working hide/show, covering CA / US / MX.
- Full public traces at local zoom; display-LOD at continent zoom; archival files unsmoothed. Line 5 and other v0.4 research-grade routes are not dropped or replaced by a worse schematic.
- Faceplate shows capacity in bbl/d when published, diameter in mm (inches in parentheses if that is how the source published it), MAOP/pressure only if published, plus sources[] and conflicts[].
- ESTIMATE / schematic legs stay dashed (existing convention).
- Missing file does not crash the app. Tests pass under the flock wrapper. No restricted geometries committed.

## Fields
EIA `opername` / `pipename` / length, OSM substance and all public tags, NACEI liquids crossing diameter / MaxOP / volume, CER attributes by name. Shared field schema as in the README polish spec.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Crude and products must stay visually distinct from each other and from gas (`#3fa7ff`) and HGL (`#ff4fd8`). Zoom bands as in the pack table. Cache-first derived files; no invented direction or capacity.

## Tests
Fixtures for both product classes; Line 5 (or a documented stand-in fixture) still present; toggles independent; ESTIMATE dash style asserted if the fixture is schematic; sources[] required.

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
