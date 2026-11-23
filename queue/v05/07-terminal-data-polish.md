---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: tools/terminals_curated.json tools/build_terminals.py docs/v04.md data/terminals.json docs/v05.md
read: tools/terminals_curated.json docs/v04.md tools/build_terminals.py
ctx: 32k
title: SWO 07: terminal data polish (Edmonton, Bayonne, Superior)
---
# SWO 07 · Terminal data polish (Edmonton, Bayonne, Superior)

Depends on: none. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `tools/terminals_curated.json`, `tools/build_terminals.py`, `docs/v04.md`, `data/terminals.json` (rebuild output), `docs/v05.md` (create or append).

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
Revisit the three known capacity conflicts from **public sources only**. If a later public source clearly supersedes an older one, update the curated figure and say why. If they still disagree, **keep both figures with dates** and a "sources disagree" note in the popup and in `docs/v04.md`. Do not pick a number to look tidy. Tank-farm footprints stay **ESTIMATE**.

## Current conflicts (v0.4.0)
- **Edmonton / Strathcona, AB:** 761,600 m³ (4.79 million bbl), 29 tanks, Enbridge Edmonton Terminal — 2006 CER application (`https://docs2.cer-rec.gc.ca/ll-eng/llisapi.dll/Open/396038`). Oil Sands Magazine lists Enbridge Edmonton at 13.11 million bbl. `tools/terminals_curated.json` already notes the disagreement. OSM footprint ESTIMATE is ~4,413,829 m³ (27,762,102 bbl), 251 tanks (this is the wider Strathcona cluster, not Enbridge-only).
- **Bayonne, NJ (IMTT):** 12.5 million bbl across 392 tanks (current IMTT terminal page); historically about 16 million bbl before consolidation (IMTT consolidation page / 2021 sustainability report). OSM ESTIMATE ~2,223,020 m³ (13,982,351 bbl), 297 tanks. Sources: `https://imtt.com/terminals/bayonne-nj/`, `https://imtt.com/consolidation-of-nj-operations/`.
- **Superior, WI (Enbridge):** about 12 million bbl on the current Enbridge page; an older Enbridge handout gives 13.0 million bbl shell and 45 tanks. OSM ESTIMATE ~1,859,766 m³ (11,697,556 bbl), 72 tanks. Source: `https://www.enbridge.com/projects-and-infrastructure/public-awareness/enbridge-in-wisconsin/superior-terminal`.

## Steps
1. Re-read the existing source URLs and look for **newer public** operator, regulator (CER, EIA, PHMSA, NEB/CER filings) or company pages. Record retrieval date. If a URL is dead, say so and keep the last archived figure with the old URL. No paywalled-only claims unless a public excerpt is already cited.
2. Update `tools/terminals_curated.json` notes/figures. Rebuild with `python3 tools/build_terminals.py` so `data/terminals.json` and the docs table stay in sync. Refresh the three rows (and the method paragraph) in `docs/v04.md`. Summarise the outcome in `docs/v05.md`.
3. Popups must still show ESTIMATE on footprint-derived volumes, metric plus bbl, and every source link. Do not add valve, dock-security, or staffing detail.
4. Do not quietly change the other 131 terminals. If you notice an obvious typo in a source URL while you are here, you may fix it and list it in `docs/v05.md`.

## Acceptance
- The three terminals still appear in the layer; each popup and `docs/v04.md` row states sourced figures with dates, or both sides of a remaining conflict, plus any ESTIMATE footprint.
- `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
- No private home data. No new unsourced capacities.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
