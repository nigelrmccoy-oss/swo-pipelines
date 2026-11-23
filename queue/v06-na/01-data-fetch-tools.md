---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/overpass.py tools/fetch_eia.py tools/fetch_nacei.py tools/fetch_na_osm.py .gitignore docs/datasets.md
read: tools/fetch_eia.py tools/fetch_swo_osm.py tools/fetch_facilities_osm.py docs/datasets.md research/na-expansion-sources.md queue/v05/04-overpass-local-fallback.md
title: SWO v06 01: NA public-data fetch tools
---
# SWO v06 01 · NA public-data fetch tools

Depends on: v0.5 Overpass-local-first work if it has landed (`tools/overpass.py` or the same behaviour in `tools/fetch_*osm*.py`). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Files you may edit: `tools/overpass.py` (new or extend), `tools/fetch_eia.py`, `tools/fetch_nacei.py` (new), `tools/fetch_na_osm.py` (new), `.gitignore`, `docs/datasets.md`. You may add a small shared licence/metadata helper under `tools/`. Do not add globe layers or UI in this prompt.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
One reusable, licence-aware fetch path for the rest of this pack. Full-resolution public EIA / NETL pipeline layers, NACEI points, and tiled OSM extracts for Canada / US / Mexico, each file stamped with `source_url`, `license`, `retrieved`, and attribution. Bulky raw dumps go in a gitignored directory. No gameplay and no layer toggles here.

## Current behaviour
- `tools/fetch_eia.py` already pulls NETL `EIA_pipeline_data` layers 0–3 into `data/gis/us_{hgl,products,crude,natgas}.geojson`, but it **downsamples** (`maxAllowableOffset=0.003`, `geometryPrecision=4`) and stamps `retrieved: 2026-10-13`. Live counts on 2026-11-22: HGL 133, products 329, crude 236, gas 32,961 (the committed gas file has 32,920).
- OSM fetchers (`tools/fetch_swo_osm.py`, `tools/fetch_facilities_osm.py`, …) are boxed to SW Ontario / Michigan and still default to `overpass-api.de` unless v0.5 prompt 04 has landed.
- NACEI border-crossing GeoJSON is already in `data/gis/`; refineries, LNG, processing and storage are not.
- Catalogue: `research/na-expansion-sources.md`.

## Steps
1. Shared Overpass helper (or extend the v0.5 one): `http://127.0.0.1:12346/api/interpreter` first, then the same public mirrors as v0.5. Never touch `overpass-ontario`. Tile bboxes; stop after 3 missed tiles and report what remains. User-Agent must identify this project. Credit © OpenStreetMap contributors (ODbL 1.0).
2. Fix `tools/fetch_eia.py`: default to **full public resolution** (no `maxAllowableOffset`, sensible coordinate precision that does not junk the trace). Optional `--lod` may write a separate simplified display file. Paginate with `resultOffset` as now. Record licence as U.S. government public domain and the FeatureServer URL. Do not commit a huge raw file if `.gitignore` says not to; write derived output plus the script.
3. `tools/fetch_nacei.py`: anonymous GeoJSON (or the Open Canada / NRCan FTP SHP) for NACEI layers listed in the sources file: gas crossings (2), liquids crossings (3), processing (4), LNG (5), refineries (10), underground storage (37). Skip power plants and electric crossings. Stamp OGL-Canada and the portal / MapServer URL. Confirm the Open Government Licence on the portal record.
4. `tools/fetch_na_osm.py`: continent-scale **tiled** queries for `man_made=pipeline` (hydrocarbon substances), stations, refineries, storage, and `pipeline=valve`. Do not run one single-country timeout-600 query for all of Canada or the US. Write per-tile raw under gitignored `data/ref/na_raw/` (add that path to `.gitignore`) and a merge step later prompts can call.
5. Do **not** fetch or commit: NPMS GIS, CER Interactive Map centerlines, AER Enhanced Pipeline Graphics. If a licence is unclear, skip and document in `docs/datasets.md`.
6. Extend `docs/datasets.md` with a v0.6 section describing the tools and the licence rules. Do not bulk-download every layer in this prompt if time is tight: land the tools, run a **small smoke fetch** (for example one EIA layer count/page and one Overpass bbox) under the flock/timeout wrapper, and leave full pulls to prompts 02–08.

## Acceptance
- `tools/fetch_eia.py` can refetch an EIA layer at **full public resolution** (no `maxAllowableOffset`; optional `--lod` writes a separate display file only).
- Overpass helper tries `http://127.0.0.1:12346/api/interpreter` first (unit or dry-run log). Public mirrors are fallback. Three missed tiles stops the batch and reports remainder.
- `.gitignore` includes `data/ref/na_raw/`.
- `docs/datasets.md` states the dropped sources (NPMS GIS, CER Interactive Map centerlines, AER shapefile in the public repo).
- Every written FeatureCollection has `source_url`, `license`, `retrieved`, and attribution; every feature can carry the shared fields listed in the pack polish spec (omit unpublished fields; never invent).
- Re-running a fetch without `--refresh` does not re-download when a good output already exists (cache-first). A forced network error leaves the last good file in place.
- No files under `data/private/` are touched. No globe UI in this prompt.
- Tests: a small unit or smoke (mocked HTTP or a recorded fixture) covers local-Overpass-first, skip-if-exists, and metadata stamps. No live continent pull is required for the test.

## Fields, zoom, visual, performance, errors
This prompt has no map UI. It must still emit the **shared feature fields** in the pack polish spec so later layers can fill hover and faceplate panels. Display-LOD files, if written, are only for the continent height band; the archival file stays full resolution.

Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Error handling: skip existing outputs unless `--refresh`; on HTTP/Overpass failure keep the last good file, log to a file (not only stderr), and fail hard only if nothing usable remains. User-Agent identifies this project. Cap runs with flock/timeout. Do not write Esri imagery to disk.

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

