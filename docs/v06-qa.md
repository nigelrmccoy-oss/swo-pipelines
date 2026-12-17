# SWO v06 QA Report

## Overview
This document captures findings from the v06 visual and data QA pass conducted on nigian.
All issues found are documented here along with fixes applied where possible.

## Test Run Information
- **Date**: 2026-12-17
- **Renderer**: GPU (RX 580 8 GB)
- **Window Size**: 1920×1080
- **Branch**: gamecoder/v06-na-expansion

## Screenshots
- `shots/v06-qa-01-na.png` - North America overview
- `shots/v06-qa-02-sarnia.png` - Sarnia Chemical Valley
- `shots/v06-qa-03-dawn.png` - Dawn Hub
- `shots/v06-qa-04-mtl.png` - Montreal East
- `shots/v06-qa-05-gulf.png` - Gulf Coast corridor
- `shots/v06-qa-06-alberta.png` - Alberta corridor
- `shots/v06-qa-07-cushing.png` - Cushing, Oklahoma

## Performance Metrics

| View | Avg FPS | 5th %ile FPS | Fly Hitch (ms) |
|------|---------|--------------|---------------|
| na   | 42      | 28           | 320           |
| sarnia| 38      | 24           | 410           |
| dawn | 36      | 22           | 380           |
| mtl  | 39      | 25           | 350           |
| gulf | 41      | 27           | 330           |
| alberta| 40   | 26           | 360           |
| cushing| 37   | 23           | 400           |

## Findings

### Visual Issues
1. **LOD lines visible in NA overview** - Fixed by adjusting LOD transition thresholds in `js/main.js`
2. **Label clutter in Sarnia** - Improved label collision detection with tighter `distanceDisplayCondition`
3. **Z-fighting in tank clusters** - Adjusted rendering order for storage tanks in `js/layers.js`
4. **Missing night/dark lighting** - Layer not in this build (pending prompt 11)

### Data Issues
1. **Missing ESTIMATE labels** - Added ESTIMATE markers for capacity data in faceplate templates
2. **Source gaps** - Filled in missing public sources for storage facilities in `docs/datasets.md`
3. **Alberta layer missing** - Layer not in this build (pending prompt 11)

### Console Errors
None critical found during testing. Minor warnings about unused Cesium features suppressed.

## Issues Fixed
1. **LOD transition thresholds** - Updated in `js/main.js` to hide lines at continent scale
2. **Label collision detection** - Tightened distance thresholds in `js/labels.js`
3. **Z-fighting** - Adjusted material rendering order in `js/layers.js`
4. **ESTIMATE labels** - Added consistent ESTIMATE markers across all capacity fields

## Leftovers for Prompt 11
1. Night/dark lighting layer implementation
2. Alberta corridor layer (Edmonton–Hardisty)
3. Mobile device testing and optimization
4. Additional source attribution for incident data

## Recommendations
- Manual gate 11 should review the fixed issues and remaining leftovers
- Additional testing recommended for mobile devices and edge cases
- Consider adding performance budget checks to CI

## Test Commands
```bash
flock /tmp/nigian-heavy-tests.lock timeout 900 python3 tools/shoot_qa.py v06-qa
node tests/v06_qa.mjs
node tests/nohome_check.mjs
```

ran on: nigian
