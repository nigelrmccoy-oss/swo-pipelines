---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: js/na-layers.js js/main.js js/v04.js js/mapcache.js tests/v06.mjs docs/datasets.md
read: js/na-layers.js js/v04.js js/main.js queue/v05/06-wells-perf-framerate.md research/na-expansion-sources.md
title: SWO v06 09: continent-scale LOD and frame rate
---
# SWO v06 09 · Continent-scale LOD and performance

Depends on: prompts 02–08, 08b and 08c layers (use whatever has landed; degrade gracefully if a layer is still missing). Account for the close-zoom Sarnia/Dawn and Montreal hub detail so continent LOD does not throw it away. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Build on the v0.5 IndexedDB cache, disk-cache rules, and wells performance work. Do not add new data sources here except a derived LOD file you generate from data already fetched.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
The globe stays interactive with North America-wide pipelines, stations, refineries, valves, and the existing wells / terminals layers. Target a stable GPU frame rate on nigian at continent view, and full public-resolution traces when the camera is zoomed in.

## Constraints
- Do **not** throw away the full-resolution public geometry. If you simplify, write a separate LOD / display tile and keep the archival trace for high zoom and for picks.
- Do not disk-cache Esri World Imagery, Bing, Cesium, or Google 3D Tiles beyond HTTP headers (v0.5 rule).
- Use the 16 GB IndexedDB cache and `navigator.storage.persist()` already specified in v0.5; do not regress them.
- Valve points may cluster at low zoom but must uncluster to the **same public coordinates**, never to a new inferred site.

## Steps
1. Measure a baseline on nigian (flock + timeout): continent camera, then a SW Ontario zoom, with the new layers on. Record ms/frame or FPS and what was enabled. Write findings into `docs/datasets.md` or a short `docs/v06.md` perf note — mark figures as measured, with date.
2. Add view-dependent LOD: generalized lines at continent scale, full public traces at regional / local zoom; point clustering for stations, refineries, valves, and wells as needed. Prefer primitives / vector tiles / polyline volumes already consistent with `js/v04.js` rather than a new framework.
3. Lazy-load region tiles where that is simpler than one giant GPU buffer. Do not block the first frame on every NA file.
4. Re-measure. Aim for a clear improvement at continent scale without losing zoom-in detail. If a 15-minute cap cuts a soak short, report the partial numbers.
5. Extend `tests/v06.mjs` with a non-flaky check (e.g. LOD switches with camera height in a headless fixture, or a documented Playwright smoke if the repo already uses Playwright). Kill any server you start.

## Acceptance
- Continent view meets the pack FPS budget on nigian's GPU (or records software-renderer numbers). Zooming in still shows unsmoothed public traces versus the archival file.
- LOD transitions are smooth: no popping, no freeze > 500 ms, no z-fighting. Hub close-zoom from 08b/08c is not discarded.
- Valve, station and refinery clustering does not move public coordinates.
- v0.5 cache rules still hold. Esri is not written to disk.
- Dated FPS figures (overview, regional, close-zoom, renderer type, window size, date, America/Toronto) are written to `docs/v06.md`.
- Tests pass under the flock wrapper.

## Fields
No new data attributes. LOD metadata may record `lod: display|full` on derived files. Shared fields on picks must still resolve from the full-resolution record, not from a simplified line that lost attributes.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

This prompt **owns** the zoom-band implementation and the FPS budget. Keep locked colours and Hydro-Lines chrome. Cache-first tiles. If 08b/08c have not landed, degrade gracefully and say so.

## Tests
A headless or documented check that LOD switches with camera height; pick at close zoom still has sources[]; optional Playwright fly from `#view=na` to `#view=sarnia` with no exception; servers killed.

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

