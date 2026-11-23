---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: tools/serve.py js/mapcache.js .gitignore
read: js/mapcache.js tools/serve.py
ctx: 32k
title: SWO 03: disk cache for terrain and OSM (never Esri)
---
# SWO 03 · Disk cache for AWS Terrain and OSM (never Esri)

Depends on: 01 (the `store` object in `js/mapcache.js`). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `tools/serve.py`, `js/mapcache.js`, `.gitignore`.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
Add a localhost-only disk backend behind `tools/serve.py` for **AWS Terrain Tiles and OSM/Overpass** payloads, so they survive a browser-data wipe and can be reused by a future exe. **Esri World Imagery must never be written to disk or bundled in an exe** (`exportTilesAllowed: false`). Bing, Cesium ion and Google 3D Tiles stay HTTP-header-only.

## Current behaviour
- `tools/serve.py` binds `127.0.0.1` only and refuses `/data/private/` and dot-paths to any non-localhost Host. Keep that lock-down; extend it, do not loosen it.
- Prompt 01's IndexedDB cache is the browser store. This prompt adds `GET/PUT/DELETE` under `/cache/*` on the same server.
- There is no Electron wrapper yet (exe packaging is future work). This disk folder is the path a future exe should reuse.

## Read-only pattern
`/home/nig/nig-drives/electron/map-cache.cjs`: keys are version-prefixed strings (≤ 2048 chars); on-disk file name is `sha256(key)` plus a small index; cap 16 GB; evict oldest-used to 95% of cap. Hydro-Lines `00h-desktop-disk-cache.md` describes the same idea. Do not edit those files.

## Steps
1. **Directory:** store files under `.map-cache/` at the repo root. Add `.map-cache/` to `.gitignore`. Never place this under `data/private/` or inside a published `data/` path.
2. **`tools/serve.py`:** add `/cache/` routes, localhost only (same Host/bind rules as the rest of the server). Suggested API (adjust if you need to, but keep it local-only and path-safe):
   - `GET /cache/stats` → JSON `{ bytes, count, cap }`
   - `GET /cache/item?key=` → 200 with the blob, or 404
   - `PUT /cache/item?key=` with a raw body → store; reject keys that start with `v1:esri:` (or otherwise fail `diskAllowed`), keys without the `v1:` prefix, keys longer than 2048 chars, or path-like keys that escape the folder
   - `DELETE /cache/item?key=` and `DELETE /cache/` (clear)
   - File name = sha256(key). LRU evict to 95% of 16 GB (this disk cap is shared with the idea of the 16 GB game cache; do not let disk grow past 16 GB even if IndexedDB is also in use).
   - Refuse Esri payloads even if a client asks. Log a one-line rejection, no body stored.
3. **`js/mapcache.js`:** if the page is served from this local server, use the disk store as a second layer for keys where `diskAllowed(key)` is true (terrain, OSM/Overpass): read IndexedDB, then `/cache/item`, then the network. Write successful terrain/OSM fetches to both. Esri stays IndexedDB-only. If `/cache/` is missing (plain `python3 -m http.server` or a non-local host), skip disk quietly.
4. Do not change bind address, and do not weaken the `/data/private/` guard.

## Acceptance
- `python3 -c` or a short curl script against `python3 tools/serve.py` (localhost) shows: a terrarium key can be PUT and GET; an `v1:esri:…` key is rejected and no file appears in `.map-cache/`; `/data/private/` is still refused; a request with a non-local Host still cannot read private paths or the cache if that is the existing policy — at minimum private data stays blocked.
- `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
- `.map-cache/` is gitignored and is not committed. Kill the server.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
