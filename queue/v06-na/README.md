# SWO Pipelines v0.6 — North America expansion prompts

Bite-sized Game Coder / Devstral prompts to expand [SWO Pipelines](https://github.com/nigelrmccoy-oss/swo-pipelines) from the current SW Ontario detail (plus the existing NA / Montreal / Eastern Seaboard coverage) to **all of North America**, using public data only. Written after the v0.5 polish pack. These prompts are **lowest priority** and should be queued behind v0.5 and every other job on nigian.

Source catalogue (URLs, licences, live counts, dropped sources): [`research/na-expansion-sources.md`](../../research/na-expansion-sources.md), researched 2026-11-22 (America/Toronto). **Do not implement the expansion in this pack's authoring commit** — these files are the queue.

## Convention

This pack follows the **Game Coder prompt-queue** format in `/mnt/240G/ai/coder/queue/README.md`, same as `queue/v05/`.

- Each task is one markdown file with YAML front matter (`repo`, `branch`, `files`, optional `read`, `ctx`, `title`) so it can be dropped into `/mnt/240G/ai/coder/queue/pending/`.
- Source of truth: `/home/nig/swo-pipelines/queue/v06-na/` (this folder), committed on `master`.
- Branch for the work: `gamecoder/v06-na-expansion` (the daemon will not commit to `main`/`master`).
- Branch from `master` if v0.5.0 is already tagged there; otherwise branch from `gamecoder/v05-polish` after v0.5 prompts 01–08 have landed. This pack assumes the v0.5 map cache, Options panel, disk cache rules, and local-Overpass-first tools exist or will exist — do not regress them.
- To enqueue behind everything else, copy **01–10, including `08b`, `08c` and `10b`,** into pending as `zzz-swo-v06-NN-<slug>.md` (08b and 08c sort after 08 and before 09; 10b sorts after 10 and before 11). **Do not copy `11-v060-final-gate.md` or this README into pending/** — the daemon never pushes and never commits to `master`. Prompt 11 is a manual gate for the SWO Pipelines agent after 01–10, 08b, 08c and 10b have landed.
- Game Coder's Code Checker (Phi-4) lives at `~/bin/code-check.sh` → `/mnt/240G/ai/coder/tools/code_check.py`. The daemon already runs it on each queued prompt. Prompt 11 runs it again on the whole v0.6 branch before the push.

## Run order

| # | File | Depends | Task |
|---|---|---|---|
| 01 | `01-data-fetch-tools.md` | v0.5 Overpass/cache if present | Shared fetch tools, licences, full-resolution EIA refetch, tiled Overpass, sources metadata, gitignore for raw |
| 02 | `02-na-gas-transmission.md` | 01 | NA gas transmission layer (EIA + OSM CA/MX + NACEI crossings + CER attributes) |
| 03 | `03-na-crude-products.md` | 01 | NA crude and products pipelines |
| 04 | `04-ngl-co2.md` | 01 | HGL/NGL and public CO2 pipelines |
| 05 | `05-compressor-pump-stations.md` | 01 | Compressor and pump stations, plus NACEI storage / LNG / processing |
| 06 | `06-refineries-current.md` | 01 | Operating refineries (EIA 2026, NACEI, OSM, CER) |
| 07 | `07-refineries-past-timeline.md` | 06 | Dedicated toggleable **Old refineries** layer for all of North America (closure year, current site use, source) plus a year slider |
| 08 | `08-public-valve-sites.md` | 01 | Public valve / block-valve points already in OSM or public datasets (no interpolation) |
| 08b | `08b-sarnia-dawn-hub.md` | 01–08 | High-detail SW Ontario hub: Sarnia Chemical Valley, Dawn/Tecumseh storage, St. Clair and Windsor crossings, Lake Erie offshore public wells |
| 08c | `08c-montreal-hub.md` | 01–08 | High-detail Montreal East hub: Suncor, closed east-end refineries, Line 9, PMPL, Trans-Northern, TQM/Énergir, Valero–Lévis link |
| 09 | `09-continent-lod-perf.md` | 02–08, 08b, 08c | Continent-scale LOD, clustering, and frame-rate budget (builds on v0.5 cache / wells perf; account for hub close-zoom) |
| 10 | `10-gameplay-incidents-na.md` | 02–07 | Flow and public incidents across NA (PHMSA CSVs, CER incidents) |
| 10b | `10b-polish-qa-pass.md` | 01–10, 08b, 08c | Visual and data QA sweep, fixes, screenshots at set views, `docs/v06-qa.md` |
| 11 | `11-v060-final-gate.md` | 01–10, 08b, 08c, 10b | **Manual.** Tests, gitleaks, privacy grep, Phi Code Checker, QA report, then `gh` push and tag `v0.6.0`. Not for `pending/` |

Keep the numeric order when enqueueing (08b and 08c between 08 and 09; 10b between 10 and 11). 02–08 can share the fetch tools from 01; 08b/08c need those layers; 09–10 need the layers and hubs in place; 10b is the polish/QA pass before the manual gate.

## Accuracy bar (every prompt)

Nigel's direction (2026-11-22): make everything as accurate and detailed as possible with all public data.

- Highest-resolution public geometry: real OSM and regulator traces, not approximations. Do not re-apply the old `tools/fetch_eia.py` simplify (`maxAllowableOffset=0.003`, `geometryPrecision=4`) to the archival copy.
- Every public attribute: diameter, MAOP/pressure if published, product, capacity, operator, in-service and retired years, station horsepower.
- Multiple datasets with conflict notes and a source on every item.
- Estimates marked **ESTIMATE**. Metric, plus bbl/d where the industry uses it.

## Pack polish spec (every UI prompt)

Follow this spec in prompts 02–10, 08b, 08c and 10b. Prompt 01 implements the data fields and cache-first fetch behaviour that the UI depends on. Prompt 11 checks that the QA report from 10b exists. Do not edit `/home/nig/hydro-lines`.

### Shared feature fields

Keep every field a public source actually publishes. Omit a field when it is unpublished; never invent a value. Mark estimates **ESTIMATE** (CSS class `.est`).

On every feature (as applicable): `id` (stable), `name`, `operator`, `product` / `substance` / `type`, `status`, `diameter_mm` (original inches may appear in parentheses), `pressure` or MAOP with unit, `capacity` with unit (bbl/d, bbl/cd, bbl/sd, PJ, km³/d, …), `start_date` / `in_service`, `retired_date` / `closure_year`, `hp_kW` and original hp for stations, `length_km`, `current_site_use` for old or converted sites, `sources[]` (`url`, `license`, `retrieved`, `credit`), `conflicts[]` (`field`, `values[]`, `sources[]`), `estimate` (list of field names), `osm_id` / OSM permalink when the geometry is OSM, `license`.

Info panels (`#mapTip` hover and `#faceplate` pick) must list every populated field above plus source links (ODbL credit when OSM). Empty unpublished fields are omitted, not filled with guesses.

### Zoom-level detail targets (Cesium camera height, metres)

| Band | Height | Lines | Points / labels | 3D |
|---|---|---|---|---|
| Continent | > 2.5×10⁶ | Display-LOD / generalized public traces, ~2 px | Major hubs and systems only; stations/refineries clustered; **no** individual valves | Off |
| Regional | 2.5×10⁵–2.5×10⁶ | Full public traces appear | Plant and station icons; system labels; valves clustered | Off |
| Local | 4×10⁴–2.5×10⁵ | Full-resolution public traces | Plant names; tanks as ground circles or footprints | Optional low boxes |
| Close-zoom hubs | < 4×10⁴ (Sarnia, Dawn, Montreal East) | Unsimplified archival traces | Individual public valves; named pools; decluttered labels (`distanceDisplayCondition`, no overlap piles) | OSM tanks / buildings / flares only where already mapped or a cited public footprint exists |

LOD switches must be smooth: no popping, no multi-second hitch, no z-fighting (prefer `GroundPolylinePrimitive` / `CLAMP_TO_GROUND` and `disableDepthTestDistance` as in current `js/main.js`; 3D tanks sit on a consistent height reference slightly above terrain).

### Visual polish (Hydro-Lines shared look)

Keep the sister-app chrome from v0.5 prompt 05 and `css/style.css`: dark panels `#0e1216` / `--bg #14181d` / `--panel #1d232a`, typography `13px/1.35 system-ui`, `#top` header, `.brand`, `.on` toggles, collapsible `#mapLegend`, `#faceplate`, `#banner`, compact 720p rules. Do not redesign the shell. Do not edit hydro-lines.

Lock product and facility colours already used in `js/main.js` (extend, do not reshuffle):

| Class | Colour | Notes |
|---|---|---|
| Gas | `#3fa7ff` | Transmission |
| Crude | `#e04040` | Trunk crude |
| Products | `#2ecc71` | Refined products |
| HGL / NGL | `#ff4fd8` | |
| CO2 | `#48c9b0` | New, distinct from gas and products |
| Compressor | `#3fa7ff` | Point, same family as gas |
| Pump | `#ff8c1a` | |
| Terminal | `#ffd700` | |
| Tank farm / cluster | `#ffa94d` | |
| Storage (underground / NGL cavern) | `#c9a0ff` | |
| Operating refinery | `#ffd700` | |
| Old refineries / decommissioned | `#6e6e6e` | Dashed or muted outline |
| ESTIMATE text | `#c9a0ff` (`.est`) | |
| Incidents | `#ff4d4d` (`--crit`) | |
| Valves | small white / light-grey point, dark outline, not a new product hue | |

Every toggleable class has a legend entry with a swatch, a visible toggle, and a working hide/show. Labels: white fill, black outline, system-ui, declutter at each zoom band. Dashed style remains for ESTIMATE / schematic / project / replaced lines (existing convention). Night/day: chrome stays dark (Hydro-Lines look). The globe may follow Cesium sun lighting; line and label colours must stay readable on sunlit land and on dark water at night. Do not invent a second light-theme skin.

### Performance budget (nigian GPU)

Measure with `viewer.scene.debugShowFramesPerSecond` or an 8 s `requestAnimationFrame` sample after 5 s settle. Window ~1920×1080 or nigian's native desktop size. Wrap in `flock /tmp/nigian-heavy-tests.lock timeout 900`. Say whether a real GPU or SwiftShader/software is presenting.

If a real GPU is presenting, targets are:

- NA overview, pipeline layers on, wells clustered or off: average ≥ 30 FPS, 5th percentile ≥ 20
- Regional (Great Lakes, Alberta, or Gulf): average ≥ 30 FPS
- Close-zoom Sarnia or Montreal with hub 3D: average ≥ 30 FPS, 5th percentile ≥ 20
- Fly continent → hub: no freeze longer than 500 ms; no z-fighting flash

If only software rendering is available, record the numbers and the renderer; do not fail the prompt solely on FPS. Write dated figures into `docs/v06.md` or the 10b QA report. Prompt 09 owns the LOD implementation; later prompts must not regress the budget.

### Error handling and cache-first

- Map tiles and terrain: v0.5 IndexedDB cache, persist(), cache before network. Disk cache for AWS Terrain and OSM only; never write Esri, Bing, Cesium or Google 3D Tiles to disk beyond HTTP headers.
- Layer data: read local derived files first. Fetch tools skip existing outputs unless `--refresh`. On HTTP / Overpass failure, keep the last good file, log the error, and only fail hard if nothing usable remains. Local Overpass first; stop after 3 missed tiles.
- UI: a missing layer file does not crash the app. The legend entry stays, marked unavailable, with a short `#banner` or Options note. No uncaught console errors in the happy path or the missing-file path. Failed imagery tiles are skipped, not retried in a tight loop.

### Tests

`tests/v06.mjs` (and `tests/v06_qa.mjs` in 10b) must be fixture-based where possible (no live Overpass in unit tests). Playwright smokes may use `tools/serve.py` under the flock wrapper; kill the server when done. Assert: required fields on fixtures, ESTIMATE preserved, legend toggles, sources present, no interpolated valves, `tests/nohome_check.mjs` still passes.

## Safety limits (every prompt)

- Public valve sites only when already published. No inferred spacing. ODbL credit for OSM. No facility security details.
- Do not use PHMSA NPMS GIS / PIMMA, do not scrape the Public Map Viewer, do not copy CER Interactive Map centerlines, do not commit AER pipeline shapefiles (see the sources file “Dropped” section).
- No login-walled data, no scraping.

## Future work (no prompt in this pack)

**Exe / desktop packaging** remains skipped. A later pack can revisit it.

## Global rules (every prompt repeats these)

- Public sources only, with a sources-file entry for every claim.
- Public valve points only as above; no security details.
- Home data stays in gitignored `data/private/`.
- Never touch wr-water, wwtp-na, GEV or hydro-lines (read-only references to hydro-lines and nig-drives are allowed).
- Metric units, with bbl/d where the industry uses them. Mark estimates ESTIMATE.
- Lowest priority; `flock /tmp/nigian-heavy-tests.lock`; 15-minute cap; kill servers you start.
- Do not push except in the manual prompt 11.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.

