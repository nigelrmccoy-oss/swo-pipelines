---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_na_osm.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md docs/v06.md tests/v06.mjs
read: research/na-expansion-sources.md docs/research.md docs/datasets.md docs/v03.md js/na-layers.js js/main.js queue/v06-na/06-refineries-current.md queue/v06-na/07-refineries-past-timeline.md
title: SWO v06 08b: SW Ontario hub detail (Sarnia, Dawn, Chemical Valley)
---
# SWO v06 08b · High-detail SW Ontario hub (Sarnia / Dawn / Chemical Valley)

Depends on: prompts 01–08 (fetch tools, NA layers, current and past refineries, public valves). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Run **before** prompt 09 (continent LOD) so the LOD pass can account for this close-zoom detail. Prompt 08c (Montreal hub) is a sibling, not a blocker.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`. This file is `08b` / `08c` and must be enqueued so it sorts after `08-public-valve-sites` and **before** `09-continent-lod-perf`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
A close-zoom, high-detail **SW Ontario hub** layer (or tightly related sublayers) covering Sarnia Chemical Valley, the St. Clair River crossings, Dawn Hub and nearby storage, the connecting pipelines, Windsor/Detroit crossings, and Lake Erie offshore gas **only where public data exists**. Replace town-to-town approximations in this box with the highest-resolution OSM buildings, landuse, tanks and pipeline traces from the **local Overpass**. Add close-zoom 3D (tanks, flares, process-unit footprints) **only** where OSM or public imagery already shows them. Every feature has a source. Estimates are **ESTIMATE**. No inferred valves. No security details.

Starting notes from this research pass (2026-11-22, America/Toronto) must be **re-checked** at fetch time and entered in `docs/datasets.md` with URLs and dates. Do not treat the figures below as already in the game data.

## Area
Focus box roughly Sarnia–Corunna–Courtright–Mooretown–Dawn–Euphemia–St. Clair Township–Windsor, plus the Michigan shore of the St. Clair River (Marysville, St. Clair, Port Huron) and the Ontario waters of Lake Erie used for public offshore wells. Do not degrade existing SW Ontario / Line 5 work; refine it.

## What to cover

### Chemical Valley plants (operating and confirmed closed)
Use company pages, Sarnia-Lambton public economic pages, CER/OEB filings, and OSM footprints. Starting leads (confirm capacities and status):

- **Imperial Oil Sarnia** — company page https://www.imperialoil.ca/company/operations/sarnia ; existing research lists about 113,000 bbl/d (other listings 119–124). Operating.
- **Suncor Sarnia** — https://www.suncor.com/en-ca/what-we-do/refining/sarnia-refinery — 92,000 bbl/d, in service 1952, products via Sun-Canadian, address 1900 St Clair Parkway. Sun Oil / Sunoco history: the plant is **still operating** (it is not a closed refinery). Record the Sun → public Suncor / Sunoco-separation history from public sources (Wikipedia is only a lead; prefer Suncor and contemporary reporting).
- **Shell Sarnia Manufacturing Centre (Corunna)** — existing research about 72,000 bbl/d (other listing 85,000); conflict-note and prefer a current Shell / CAER public page.
- **NOVA Chemicals** — Corunna cracker (began 1977, purchased by NOVA 1988; public fact sheet https://www.novachem.com/wp-content/uploads/MEGrowthFactSheet_Dec2017-1.pdf : 1.8 billion lb/year ethylene, Moore and St. Clair River polyethylene sites). **Petrosar** is the predecessor at Corunna, amalgamated into NOVA Chemicals (Canada) on 1990-01-02 (Corporations Canada https://ised-isde.canada.ca/cc/lgcy/fdrlCrpDtls.html?Open=1&corpId=2547872). Treat Petrosar as sourced history of the **same site**, not a second invented plant, unless a public map shows a distinct closed footprint.
- **ARLANXEO**, **INEOS** (Styrolution: existing notes say closed Dec 2025 — confirm with a dated public source and put it on the prompt 07 **Old refineries** / closed-site list only if it was a refinery; if it is a petrochemical plant, show it as a closed chemical site with year and current use, not as a refinery).
- Other public cluster names from https://www.sarnialambton.on.ca/chemicals-and-energy (Air Products, CF Industries, Cabot, etc.): include a plant only when you have a public location (OSM footprint or a sourced point).

### NGL / fractionation / terminals
- Plains Midstream Sarnia NGL fractionation and storage, historically with Pembina interest (2016 Sarnia-Lambton / RBN public write-up: C3/C4 mix from Alberta, products propane, n-butane, isobutane; Corunna NGL caverns). **Ownership: Keyera announced close of the purchase of Plains’ Canadian NGL business, including the Sarnia Frac Plant and Storage Facility, 2026-05-21** (https://www.sarnianewstoday.ca/sarnia/news/2026/05/21/sarnia-frac-plant-shifts-to-canadian-hands-as-keyera-finalizes-53b-acquisition). Confirm the operator at fetch time and label the date.
- Related public storage mentioned in that 2016 article (Pembina Corunna caverns; DCP Marysville MI; Plains St. Clair MI): include only with a sourced location and a dated capacity; mark the 2016 figures as possibly stale.
- Existing `data/terminals.json` / v0.4 OSM tank-farm clusters in this box: keep, name, and source them; add close-zoom tanks from OSM.

### Pipeline corridors and river crossings
Refine with OSM + already-fetched EIA/NACEI/CER-attribute work. Lines to treat in this box: **Line 5** (St. Clair River crossing at Marysville–Sarnia), **Line 78** (former 6B), **Line 9** (Sarnia origin), **Dawn Parkway**, **Vector**, **Panhandle** / PREP, **Bluewater**, **Great Lakes Gas Transmission**, Sun-Canadian, and other OSM-tagged hydrocarbon ways. Crossing points only where a public trace or NACEI crossing already exists — do not invent extra St. Clair pipes (this was an explicit gap in `docs/research.md`). Windsor / Detroit: **Ojibway** and any other crossing that has public geometry (Enbridge Gas hub points include Dawn, Kirkwall, Parkway, Union St. Clair / Michcon, Ojibway, Bluewater: https://www.enbridgegas.com/storage-transportation/services/hub).

### Dawn Hub, Tecumseh, and named storage pools
Public aggregates (Enbridge Gas Storage Reporting, **as of 2026-10-01**, https://www.enbridgegas.com/storage-transportation/operational-information/storage-reporting):

| Pool (as published) | Total (PJ) | Base (PJ) | Working (PJ) | Peak withdrawal (GJ/d) | Peak injection (GJ/d) |
|---|---:|---:|---:|---:|---:|
| Dawn | 250.8 | 61.3 | 189.5 | 3,999,425 | 1,602,310 |
| Tecumseh | 165.5 | 32.4 | 133.1 | 2,567,884 | 1,052,460 |
| Total | 416.3 | 93.7 | 322.6 | 6,567,309 | 2,654,770 |

Hub context: https://www.enbridgegas.com/storage-transportation/doing-business-with-us/our-dawn-facility

**Named pools** appear in public OEB records (use the filing, not a guess). Examples: Dawn 156, Dawn 167, Dawn 59-85, Dawn 47-49, Dawn 1-27-VI (Bentpath east), Dawn 7-28-V (Booth Creek), Bentpath, Rosedale (Enniskillen), Kimball-Colinville, Bickford, Sombra. Capacities in older tables (e.g. https://www.rds.oeb.ca/CMWebDrawer/Record/464181/File/document) are dated — stamp the year and mark stale figures. Recent MOP applications: Kimball-Colinville and Bickford (EB-2024-0322), Dawn 156 / Bentpath / Rosedale (EB-2026-0082, notice https://www.rds.oeb.ca/CMWebDrawer/Record/936087/File/document). Show a named pool only with a public map, a public legal description, or an ESTIMATE location clearly labelled. Do **not** invent cavern or wellhead layouts.

Compressor horsepower: OEB Dawn-to-Corunna evidence (EB-2022-0086, https://www.rds.oeb.ca/CMWebDrawer/Record/751975/File/document) listed about 253,000 HP at Dawn and 36,750 HP at the Corunna compressor station, plus unit lists. Re-check after that replacement project; use current public figures and keep the unit list only if it is still published. Convert to kW for display, with original hp in parentheses.

### Lake Erie offshore gas gathering
Ontario LIO Open Data includes petroleum wells, pools, and the Crown lake grid (Open Government Licence – Ontario; e.g. https://ws.lioservices.lrc.gov.on.ca/arcgis2/rest/services/LIO_OPEN_DATA/LIO_Open08/MapServer). Use wells / pools if the licence allows redistribution in this public repo. OSM ways if tagged. Public OEB filings (e.g. Lagasco EB-2019-0166) may describe offshore gathering and abandoned lines — include geometry **only** if a public, redistributable map is attached. The OGSR “Oil & Gas Pools & Pipelines of Southern Ontario” print map is a paid product with restrictive terms — **do not vendor it**. If gathering centerlines cannot be obtained under an open licence, show public well points and say the gathering routes are not in open data.

### Close-zoom 3D
At local camera heights, extrude or instanced-mesh **OSM** `building=*`, `landuse=industrial`, `man_made=storage_tank`, and `man_made=flare` / chimney only when those objects are already mapped, or when a public imagery footprint is traced and credited. Tank volumes may follow the v0.4 ESTIMATE rule (footprint × tagged or assumed height) and must stay labelled ESTIMATE. Do not invent process units, pipe racks, or flare stacks that are not in OSM or a cited public footprint. Do not add fences, cameras, or guard posts.

## Steps
1. Tiled local-Overpass extract for the focus box (pipelines, tanks, buildings, landuse, stations, valves already in OSM, industrial plants). Credit ODbL. Use prompt 01 tools; 3-miss cooldown.
2. Curated hub JSON (compact, licence-clean) joining OSM footprints to the sourced plant / pipeline / pool attributes. Conflict table for capacity and ownership disagreements (Imperial and Shell capacity listings; Keyera vs Plains).
3. Layer toggles: Chemical Valley plants, Dawn/Tecumseh storage, crossings, refined corridors if needed. Pick UI shows attributes and source links. Closed or historical sites (Petrosar history, INEOS if confirmed) must also appear on the prompt 07 **Old refineries** layer when they are refineries, or as sourced closed industry if they are not.
4. Close-zoom 3D as above; continent / regional views can stay 2D until prompt 09.
5. Tests in `tests/v06.mjs`: Imperial, Suncor, Shell, Dawn and Tecumseh aggregates, and at least one named OEB pool load from fixtures; no `data/private` paths; ESTIMATE preserved; no interpolated valves.
6. Update `docs/datasets.md` and a short `docs/v06.md` hub section.

## Acceptance
- Close zoom on Sarnia and Dawn shows OSM-grade traces, tanks and (where mapped) building footprints, not schematic waypoints from `docs/research.md`.
- Dawn and Tecumseh published capacities are visible with the 2026-10-01 (or newer) source; named pools appear only when a public filing names them.
- Keyera/Plains operator is dated. Petrosar is NOVA Corunna history, not a duplicate open refinery.
- Lake Erie does not show invented gathering lines.
- Locked colours and Hydro-Lines chrome are used. Labels are decluttered at close zoom (no pile-ups over Chemical Valley). Faceplate lists every populated shared field plus sources.
- 3D tanks/flares/units appear only from OSM or a cited public footprint. No z-fighting with the terrain or pipelines.
- A `#view=sarnia` (existing) and a Dawn view or deeplink work. Missing optional archives do not crash. Tests pass under the flock wrapper. Servers stopped.

## Fields
Shared schema plus, for storage: total / base / working PJ, injection and withdrawal GJ/d, pool name as published, filing URL and date; for stations: `hp_kW`; for plants: capacity in bbl/d or published chemical rates. ESTIMATE on city-level or stale 2016 NGL figures.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Close-zoom band (< 4×10⁴ m) is the quality target for this prompt. Continent view may stay simple until prompt 09. Meet the close-zoom FPS budget if a GPU is presenting, or record software FPS. Cache-first local Overpass tiles. No security features.

## Tests
Fixtures: Imperial, Suncor, Shell, Dawn and Tecumseh aggregates, at least one named OEB pool; ESTIMATE preserved; no interpolated valves; no `data/private`; deeplink or camera helper for Sarnia/Dawn.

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

