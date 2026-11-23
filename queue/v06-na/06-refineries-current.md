---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_refineries.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md tests/v06.mjs
read: research/na-expansion-sources.md docs/datasets.md js/na-layers.js
title: SWO v06 06: current North American refineries
---
# SWO v06 06 · Current / operable refineries

Depends on: prompt 01. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Operating plants only; closures and the timeline slider are prompt 07.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
A toggleable **operating refinery** (and upgrader / asphalt, when the source classifies them that way) layer for CA / US / MX, with public coordinates, operator, type, and capacities in bbl/d (and km³/d or bbl/cd, bbl/sd when published), every source cited, conflicts recorded.

## Data
- EIA Refinery Capacity Report 2026 is the authoritative **current U.S.** list: https://www.eia.gov/petroleum/refinerycapacity/ (`refcap26.xlsx`, Table 3). Public domain. As of 1 Jan 2026. Tables are named places; coordinates come from HIFLD / NACEI / OSM and are ESTIMATE when only city-level.
- HIFLD / PEDP Petroleum Refineries: https://hifld.publicenvirodata.org/collections/hifld/datasets/petroleum-refineries (also DataLumos DOI 10.3886/E240514V1). Locations are already approximate public-research points. Keep EIA-820 attributes when present.
- NACEI refineries layer 10: **168** points, CA / US / MX, August 2017, OGL-Canada, with atmospheric distillation and unit capacities in Mb/d and km³/d. Stale versus 2026 — use for MX/CA coordinates and as a baseline; conflict with EIA 2026 on US plants that closed, changed hands, or are new.
- CER North American refinery / upgrader capacity statistics: https://www.cer-rec.gc.ca/en/data-analysis/energy-commodities/crude-oil-petroleum-products/statistics/north-american-crude-oil-refinery/index.html for Canadian / trilateral figures.
- OSM `industrial=refinery` footprints or centroids, ODbL, tiled local-Overpass first.
- SENER / NACEI Mexico files only when they are the same public NACEI family (prefer the NRCan FTP copy).

Do not mark a NACEI 2017 plant as still operating if EIA 2026 or a later public Canadian / Mexican source says it is closed or converted — leave it for prompt 07.

## Steps
1. Fetch and join on name / owner / place. Record conflicts (capacity, owner, coordinates). Do not invent unit layouts or gate positions.
2. Display: name, operator, country, type, atmospheric capacity (bbl/cd or bbl/d as published, also metric), other public unit capacities, status=operating, sources[].
3. Legend + pick UI. Existing terminal / station layers stay.
4. Tests with at least one US EIA plant, one Canadian plant, and one Mexican plant, using public fixtures (no live fetch required in the test).
5. Update `docs/datasets.md`.

## Acceptance
- Toggleable **operating refineries** layer (`#ffd700`), separate from Old refineries (prompt 07). At least one sourced US, Canadian, and Mexican operating plant in fixtures or live data.
- 2017-only NACEI plants that later closed are **not** shown as operating.
- Faceplate: name, operator, country, type, atmospheric and other public capacities (bbl/cd or bbl/d, plus metric), status=operating, sources[], conflicts[] (e.g. EIA 2026 vs NACEI 2017). Coordinates ESTIMATE when only city-level.
- Labels appear from the regional zoom band down; continent view is clustered or major-only. Missing file does not crash. Tests pass under the flock wrapper.

## Fields
EIA Table 3 / `refcap26.xlsx` capacities, HIFLD/PEDP location attributes, NACEI AD_Mbpd and unit capacities (Mb/d and km³/d), OSM tags. Shared field schema. No `closure_year` on this layer.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Do not use the muted old-refinery grey `#6e6e6e` for operating plants. Cache-first. No security layouts.

## Tests
US / CA / MX fixtures on the operating layer; a known-closed plant is absent; capacity fields and sources[] present; toggle works.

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

