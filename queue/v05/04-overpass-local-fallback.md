---
repo: /home/nig/swo-pipelines
branch: gamecoder/v05-polish
files: tools/overpass.py tools/fetch_swo_osm.py tools/fetch_tiles_osm.py tools/fetch_facilities_osm.py tools/fetch_terminals.py docs/datasets.md
read: tools/fetch_swo_osm.py tools/fetch_tiles_osm.py tools/fetch_facilities_osm.py tools/fetch_terminals.py docs/datasets.md
ctx: 32k
title: SWO 04: local Overpass first, public-mirror fallback
---
# SWO 04 · Local Overpass first, public-mirror fallback

Depends on: none. Repo `/home/nig/swo-pipelines`, branch `gamecoder/v05-polish`. Files you may edit: `tools/overpass.py` (new), `tools/fetch_swo_osm.py`, `tools/fetch_tiles_osm.py`, `tools/fetch_facilities_osm.py`, `tools/fetch_terminals.py`, `docs/datasets.md`.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
All Overpass calls from the fetch tools go to the self-hosted Ontario Overpass on nigian first, `http://127.0.0.1:12346/api/interpreter` (localhost only, no rate limits), with public mirrors as a fast fallback. Credit **© OpenStreetMap contributors** (ODbL) stays on every written extract. Do not touch the `overpass-ontario` container.

## Current behaviour
- `tools/fetch_swo_osm.py` line 3: hard-coded `https://overpass-api.de/api/interpreter`. Bbox `41.5,-87.5,46.5,-79.0` (SW Ontario + Michigan).
- `tools/fetch_tiles_osm.py` and `tools/fetch_terminals.py` rotate public mirrors only (`overpass.private.coffee`, `overpass-api.de`, `maps.mail.ru`, sometimes `overpass.kumi.systems`).
- `tools/fetch_facilities_osm.py` uses `os.environ.get("OV", "https://overpass-api.de/api/interpreter")`.
- License strings already mention ODbL / OpenStreetMap contributors; keep them, and use the © form in new or updated metadata.

## Why a fallback is required
The local server holds an **Ontario-only** extract and may be mid re-import (down or empty). SWO queries often include Michigan / New York / interstate boxes, so a local result can be partial. A failed or too-thin local response is not an error: fall through to the public mirrors. Read (do not edit) `/home/nig/hydro-lines/tools/fetch_osm.py` for the local-first + coverage-check + IPv4-forced public fallback pattern.

## Steps
1. Add `tools/overpass.py` used by the four fetch scripts:
   - Default local URL: `os.environ.get("OVERPASS_LOCAL", "http://127.0.0.1:12346/api/interpreter")`.
   - Public list (reuse what the scripts already use): `overpass-api.de`, `overpass.kumi.systems`, `overpass.private.coffee`, `maps.mail.ru` Overpass. Honour `OV=` as a single-endpoint override if already present.
   - Flags or env: `--local-only` / `OVERPASS_PUBLIC=0` and `--public-only` / skip local, for debugging.
   - Try local first with a modest timeout. If the connection fails, the payload is empty, or a caller-supplied `covered(result)` check fails, try public mirrors one at a time, politely (existing sleeps can stay). Force IPv4 for public hosts if this machine's IPv6 route hangs (same reason as Hydro-Lines).
   - User-Agent stays a polite `swo-pipelines/0.5 (personal research)` or the current personal UA.
   - Return `(data, endpoint_used)` so writers can record `source_url`.
2. Switch the four scripts to this helper. Do not change query text or output paths unless required to record the endpoint actually used.
3. In `docs/datasets.md`, document: local Overpass first, public fallback, Ontario-only extract limitation, ODbL, **© OpenStreetMap contributors**. Do not invent new pipeline attributes.

## Acceptance
- A dry run (or a tiny unit check) shows the helper's endpoint order is local then public, and a down local server does not raise before the fallback is tried. Do **not** re-fetch the full continental OSM extracts in this prompt (too heavy, and the 15-minute cap). If you smoke one tiny bbox query, wrap it in `flock /tmp/nigian-heavy-tests.lock timeout 900 …` and stop at 15 minutes.
- `python3 -m py_compile` on the touched Python files succeeds.
- Existing `npm test` still passes (no need to regenerate GeoJSON):
  `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
- The `overpass-ontario` container is not modified, restarted, or re-imported.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.
