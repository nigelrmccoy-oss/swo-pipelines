---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: index.html js/main.js css/style.css
read: js/mapcache.js index.html css/style.css
ctx: 32k
title: SWO 02: Options panel with map-cache size and Clear
---
# SWO 02 · Options panel: map cache size and Clear button

Depends on: 01 (needs `js/mapcache.js` with `stats()`, `clear()`, `askPersist()`). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `index.html`, `js/main.js`, `css/style.css`.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
An Options panel shows the map-cache size, tile count and whether persistent storage is granted, and a Clear button empties the cache. Match the existing dark panel look (`#faceplate` / `#homePanel`).

## Current behaviour
- `index.html` has `#top` (brand, product filters, search, quick views, speed, Line 5 checkbox), `#kpis`, `#mapLegend`, `#faceplate`, `#homePanel`, `#banner`. There is no Options control.
- `css/style.css` already has compact rules at `max-height: 800px` and `max-width: 700px`. Keep them working.
- Do not change layer logic, flow, or the home layer.

## Steps
1. **`index.html`:** Add `<button type="button" id="optBtn" title="Options">⚙ Options</button>` at the end of `#top` (after the Line 5 label). Add `<aside id="options" class="hidden">` with:
   - `<h4>Options</h4>`
   - a Map cache section: `Size <b id="mcSize"></b> of 16 GB`, `Tiles <b id="mcCount"></b>`, `Persistent storage <b id="mcPersist"></b>`
   - a short note: Esri World Imagery is a browser cache only (30-day max age, not written to disk). AWS Terrain and OSM may also use the disk store. Bing, Cesium ion and Google 3D Tiles are never stored.
   - `<button type="button" id="mcClear">Clear map cache</button>`
   - a close control
   Keep `id`s `optBtn`, `options`, `mcSize`, `mcCount`, `mcPersist`, `mcClear` stable.
2. **`js/main.js`:** Toggle `#options` from `#optBtn`. While open, refresh via `SWO.mapcache.stats()` every 5 s; stop the timer when closed. Format bytes as MB/GB with one decimal. Persisted shows `yes` or `no` plus a small Request button that calls `askPersist()` and re-renders. `#mcClear` confirms (`Clear the map cache? Tiles will download again.`), then `await clear()`, then re-renders. Esc closes the panel (`addEventListener`; do not clobber other key handlers). Already-drawn tiles may stay on screen after Clear.
3. **`css/style.css`:** `#options` is a dark panel, about 300px, `z-index` above the globe, sitting under the header like `#faceplate`. Show `#mcSize` in `var(--warn)` when usage is over 90% of cap. Keep the 720p compact header and mobile legend rules.

## Acceptance
- `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
- Opening Options shows size, count and persisted state. After tiles have loaded, size/count are non-zero. Clear + confirm drops the count to 0. Esc and the close control hide the panel.
- `?nohome` still hides the home button, filter and KPI (`tests/nohome_check.mjs`).
- Do not edit `js/mapcache.js` or hydro-lines.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
