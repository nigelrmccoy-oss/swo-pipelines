---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: js/v04.js tests/v04.mjs docs/v05.md
read: js/v04.js tests/v04.mjs js/main.js
ctx: 32k
title: SWO 06: wells layer performance and GPU frame-rate check
---
# SWO 06 · Wells layer performance and GPU frame-rate check

Depends on: none (uses the v0.4 wells layer). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `js/v04.js`, `tests/v04.mjs`, `docs/v05.md` (new, for the frame-rate note).

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
Keep the Wells & field layer usable with 276,442 wells, and measure frame rate on nigian with the layer on. Record the result honestly (real GPU vs SwiftShader).

## Current behaviour
- `js/v04.js`: wells are lazy-loaded and drawn with view-dependent clustering. `WELL_CAP = 30000` — when more than that are in view, a grid-cell cluster is shown; otherwise `PointPrimitiveCollection` points. Rebuild is scheduled on camera `moveEnd` (120 ms debounce). Plugged/abandoned wells are hidden by default. Field sites use primitives.
- The layer is off by default (`#filters button[data-c=wells]`).
- Headless tests (`tests/smoke.mjs`, `tests/v04.mjs`) launch Chromium with `--use-gl=angle --use-angle=swiftshader`. That is **not** a real GPU.

## Steps
1. Profile the wells rebuild and draw path in `js/v04.js` (cluster build, primitive add/remove, camera handler). Make small, targeted changes only if you can show they help: e.g. avoid rebuilding when the view box has not changed enough, cap labels, reuse primitive slots, skip work when the layer is off. Do not drop wells on the floor, and do not change public attributes or filters.
2. Keep `WELL_CAP` unless a measured reason says otherwise; if you change it, say why in `docs/v05.md`.
3. **Frame-rate check** (wrap in flock, 15-minute cap):
   `flock /tmp/nigian-heavy-tests.lock timeout 900 …`
   Start `python3 tools/serve.py 8770`, open the app with `?nohome`, turn Wells on, fly to North America and to the Lake Erie offshore cluster. Measure FPS (Cesium `viewer.scene.debugShowFramesPerSecond` or a short `requestAnimationFrame` sample of 5–10 s after tiles/wells settle).
   - If nigian is actually presenting via a GPU, say so and record min / average FPS for those two views, window size, and whether wells were clustered or points.
   - If WebGL is SwiftShader / software, **do not call it a GPU result**. Label the numbers ESTIMATE / software-renderer and say a real-GPU pass is still outstanding.
   Write the figures and method into `docs/v05.md`. Kill the server.
4. If you add an assertion to `tests/v04.mjs` (e.g. rebuild finishes, cluster/point mode switches, no page errors with wells on), keep it short and inside the existing Playwright pattern.

## Acceptance
- `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'` (smoke already includes `tests/v04.mjs`).
- `docs/v05.md` has the frame-rate note, clearly marked GPU vs software. No home data, no valve data.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
