# North America expansion — candidate public datasets

Research date: **2026-11-22** (America/Toronto). This is a source catalogue for the v0.6 prompt pack in `queue/v06-na/`. It is not the game data, and no bulk GIS was written into the repo during this research.

Checks used official pages, FeatureServer **count-only** queries, and layer metadata. No NPMS login, no scraping of map viewers, and no dataset was copied into `data/`. Fetching is for the local coder, as directed by the prompts.

## Scope and rules

Expand SWO Pipelines from the current SW Ontario / Great Lakes focus (with existing North America, Montreal and Eastern Seaboard coverage) to **all of North America** (Canada, United States, Mexico) using **public sources only**.

Aim for the **highest-resolution public geometry** and **every published attribute**:

- Prefer real OSM ways and official public regulator traces over town-to-town approximations or oversimplified linework. The existing `tools/fetch_eia.py` currently requests `maxAllowableOffset=0.003` and `geometryPrecision=4`; v0.6 should keep a full-resolution public copy and only derive a separate LOD layer for display.
- Keep every public field that ships with a dataset or OSM tags: diameter, MAOP or pressure **if published**, product / substance, capacity, operator, in-service and retired years, station horsepower, name, status, and any other public attribute.
- Merge multiple datasets. When they disagree, keep all values with source URLs and a short conflict note. Do not silently pick a winner.
- Every feature and every claim needs a source URL (and an OSM id / permalink when the geometry is OSM). Mark estimates **ESTIMATE**. Metric units, with bbl/d (and bbl/cd, bbl/sd) where the industry uses them.
- **Valve / block-valve points** are in scope only where a public map or dataset already publishes that point. Do not infer, interpolate, or space valves along a line. Do not add facility security details (guards, cameras, fences, patrols, access protocols, or layouts beyond the public point and its published tags). ODbL credit is required for OSM geometry.

Home data stays in gitignored `data/private/`. Never write Gildner, B703, 52142G014, or private coordinates into a committable file.

## Geometry and licence precedence

Use a source only if it is anonymously downloadable and the licence allows redistribution in this public MIT-licensed repo (plus the source's required credit).

1. **U.S. EIA / HIFLD Open archives** — U.S. government work, public domain. Best official U.S. trunk / transmission linework found in this pass. Attribute tables on the live NETL-hosted layers are thin (often operator, name, type, length only). Fill diameter, pressure, dates and capacity from OSM and other public tables, with conflict notes.
2. **OSM** (ODbL 1.0, © OpenStreetMap contributors) — often the most detailed public centerline, and the main redistributable geometry for Canada and Mexico interiors. Query the local Overpass at `http://127.0.0.1:12346/api/interpreter` first; public mirrors are the fallback. Never touch the `overpass-ontario` container. Tile continent-scale queries; use the v0.5 missed-tile cooldown (stop after 3 missed tiles).
3. **NACEI (2017)** — Open Government Licence – Canada (confirm on each Open Government Portal record). Mostly **points** (border crossings, refineries, LNG, processing plants, underground storage), not national pipeline routes. Good for MX/CA/US facility points and crossing attributes (diameter and volume are sometimes present). Vintage is August 2017; treat as a baseline and conflict it against 2026 EIA / CER figures.
4. **CER open data CSVs** — Open Government Licence – Canada: pipeline **attributes**, incidents, and market statistics. **Do not copy pipeline centerlines from the CER Interactive Pipeline Map** (see Dropped).
5. **Provincial / state open data** — only after a licence check. Alberta's free pipeline shapefile is copyright-restricted (see Dropped). BCER has a GIS Open Data Portal; confirm terms before any file is committed.
6. **Global Energy Monitor** trackers — CC BY 4.0, useful especially where official Mexican or Canadian routes are missing. The project site was bot-walled (HTTP 403 / challenge) from nigian on 2026-11-22; still a valid public source if a download works with no login.

When EIA and OSM both cover a U.S. corridor, keep the more detailed public trace for display, store the other as an alternate / conflict, and never invent a centerline between two points.

## Already in this repo (v0.2–v0.4)

Recorded in `docs/datasets.md`. Retrieved 2026-10-13 unless noted.

| File | What it is |
|---|---|
| `data/gis/us_natgas.geojson` | EIA / NETL layer 3, 32,920 features (live count on 2026-11-22: **32,961**) |
| `data/gis/us_crude.geojson` | EIA / NETL layer 2, 236 features (live count still **236**) |
| `data/gis/us_products.geojson` | EIA / NETL layer 1, 329 features (still **329**) |
| `data/gis/us_hgl.geojson` | EIA / NETL layer 0, 133 features (still **133**) |
| `data/gis/nacei_border_gas.geojson` | NACEI layer 2, 99 border-crossing **points** |
| `data/gis/nacei_border_liquids.geojson` | NACEI layer 3, 52 border-crossing **points** |
| `data/gis/osm_swo_pipelines.geojson` | OSM ways in the SW Ontario / Michigan box only |
| `data/terminals.json` | Curated terminals (v0.4: 134). Reuse; do not start over. |

Mexico OSM pipeline ways were **not** included in v0.2 (Overpass 504s on 2026-10-13). v0.6 should retry via local Overpass, tiled, with public-mirror fallback.

---

## 1. Pipelines — natural gas transmission

| Dataset | URL | Licence | Format | Coverage | Notes (checked 2026-11-22) |
|---|---|---|---|---|---|
| EIA Natural Gas Interstate and Intrastate Pipelines (DOE/NETL host) | https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/3 | U.S. government public domain | ArcGIS FeatureServer (GeoJSON query) | US (some lines approach the border) | Anonymous query works. Count **32,961**. Fields: `typepipe`, `operator`, `miles`, `km`. No diameter or MAOP in this layer. `tools/fetch_eia.py` already targets it but **simplifies** geometry — refetch at full public resolution. |
| Same layers, EIA Energy Atlas / layer info | https://www.eia.gov/maps/layer_info-m.php redirects to https://atlas.eia.gov/ | Public domain if the GIS is EIA's | Web map | US | FAQ https://www.eia.gov/tools/faqs/faq.php?id=89&t=6 now points at pipeline-**project** XLS files and says EIA does not publish pipeline data for other countries. The NETL FeatureServer is the working anonymous GIS host. |
| HIFLD Open archive (DataLumos) | https://www.datalumos.org/datalumos/project/239743/version/V1/view (DOI 10.3886/E239743V1) | HIFLD / EIA; U.S. public domain. Portal closed 2025-08-26; this is an archive (updated Jan 2020 in the project summary; files dated 2025-11-06) | Shapefile, GeoJSON, GeoPackage, FGDB | US | Page was Cloudflare-walled from nigian. Fallback if NETL is down. |
| HIFLD Next / PEDP | https://hifld.publicenvirodata.org/collections/hifld/datasets/natural-gas-interstate-and-intrastate-pipelines | U.S. public domain (confirm on page) | GeoJSON, shapefile, GPKG, etc. | US | Page returned 200. |
| OSM gas transmission | Local Overpass `http://127.0.0.1:12346/api/interpreter`; fallbacks e.g. https://overpass-api.de/api/interpreter | ODbL 1.0, © OpenStreetMap contributors | Overpass JSON → GeoJSON | CA / US / MX | `man_made=pipeline` + `substance=gas` / `natural_gas` (and `usage=transmission` when tagged). Keep `diameter`, `pressure`, `operator`, `name`, `start_date`, `location`, `ref`. Tag docs: https://wiki.openstreetmap.org/wiki/Tag:man_made%3Dpipeline |
| NACEI gas border crossings | https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2 and Open Canada / FTP shapefiles under https://ftp.maps.canada.ca/pub/nacei_cnaie/energy_infrastructure/ | Open Government Licence – Canada | Points (GeoJSON / SHP / XLSX) | CA–US and US–MX crossings | Count **99**. Fields include diameter (in and mm), MaxOP (psi and kPa), volume, owner, from/to. Not route geometry. Already in `data/gis/nacei_border_gas.geojson`. |
| CER pipeline attributes | https://open.canada.ca/data/en/dataset/16282d1a-383f-4b9e-b703-a3ee21e59dc5 — CSV https://www.cer-rec.gc.ca/open/energy/pipeline-attributes.csv | Open Government Licence – Canada | CSV (no geometry) | Federally regulated Canadian systems | Join to OSM / NACEI by pipeline name. Capacity, commodity, length, profile links. Updated as of the 2026-02-17 portal record. |
| GEM Global Gas Infrastructure Tracker | https://globalenergymonitor.org/projects/global-gas-infrastructure-tracker/ | CC BY 4.0 (standard GEM terms) | Spreadsheet / GeoJSON (when offered) | World, including CA / US / MX | Site 403 from nigian on this check. Use only with attribution, and only a no-login download. |

## 2. Pipelines — crude oil and petroleum products

| Dataset | URL | Licence | Format | Coverage | Notes |
|---|---|---|---|---|---|
| EIA Crude Oil Trunk Pipelines | https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/2 | U.S. public domain | FeatureServer / GeoJSON | US | Count **236**. Fields: `opername`, `pipename`, `miles`, `km`. Full-resolution refetch. |
| EIA Petroleum Products Pipelines | https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/1 | U.S. public domain | FeatureServer / GeoJSON | US | Count **329**. |
| NACEI liquids border crossings | https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3 | Open Government Licence – Canada | Points | CA–US and US–MX | Count **52**. Already in `data/gis/nacei_border_liquids.geojson`. Diameter, MaxOP, volume when present. |
| OSM oil / products | Local Overpass, same as above | ODbL 1.0 | Ways | CA / US / MX | `substance` ~ oil, crude, fuel, petroleum, gasoline, diesel, jet_fuel, etc. Keep all public tags. |
| CER attributes | same CSV as §1 | OGL-Canada | CSV | Federal Canadian oil and products systems | Join by name; do not copy CER map geometry. |
| GEM Global Oil Infrastructure Tracker | https://globalenergymonitor.org/projects/global-oil-infrastructure-tracker/ | CC BY 4.0 | Spreadsheet / GeoJSON | World, incl. CA / US / MX | Same access caveat as the gas tracker. |
| SENER / NACEI Mexico maps page | https://base.energia.gob.mx/nacei/mapas_infraestructura_energetica.aspx | NACEI / SENER (same family as Open Canada NACEI files) | Viewer, PDFs, and 2016 SHP/XLSX links for crossings, plants, LNG, refineries | MX / NA points | Points to INEGI viewer `http://gaia.inegi.org.mx/mdm6NA/` (empty reply from nigian). **No official Mexican hydrocarbon route shapefile** was confirmed as anonymously downloadable and redistributable. Use OSM + NACEI points + any CRE/SENER file the coder can prove is public. |

## 3. Pipelines — NGL / HGL and CO2

| Dataset | URL | Licence | Format | Coverage | Notes |
|---|---|---|---|---|---|
| EIA Hydrocarbon Gas Liquids (HGL) Pipelines | https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/0 | U.S. public domain | FeatureServer / GeoJSON | US | Count **133**. Include. |
| OSM NGL / LPG / NGL products | Local Overpass | ODbL 1.0 | Ways | CA / US / MX | `substance` ~ ngl, lpg, propane, butane, ethane, ethylene, and similar public tags. |
| NETL CO2 transportation pipelines | https://arcgis.netl.doe.gov/server/rest/services/Hosted/Co2_Transportation_Pipeline_wma84/FeatureServer/0 | Copyright text: “U.S. Pipeline and Hazardous Materials Safety Administration (PHMSA), 2023”. Layer metadata: digitized from PHMSA's **public** “Active CO2 pipelines in the NPMS” map, cited as https://www.npms.phmsa.dot.gov/Documents/NPMS_CO2_Pipelines_Map.pdf | FeatureServer / GeoJSON | US | Anonymous count **66**. Fields: `id`, `type`, `length` only. Geometry is a digitization of a public map, **not** an NPMS GIS extract — treat as approximate, credit PHMSA 2023, and do **not** pull restricted NPMS GIS. The cited PDF URL returned an HTML NPMS home page from nigian on 2026-11-22; re-check at fetch time. |
| OSM CO2 | Local Overpass | ODbL 1.0 | Ways | CA / US / MX | `substance=carbon_dioxide` / `co2` when tagged. Merge with the NETL layer; conflict-note alignment. |

If the coder cannot confirm the NETL CO2 layer may be redistributed, keep OSM CO2 only and document the drop in `docs/datasets.md`.

## 4. Compressor stations, pump stations, storage, LNG, processing

Terminals already exist (`data/terminals.json`, v0.4 polish in v0.5 prompt 07). Reuse and extend; do not rebuild from scratch.

| Dataset | URL | Licence | Format | Coverage | Notes |
|---|---|---|---|---|---|
| HIFLD Natural Gas Compressor Stations (historical Open layer) | Described e.g. https://www.arcgis.com/home/item.html?id=d910e5aca7434d19899b1e5a05234051 (ORNL / HIFLD). A NASA HIFLD Open energy MapServer `https://maps.nccs.nasa.gov/mapping/rest/services/hifld_open/energy/MapServer/6` is documented with US points and fields including `cert_hp`, `operator`, `pipeco`, `status`, `source`. | U.S. government / HIFLD Open (public domain style; confirm on the archive used) | Points | Continental US; some releases also added stations in AB, BC, SK | HIFLD Open closed 2025-08-26. The NASA host **did not connect** from nigian on 2026-11-22. PEDP slug `natural-gas-compressor-stations` was 404. Coder should search PEDP and DataLumos for an anonymous public copy and keep **certified horsepower** and other public fields when found. If no public archive is fetchable without a login, use OSM + public company / regulator maps and record the gap. |
| HIFLD Petroleum pumping stations (historical Open layer) | Same HIFLD Open energy family (ORNL); NASA MapServer and municipal mirrors have listed `petroleum_pumping_stations`. | Same archive terms | Points | US (confirm in the copy) | Same archive search. PEDP slug 404 on this check. |
| OSM stations | Local Overpass | ODbL 1.0 | Points / ways | CA / US / MX | `pipeline=substation`, `man_made=pumping_station`, `man_made=compressor_station`, `landmark=compressor_station` (and similar public tags). Keep `substance`, `operator`, `name`, `start_date`, and any horsepower / capacity tags if present. Do not invent HP. |
| NACEI natural gas processing plants | https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/4 — SHP https://ftp.maps.canada.ca/pub/nacei_cnaie/energy_infrastructure/ | OGL-Canada | Points | CA / US / MX, Aug 2017 | Count **1,278**. |
| NACEI LNG terminals | …/MapServer/5 (and type layers 6–9) | OGL-Canada | Points | CA / US / MX, 2017 | Count **15**. |
| NACEI underground storage | …/MapServer/37 | OGL-Canada | Points | CA / US / MX, 2017 | Count **448**. |
| PEDP Above Ground LNG Storage Facilities | https://hifld.publicenvirodata.org/collections/hifld/datasets/above-ground-lng-storage-facilities | Confirm on page (HIFLD / U.S. public domain expected) | GIS downloads | US (confirm) | Page returned 200. |
| Existing SWO terminals | `data/terminals.json` | Mixed public sources, already cited | JSON | NA hubs already curated | Extend only with public sources. |

Do not include NACEI **power plants** or electric-line border crossings (Hydro-Lines scope).

## 5. Refineries — current / operable

| Dataset | URL | Licence | Format | Coverage | Notes |
|---|---|---|---|---|---|
| EIA Refinery Capacity Report 2026 | https://www.eia.gov/petroleum/refinerycapacity/ — workbook `refcap26.xlsx`, PDFs including Table 3 (capacity of operable refineries). Archives back through the 1990s on the same page. | U.S. public domain | XLSX / PDF / EIA tables | US, DC, PR, VI, Guam and other U.S. possessions, as of 1 Jan 2026 | Authoritative **current U.S.** capacities (bbl/cd, bbl/sd) and operators. Table 3 is facility-level. Locations in the tables are named places; coordinates come from HIFLD / NACEI / OSM, with ESTIMATE if only city-level. |
| HIFLD / PEDP Petroleum Refineries | https://hifld.publicenvirodata.org/collections/hifld/datasets/petroleum-refineries and DataLumos DOI 10.3886/E240514V1 | EIA Form EIA-820 attributes; locations approximated from public research (federal sites, company pages, public imagery). U.S. public domain. | GeoJSON, shapefile, GPKG, etc. | 50 states, DC, PR, VI, Guam, other U.S. possessions | PEDP page 200. “Approximate location based on research of publicly available information.” |
| NACEI Refineries (incl. upgraders and asphalt) | https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/10 — portal https://open.canada.ca/data/en/dataset/57e7bc4c-680b-4640-9fa1-ded7ce186fab — SHP https://ftp.maps.canada.ca/pub/nacei_cnaie/energy_infrastructure/Refineries_NorthAmerica_201708_SHP.zip | Open Government Licence – Canada | Points, XLSX | **CA / US / MX**, Aug 2017 | Count **168**. Rich capacity fields: atmospheric distillation and several process units, in both Mb/d and km³/d, plus owner, type, source agency, period. Stale versus 2026 EIA — conflict-note closures, new plants, and ownership changes. |
| CER North American crude oil refinery and upgrader capacity | https://www.cer-rec.gc.ca/en/data-analysis/energy-commodities/crude-oil-petroleum-products/statistics/north-american-crude-oil-refinery/index.html | OGL-Canada for posted open files; confirm per file | Tables / open data | CA / US / MX (capacity statistics) | Use for Canadian and trilateral capacity context, not as a substitute for coordinates. |
| OSM | `industrial=refinery` and related public tags, local Overpass | ODbL 1.0 | Points / footprints | CA / US / MX | Use footprints or centroids already mapped; keep all public tags. |
| SENER NACEI refinery files | Linked from https://base.energia.gob.mx/nacei/mapas_infraestructura_energetica.aspx (2016 SHP/XLSX / PDF) | NACEI family | Points | MX / NA | Same vintage family as NACEI 2016/2017. Prefer the Open Canada / NRCan FTP copy when it is the same dataset. |

## 6. Refineries — past / closed / converted (timeline)

| Dataset | URL | Licence | Format | Coverage | Notes |
|---|---|---|---|---|---|
| EIA Table 13, Refinery Capacity 2026 | https://www.eia.gov/petroleum/refinerycapacity/table13.pdf (from the 2026 report) | U.S. public domain | PDF table | US + PR + USVI, shutdowns between 1 Jan 1990 and 1 Jan 2026 | Official list: operator, location (city, state), atmospheric crude capacity (bbl/cd), downstream charge capacity (bbl/sd), date of last operation, shutdown date. U.S. total atmospheric capacity listed as **3,550,327 bbl/cd**. Footnotes: (a) still operating as other than a refinery; (b) asphalt later; (c) never operated; **(d) converted to a renewable diesel plant**. Source: EIA-810 and EIA-820. Geocode from public sources; do not invent precise gates or unit layouts. |
| Earlier EIA Refinery Capacity Reports | https://www.eia.gov/petroleum/refinerycapacity/archive/ | U.S. public domain | PDF / XLS | US, annual | For pre-1990 closures or to verify a plant that left Table 13. Cite the specific year report. |
| CER market snapshot (2018) on fewer Canadian refineries | https://www.cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2018/market-snapshot-canadas-refining-capacity-increases-despite-fewer-refineries.html | Crown / CER public page; prefer OGL files when citing figures | HTML (and any linked tables) | Canada | Public starting list (confirm dates against the page and later CER material): Petro-Canada Oakville (2005), Shell Montréal-Est (2010), Parkland Bowden (2012), Imperial Oil Dartmouth (2013). Expand with later public CER / company / provincial sources (e.g. Come-by-Chance / Braya status is complicated — cite a dated public source and do not guess). |
| NACEI 2017 refinery points | same as §5 | OGL-Canada | Points | CA / US / MX | Use as a 2017 “then” layer on the timeline; plants missing from 2026 EIA / current Canadian lists need a closure, conversion, or idling source before they are marked closed. |
| Mexico closures / idling | SENER, PEMEX and CRE **public** reports and press releases only | Mexican government public terms; cite the exact document | Reports / tables | MX | No single official historical GIS of closed Mexican refineries was found in this pass. Build a sourced table (name, place, closure or idle year, capacity if published). Dos Bocas / Olmeca is a new plant — do not treat it as closed. |

Timeline UI should include operating, idle, closed, converted (incl. renewable diesel), and never-operated, each with the source and the year.

## 7. Public valve / block-valve sites

| Dataset | URL | Licence | Format | Coverage | Notes |
|---|---|---|---|---|---|
| OSM `pipeline=valve` (and valves on pipeline ways) | Local Overpass; tag docs https://wiki.openstreetmap.org/wiki/Tag:pipeline%3Dvalve | ODbL 1.0, © OpenStreetMap contributors | Nodes (usually on `man_made=pipeline` ways) | CA / US / MX, only where already mapped | Include only existing public nodes. Keep public tags: `valve` (mechanism), `location`, `diameter` (mm, ISO 6708 when tagged), `operator`, `manufacturer`, `ref`, `start_date`, `turn_to_close`. Credit ODbL. The OSM wiki warns not to enter restricted perimeters to survey valves — the fetch should only use data already in OSM or other public maps. |
| Public regulator maps or datasets that already show valve sites | Only if anonymously downloadable and redistributable | Varies — record licence | Points | As published | Include a site only when the dataset already has that point. Do not derive valves from pipeline mileposts or typical spacing. |
| OSM `pipeline=marker` | OSM | ODbL 1.0 | Nodes | As mapped | **Markers are not valves.** Optional separate marker overlay, clearly labelled. Do not treat a marker as a block valve. |

**Do not use NPMS / PIMMA GIS** for valves (see Dropped). Do not scrape the NPMS Public Map Viewer.

## 8. Incidents, storage context, and other supporting public tables

| Dataset | URL | Licence | Format | Coverage | Notes |
|---|---|---|---|---|---|
| PHMSA pipeline incident “flagged files” / source data | https://www.phmsa.dot.gov/data-and-statistics/pipeline/pipeline-incident-flagged-files and https://www.phmsa.dot.gov/data-and-statistics/pipeline/source-data | U.S. public domain (incident CSVs, **not** NPMS GIS) | CSV / ZIP | US | Official public incident tables used for gameplay. Both URLs returned HTTP 403 to this research user-agent; they remain the official pages — fetch without scraping a map. Do not use NPMS accident layers that require an account. |
| PHMSA public summaries (no pipeline GIS) | https://www.npms.phmsa.dot.gov/GeneralPublic — county mileage XLSX, operator directory, attribute dictionary, Public Map Viewer (view-only) | Public summaries; NPMS GIS is **not** public | XLSX / HTML | US, county aggregates | Mileage-by-county is OK as a statistic. The Public Viewer is one-county, no GIS download — do not scrape it. |
| CER pipeline incident data | https://www.cer-rec.gc.ca/en/safety-environment/industry-performance/pipeline-incident-data/index.html (and the Interactive Map's “Download the incident data” link) | Open Government Licence – Canada (incident files) | CSV | Federally regulated Canadian pipelines, incidents since 2008 | Public. Locations are approximate per CER. Provincial incidents are out of this file. |
| EIA pipeline projects XLS | Linked from https://www.eia.gov/tools/faqs/faq.php?id=89&t=6 | U.S. public domain | XLS | US projects | Useful for in-service years and announced capacities, not as a substitute for traces. |

## Overpass and cache (v0.5, do not regress)

- Local interpreter first: `http://127.0.0.1:12346/api/interpreter`.
- Public mirrors as fallback (as in v0.5 prompt 04).
- Never touch the `overpass-ontario` container.
- ODbL credit: © OpenStreetMap contributors.
- Tile large queries; stop after 3 missed tiles (cooldown from v0.5 / WR Water rule).
- Map cache: IndexedDB 16 GB LRU, persist(), cache before network; disk cache for AWS Terrain and OSM only; never disk-cache Esri World Imagery, Bing, Cesium or Google 3D Tiles beyond HTTP headers.

## Dropped, out of scope, or not for the public repo

| Source | Why |
|---|---|
| **PHMSA NPMS GIS, PIMMA, and GIS data requests** | Controlled Unclassified Information. Distribution is limited to operators and government officials. Public Map Viewer is view-only, one county, no GIS download, and omits sensitive attributes. FOIA exemptions are cited on https://www.npms.phmsa.dot.gov/DataMayAccess.aspx and https://www.npms.phmsa.dot.gov/GeneralPublic. **Do not log in, request, or scrape it.** |
| **CER Interactive Pipeline Map centerlines** | https://www.cer-rec.gc.ca/en/safety-environment/industry-performance/interactive-pipeline/index.html states the pipeline data “is subject to licensing terms and may not be reproduced, published, distributed or transferred in whole or in part.” Incident data and other OGL files are fine. About 90% of federal operating pipelines as of March 2017, locations approximate. Use OSM + OGL attribute CSVs instead. |
| **AER Enhanced Pipeline Graphics File in the public repo** | https://www1.aer.ca/ProductCatalogue/557.html — free self-serve SHP of AER-approved Alberta pipelines, updated daily, plus a point shapefile of pipeline installations. Catalogue terms: products are **copyright**, “provided for informational purposes only,” and “No unauthorized commercial reproduction or exploitation is allowed.” Do **not** vendor this into the public GitHub repo. OSM remains the redistributable Alberta geometry. If used at all, keep it local and gitignored, and do not ship it. |
| **NACEI power plants and electric border crossings** | Out of scope. That is Hydro-Lines territory. Do not import those layers. |
| **CONAGUA / other water “ductos” layers** | Not confirmed as hydrocarbon pipelines. Do not use water-utility geometry as oil or gas lines. |
| **Invented valves, interpolated spacing, unpublished MAOP / diameter / HP** | Not public data. Leave the field empty or mark a published estimate as ESTIMATE. |
| **Facility security details** | Out of scope even when a news story mentions them. |
| **NASA HIFLD Open energy MapServer** | `maps.nccs.nasa.gov` did not connect from nigian on 2026-11-22. Try PEDP / DataLumos / other anonymous mirrors instead. |
| **EIA Energy Atlas sign-in layers** | If a particular EIA service requires a login, skip it and use the still-anonymous NETL FeatureServer or a HIFLD archive. |
| **Wells continent-wide rebuild** | v0.4 already has a large wells layer for the existing focus. Do not expand wells in v0.6 unless a later prompt says so. |
| **Exe / Electron packaging** | Skipped per Nigel, 2026-11-22. |

## Suggested raw / derived layout (for the fetch prompt)

- Bulky raw downloads: gitignored, e.g. `data/ref/na_raw/` (add the path to `.gitignore`). Do not commit multi-hundred-MB GeoJSON if a compact derived file plus a documented fetch script will do.
- Derived, licence-clean game data: e.g. `data/gis/na_*.geojson` or a compact binary, each file with `source_url`, `license`, `retrieved`, and attribution text.
- Sources log: extend `docs/datasets.md` (and a v0.6 sources section) for every new or changed claim.
- Conflict table: a machine-readable list (CSV or JSON) of attribute / geometry disagreements with both sources.

## Live counts (anonymous, 2026-11-22, America/Toronto)

| Layer | Count |
|---|---|
| EIA HGL pipelines | 133 |
| EIA products pipelines | 329 |
| EIA crude trunk pipelines | 236 |
| EIA natural gas pipelines | 32,961 |
| NETL CO2 pipelines (public-map digitization) | 66 |
| NACEI refineries | 168 |
| NACEI LNG terminals | 15 |
| NACEI gas processing plants | 1,278 |
| NACEI underground storage | 448 |
| NACEI gas border crossings | 99 |
| NACEI liquids border crossings | 52 |
