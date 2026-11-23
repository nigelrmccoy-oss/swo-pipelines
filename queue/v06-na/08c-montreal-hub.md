---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_na_osm.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md docs/v06.md tests/v06.mjs
read: research/na-expansion-sources.md docs/v03.md docs/v04.md docs/datasets.md js/na-layers.js queue/v06-na/07-refineries-past-timeline.md queue/v06-na/08b-sarnia-dawn-hub.md
title: SWO v06 08c: Montreal hub detail (East End, Line 9, PMPL, Lévis link)
---
# SWO v06 08c · High-detail Montreal hub (East End, Line 9, PMPL)

Depends on: prompts 01–08 (and 08b is a sibling, not a blocker). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Run **before** prompt 09 (continent LOD). Same style and accuracy bar as `08b-sarnia-dawn-hub.md`.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`. This file is `08b` / `08c` and must be enqueued so it sorts after `08-public-valve-sites` and **before** `09-continent-lod-perf`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
A close-zoom, high-detail **Montreal / Montréal-Est** hub: the operating Suncor refinery, closed east-end refineries (with current site use), Line 9 terminus and Montreal Terminal, the Portland–Montreal Pipe Line (history, deactivations, current status), Trans-Northern, TQM and TC Energy gas, Énergir, Valero / Parachem petrochemicals, port tank farms, and the **Pipeline Saint-Laurent** link to Valero’s Jean Gaulin refinery at Lévis. Replace the schematic Line 9 / PMPL legs called out in `docs/v03.md` with the highest-resolution public OSM (and regulator) traces you can get. Close-zoom 3D only for tanks, flares and unit footprints already in OSM or a cited public imagery footprint. Every item has a source. **ESTIMATE** where needed. Public valves only. No security details.

Re-check every starting figure below at fetch time (research pass 2026-11-22, America/Toronto).

## Area
Montréal-Est, Pointe-aux-Trembles / Rivière-des-Prairies, the port, the Line 9 / PMPL / Trans-Northern approaches, and, if you include the products link, the Pipeline Saint-Laurent corridor toward Lévis. Existing v0.4 Montreal/Quebec tank-farm clusters stay and should be named from public sources.

## What to cover

### Operating refinery
- **Suncor Montreal** — official page https://www.suncor.com/en-ca/what-we-do/refining/montreal-refinery : 157,000 bbl/d, in service 1955, 11701 Sherbrooke Street East, crude via Line 9, the Portland–Montreal pipeline, marine and rail; products via Trans-Northern, truck, rail and marine. Older public figures (e.g. CER 2018 137,000 bbl/d, v0.3 Wikipedia 137,000) must be conflict-noted; prefer the current company page. History lead in `docs/v03.md`: Petrofina → Petro-Canada → Suncor (2009 merger). This plant is **operating** — do not put it on the Old refineries layer.

### Closed east-end refineries (also on the prompt 07 Old refineries layer)
Each needs a closure year (or a conflict note if sources disagree), **current site use**, a source URL, and the best public footprint or an ESTIMATE coordinate.

- **Shell Montreal East** — refining ended **October 2010**; Shell announced conversion to a distribution terminal (CBC, 2010-06-04: https://www.cbc.ca/news/canada/montreal/shell-confirms-closure-of-montreal-refinery-1.973360 ; last crude then scheduled for August, last refining September). MPLL filed to deactivate dedicated delivery laterals in 2011 (https://docs2.cer-rec.gc.ca/ll-eng/llisapi.dll/Open/768779). Current use: fuel terminal (confirm operator/name at fetch time). v0.3 point: 45.6253, -73.5303 (re-verify against OSM).
- **Imperial / Esso Montreal East** — closed 1983. Public sources differ on the month: NYT announcement 1983-10-27 (cited in `docs/v03.md`); UPI 1985-08-28 says Imperial closed in December 1983 (https://www.upi.com/Archives/1985/08/28/Gulf-Canada-Ltd-recently-acquired-by-Canadian-interests-announced/6598494049600/); a 1986 House of Commons speech says October 1983 (https://www.lipad.ca/full/permalink/3611510/). Record the conflict; do not pick a silent winner. Current site use from a public source, or “unknown (no public use found)” with the search date.
- **Texaco Montreal East** — 1982 vs 1983 conflict already noted in `docs/v03.md` (UPI close announcement vs later summaries that say February 1983). Conflict-note. Current site use from a public source (Wikipedia is only a lead).
- **BP Montreal East / Anjou** — June 1983 (Hansard) vs August 1983 (UPI 1985). Conflict-note. Current site use from a public source.
- **Gulf Canada Montreal East** — announced 1985-08-28 (UPI); later site history is messy (Ultramar, Kemtec, Coastal Petrochemical / possible later reuse — Wikipedia “Montreal East Refinery (Gulf Oil Canada)” is a lead, not sufficient alone). Confirm **current** use from a company or government source. Do not invent a restart without a dated public record.
- **Petro-Canada Montreal** is the ancestor of the **operating Suncor** plant, not a separate 1980s closure. Do not list it as closed.

Also fold these sites into prompt 07’s dedicated **Old refineries** layer (closure year, current use, source), consistent with the rest of North America.

### Line 9 terminus, Montreal Terminal, PMPL
- Enbridge Line 9B terminus and Montreal-area tanks / Enbridge or Suncor terminal: use CER Line 9 profile https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/enbridge-line-9 plus OSM. Replace long schematic legs in `docs/v03.md` where OSM now has traces.
- **Portland–Montreal Pipe Line** (US: Portland Pipe Line Corp.; Canada: Montreal Pipe Line Limited, CER profile https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/montreal , updated 2024–2025): South Portland, Maine to Montreal. Three lines in one right-of-way, built 1941–1965. CER: only the **24-inch** is in operation; the **12-inch was deactivated in 1982** and the **18-inch in 2011** after the Shell closure. Utilization fell after the 2015 Line 9 reversal. Parent company listed as Suncor. Canadian regulated length figures on the profile should be copied with the profile date (the page quotes both ~115 km and 232 km in different boxes — conflict-note and use the data dictionary / map, not a guess). v0.3 warned the Canadian segment was approximate via-points: **prefer OSM or other public traces**; if still missing, keep ESTIMATE via-points and say so. Press stories that the line “shut down” in 2016 conflict with the CER “24-inch still operating” text — prefer CER and record the conflict. History (wartime import route, later idle/reversal context) belongs in the pick UI, sourced.

### Other pipelines, gas, petrochemicals, port tanks, Lévis
- **Trans-Northern** refined products (Montreal–Ontario). Improve on the partial OSM coverage noted in `docs/v03.md`.
- **TQM** (Trans Québec & Maritimes) and **TC Energy** Canadian Mainline connections in the Montreal area; **Énergir** distribution / LNG / public system maps only where geometry is public and redistributable.
- **Valero / Énergie Valero** Montreal East terminal and **Parachem** (or successor) petrochemicals: include with OSM footprints and a public company or news source.
- **Pipeline Saint-Laurent** from the **Valero Jean Gaulin (Lévis)** refinery to Montreal East (CER 2018 overview: https://www.cer-rec.gc.ca/en/data-analysis/energy-commodities/crude-oil-petroleum-products/report/archive/2018-refinery-report/2018cndnrfnrvrvw-eng.pdf). Include the Lévis plant as the sourced southern/eastern terminus of that products line (capacity figures in that report are 2018 — refresh from a current Valero or CER page).
- Port and East End tank farms: name the v0.4 OSM clusters where a public source allows (leads: Vopak, Norcan, Shell, Suncor, Valero / Ultramar terminals on https://en.wikipedia.org/wiki/List_of_oil_facilities_in_Montreal — verify each). Volumes stay ESTIMATE unless a company page publishes them (Suncor’s Montreal page cites 1.4 billion litres of crude storage at the refinery facility).

### Close-zoom 3D
Same rule as 08b: extrude OSM buildings, industrial landuse, `man_made=storage_tank`, and flares/chimneys only when already mapped or traced from cited public imagery. No invented units, racks, or security features.

## Steps
1. Tiled local-Overpass extract for the Montreal East / Line 9 / PMPL box (and a Saint-Laurent / Lévis corridor if included). ODbL credit. Prompt 01 tools; 3-miss cooldown.
2. Curated hub JSON with sources[] and conflict notes (Suncor capacity 157 vs 137 kbbl/d; Imperial/Texaco/BP months; PMPL length and 2016 “shutdown” vs CER operating 24-inch).
3. Toggles for operating plant, Old refineries (shared with prompt 07), liquids lines, gas lines, tank farms. Pick UI includes history and current use.
4. Close-zoom 3D as above.
5. Tests: Suncor operating and not on the Old refineries layer; Shell 2010 closure with current-use “terminal”; at least one 1983-era closed plant; PMPL 24-inch vs deactivated laterals documented; no `data/private`; no interpolated valves.
6. Update `docs/datasets.md` and `docs/v06.md`.

## Acceptance
- Montreal East at close zoom uses OSM-grade tanks and plant footprints, not only v0.3 waypoints.
- Operating Suncor is on the operating-refinery layer, not Old refineries. Shell 2010 appears on Old refineries with current use “terminal” (or the confirmed public use) and a source. At least one 1980s closed plant is sourced, with date conflicts recorded where they exist.
- PMPL status matches a dated CER (or equally official) source; 24-inch vs deactivated 12- and 18-inch laterals are in the faceplate; 2016 “shutdown” press is conflict-noted if it disagrees.
- Line 9 / Trans-Northern / Saint-Laurent are improved where public traces exist; remaining gaps are dashed ESTIMATE.
- `#view=mtl` still works. Labels decluttered. 3D only from OSM or cited public footprints. No z-fighting. Tests pass under the flock wrapper. Servers stopped.

## Fields
Shared schema plus PMPL segment status (operating/deactivated, year), Line 9 direction/history, Suncor capacity with conflict note (157,000 vs older 137,000 bbl/d), `current_site_use` on old sites, Pipeline Saint-Laurent / Lévis link attributes when published.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Close-zoom band is the quality target. Use locked colours (crude, products, gas, old-refinery grey, terminal gold). Cache-first. Prefer CER over conflicting press, but keep the conflict in the faceplate.

## Tests
Suncor operating and not on Old refineries; Shell 2010 + current use; one 1983-era plant; PMPL laterals documented; no `data/private`; no interpolated valves; mtl deeplink still works.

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

