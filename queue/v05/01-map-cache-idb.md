---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: js/mapcache.js js/terrain.js js/main.js
read: js/terrain.js js/main.js index.html tests/smoke.mjs
ctx: 32k
title: SWO 01: persistent IndexedDB map cache (16 GB LRU)
---
# SWO 01 · Persistent IndexedDB map cache (16 GB LRU)

Depends on: none. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `js/mapcache.js` (new), `js/terrain.js`, `js/main.js`.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
Downloaded map assets survive reloads and restarts in a persistent IndexedDB cache. Read the cache before the network. Keys are version-prefixed. Cap is **16 GB** with LRU eviction (oldest-used first). Call `navigator.storage.persist()`. Expose `stats()` and `clear()` for prompt 02. Do not add the Options UI here.

## Current behaviour
- `js/main.js` line 16: `UrlTemplateImageryProvider` for Esri World Imagery (`https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}`, maximumLevel 19). Line 18 builds the Viewer with that base layer and `terrainProvider: makeTerrain()`.
- `js/terrain.js` line 3: `TERRAIN_URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'`. Line 7: `fetch(url).then(r => { if (!r.ok) throw …; return r.blob(); })` then `createImageBitmap`. Lines 4–9 keep an in-memory `Map` of 600 decoded tiles. Keep that memory map: it sits in front of IndexedDB.
- `js/main.js` around line 253: `window.SWO = { … version: '0.4.0' }`. Leave the displayed version at 0.4.0; prompt 09 bumps it.
- There is no map cache today.

## Read-only patterns (do not edit these repos)
- `/home/nig/nig-drives/src/game/map/OverpassCache.ts` — IndexedDB `{key, t}` store, index on `t`, `askPersist()` retried on first `pointerdown`, `estimate()` every 50 puts, evict oldest until under cap.
- `/home/nig/nig-drives/electron/map-cache.cjs` — version-prefixed keys, `sha256(key)` file names, 16 GB cap, evict to 95%. Key length ≤ 2048.
- Hydro-Lines prompt `~/Desktop/hydro-lines-devstral-prompts/00e-map-cache-idb.md` and research ` /home/nig/hydro-lines/research/scenery-api-20261121.md` (licence notes). Do not edit hydro-lines.

## Steps
1. **`js/mapcache.js`** (plain ES module, no deps):
   - `export const V = 'v1'`. DB name `swo-pipelines-mapcache` (version 1), object store `tiles`, `keyPath: 'key'`, index `t`.
   - Record shape: `{ key, t, size, blob }` (`t` = last-used ms).
   - `CAP = 16 * 2**30`. Effective cap `min(CAP, 0.8 * quota)` from `navigator.storage.estimate()`.
   - Keys always start with `V + ':'`, e.g. `v1:esri:{level}/{y}/{x}`, `v1:terrarium:{z}/{x}/{y}`, `v1:overpass:…`. On open, background-delete keys that do not start with the current `V:` (do not block startup).
   - Use one internal `store` object (`get/put/del/stats/clear`) so prompt 03 can add a disk backend behind it.
   - `cacheable(url)` allowlist: Esri World Imagery host `services.arcgisonline.com` (World_Imagery only), AWS Terrain (`s3.amazonaws.com/elevation-tiles-prod/`, `elevation-tiles-prod.s3.amazonaws.com`), `tile.openstreetmap.org`, Overpass hosts (`overpass-api.de`, `overpass.kumi.systems`, `overpass.private.coffee`, `maps.mail.ru`, `127.0.0.1:12346`).
   - **Deny first**, even if a later pattern would match: `virtualearth.net` / `bing.com`, `api.cesium.com` / `assets.ion.cesium.com`, `tile.googleapis.com`. Those go straight to `fetch` and use HTTP cache headers only.
   - **Esri in IndexedDB is a browser cache only** (Esri Master License, `exportTilesAllowed: false`, not for offline export). Max age **30 days**: on a hit older than that, re-fetch when online and serve the stale tile when offline. Soft sub-cap **2 GiB** for the `esri:` prefix, evicting oldest `esri:` entries first. Never write Esri blobs to a disk folder or exe store (that is prompt 03's rule; this module must expose a `diskAllowed(key)` that is false for `esri:`).
   - Terrain and OSM/Overpass entries have no max age; optional stale-while-revalidate after 30 days when online (same idea as nig-drives `cachedDem`).
   - `export async function cachedBlob(url, key)`: if not cacheable, `fetch` → blob. Else read IndexedDB first. On hit, return the blob; bump `t` only if stored `t` is more than 1 h old. On miss, fetch with a limiter of max **8** in-flight requests, store OK blobs, return the blob. Do not store non-OK responses.
   - `export async function askPersist()`: `navigator.storage.persist()`, retry on first `pointerdown` if it was denied or unavailable. Record the result for `stats()`.
   - `export async function stats()`: `{ bytes, count, cap, persisted, notice, esriBytes }`.
   - `export async function clear()`: delete all records.
   - LRU: when over the effective cap, delete oldest-by-`t` until at or under 95% of cap. Run this check every 50 puts (and after Esri's 2 GiB sub-cap).
2. **Terrain hook (`js/terrain.js` line 7):** replace the raw fetch(TERRAIN_URL…) blob step with cachedBlob() using the versioned key v1:terrarium:{z}/{x}/{y}. Keep createImageBitmap, the OffscreenCanvas decode, the 600-entry memory map, and the zero-height fallback.
3. **Imagery hook (`js/main.js`, right after the `UrlTemplateImageryProvider` is created):** keep credit, tiling scheme and `maximumLevel`. Override `imagery.requestImage` so it uses `cachedBlob` + `createImageBitmap` with key `v1:esri:{level}/{y}/{x}`. Cesium 1.138 accepts a `Promise<ImageBitmap>`. Do not change Viewer options.
4. Call `askPersist()` once after startup (and the pointerdown retry). Expose the module on `window.SWO.mapcache` (do not otherwise rearrange `window.SWO`).
5. Credit strings and Cesium's own attribution stay as they are.

## Acceptance
- Existing tests still pass:
  `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
  from `/home/nig/swo-pipelines`. Kill the server when done.
- After a page load, `SWO.mapcache.stats()` is defined; after imagery/terrain have been requested, `count` and `bytes` are > 0.
- `cacheable` is false for a Bing / Cesium ion / Google 3D Tiles URL, true for the Esri World Imagery tile URL and the terrarium URL.
- A second load of the same view reads tiles from the cache (no requirement to prove this with a network monitor if you can unit-check `store.get` after a `put`).
- No Options UI, no disk folder, no version bump, no files outside the list.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
