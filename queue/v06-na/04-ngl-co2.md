---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_eia.py tools/fetch_co2.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md tests/v06.mjs
read: research/na-expansion-sources.md js/na-layers.js docs/datasets.md
title: SWO v06 04: NGL/HGL and public CO2 pipelines
---
# SWO v06 04 · NGL / HGL and public CO2 pipelines

Depends on: prompt 01. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Add HGL/NGL and, if licence-clean, CO2. Do not add valves or refineries.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
Toggleable **HGL / NGL** layer, and a **CO2** layer built only from public, redistributable sources. If CO2 cannot be confirmed as redistributable, drop the NETL layer, keep OSM CO2 if any, and write why in `docs/datasets.md`.

## Data
- EIA / NETL layer 0, Hydrocarbon Gas Liquids, **133** features, public domain. Full resolution.
- OSM ways tagged ngl, lpg, propane, butane, ethane, ethylene, and similar public substances. ODbL. Keep all public tags, including diameter and pressure when present.
- NETL CO2 layer: https://arcgis.netl.doe.gov/server/rest/services/Hosted/Co2_Transportation_Pipeline_wma84/FeatureServer/0 — **66** features, anonymous count on 2026-11-22. Metadata: digitized from PHMSA's **public** “Active CO2 pipelines in the NPMS” map (2023), not an NPMS GIS extract. Fields are thin (`id`, `type`, `length`). Treat geometry as **approximate**. Credit PHMSA 2023. **Do not** download NPMS GIS or scrape the Public Viewer. Re-check the cited PDF URL at fetch time (it served HTML from nigian on 2026-11-22).
- OSM `substance=carbon_dioxide` / `co2` ways, merged with conflict notes.
- If NETL terms or PHMSA policy look unclear at fetch time, ship OSM only and document the drop.

## Steps
1. Fetch HGL at full resolution; fetch CO2 only after reading the layer metadata and recording the digitization caveat.
2. Distinct legend entries for HGL/NGL and CO2. Pick UI lists sources and the approximate-geometry warning for the digitized CO2 map.
3. Extend tests with a fixture for HGL and a short comment or fixture for CO2 status (included or dropped).
4. Update `docs/datasets.md`.

## Acceptance
- Toggleable **HGL/NGL** layer in `#ff4fd8` with legend + hide/show, sourced (EIA 133-feature layer and OSM tags).
- **CO2** is either a clearly labelled approximate public-map layer in `#48c9b0` (PHMSA 2023 digitization caveat in the faceplate) or explicitly dropped in `docs/datasets.md` with a reason. If present, it has a legend entry.
- No NPMS GIS in the repo. Hover/faceplate lists shared fields and sources. Missing file does not crash. Tests pass under the flock wrapper.

## Fields
EIA HGL attributes; OSM NGL/LPG/propane/butane/ethane/ethylene tags; CO2 `id`, `type`, `length` plus OSM CO2 tags; `sources[]`, `conflicts[]`, and an `approximate_geometry` flag on digitized CO2. Shared field schema as in the README polish spec.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

CO2 teal `#48c9b0` must not be reused for gas or products. Digitized CO2 should not be drawn sharper than the archival gas/crude traces in a way that implies survey grade. Cache-first; do not fetch NPMS.

## Tests
HGL fixture with sources[]; CO2 fixture or a documented skip; colour tokens exported or asserted; toggle works; no NPMS URL in committed data files.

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

