---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: js/main.js js/na-layers.js tools/fetch_incidents.py tests/v06.mjs tests/shots_v04.mjs docs/datasets.md
read: js/main.js research/na-expansion-sources.md queue/v05/08-gameplay-tour.md docs/datasets.md
title: SWO v06 10: NA flow and public incidents gameplay
---
# SWO v06 10 · Gameplay: flow and public incidents across North America

Depends on: prompts 02–07 (pipeline and refinery layers). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v06-na-expansion`. Extend the v0.5 / v0.4 flow, incidents, and tour work so it is meaningful at continent scale. Do not add valve interpolation or security content.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done, including the v0.5 SWO pack (`zzz-swo-v05-*`), Hydro-Lines, TTC Sim, Nig Drives, ION LRT, and anything else already in `/mnt/240G/ai/coder/queue/pending/`. Pending copies of this pack must be named `zzz-swo-v06-NN-*.md` so they sort after `zzz-swo-v05-*`.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.


## Goal
Players can follow **public product flow** on the NA layers and inspect **public incident** points (PHMSA incident CSVs, CER incident data), with every event sourced and dated. Existing Line 5 / Great Lakes Tunnel tour beats should still work.

## Data
- PHMSA pipeline incident flagged files / source data (U.S. public domain **CSV**, not NPMS GIS): official pages https://www.phmsa.dot.gov/data-and-statistics/pipeline/pipeline-incident-flagged-files and https://www.phmsa.dot.gov/data-and-statistics/pipeline/source-data . Those URLs 403'd this research user-agent on 2026-11-22; they are still the official public pages — fetch the CSV/ZIP, do not scrape a map viewer, do not use PIMMA.
- CER incident data (OGL-Canada): https://www.cer-rec.gc.ca/en/safety-environment/industry-performance/pipeline-incident-data/index.html — federally regulated Canadian incidents since 2008; locations are approximate per CER. Not provincial systems.
- Do not invent incidents, exact leak volumes, or unstated causes. Use the fields the CSV publishes. Mark approximate coordinates if the source says they are approximate.
- Flow animation should use published direction / from-to / product when available (NACEI crossings have from/to; CER and EIA attributes have commodity). If direction is unknown, do not fake it — show the line without a false arrow, or label ESTIMATE only with a source for the guess (and prefer not to guess).

## Steps
1. `tools/fetch_incidents.py` downloads the public CSVs into gitignored raw (or a compact derived JSON of fields you actually display: date, operator, commodity, location, published numbers, source URL). Stamp licence and retrieved date.
2. Incident layer toggle, filter by year / commodity if cheap. Pick UI cites the PHMSA or CER record.
3. Extend flow / tour so a short `#tour` (or documented deep link) can move from a public US corridor to a public Canadian one and to a sourced refinery, without breaking the Line 5 beat. Do not require a long video soak if time is tight; one deterministic tour script is enough.
4. Tests: fixture incidents render; a fixture with no published direction does not grow a fake arrow; privacy grep remains clean.
5. Update `docs/datasets.md`.

## Acceptance
- Toggleable **incidents** layer (`#ff4d4d`) with sources on every event (PHMSA CSV or CER incident file). No NPMS GIS.
- Flow animation uses published direction / from-to / product only; if unknown, no fake arrow and no invented volume.
- Line 5 / Great Lakes Tunnel tour beats still work. A short `#tour` or documented deeplink can also visit a public US corridor and a public Canadian one.
- Year/commodity filters, if present, do not break the legend. Faceplate lists published incident fields and the source URL.
- Tests pass under the flock wrapper. Servers stopped.

## Fields
Incident: date, operator, commodity, location, published volumes/numbers, approximate-location flag when the source says so, `sources[]`. Flow segments: product, direction only if published. Shared field schema on the underlying pipelines.

## Zoom, visual, performance, errors
Follow the pack polish spec in `queue/v06-na/README.md` (shared fields, zoom bands, Hydro-Lines chrome and locked colours, FPS budget, cache-first errors).

Incidents cluster at continent zoom; individual points at regional/local. Flow shaders must not tank the FPS budget (measure a 8 s sample with flow on). Cache-first incident JSON. Missing CSV: banner, no crash.

## Tests
Fixture incidents render with sources[]; a fixture with no published direction has no arrow; Line 5 tour hook still present; no `data/private`; toggle works.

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

