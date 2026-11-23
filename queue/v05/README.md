# SWO Pipelines v0.5 — queued polish prompts

Bite-sized Game Coder / Devstral prompts for polishing [SWO Pipelines](https://github.com/nigelrmccoy-oss/swo-pipelines) **alongside Hydro-Lines**, after v0.4.0. Writing these prompts is the queue; they are **lowest priority** and run only after every other queued job on nigian.

## Convention

This pack follows the **Game Coder prompt-queue** format documented in `/mnt/240G/ai/coder/queue/README.md`, and the in-repo prompt layout used by TTC Sim (`/home/nig/ttc-sim/prompts/`, with a Desktop symlink). Hydro-Lines keeps a matching pack at `~/Desktop/hydro-lines-devstral-prompts`.

- Each task is one markdown file with YAML front matter (`repo`, `branch`, `files`, optional `read`, `ctx`, `title`) so it can be dropped into `/mnt/240G/ai/coder/queue/pending/`.
- Source of truth: `/home/nig/swo-pipelines/queue/v05/` (this folder), committed on `master`. Desktop shortcut: `~/Desktop/swo-pipelines-devstral-prompts` → this folder.
- Branch for the work: `gamecoder/v05-polish` (the daemon will not commit to `main`/`master`).
- To enqueue behind everything else, copy **01–08 only** into pending as `zzz-swo-v05-NN-<slug>.md` (the `zzz-` prefix sorts after `zz-ion-lrt-*` and every other current pending name). **Do not copy `09-v050-final-gate.md` or this README into pending/** — the daemon never pushes and never commits to `master`. Prompt 09 is a manual gate for the SWO Pipelines agent after 01–08 have landed.
- Game Coder's Code Checker (Phi-4) lives at `~/bin/code-check.sh` → `/mnt/240G/ai/coder/tools/code_check.py`. The daemon already runs it on each queued prompt. Prompt 09 runs it again on the whole v0.5 branch before the push.

## Run order

| # | File | Depends | Task |
|---|---|---|---|
| 01 | `01-map-cache-idb.md` | none | Persistent IndexedDB map cache, 16 GB LRU, version-prefixed keys, cache before network, `navigator.storage.persist()` |
| 02 | `02-map-cache-options-ui.md` | 01 | Options panel: cache size, tile count, persisted flag, Clear button |
| 03 | `03-map-cache-disk.md` | 01 | Disk store behind `tools/serve.py` `/cache/*` for AWS Terrain and OSM only. Esri World Imagery is never written to disk or an exe |
| 04 | `04-overpass-local-fallback.md` | none | `tools/fetch_*osm*.py` (and `fetch_terminals.py`) call `http://127.0.0.1:12346/api/interpreter` first, public mirrors as fallback. © OpenStreetMap contributors |
| 05 | `05-shared-ux-crosslinks.md` | 02 | Shared header / legend / layer-toggle / Options patterns with Hydro-Lines, plus cross-links. Do not edit hydro-lines |
| 06 | `06-wells-perf-framerate.md` | none | Wells layer performance and a GPU frame-rate check |
| 07 | `07-terminal-data-polish.md` | none | Revisit Edmonton, Bayonne and Superior conflicts from public sources; keep ESTIMATE labels |
| 08 | `08-gameplay-tour.md` | none | Flow, incidents, Line 5 shut + Great Lakes Tunnel scenario, and the `#tour` script |
| 09 | `09-v050-final-gate.md` | 01–08 | **Manual.** Tests, gitleaks, privacy grep, Phi Code Checker, then `gh` push and tag `v0.5.0`. Not for `pending/` |

Prompts 04, 06, 07 and 08 do not depend on the cache pack and can run in this numeric order after (or, if the cache prompts are delayed, still in this sequence once 01–03 are done or skipped only if a later prompt's `files:` do not need them). Keep the numeric order when enqueueing.

## Future work (no prompt in this pack)

**Exe / desktop packaging** does not fit the repo yet (no Electron or installer, same no-build HTML/JS style as v0.4). A later pack can add a disk-backed exe cache reusing prompt 03 and nig-drives `electron/map-cache.cjs`. Until then, the browser + `tools/serve.py` path is the product.

## Global rules (every prompt repeats these)

- Public sources only, with a sources-file entry for every claim.
- No valve or security details.
- Home data stays in gitignored `data/private/`.
- Never touch wr-water, wwtp-na, GEV or hydro-lines (read-only references to hydro-lines and nig-drives are allowed).
- Metric units, with bbl/d where the industry uses them. Mark estimates ESTIMATE.
- Lowest priority; `flock /tmp/nigian-heavy-tests.lock`; 15-minute cap; kill servers you start.
- Do not push except in the manual prompt 09.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started (`tools/serve.py` or otherwise) when you finish. Do not start a long-lived dev server. Work only on nigian. No Cursor, no cloud.

Work only on nigian. No Cursor, no cloud.
