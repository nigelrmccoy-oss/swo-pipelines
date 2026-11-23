---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_nacei.py tools/fetch_hifld_stations.py tools/fetch_na_osm.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md tests/v06.mjs
read: research/na-expansion-sources.md js/na-layers.js docs/datasets.md data/terminals.json
title: SWO v06 05: compressor and pump stations, storage, LNG, processing
---
# SWO v06 05 · Compressor and pump stations (plus storage, LNG, processing)

Depends on: prompt 01. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Reuse `data/terminals.json`; do not rebuild terminals from scratch. Do not add valves or refineries here.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
Toggleable public **compressor stations**, **pump stations**, and supporting midstream points: NACEI **underground storage**, **LNG terminals**, and **gas processing plants**. Keep every public attribute, including **certified / published horsepower** when a public dataset has it. Do not invent HP, capacity, or locations.

## Data
- OSM: `man_made=compressor_station`, `man_made=pumping_station`, `pipeline=substation`, and similar public tags, tiled via local Overpass first. ODbL. Keep name, operator, substance, start_date, and any HP / capacity tags.
- HIFLD Open compressor and petroleum pumping station archives, **if** an anonymous public copy can be fetched (PEDP, DataLumos, or another no-login mirror). Historical layer fields included `cert_hp`, operator, pipeline company, status, and source. HIFLD Open closed 2025-08-26; the NASA MapServer did not connect from nigian on 2026-11-22; PEDP slugs for those two layers were 404. Search, and if nothing licence-clean is available, use OSM + NACEI and record the gap in `docs/datasets.md`.
- NACEI (OGL-Canada, Aug 2017): processing plants (1,278), LNG terminals (15), underground storage (448). Skip power plants.
- PEDP above-ground LNG storage, if the page is still public: https://hifld.publicenvirodata.org/collections/hifld/datasets/above-ground-lng-storage-facilities
- Existing terminals stay; add a station only when a public source has a point. Town-name geocodes from v0.2 (`docs/datasets.md` stations) may be shown as ESTIMATE if they are still only place-level.

## Steps
1. Fetch available point layers under the flock/timeout cap. Stamp source_url, licence, retrieved.
2. Merge by proximity **only to attach attributes to the same already-published site** (e.g. OSM and HIFLD naming the same station). Do not create a new station from a midpoint or from a pipeline vertex.
3. Pick UI: operator, pipeline, substance, status, published HP (kW, with original hp in parentheses if that is how the source published it), capacity if published, sources[].
4. Distinct symbols for compressor, pump, storage, LNG, processing. Do not draw fences, cameras, or access roads as security features.
5. Extend tests with fixtures. Update `docs/datasets.md`, including any archive that could not be fetched.

## Acceptance
- Toggleable layers or clearly distinct legend entries for **compressor** (`#3fa7ff` points), **pump** (`#ff8c1a`), **storage** (`#c9a0ff`), **LNG**, and **processing**, plus existing v0.4 terminals (`#ffd700`).
- No invented points, HP, or capacity. HP displays in kW with original hp in parentheses when published.
- Faceplate lists shared fields, `hp_kW`, `pipeco` if published, and sources[]. No fences, cameras, or access roads as security features.
- Points cluster at continent zoom and open to the **same public coordinates** at local zoom (no midpoint drift).
- v0.4 terminals still present. Missing archive (HIFLD compressors) is documented, not faked. Tests pass under the flock wrapper.

## Fields
OSM station tags, HIFLD `cert_hp` / operator / status / source when a public archive is fetched, NACEI processing / LNG / storage attributes. Shared field schema; `hp_kW` and `capacity` only when published.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Continent: clustered icons, no per-station labels. Local: named stations. Close-zoom hubs may show footprints but no invented unit 3D. Cache-first. If a HIFLD archive cannot be fetched, OSM + NACEI still render.

## Tests
Fixtures for compressor, pump, and one terminal; HP absent unless the fixture has it; cluster test does not move coordinates; no `data/private`; toggle and sources[] asserted.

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

