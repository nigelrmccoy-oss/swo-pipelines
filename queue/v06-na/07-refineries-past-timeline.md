---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: tools/fetch_refineries.py js/na-layers.js js/main.js index.html css/style.css docs/datasets.md tests/v06.mjs
read: research/na-expansion-sources.md js/na-layers.js docs/datasets.md
title: SWO v06 07: past refineries and timeline slider
---
# SWO v06 07 · Past refineries and timeline slider

Depends on: prompt 06 (current refineries). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Add a dedicated toggleable **Old refineries** layer (closed, idle, converted, and never-operated plants, all of North America), plus a year slider.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
A sourced history of **former and converted** North American refineries, plus a dedicated, toggleable map layer named **Old refineries**, separate from the operating-refineries layer in prompt 06.

The **Old refineries** layer covers **all of North America** (US, Canada, Mexico). Each site must show at least: **closure (or conversion) year**, **current site use** (for example terminal, renewable-diesel plant, petrochemical plant, vacant, redeveloped, or “unknown — no public use found” with the search date), and a **source URL**. Also keep last-operation date, historic operator, and capacity when published.

A **timeline slider** may filter this layer (and/or a combined historical view) so that a chosen year shows which plants were still refining then. Operating plants from prompt 06 stay on the operating layer even if they have a long history (e.g. Suncor Sarnia, Suncor Montreal). Converted plants (EIA Table 13 footnote d, renewable diesel) belong on **Old refineries** (or a clearly labelled converted subset of that layer), not on the operating-refinery layer. Every plant has a source. No inferred years.

## Data
- EIA Table 13 (Refinery Capacity 2026): https://www.eia.gov/petroleum/refinerycapacity/table13.pdf — U.S. (plus PR and USVI) plants permanently shut down between 1 Jan 1990 and 1 Jan 2026. Public domain. Official fields: operator, city/state, atmospheric crude capacity (bbl/cd), downstream charge capacity (bbl/sd), date of last operation, shutdown date. U.S. total atmospheric capacity on the table: 3,550,327 bbl/cd. Footnotes: (a) still operating as other than a refinery; (b) asphalt continued later; (c) never operated; **(d) converted to a renewable diesel plant**. Source: EIA-810 and EIA-820. Geocode from public sources (HIFLD / NACEI / OSM / city); mark coordinates ESTIMATE when only a city is published.
- Earlier EIA Refinery Capacity Reports at https://www.eia.gov/petroleum/refinerycapacity/archive/ for pre-1990 U.S. closures, cited by year.
- Canada: start from the public CER 2018 snapshot https://www.cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2018/market-snapshot-canadas-refining-capacity-increases-despite-fewer-refineries.html (Oakville 2005, Shell Montréal-Est 2010, Parkland Bowden 2012, Imperial Oil Dartmouth 2013 — confirm on the page) and **expand** with later public CER, company, or provincial sources. Status of plants such as Come-by-Chance / Braya is not something to guess; use a dated public source.
- Mexico: SENER / PEMEX / CRE public reports only. No single official closed-refinery GIS was found in the sources file; build a small sourced table.
- NACEI 2017 points as a “then” baseline: a 2017 plant missing from current lists needs a public closure, idle, or conversion source before it is marked closed.

Statuses: operating (from prompt 06), idle, closed, converted (including renewable diesel), never-operated. Each with year and URL.

## Steps
1. Build `data/` derived JSON (licence-clean, compact) of past / converted plants with sources[], closure or conversion year, and current site use. Do not commit a scanned PDF if the parsed table + source URL will do. Include Canadian and Mexican closures from the sources above, and the Montreal East / Petrosar-history sites that prompts 08b and 08c will refine — it is OK if 08b/08c later add footprints; this prompt must still create the NA-wide layer.
2. Add a dedicated, independently toggleable legend entry **Old refineries**, visually distinct from the prompt 06 operating layer. Do not mix closed and operating plants on one layer.
3. UI: a year slider (range covering the sourced years, at least 1990–2026 for the EIA table, and earlier if you added sourced pre-1990 plants, including the 1980s Montreal East closures). At year Y, show plants whose public in-service / last-operation / shutdown dates say they existed then. Label converted plants clearly.
4. Pick UI shows shutdown or conversion year, last operation, **current site use**, capacity, footnote meaning, and source links.
5. Tests: a Table 13 plant is closed after its shutdown year and is not on the operating layer; a footnote (d) plant is converted, not a mystery; the Old refineries toggle hides the layer; slider fixture does not hit the network; a fixture site has closure year, current use, and a source URL.
6. Update `docs/datasets.md`.

## Acceptance
- A dedicated **Old refineries** legend toggle exists, colour `#6e6e6e`, and is **separate** from the operating layer. Toggling it off hides only old/converted/never-operated sites.
- Every visible old site has **closure or conversion year**, **current site use**, and a **source URL** in the faceplate (plus other shared fields when published).
- Year slider changes the visible set from sourced dates only (range at least 1990–2026, earlier if pre-1990 sites were added, including 1980s Montreal East when sourced).
- EIA Table 13 plants are represented (city-level ESTIMATE coordinates allowed). Footnote (d) plants are converted, not operating. Shell Montreal East (2010, terminal) is included when sourced; 08c may refine the footprint later.
- Tests pass under the flock wrapper. No invented years.

## Fields
All shared fields plus `closure_year` (or conversion year), `date_last_operation`, `current_site_use`, EIA footnote (`a`/`b`/`c`/`d`) when applicable, historic operator, historic capacity (bbl/cd, bbl/sd).

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Muted grey, optional dashed outline, distinct from gold operating refineries. Slider UI matches the dark Hydro-Lines chrome (no new light theme). Cache-first. Missing current-use becomes “unknown — no public use found” plus the search date, not a blank.

## Tests
Table 13 fixture closed after shutdown year and absent from the operating layer; footnote (d) is converted; toggle hides the layer; fixture has closure year, current use, and source URL; slider fixture is offline.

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

