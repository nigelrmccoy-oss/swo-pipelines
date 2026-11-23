# SWO Pipelines v0.6 — North America expansion prompts

Bite-sized Game Coder / Devstral prompts to expand [SWO Pipelines](https://github.com/nigelrmccoy-oss/swo-pipelines) from the current SW Ontario detail (plus the existing NA / Montreal / Eastern Seaboard coverage) to **all of North America**, using public data only. Written after the v0.5 polish pack. These prompts are **lowest priority** and should be queued behind v0.5 and every other job on nigian.

Source catalogue (URLs, licences, live counts, dropped sources): [`research/na-expansion-sources.md`](../../research/na-expansion-sources.md), researched 2026-11-22 (America/Toronto). **Do not implement the expansion in this pack's authoring commit** — these files are the queue.

## Convention

This pack follows the **Game Coder prompt-queue** format in `/mnt/240G/ai/coder/queue/README.md`, same as `queue/v05/`.

- Each task is one markdown file with YAML front matter (`repo`, `branch`, `files`, optional `read`, `ctx`, `title`) so it can be dropped into `/mnt/240G/ai/coder/queue/pending/`.
- Source of truth: `/home/nig/swo-pipelines/queue/v06-na/` (this folder), committed on `master`.
- Branch for the work: `gamecoder/v06-na-expansion` (the daemon will not commit to `main`/`master`).
- Branch from `master` if v0.5.0 is already tagged there; otherwise branch from `gamecoder/v05-polish` after v0.5 prompts 01–08 have landed. This pack assumes the v0.5 map cache, Options panel, disk cache rules, and local-Overpass-first tools exist or will exist — do not regress them.
- To enqueue behind everything else, copy **01–10, including `08b` and `08c`,** into pending as `zzz-swo-v06-NN-<slug>.md` (08b and 08c sort after 08 and before 09). **Do not copy `11-v060-final-gate.md` or this README into pending/** — the daemon never pushes and never commits to `master`. Prompt 11 is a manual gate for the SWO Pipelines agent after 01–10 and 08b/08c have landed.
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
| 11 | `11-v060-final-gate.md` | 01–10, 08b, 08c | **Manual.** Tests, gitleaks, privacy grep, Phi Code Checker, then `gh` push and tag `v0.6.0`. Not for `pending/` |

Keep the numeric order when enqueueing (08b and 08c between 08 and 09). 02–08 can share the fetch tools from 01; 08b/08c need those layers; 09–10 need the layers and hubs in place.

## Accuracy bar (every prompt)

Nigel's direction (2026-11-22): make everything as accurate and detailed as possible with all public data.

- Highest-resolution public geometry: real OSM and regulator traces, not approximations. Do not re-apply the old `tools/fetch_eia.py` simplify (`maxAllowableOffset=0.003`, `geometryPrecision=4`) to the archival copy.
- Every public attribute: diameter, MAOP/pressure if published, product, capacity, operator, in-service and retired years, station horsepower.
- Multiple datasets with conflict notes and a source on every item.
- Estimates marked **ESTIMATE**. Metric, plus bbl/d where the industry uses it.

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

