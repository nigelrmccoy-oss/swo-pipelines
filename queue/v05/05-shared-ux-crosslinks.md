---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: index.html css/style.css js/main.js
read: index.html css/style.css js/main.js
ctx: 32k
title: SWO 05: shared look and Hydro-Lines cross-links
---
# SWO 05 · Shared look and cross-links with Hydro-Lines

Depends on: 02 (Options control ids `optBtn` / `options` should already exist; if 02 has not landed, add a minimal Options button rather than skipping the cross-link). Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `index.html`, `css/style.css`, `js/main.js`.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
SWO Pipelines and Hydro-Lines should feel like sister apps: matching header, legend, layer-toggle and Options patterns, plus visible cross-links. **Do not edit any file under `/home/nig/hydro-lines`.** A reciprocal link on the Hydro-Lines side is for that project later.

## Current behaviour (SWO)
- Dark chrome, `#top` header with `.brand` (`SWO-PIPELINES v0.4.0`), `#filters` product/layer toggles, search, `#views`, speed, Line 5 checkbox; `#kpis`; collapsible `#mapLegend` (defaults collapsed below 800 px height); `#faceplate` / `#homePanel`; `#banner`. Compact header at 720p. See `index.html` and `css/style.css`.

## Read-only sister references (do not edit)
- `/home/nig/hydro-lines/index.html`, `css/style.css` (current v0.1.1 shell: same `#top` / `#kpis` / `#mapLegend` / `#faceplate` / `#banner` skeleton, same dark `#0e1216` panels).
- `/home/nig/hydro-lines/design/DESIGN.md` and `design/mockup.html` (the in-progress designed UI). Hydro-Lines is also mid-queue, so do not clone dispatch / day / hour / MW sliders, and do not depend on a control that only exists in the mockup.
- Shared language to keep: `.brand` + version chip, product/layer toggle buttons with `.on`, collapsible legend, footer credits, compact 720p and mobile rules, Options gear (`#optBtn`) from prompt 02.

## Steps
1. Align typography, spacing, panel chrome, toggle-button and legend styling with the sister app where SWO is already close. Small CSS token tweaks are fine; a visual redesign is not. Keep SWO-only controls (product filters, Line 5 scenario, My home, search).
2. Cross-links, discreet, in the header brand or the Options panel (or both, if Options exists):
   - "Sister app: Hydro-Lines" → `http://127.0.0.1:8790/` (local play, same machine).
   - Also `https://github.com/nigelrmccoy-oss/hydro-lines` (public repo).
   Use `target="_blank" rel="noopener"` for the GitHub link. Do not add tracking, and do not load any Hydro-Lines script.
3. Keep accessibility of the existing search, filters and `?nohome` behaviour. Do not show the home layer in the default public UI.
4. Leave the on-screen version string at v0.4.0; prompt 09 bumps it.

## Acceptance
- `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
- The Hydro-Lines name is visible and the two links above are present. `tests/nohome_check.mjs` still passes. No file under `/home/nig/hydro-lines` has been modified (`git -C /home/nig/hydro-lines status --porcelain` stays empty because of this prompt; if it was already dirty, you still did not touch it).

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
