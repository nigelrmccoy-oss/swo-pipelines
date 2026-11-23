---
repo: /home/nig/swo-pipelines
branch: gamecoder/v06-na-expansion
ctx: 32k
files: package.json index.html js/main.js CHANGELOG.md README.md docs/v06.md docs/datasets.md
read: package.json CHANGELOG.md README.md docs/datasets.md docs/v06-qa.md queue/v05/09-v050-final-gate.md queue/v06-na/10b-polish-qa-pass.md tests/nohome_check.mjs
title: SWO v06 11: manual v0.6.0 final gate
---
# SWO v06 11 · Manual v0.6.0 final gate

**Do not copy this file into `/mnt/240G/ai/coder/queue/pending/`.** The Game Coder daemon must not push and must not commit to `master`. This prompt is for the SWO Pipelines agent (or Nigel) after prompts 01–10, including 08b, 08c and the 10b QA pass, have landed on `gamecoder/v06-na-expansion`.

Depends on: prompts 01–10, including 08b, 08c and 10b. Repo `/home/nig/swo-pipelines`.

## Queue priority
Run only when 01–10, 08b, 08c and 10b are done and reviewed enough to ship. Read `docs/v06-qa.md` before tagging. Work only on nigian. No Cursor, no cloud, no credits. Leave xmrig alone. Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container.

Wrap heavy runs in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Kill any server you started. Cap 15 minutes per run; if a suite must be split, run it in pieces and report each piece.

## Goal
Merge or fast-forward the v0.6 work onto `master`, verify tests and privacy, run Phi Code Checker, then a **normal** `gh` push and tag **`v0.6.0`**. No `--force`.

## Steps
1. Confirm `gamecoder/v06-na-expansion` contains prompts 01–10, 08b, 08c and 10b work (or document any prompt that was skipped and why). Confirm the dedicated **Old refineries** layer from prompt 07 is present. Confirm `docs/v06-qa.md` exists, covers the seven set views (NA overview, Sarnia, Dawn, Montreal, Gulf Coast, Alberta, Cushing), and that leftovers are either fixed or listed in the release notes. Update `package.json`, visible `SWO.version`, `README.md`, `CHANGELOG.md`, and `docs/v06.md` so the version is **0.6.0**. Mention North America coverage, public-source limits (no NPMS GIS, no CER map centerlines, no AER shapefiles in the repo), ODbL credit, and the public valve-sites rule.
2. Tests, under flock/timeout, including `npm test`, `node tests/v04.mjs` if still present, and `node tests/v06.mjs`. Fix failures that belong to this release.
3. **gitleaks** on the repo (same invocation style as the v0.5 gate). Known Cesium vendor false positives may be listed; new secrets are a hard fail.
4. **Privacy grep** on committable product files (not `data/private/`, not gitignored raw): `Gildner`, `B703`, `52142G014`, and any private coordinates. `tests/nohome_check.mjs` must pass. `data/private/` must still be gitignored and must not have been staged.
5. Phi Code Checker:
   `~/bin/code-check.sh /home/nig/swo-pipelines`
   which execs `/mnt/240G/ai/coder/tools/code_check.py`. Address FAIL and any WARN that names a real bug. Style/perf/missing-test notes can be listed as follow-ups. This is in addition to the per-prompt reviews the daemon already ran.
6. Licence scan of committed `data/gis` (and similar): every file has source_url / licence metadata; nothing is NPMS GIS, CER Interactive Map centerline, or AER pipeline shapefile.
7. If all of the above pass: commit any remaining docs/version bumps on `master`, **normal** `git push origin master`, tag `v0.6.0`, push the tag, and `gh release create v0.6.0` with the changelog. No `--force`.
8. Stop every server you started. Optional screenshots under `shots/` stay gitignored unless you are asked to attach them to the release. Do not touch the ThinkPad in this prompt unless Nigel has already asked for that update in the same job.

## Acceptance
- Tests pass (`npm test`, `tests/v06.mjs`, `tests/v06_qa.mjs` if present, `nohome_check`), privacy grep is clean on product files, gitleaks is clean (aside from the known Cesium vendor false positive), Phi review is done, licence scan is clean.
- `docs/v06-qa.md` from prompt 10b is present and reviewed; remaining QA leftovers are in the changelog.
- Visual polish spec (locked colours, Hydro-Lines chrome, Old refineries toggle, sources on faceplates) is not knowingly regressed.
- https://github.com/nigelrmccoy-oss/swo-pipelines/releases/tag/v0.6.0 exists.
- Nigian's `/home/nig/swo-pipelines` `master` matches the tag.
- Report: release/commit link, test results, short changelog, what is left, ending with `ran on: nigian`.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- Highest-resolution public geometry and every public attribute, with conflict notes. Estimates marked ESTIMATE.
- Public valve / block-valve points only when already published; no interpolation; ODbL credit for OSM; no facility security details.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them.
- Do not push, tag, or merge to `master` until steps 2–6 pass. The “do not push” line is waived **only after** those steps pass, and only for the normal push + tag in step 7.
- End any report with `ran on: nigian`.
