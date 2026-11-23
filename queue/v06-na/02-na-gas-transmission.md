---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_eia.py tools/fetch_na_osm.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md tests/v06.mjs
read: research/na-expansion-sources.md tools/fetch_eia.py js/main.js js/v04.js docs/datasets.md
title: SWO v06 02: North America gas transmission layer
---
# SWO v06 02 · North America gas transmission

Depends on: prompt 01. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Files you may edit: fetch tools as needed, a new `js/na-layers.js` (or equivalent), `js/main.js`, `index.html`, `css/style.css`, `docs/datasets.md`, `tests/v06.mjs` (new). Do not start crude, products, valves, or refineries here.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
A toggleable **natural gas transmission** layer covering Canada, the United States and Mexico, drawn from the highest-resolution public traces, with every public attribute and a source on each feature.

## Data (see `research/na-expansion-sources.md`)
- US official traces: EIA / NETL layer 3 (32,961 features on 2026-11-22). Public domain. Fields are thin (`typepipe`, `operator`, length) — keep them all.
- OSM ways (`man_made=pipeline`, gas / natural_gas, prefer `usage=transmission` when tagged) for CA, MX, and denser US detail. ODbL. Keep `diameter`, `pressure`, `operator`, `name`, `start_date`, `location`, `ref`, and any other public tags.
- NACEI gas border-crossing **points** (99) for crossing attributes (diameter, MaxOP, volume when present). OGL-Canada.
- CER pipeline-attributes CSV (OGL-Canada) joined by pipeline name for federal Canadian capacity / commodity. **Do not** copy CER Interactive Map centerlines.
- Optional GEM gas tracker only if a no-login CC BY 4.0 download works; attribute GEM.

Geometry rule: display the most detailed public centerline; store the other source as an alternate and note conflicts (alignment, operator, diameter). Never interpolate a line between two points. Existing SW Ontario OSM detail must not get worse.

## Steps
1. Fetch / refresh the gas sources with prompt 01 tools under the flock/timeout cap. If a full US gas pull cannot finish in 15 minutes, save partial output, document the resume flag, and keep going with what is already in `data/gis/us_natgas.geojson` plus OSM tiles you did get — then say what is left.
2. Build a merged gas layer (GeoJSON or a compact derived format) with properties: id, name, operator, product, diameter_mm (or ESTIMATE / empty), pressure or MAOP if published (with unit), capacity if published, start_date / retired, length_km, sources[], conflicts[], license.
3. Render in Cesium as a toggleable layer (legend + layer control). Colour distinct from crude / products (those land in later prompts). Click / pick shows attributes and source links, including ODbL where applicable.
4. Tests in `tests/v06.mjs`: layer loads, a known public corridor exists (e.g. a documented US EIA operator or an OSM way id used only as a fixture), no `data/private` paths, ESTIMATE strings are preserved. Keep tests off live Overpass if possible (fixture snippet).
5. Document counts, dates and credits in `docs/datasets.md`.

## Acceptance
- A toggleable **natural gas** layer covers CA / US / MX, uses the locked colour `#3fa7ff`, and has a legend swatch + working hide/show.
- Display uses the most detailed public centerline at local zoom and a derived LOD at continent zoom; the archival full-resolution file is preserved. Existing SW Ontario OSM detail is not worse.
- Attribution is visible (EIA / NACEI / © OpenStreetMap contributors as applicable).
- No CER map geometry, no NPMS, no AER shapefile in the repo.
- Hover and faceplate show every populated shared field plus source links. Unpublished fields are omitted. Conflicts are listed, not silently resolved.
- At camera height > 2.5×10⁶ m, lines are display-LOD; below 2.5×10⁵ m, full public traces are visible.
- Missing gas data file: app does not crash; legend marks the layer unavailable; no uncaught console error.
- `tests/v06.mjs` passes under the flock wrapper: fixture corridor exists, fields and ESTIMATE preserved, toggle works, no `data/private` paths.

## Fields
Keep all published EIA fields (`typepipe`, `operator`, length, …) plus OSM `diameter`, `pressure`, `name`, `start_date`, `location`, `ref`, NACEI crossing diameter / MaxOP / volume, and CER attribute capacity / commodity when joined. Shared field schema as in the README polish spec.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Layer-specific: gas is `#3fa7ff`. Do not use crude or products colours. Continent view must meet the pack FPS budget once prompt 09 has landed; until then, do not add per-feature labels at continent scale. Cache-first reads of `data/gis` derived files; fetch tools from 01.

## Tests
Fixture with an EIA operator or an OSM way id; sources[] non-empty; diameter/pressure present only when the fixture has them; legend toggle removes the primitive/entities; `nohome_check` still passes.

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

