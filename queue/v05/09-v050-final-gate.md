# SWO 09 · v0.5.0 final gate (manual — do not queue)

**Do not copy this file into `/mnt/240G/ai/coder/queue/pending/`.** The Game Coder daemon never pushes and never commits to `master`. This gate is for the SWO Pipelines agent (or Nigel) after prompts 01–08 have landed on `gamecoder/v05-polish` and been reviewed.

Depends on: 01–08. Repo `/home/nig/swo-pipelines`. Work only on nigian. No Cursor, no cloud.

## Queue priority (read this first)
This prompt is **lowest priority**. Run it only after all other queued nigian work is done (Hydro-Lines `00-zz-hl-*`, TTC Sim `01-ttc-*`, Nig Drives `v160-*`/`v170-*`, ION LRT `zz-ion-lrt-*`, and anything else already in `/mnt/240G/ai/coder/queue/pending/`). Pending copies of this pack must be named `zzz-swo-v05-NN-*.md` so they sort last.

Wrap every heavy run (tests, Playwright, screenshots, fetches, soaks) in:
`flock /tmp/nigian-heavy-tests.lock timeout 900 <command>`
Cap any run at 15 minutes. On the cap, stop and report pass/fail plus partial findings. Kill any server you started when you finish. Work only on nigian. No Cursor, no cloud.

## Goal
Ship **v0.5.0**: playable build, tests green, privacy and gitleaks clean, Phi Code Checker review, then a normal (not force) `gh` push of `master` and the `v0.5.0` tag, plus a GitHub release. End the report with `ran on: nigian`.

## Files you may update in this gate
`README.md`, `CHANGELOG.md`, `package.json`, `index.html`, `js/main.js` (version string only, unless a test forces a one-line fix), `docs/v05.md`, and any test fix that is required to pass the existing suites. Do not start new features here.

## Steps
1. Merge or cherry-pick `gamecoder/v05-polish` onto a clean local `master` only after 01–08 are in and you are ready to release. Do not force-push. If tests fail, fix and retest; do not push a red build.
2. Bump the public version to **0.5.0** (`package.json`, `index.html` title/brand, `js/main.js` `window.SWO.version`, README title). Write `CHANGELOG.md` and finish `docs/v05.md` (cache, Overpass, UX links, wells FPS, terminal outcomes, gameplay/tour).
3. **Tests** (15-minute cap, flock, then kill the server):
   `flock /tmp/nigian-heavy-tests.lock timeout 900 bash -lc 'python3 tools/serve.py 8770 >/dev/null 2>&1 & S=$!; sleep 2; npm test; r=$?; kill $S; exit $r'`
   `npm test` already runs smoke (including `tests/v04.mjs`), `tests/nohome_check.mjs` and `tests/deeplink.mjs`.
4. **Privacy grep** on the release tree (tracked files only, not `data/private/`):
   `git grep -n -E 'Gildner|B703|52142G014|-80\.515|80\.5149' -- . ':(exclude)queue/' ':(exclude)data/private/'`
   There must be **no matches** in committable product/data/docs other than this prompt pack's mention of the grep terms (this file and other `queue/v05/` prompts may name the strings as things to forbid). If a product file matches, stop and fix; do not push.
5. **gitleaks** on the new commits:
   `/home/nig/.local/gitleaks/gitleaks detect --source /home/nig/swo-pipelines --no-git` and/or `detect --source /home/nig/swo-pipelines --log-opts 'v0.4.0..HEAD'`
   (also at `/mnt/240G/ai/coder/tools/bin/gitleaks` if the first path is missing). Cesium's stock ion token in `vendor/cesium` is a known false positive; do not "fix" it by deleting vendor, and do not add a real ion key. Any other finding blocks the push.
6. **Code Checker (Phi-4)** on the v0.5 diff, per Nigel's rule:
   `~/bin/code-check.sh /home/nig/swo-pipelines`
   which execs `/mnt/240G/ai/coder/tools/code_check.py`. Address FAIL and any WARN that names a real bug. Style/perf/missing-test notes can be listed as follow-ups. This is in addition to the per-prompt reviews the daemon already ran.
7. If all of the above pass: commit any remaining docs/version bumps on `master`, **normal** `git push origin master`, tag `v0.5.0`, push the tag, and `gh release create v0.5.0` with the changelog. No `--force`.
8. Stop every server you started. Optional screenshots under `shots/` stay gitignored unless you are asked to attach them to the release.

## Acceptance
- Tests pass, privacy grep is clean on product files, gitleaks is clean (aside from the known Cesium vendor false positive), Phi review is done.
- https://github.com/nigelrmccoy-oss/swo-pipelines/releases/tag/v0.5.0 exists.
- Nigian's `/home/nig/swo-pipelines` `master` matches the tag. Do not touch the ThinkPad in this prompt unless Nigel has already asked for that update in the same job.
- Report: release/commit link, test results, short changelog, what is left, ending with `ran on: nigian`.

## Global rules
- Public sources only. Every new or changed claim needs a sources-file entry with a URL and date.
- No valve or block-valve locations, and no facility security details beyond what public maps already show.
- Home data stays in the gitignored `data/private/`. Do not write Gildner, B703, 52142G014, or the private coordinates into any committable file.
- Never touch `wr-water`, `wwtp-na`, GEV, `hydro-lines`, or the `overpass-ontario` container. nig-drives is read-only reference.
- Metric units, with bbl or bbl/d where the industry uses them. Mark estimates **ESTIMATE**.
- Do not push, tag, or merge to `master`. Branch: `gamecoder/v05-polish`.
- End any report with `ran on: nigian`.

The "do not push" line in the global rules is waived **only after** steps 3–6 pass, and only for the normal push + tag in step 7.
