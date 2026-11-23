---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_na_osm.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md tests/v06.mjs
read: research/na-expansion-sources.md js/na-layers.js docs/datasets.md
title: SWO v06 08: public valve sites layer
---
# SWO v06 08 · Public valve / block-valve sites layer

Depends on: prompt 01. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. This is a **public valve sites** layer, not a “drop valves” task. Nigel's direction (2026-11-22): block valves are OK only where they are already in public data.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
A toggleable layer of **valve and block-valve points that public maps or datasets already publish**. Maximum public detail on those points (diameter, mechanism, operator, ref, start_date, and other published tags). No inferred locations. No security details.

## What to include
- OSM nodes already tagged `pipeline=valve` (typically on a `man_made=pipeline` way). Tag docs: https://wiki.openstreetmap.org/wiki/Tag:pipeline%3Dvalve . Keep public tags: `valve` (mechanism), `location`, `diameter` (mm when tagged), `operator`, `manufacturer`, `ref`, `start_date`, `turn_to_close`. Fetch via local Overpass first, tiled, ODbL credit © OpenStreetMap contributors. Each feature must carry an OSM permalink (`https://www.openstreetmap.org/node/…`).
- Points from a **public regulator map or dataset** that already shows valve or block-valve sites, only if the file is anonymously downloadable and the licence allows redistribution in this public repo. Cite the dataset URL and licence on every feature.

## What not to include
- Do **not** infer, interpolate, or space valves along a pipeline (no “every N km”, no milepost math, no typical-design layouts).
- Do **not** use PHMSA NPMS GIS, PIMMA, or scrape the NPMS Public Map Viewer.
- Do **not** commit AER pipeline-installation shapefiles (AER copyright; see the sources file).
- Do **not** treat `pipeline=marker` as a valve. An optional **marker** overlay is allowed only if it is clearly labelled “pipeline markers (OSM), not valves.”
- Do **not** add guards, cameras, fences, patrols, access protocols, or facility layouts beyond the public point and its published tags.
- Do not survey or encourage entering restricted perimeters.

If, after the OSM pull and a licence-clean regulator search, the public point set is sparse in a region, **ship the sparse set** and say so. Sparseness is expected. Do not fill gaps.

## Steps
1. Tiled Overpass fetch of `pipeline=valve` (and only that, for the valve layer) across CA / US / MX, local interpreter first, 3-miss cooldown.
2. Search only obviously public regulator downloads mentioned in `research/na-expansion-sources.md` or discovered with a no-login licence check. If none are redistributable, OSM-only is a valid outcome — document it.
3. Layer toggle, zoom-dependent density (hide or cluster at continent scale so the globe stays usable; show individual public points when zoomed in). Pick UI: tags, source, ODbL notice. No security fields.
4. Tests: a fixture OSM node id appears; a test asserts there is no generator that places valves by spacing; privacy grep still clean.
5. Update `docs/datasets.md` with counts, date, and the no-interpolation rule.

## Acceptance
- Toggleable **public valve sites** layer contains only pre-existing public points (OSM `pipeline=valve` and licence-clean regulator points), each with a source URL or OSM permalink and ODbL credit when OSM.
- No interpolated, spaced, or inferred points. `pipeline=marker` is not classified as a valve (optional separate “markers, not valves” overlay only if clearly labelled).
- No NPMS, no AER installations, no security details in the UI.
- Continent / regional: hidden or clustered; close-zoom: individual points at the **same** public coordinates. Faceplate lists public tags (`valve`, `location`, `diameter`, `operator`, `ref`, `start_date`, …) and sources.
- Tests pass under the flock wrapper.

## Fields
Shared fields plus OSM `valve` (mechanism), `location`, `diameter`, `operator`, `manufacturer`, `ref`, `start_date`, `turn_to_close`, `osm_id`. No security fields.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Small white/light-grey points with a dark outline — not a new product colour. Heavy clustering above 2.5×10⁵ m so the globe stays usable. Cache-first Overpass tiles; 3-miss cooldown. Sparse regions stay sparse.

## Tests
Fixture OSM node id appears; a test fails if any generator places valves by spacing or milepost; toggle and sources[] asserted; privacy grep still clean.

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

