---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: js/main.js tests/shots_v04.mjs tools/shoot_tour.py
read: js/main.js tests/shots_v04.mjs tools/shoot_tour.py
ctx: 32k
title: SWO 08: gameplay polish and tour (flow, Line 5 tunnel)
---
# SWO 08 · Gameplay polish and tour (flow, incidents, Line 5 tunnel)

Depends on: none. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `js/main.js`, `tests/shots_v04.mjs`, `tools/shoot_tour.py`. If you must mention the work in a doc, you may also add a short paragraph to `docs/v05.md` — only if you list that file here first (add it to `files:` if you edit it). Prefer not to; keep this prompt to the three files above.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
Make the existing sim easier to follow: flow animation, incident notes already in the research data, the Line 5 shut switch, and the **Great Lakes Tunnel** project, plus a `#tour` that covers the v0.4 layers. Do not build a fake hydraulic model. Do not add valve or block-valve locations.

## Current behaviour
- Flow dots in `js/main.js` run only on lines with sourced geometry, in the sourced direction, density/speed from sourced capacity. They stop on approximate, endpoints-only, replaced, or `kind === 'project'` lines, and when `#l5off` is on for `line5` and `line5_straits`.
- `#l5off` ("Scenario: Line 5 shut at Straits") writes the URL hash and updates the Sarnia crude-capacity KPI (nameplate arithmetic only).
- Incidents already appear on researched line faceplates from `data/swo.json`. Do not invent incidents.
- `glt` — "Great Lakes Tunnel (Line 5 replacement segment)" — is already a `kind: 'project'` line with public status (USACE permit Aug 12 2026, EGLE permits, MI Supreme Court vacated MPSC approval Jul 31 2026, etc.). It has no flow, as projects should.
- `#tour` (hash contains `tour`) walks quick views, Line 5 shut, search, popups; 20 s per step. It does not yet open a large terminal, turn on wells, or open the tunnel project.

## Steps
1. **Flow / readability:** small polish only (dot contrast, pause when speed is 0, no dots on dashed schematic legs if any slipped through). Keep the no-flow rules above.
2. **Line 5 + tunnel:** keep the existing shut switch. Make the Great Lakes Tunnel easy to find from the Line 5 faceplate (a link/button that opens `glt` or flies to Mackinac and opens the project). The tunnel remains a proposed project; use the sourced status text; no construction or security detail beyond those public sources. Do not add a second "pressure" or hydraulic scenario unless every displayed number is sourced or clearly marked ESTIMATE — prefer not to add one.
3. **Incidents:** if a line has sourced incidents, keep them easy to see in the faceplate. Do not add unsourced events.
4. **Tour:** add steps for (a) a large terminal popup (e.g. Cushing or NY Harbor / Bayonne), (b) Wells & field on, Lake Erie view, (c) open `glt` / the tunnel project at Mackinac, then turn wells back off in the end step. Keep about 20 s per step. If a full tour would exceed 15 minutes, shorten pauses rather than dropping the new steps. Update `tests/shots_v04.mjs` or `tools/shoot_tour.py` only if they hard-code the old step list.
5. Do not change `?nohome` behaviour. Do not bump the public version string.

## Acceptance
- `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
- `#l5off=1` still stops Line 5 flow and updates the KPI. Opening Line 5 still leads to the tunnel project. `#tour` runs without page errors through the new steps (you may run a shortened tour under the 15-minute cap). Kill the server.
- No valve locations, no private home data.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
