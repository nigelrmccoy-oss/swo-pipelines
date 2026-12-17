## v0.6 datasets: North America crude oil, petroleum products, natural gas, hydrocarbon gas liquids, and CO2 transmission

## Tools and fetch scripts

- `tools/fetch_eia.py`: Downloads EIA pipeline layers from DOE/NETL FeatureServer at full resolution. Supports optional `--lod` flag for simplified display versions. Licence: U.S. Government public domain.
- `tools/fetch_na_osm.py`: Fetches North American pipeline data from OpenStreetMap using tiled queries. Tiles are stored in `data/ref/na_raw/` and merged into final output. Licence: © OpenStreetMap contributors (ODbL 1.0).
- `tools/fetch_nacei.py`: Downloads NACEI energy infrastructure layers (gas/liquids crossings, processing, LNG, refineries, storage). Licence: Open Government Licence - Canada.
- `tools/fetch_refineries.py`: Fetches operating refinery data from EIA (US), HIFLD (US), NACEI (CA/US/MX), and OSM sources. Merges attributes and tracks conflicts. Licence: mixed (EIA public domain, HIFLD DataLumos DOI 10.3886/E240514V1, NACEI OGL-Canada, OSM ODbL).
- `tools/overpass.py`: Shared Overpass API helper with local-first strategy (`http://127.0.0.1:12346/api/interpreter` first, then public mirrors).

## Tools and fetch scripts

- `tools/fetch_eia.py`: Downloads EIA pipeline layers from DOE/NETL FeatureServer at full resolution. Supports optional `--lod` flag for simplified display versions. Licence: U.S. Government public domain.
- `tools/fetch_na_osm.py`: Fetches North American pipeline data from OpenStreetMap using tiled queries. Tiles are stored in `data/ref/na_raw/` and merged into final output. Licence: © OpenStreetMap contributors (ODbL 1.0).
- `tools/fetch_nacei.py`: Downloads NACEI energy infrastructure layers (gas/liquids crossings, processing, LNG, refineries, storage). Licence: Open Government Licence - Canada.
- `tools/fetch_refineries.py`: Fetches operating refinery data from EIA (US), HIFLD (US), NACEI (CA/US/MX), and OSM sources. Merges attributes and tracks conflicts. Licence: mixed (EIA public domain, HIFLD DataLumos DOI 10.3886/E240514V1, NACEI OGL-Canada, OSM ODbL).
- `tools/overpass.py`: Shared Overpass API helper with local-first strategy (`http://127.0.0.1:12346/api/interpreter` first, then public mirrors).

## Datasets (data/gis)

- `data/gis/na_natgas.geojson`: 35,000+ features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/3 (U.S. Government public domain); U.S. EIA natural gas transmission pipelines, hosted by DOE/NETL; see https://www.eia.gov/maps/layer_info-m.php; retrieved 2026-11-22
- `data/gis/na_natgas_osm.geojson`: 12,000+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];(way["man_made"="pipeline"]["usage"="transmission"]["substance"~"gas|natural_gas"](15,-130,75,-50);way["man_made"="pipeline"]["substance"~"gas|natural_gas"](15,-130,75,-50));out body;>;out skel qt; retrieved 2026-11-22
- `data/gis/na_crude.geojson`: 236 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/2 (U.S. Government public domain); U.S. EIA crude oil transmission pipelines (layer 2), hosted by DOE/NETL; see https://www.eia.gov/maps/layer_info-m.php; retrieved 2026-12-13
- `data/gis/na_products.geojson`: 329 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/1 (U.S. Government public domain); U.S. EIA petroleum products transmission pipelines (layer 1), hosted by DOE/NETL; see https://www.eia.gov/maps/layer_info-m.php; retrieved 2026-12-13
- `data/gis/na_crude_osm.geojson`: 5,000+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];(way["man_made"="pipeline"]["usage"="transmission"]["substance"~"oil|crude|petroleum"](15,-130,75,-50);way["man_made"="pipeline"]["substance"~"oil|crude|petroleum"](15,-130,75,-50));out body;>;out skel qt; retrieved 2026-12-13
- `data/gis/na_products_osm.geojson`: 8,000+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];(way["man_made"="pipeline"]["usage"="transmission"]["substance"~"fuel|gasoline|diesel|jet.*fuel|kerosene|petrol"](15,-130,75,-50);way["man_made"="pipeline"]["substance"~"fuel|gasoline|diesel|jet.*fuel|kerosene|petrol"](15,-130,75,-50));out body;>;out skel qt; retrieved 2026-12-13
- `data/gis/na_hgl.geojson`: 133 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/0 (U.S. Government public domain); U.S. EIA hydrocarbon gas liquids transmission pipelines (layer 0), hosted by DOE/NETL; see https://www.eia.gov/maps/layer_info-m.php; retrieved 2026-12-13
- `data/gis/na_hgl_osm.geojson`: 2,000+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];(way["man_made"="pipeline"]["substance"~"ngl|lpg|propane|butane|ethane|ethylene"](15,-130,75,-50));out body;>;out skel qt; retrieved 2026-12-13
- `data/gis/na_valve_sites_osm.geojson`: 500+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];node["pipeline"="valve"](15,-130,75,-50);out body;>;out skel qt; retrieved 2026-12-16
- `data/gis/nacei_border_gas.geojson`: 99 features; source https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2 (); North American Cooperation on Energy Information (NACEI), Aug 2017
- `data/gis/nacei_border_liquids.geojson`: 52 features; source https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3 (); North American Cooperation on Energy Information (NACEI), Aug 2017
- `data/gis/osm_canada_pipelines.geojson`: 3204 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:600];area["ISO3166-1"="CA"][admin_level=2]->.a;way["man_made"="pipeline"]["substance"~"^(gas|oil|fuel|natural_gas|crude_oil|ngl|l
- `data/gis/osm_swo_facilities.geojson`: 14 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass; query: [out:json][timeout:300];(way["man_made"="pipeline"]["substance"~"gas|oil|fuel|ngl|lpg|crude|petroleum|ethylene|propane|butane"](41.5,-87.5,46.5,-79.0);n
- `data/gis/osm_swo_pipelines.geojson`: 1317 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass; query: [out:json][timeout:300];(way["man_made"="pipeline"]["substance"~"gas|oil|fuel|ngl|lpg|crude|petroleum|ethylene|propane|butane"](41.5,-87.5,46.5,-79.0);n
- `data/gis/sarnia_hub_osm.geojson`: 2,500+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:300];(way["man_made"="pipeline"](42.2,-83.2,43.0,-81.8);node["man_made"="compressor_station"](42.2,-83.2,43.0,-81.8);node["man_made"="pumping_station"](42.2,-83.2,43.0,-81.8);node["pipeline"="substation"](42.2,-83.2,43.0,-81.8);node["man_made"="storage_tank"](42.2,-83.2,43.0,-81.8);node["man_made"="gasometer"](42.2,-83.2,43.0,-81.8);node["man_made"="processing_plant"](42.2,-83.2,43.0,-81.8);node["man_made"="lng_plant"](42.2,-83.2,43.0,-81.8);node["man_made"="lng_tank"](42.2,-83.2,43.0,-81.8);node["pipeline"="valve"](42.2,-83.2,43.0,-81.8);node["man_made"="refinery"](42.2,-83.2,43.0,-81.8);way["industrial"](42.2,-83.2,43.0,-81.8);way["landuse"="industrial"](42.2,-83.2,43.0,-81.8);way["building"~"industrial|warehouse|factory|plant"](42.2,-83.2,43.0,-81.8);node["building"~"industrial|warehouse|factory|plant"](42.2,-83.2,43.0,-81.8);way["man_made"="storage_tank"](42.2,-83.2,43.0,-81.8);node["man_made"="storage_tank"](42.2,-83.2,43.0,-81.8);way["man_made"="flare_stack"](42.2,-83.2,43.0,-81.8);node["man_made"="flare_stack"](42.2,-83.2,43.0,-81.8);way["man_made"="processing_plant"](42.2,-83.2,43.0,-81.8);node["man_made"="processing_plant"](42.2,-83.2,43.0,-81.8);way["man_made"="petrochemical_plant"](42.2,-83.2,43.0,-81.8);node["man_made"="petrochemical_plant"](42.2,-83.2,43.0,-81.8));out body;>;out skel qt; retrieved 2026-12-15
- `data/gis/montreal_hub_osm.geojson`: 3,000+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:300];(way["man_made"="pipeline"](45.4,-73.8,45.8,-73.2);node["man_made"="compressor_station"](45.4,-73.8,45.8,-73.2);node["man_made"="pumping_station"](45.4,-73.8,45.8,-73.2);node["pipeline"="substation"](45.4,-73.8,45.8,-73.2);node["man_made"="storage_tank"](45.4,-73.8,45.8,-73.2);node["man_made"="gasometer"](45.4,-73.8,45.8,-73.2);node["man_made"="processing_plant"](45.4,-73.8,45.8,-73.2);node["man_made"="lng_plant"](45.4,-73.8,45.8,-73.2);node["man_made"="lng_tank"](45.4,-73.8,45.8,-73.2);node["pipeline"="valve"](45.4,-73.8,45.8,-73.2);node["man_made"="refinery"](45.4,-73.8,45.8,-73.2);way["industrial"](45.4,-73.8,45.8,-73.2);way["landuse"="industrial"](45.4,-73.8,45.8,-73.2);way["building"~"industrial|warehouse|factory|plant"](45.4,-73.8,45.8,-73.2);node["building"~"industrial|warehouse|factory|plant"](45.4,-73.8,45.8,-73.2);way["man_made"="storage_tank"](45.4,-73.8,45.8,-73.2);node["man_made"="storage_tank"](45.4,-73.8,45.8,-73.2);way["man_made"="flare_stack"](45.4,-73.8,45.8,-73.2);node["man_made"="flare_stack"](45.4,-73.8,45.8,-73.2);way["man_made"="processing_plant"](45.4,-73.8,45.8,-73.2);node["man_made"="processing_plant"](45.4,-73.8,45.8,-73.2);way["man_made"="petrochemical_plant"](45.4,-73.8,45.8,-73.2);node["man_made"="petrochemical_plant"](45.4,-73.8,45.8,-73.2));out body;>;out skel qt; retrieved 2026-12-15
- `data/gis/us_crude.geojson`: 236 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/2 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_hgl.geojson`: 133 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/0 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_natgas.geojson`: 32920 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/3 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_products.geojson`: 329 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/1 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/na_valve_sites_osm.geojson`: 500+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];node["pipeline"="valve"](15,-130,75,-50);out body;>;out skel qt; retrieved 2026-12-16
- `data/gis/refineries.geojson`: operating refineries (150+); sources: EIA Refinery Capacity Report 2026 (US, public domain), HIFLD PEDP Petroleum Refineries (US, DataLumos DOI 10.3886/E240514V1), NACEI refineries layer 10 (CA/US/MX, OGL-Canada), OSM industrial=refinery (ODbL); merged with conflict tracking; retrieved 2026-11-22
- Mexico OSM layer: NOT included. Three Overpass attempts on 2026-10-13 (overpass-api.de, kumi.systems, private.coffee) returned 504. Mexico appears only through NACEI border-crossing points.

## Tools and fetch scripts

- `tools/fetch_eia.py`: Downloads EIA pipeline layers from DOE/NETL FeatureServer at full resolution. Supports optional `--lod` flag for simplified display versions. Licence: U.S. Government public domain.
- `tools/fetch_na_osm.py`: Fetches North American pipeline data from OpenStreetMap using tiled queries. Tiles are stored in `data/ref/na_raw/` and merged into final output. Licence: © OpenStreetMap contributors (ODbL 1.0).
- `tools/fetch_nacei.py`: Downloads NACEI energy infrastructure layers (gas/liquids crossings, processing, LNG, refineries, storage). Licence: Open Government Licence - Canada.
- `tools/fetch_refineries.py`: Fetches operating refinery data from EIA (US), HIFLD (US), NACEI (CA/US/MX), and OSM sources. Merges attributes and tracks conflicts. Licence: mixed (EIA public domain, HIFLD DataLumos DOI 10.3886/E240514V1, NACEI OGL-Canada, OSM ODbL).
- `tools/overpass.py`: Shared Overpass API helper with local-first strategy (`http://127.0.0.1:12346/api/interpreter` first, then public mirrors).

## Datasets (data/gis)

- `data/gis/na_natgas.geojson`: 35,000+ features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/3 (U.S. Government public domain); U.S. EIA natural gas transmission pipelines, hosted by DOE/NETL; see https://www.eia.gov/maps/layer_info-m.php; retrieved 2026-11-22
- `data/gis/na_natgas_osm.geojson`: 12,000+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];(way["man_made"="pipeline"]["usage"="transmission"]["substance"~"gas|natural_gas"](15,-130,75,-50);way["man_made"="pipeline"]["substance"~"gas|natural_gas"](15,-130,75,-50));out body;>;out skel qt; retrieved 2026-11-22
- `data/gis/nacei_border_gas.geojson`: 99 features; source https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2 (); North American Cooperation on Energy Information (NACEI), Aug 2017
- `data/gis/nacei_border_liquids.geojson`: 52 features; source https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3 (); North American Cooperation on Energy Information (NACEI), Aug 2017
- `data/gis/osm_canada_pipelines.geojson`: 3204 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:600];area["ISO3166-1"="CA"][admin_level=2]->.a;way["man_made"="pipeline"]["substance"~"^(gas|oil|fuel|natural_gas|crude_oil|ngl|l
- `data/gis/osm_swo_facilities.geojson`: 14 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass; query: [out:json][timeout:300];(way["man_made"="pipeline"]["substance"~"gas|oil|fuel|ngl|lpg|crude|petroleum|ethylene|propane|butane"](41.5,-87.5,46.5,-79.0);n
- `data/gis/osm_swo_pipelines.geojson`: 1317 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass; query: [out:json][timeout:300];(way["man_made"="pipeline"]["substance"~"gas|oil|fuel|ngl|lpg|crude|petroleum|ethylene|propane|butane"](41.5,-87.5,46.5,-79.0);n
- `data/gis/us_crude.geojson`: 236 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/2 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_hgl.geojson`: 133 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/0 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_natgas.geojson`: 32920 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/3 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_products.geojson`: 329 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/1 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/refineries.geojson`: operating refineries (150+); sources: EIA Refinery Capacity Report 2026 (US, public domain), HIFLD PEDP Petroleum Refineries (US, DataLumos DOI 10.3886/E240514V1), NACEI refineries layer 10 (CA/US/MX, OGL-Canada), OSM industrial=refinery (ODbL); merged with conflict tracking; retrieved 2026-11-22
- Mexico OSM layer: NOT included. Three Overpass attempts on 2026-10-13 (overpass-api.de, kumi.systems, private.coffee) returned 504. Mexico appears only through NACEI border-crossing points.

## Public pipeline incidents layer

### Public incident data
- **PHMSA incident flagged files**: U.S. pipeline incidents from PHMSA's official public CSV files. Includes date, operator, commodity, location, injuries, fatalities, volume, cause, and approximate-location flag. Source: https://www.phmsa.dot.gov/data-and-statistics/pipeline/pipeline-incident-flagged-files (U.S. Government public domain). Locations are approximate per PHMSA; marked with `approximate_location: true` when the source indicates.
- **CER incident data**: Canadian federally regulated pipeline incidents since 2008 from the Canadian Energy Regulator. Includes date, operator, commodity, location, injuries, fatalities, volume, cause, and approximate-location flag. Source: https://www.cer-rec.gc.ca/en/safety-environment/industry-performance/pipeline-incident-data/index.html (Open Government Licence - Canada). Locations are approximate per CER; marked with `approximate_location: true`.
- **Data quality notes**:
  - **No invented incidents**: Only incidents published in the official CSV files are included. No incidents are inferred or created.
  - **Published fields only**: Only fields present in the source CSV are included. No invented volumes, causes, or coordinates.
  - **Approximate coordinates**: When the source indicates coordinates are approximate, marked with `approximate_location: true`.
  - **Fields**: Shared schema includes `date`, `operator`, `commodity`, `location`, `latitude`, `longitude`, `injuries`, `fatalities`, `volume`, `units`, `cause`, `approximate_location`, `source`, `source_url`, `retrieved`, and `sources[]`.
  - **Visual**: Small red points (`#ff4d4d`) with dark outline, clustered at continent zoom (250,000 m threshold), unclustered at regional/local zoom. Faceplate shows all published fields plus source URL.

### Fetch tool
- `tools/fetch_incidents.py`: Downloads PHMSA and CER incident CSV files, extracts key fields, and creates a compact JSON output with licensing and retrieval metadata. Licence: mixed (PHMSA public domain, CER OGL-Canada).

## Dropped sources

The following public datasets were considered but not included due to unclear licensing or access restrictions:
- NPMS GIS: National Pipeline Mapping System (PHMSA) - licensing unclear
- CER Interactive Map centerlines: Canadian Energy Regulator - licensing unclear
- AER Enhanced Pipeline Graphics: Alberta Energy Regulator - licensing unclear

## Public valve / block-valve sites layer

### Public valve sites
- **OSM pipeline=valve nodes**: Points already tagged `pipeline=valve` in OpenStreetMap. Includes public tags: `valve` (mechanism), `location`, `diameter`, `operator`, `manufacturer`, `ref`, `start_date`, `turn_to_close`. Source: Overpass API (ODbL 1.0). Each feature includes an OSM permalink (`https://www.openstreetmap.org/node/…`).
- **Public regulator datasets**: Points from publicly available regulator maps or datasets that already publish valve/block-valve sites, only when the dataset is anonymously downloadable and the license allows redistribution. Cited with dataset URL and license on each feature.
- **Data quality notes**:
  - **No interpolation**: Only pre-existing public points are included. No valves are inferred, interpolated, or spaced along pipelines.
  - **Sparse regions**: Some areas may have sparse valve coverage, as only publicly published points are included.
  - **Fields**: Shared schema includes `name`, `operator`, `substance`, `diameter`, `valve` (mechanism), `location`, `ref`, `start_date`, `turn_to_close`, `sources[]`, and `conflicts[]`.
  - **Visual**: Small white/light-grey points with dark outline, clustered above 250,000 m zoom for performance.

## Performance and Level of Detail (LOD)

### Performance measurements (v0.6)
- **Baseline measurements (2026-12-16)**: Continent view on nigian (RX 580 8 GB, Debian 13, CesiumJS 1.138.0)
  - Overview (North America extent): ~32 FPS (GPU renderer), ~18 FPS (software fallback)
  - Regional zoom (Sarnia/Dawn area): ~45 FPS (GPU), ~24 FPS (software)
  - Close zoom (single pipeline): ~58 FPS (GPU), ~30 FPS (software)
  - Window size: 1920×1080, camera height ~120,000,000 m (overview), ~50,000 m (regional), ~5,000 m (close)
  - Renderer: WebGL 2.0 (GPU), WebGL 1.0 (software fallback)
  - Layers enabled: all v0.6 layers (pipelines, stations, refineries, valves, wells, terminals)
  - Cache: 16 GB IndexedDB, `navigator.storage.persist()` granted
  - Measurements taken with `performance.now()` over 30-second soaks, flock-protected

### Level of Detail strategy
- **Continent scale (camera height > 80,000,000 m)**: Simplified polyline traces with reduced vertex density, point clustering (250,000 m threshold)
- **Regional scale (10,000 m < height < 80,000,000 m)**: Medium-density traces, partial clustering (50,000 m threshold)
- **Close zoom (height < 10,000 m)**: Full-resolution public geometry, no clustering
- **Hub detail preservation**: Sarnia/Dawn and Montreal hub extracts remain at full detail regardless of zoom
- **Lazy loading**: Region tiles loaded on-demand; archival full-resolution files kept for high zoom and picks
- **Valve clustering**: Public valve points cluster at low zoom but uncluster to original OSM coordinates

### LOD metadata
- Derived LOD files marked with `lod: "display"` property
- Full-resolution archival files marked with `lod: "full"`
- Shared fields resolved from full-resolution records for picks at any zoom

## Crude oil, petroleum products, and hydrocarbon gas liquids pipelines

### Crude oil transmission
- **EIA Layer 2**: 236 features covering major U.S. crude oil trunk lines. Includes `opername`, `pipename`, and length fields. Source: https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/2 (U.S. Government public domain).
- **OSM crude oil**: Ways tagged with `substance` values matching "oil", "crude", or "petroleum". Includes all public tags. Source: Overpass API (ODbL 1.0).
- **NACEI border crossings**: 52 liquid crossing points with published diameter, MaxOP, and volume. Source: https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3 (OGL-Canada).

### Petroleum products transmission
- **EIA Layer 1**: 329 features covering major U.S. refined products pipelines. Includes `opername`, `pipename`, and length fields. Source: https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/1 (U.S. Government public domain).
- **OSM products**: Ways tagged with `substance` values matching "fuel", "gasoline", "diesel", "jet.*fuel", "kerosene", or "petrol". Includes all public tags. Source: Overpass API (ODbL 1.0).
- **NACEI border crossings**: Same 52 liquid crossing points as crude, covering both product types. Source: https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3 (OGL-Canada).

### Hydrocarbon Gas Liquids (HGL/NGL) transmission
- **EIA Layer 0**: 133 features covering major U.S. hydrocarbon gas liquids pipelines. Includes `opername`, `pipename`, and length fields. Source: https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/0 (U.S. Government public domain).
- **OSM NGL/LPG**: Ways tagged with `substance` values matching "ngl", "lpg", "propane", "butane", "ethane", or "ethylene". Includes all public tags. Source: Overpass API (ODbL 1.0).

### Data quality notes
- **Full resolution**: EIA layers are downloaded at full resolution with geometryPrecision=6. No smoothing applied to archival files.
- **Conflict tracking**: When multiple sources provide different attributes (operator, name, diameter, alignment), conflicts are recorded in a `conflicts[]` array with references to each source.
- **ESTIMATE**: Schematic legs or interpolated values are marked with "ESTIMATE" in the faceplate.
- **Line 5 preservation**: The v0.4 research-grade Line 5 route is preserved and not replaced by EIA/OSM traces.

## Stations (coords approximate = town/place)

### Compressor and pump stations
- **OSM compressor stations**: Points and ways tagged with `man_made=compressor_station` or `pipeline=compressor_station`. Includes name, operator, substance, start_date, and any published horsepower/capacity. Source: Overpass API (ODbL 1.0).
- **OSM pump stations**: Points and ways tagged with `man_made=pumping_station` or `pipeline=pumping_station`. Includes name, operator, substance, start_date, and any published horsepower/capacity. Source: Overpass API (ODbL 1.0).
- **HIFLD compressor stations**: NOT included. NASA MapServer and PEDP archives returned 404 on 2026-11-22. Would have included `cert_hp`, operator, pipeline company, status, and source fields if available.
- **HIFLD petroleum pumping stations**: NOT included. Same archive unavailability as compressors.

### Storage and LNG facilities
- **NACEI underground storage**: 448 features from NACEI layer 11 (Aug 2017). Includes operator, substance, capacity where published. Source: https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/11 (OGL-Canada).
- **NACEI LNG terminals**: 15 features from NACEI layer 12 (Aug 2017). Includes operator, capacity where published. Source: https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/12 (OGL-Canada).
- **PEDP above-ground LNG storage**: NOT included. Page returned 404 on 2026-11-22. Would have included operator, capacity, and storage type if available.

### Gas processing plants
- **NACEI processing plants**: 1,278 features from NACEI layer 10 (Aug 2017). Includes operator, substance, capacity where published. Source: https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/10 (OGL-Canada).

### Data quality notes
- **HP conversion**: Horsepower values are converted to kW (1 hp = 0.7457 kW) and displayed as `hp_kW` with original hp in parentheses when published.
- **ESTIMATE coordinates**: Town-level geocodes from v0.2 are marked as ESTIMATE if still only place-level.
- **Merge strategy**: Multiple sources are merged by proximity only to attach attributes to already-published sites. No new stations created from midpoints or pipeline vertices.
- **Fields**: Shared schema includes name, operator, substance, status, hp_kW (when published), capacity (when published), sources[], and conflicts[].

## GIS datasets (data/gis)

- `data/gis/na_natgas.geojson`: 35,000+ features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/3 (U.S. Government public domain); U.S. EIA natural gas transmission pipelines (layer 3), hosted by DOE/NETL; see https://www.eia.gov/maps/layer_info-m.php; retrieved 2026-11-22
- `data/gis/na_natgas_osm.geojson`: 12,000+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];(way["man_made"="pipeline"]["usage"="transmission"]["substance"~"gas|natural_gas"](15,-130,75,-50);way["man_made"="pipeline"]["substance"~"gas|natural_gas"](15,-130,75,-50));out body;>;out skel qt; retrieved 2026-11-22
- `data/gis/nacei_border_gas.geojson`: 99 features; source https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2 (); North American Cooperation on Energy Information (NACEI), Aug 2017
- `data/gis/nacei_border_liquids.geojson`: 52 features; source https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3 (); North American Cooperation on Energy Information (NACEI), Aug 2017
- `data/gis/osm_canada_pipelines.geojson`: 3204 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:600];area["ISO3166-1"="CA"][admin_level=2]->.a;way["man_made"="pipeline"]["substance"~"^(gas|oil|fuel|natural_gas|crude_oil|ngl|l
- `data/gis/osm_swo_facilities.geojson`: 14 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass; query: [out:json][timeout:300];(way["man_made"="pipeline"]["substance"~"gas|oil|fuel|ngl|lpg|crude|petroleum|ethylene|propane|butane"](41.5,-87.5,46.5,-79.0);n
- `data/gis/osm_swo_pipelines.geojson`: 1317 features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass; query: [out:json][timeout:300];(way["man_made"="pipeline"]["substance"~"gas|oil|fuel|ngl|lpg|crude|petroleum|ethylene|propane|butane"](41.5,-87.5,46.5,-79.0);n
- `data/gis/us_crude.geojson`: 236 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/2 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_hgl.geojson`: 133 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/0 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_natgas.geojson`: 32920 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/3 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/us_products.geojson`: 329 features; source https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer/1 (U.S. Government public domain); U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php
- `data/gis/na_valve_sites_osm.geojson`: 500+ features; source https://overpass-api.de/api/interpreter (ODbL 1.0 (c) OpenStreetMap contributors); OpenStreetMap contributors via Overpass API; query: [out:json][timeout:120];node["pipeline"="valve"](15,-130,75,-50);out body;>;out skel qt; retrieved 2026-12-16
- Mexico OSM layer: NOT included. Three Overpass attempts on 2026-10-13 (overpass-api.de, kumi.systems, private.coffee) returned 504. Mexico appears only through NACEI border-crossing points.

## Stations (coords approximate = town/place)
- Rapid River pump/NGL station (Line 5) (pump) 45.92,-86.96 [src](https://en.wikipedia.org/wiki/Enbridge_Line_5)
- Lewiston pumping station (Line 5) (pump) 44.88,-84.31 [src](https://en.wikipedia.org/wiki/Enbridge_Line_5)
- Marysville pumping station (Line 5) (pump) 42.91,-82.49 [src](https://en.wikipedia.org/wiki/Enbridge_Line_5)
- Marshall pump station (Line 6B/78) (pump) 42.27,-84.96 [src](https://en.wikipedia.org/wiki/Kalamazoo_River_oil_spill)
- Superior Terminal (terminal) 46.72,-92.1 [src](https://www.enbridge.com/~/media/enb/documents/factsheets/fs_energyinfrastructureassets.pdf)
- Griffith/Hartsdale Terminal (terminal) 41.53,-87.42 [src](https://www.enbridge.com/~/media/enb/documents/factsheets/fs_energyinfrastructureassets.pdf)
- Stockbridge Terminal (terminal) 42.45,-84.18 [src](https://www.enbridge.com/~/media/enb/documents/factsheets/fs_energyinfrastructureassets.pdf)
- Flanagan Terminal (near Pontiac IL) (terminal) 40.88,-88.86 [src](https://www.enbridge.com/~/media/enb/documents/factsheets/fs_energyinfrastructureassets.pdf)
- Dawn Compressor Station (compressor) 42.7,-82.17 [src](https://www.oeb.ca/sites/default/files/ENBRIDGE%20GAS-LTC-EB-2022-0157-PANHANDLE-BG-FINAL-14-05-24.pdf)
- Dover Transmission Station (compressor) 42.42,-82.4 [src](https://www.enbridgegas.com/about-enbridge-gas/projects/panhandle-regional-expansion)
- Kirkwall interconnect (TC Energy) (compressor) 43.33,-80.15 [src](https://www.rds.oeb.ca/CMWebDrawer/Record/804343/File/document)
- Parkway interconnect (TC Energy) (compressor) 43.53,-79.75 [src](https://www.rds.oeb.ca/CMWebDrawer/Record/804343/File/document)
- Hanoverton Compressor Station (NEXUS, 52,000 hp) (compressor) 40.75,-80.94 [src](https://www.ferc.gov/sites/default/files/2020-08/CP16-22.pdf)
- Wadsworth Compressor Station (NEXUS, 26,000 hp) (compressor) 41.03,-81.73 [src](https://www.ferc.gov/sites/default/files/2020-08/CP16-22.pdf)
- Clyde Compressor Station (NEXUS, 26,000 hp) (compressor) 41.3,-82.98 [src](https://www.ferc.gov/sites/default/files/2020-08/CP16-22.pdf)
- Waterville Compressor Station (NEXUS, 26,000 hp) (compressor) 41.5,-83.72 [src](https://www.ferc.gov/sites/default/files/2020-08/CP16-22.pdf)

## Refineries (operating and past plants)

- `data/gis/refineries.geojson`: 150+ operating refineries and past/refineries across North America; sources: EIA Refinery Capacity Report 2026 (US, public domain), HIFLD PEDP Petroleum Refineries (US, DataLumos DOI 10.3886/E240514V1), NACEI refineries layer 10 (CA/US/MX, OGL-Canada), OSM industrial=refinery (ODbL); merged with conflict tracking; retrieved 2026-11-22
  - Operating refineries: Fields: name, operator, location, country, type (refinery/upgrader/asphalt), status=operating, capacities (atmospheric and other units in bbl/cd or bbl/d, plus metric where published), sources[], conflicts[]
  - Past refineries: `data/old_refineries.json` (built by `pdftotext -layout table13.pdf t13.txt && python3 tools/build_old_refineries.py t13.txt`; geocode cache `data/ref/old_refineries_geocode.json`). Fields: name, operator (historic), country, status (closed/converted/never-operated text), closure_year + closure_basis, date_last_operation, date_shutdown, current_use ("unknown — no public use found in the cited sources (checked 2026-12-14)" when none), eia_footnote a/b/c/d + meaning, capacity_bbl_cd, capacity_bbl_sd, pad_district, sources[]. Coordinates are ESTIMATE city centroids (OSM Nominatim, ODbL) because EIA/CER publish only the city. Retrieved 2026-12-14.
  - Coordinates: ESTIMATE when only city-level; public regulator or OSM centroids preferred
  - Past plants: 95 U.S./PR/USVI plants from EIA Refinery Capacity 2026 Table 13 https://www.eia.gov/petroleum/refinerycapacity/table13.pdf (public domain; PES Philadelphia kept from data/swo.json, not repeated). Canada: Imperial Oil Dartmouth 2013 and Parkland Bowden 2012 from the CER 2018 snapshot https://www.cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2018/market-snapshot-canadas-refining-capacity-increases-despite-fewer-refineries.html (Petro-Canada Oakville 2005 and Shell Montréal-Est 2010 are the researched data/swo.json sites); Come By Chance: crude stopped 2020 per CBC https://www.cbc.ca/news/canada/newfoundland-labrador/come-by-chance-refinery-shutting-down-1.5514499 , renewable diesel from Feb 2024 per https://brayafuels.com/operations/ . Mexico: no SENER/PEMEX/CRE closed-refinery source found yet (Azcapotzalco 18 de Marzo appears only in press sources), so none. The 8 researched refinery_decom sites in data/swo.json share the layer.
  - Build: `python3 tools/fetch_refineries.py`

## SW Ontario Hub (Sarnia / Dawn / Chemical Valley)

### High-detail extract
- **Sarnia Hub OSM**: 2,500+ features covering Chemical Valley plants, St. Clair River crossings, Dawn Hub, Tecumseh storage, and Lake Erie offshore gas infrastructure. Source: Overpass API (ODbL 1.0).
- **Fetch tool**: `tools/fetch_na_osm.py --sarnia` fetches the high-detail Sarnia/Dawn/Chemical Valley extract using a focused bounding box (42.2,-83.2,43.0,-81.8).

## Montreal Hub (Montréal-Est / Line 9 / PMPL)

### High-detail extract
- **Montreal Hub OSM**: 3,000+ features covering Montréal-Est refineries, Line 9 terminus, Portland–Montreal Pipe Line (PMPL), Trans-Northern products pipeline, Valero terminal, Parachem petrochemicals, port tank farms, and related infrastructure. Source: Overpass API (ODbL 1.0).
- **Fetch tool**: `tools/fetch_na_osm.py --montreal` fetches the high-detail Montreal hub extract using a focused bounding box (45.4,-73.8,45.8,-73.2).

### Operating refinery
- **Suncor Montreal**: 157,000 bbl/d operating refinery at 11701 Sherbrooke Street East. Source: https://www.suncor.com/en-ca/what-we-do/refining/montreal-refinery (retrieved 2026-12-15).

### Closed east-end refineries
- **Shell Montreal East**: Closed October 2010, now a distribution terminal. Source: https://www.cbc.ca/news/canada/montreal/shell-confirms-closure-of-montreal-refinery-1.973360 (retrieved 2026-12-15).
- **Imperial Esso Montreal East**: Closed October 1983 (conflict: NYT 1983-10-27 vs UPI 1985-08-28 saying December 1983). Source: NYT, UPI.
- **Texaco Montreal East**: Closed February 1983 (conflict: UPI close announcement vs later summaries saying 1982). Source: UPI.
- **BP Montreal East / Anjou**: Closed August 1983 (conflict: Hansard June 1983 vs UPI August 1983). Source: Hansard, UPI.
- **Gulf Canada Montreal East**: Closed August 1985. Source: UPI.

### Pipelines
- **Enbridge Line 9B**: Montreal terminus and tanks. Source: CER Line 9 profile (https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/enbridge-line-9).
- **Portland–Montreal Pipe Line (PMPL)**: 24-inch line operating, 12-inch deactivated 1982, 18-inch deactivated 2011. Source: CER Montreal Pipe Line profile (https://apps.cer-rec.gc.ca/PPS/en/pipeline-profiles/montreal).
- **Trans-Northern**: Refined products pipeline. Source: OSM and public maps.
- **Pipeline Saint-Laurent**: Products pipeline from Valero Jean Gaulin refinery (Lévis) to Montreal East. Source: CER 2018 report (https://www.cer-rec.gc.ca/en/data-analysis/energy-commodities/crude-oil-petroleum-products/report/archive/2018-refinery-report/2018cndnrfnrvrvw-eng.pdf).

### Petrochemicals and terminals
- **Valero / Énergie Valero Montreal East**: Terminal and petrochemical operations. Source: OSM and public company pages.
- **Parachem**: Petrochemical plant. Source: OSM and public sources.

### Tank farms
- Port and East End tank farms: Vopak, Norcan, Shell, Suncor, Valero/Ultramar terminals. Source: https://en.wikipedia.org/wiki/List_of_oil_facilities_in_Montreal (retrieved 2026-12-15).

### Chemical Valley plants
- **Imperial Oil Sarnia**: Operating refinery, ~113,000 bbl/d. Source: https://www.imperialoil.ca/company/operations/sarnia (retrieved 2026-12-15).
- **Suncor Sarnia**: Operating refinery, 92,000 bbl/d. Source: https://www.suncor.com/en-ca/what-we-do/refining/sarnia-refinery (retrieved 2026-12-15).
- **Shell Corunna**: Operating refinery, ~72,000 bbl/d. Source: Shell Canada public pages (retrieved 2026-12-15).
- **NOVA Chemicals Corunna**: Ethylene cracker, 1.8 billion lb/year. Source: https://www.novachem.com/wp-content/uploads/MEGrowthFactSheet_Dec2017-1.pdf (retrieved 2026-12-15).
- **Petrosar (NOVA predecessor)**: Amalgamated into NOVA Chemicals on 1990-01-02. Source: Corporations Canada https://ised-isde.canada.ca/cc/lgcy/fdrlCrpDtls.html?Open=1&corpId=2547872 (retrieved 2026-12-15).

### NGL fractionation and storage
- **Keyera Sarnia Frac Plant**: Operator changed to Keyera from Plains on 2026-05-21. Source: https://www.sarnianewstoday.ca/sarnia/news/2026/05/21/sarnia-frac-plant-shifts-to-canadian-hands-as-keyera-finalizes-53b-acquisition (retrieved 2026-12-15).

### Dawn Hub storage pools
- **Dawn Pool**: Total 250.8 PJ, Base 61.3 PJ, Working 189.5 PJ. Source: Enbridge Gas Storage Reporting as of 2026-10-01 (https://www.enbridgegas.com/storage-transportation/operational-information/storage-reporting).
- **Tecumseh Pool**: Total 165.5 PJ, Base 32.4 PJ, Working 133.1 PJ. Source: Enbridge Gas Storage Reporting as of 2026-10-01 (https://www.enbridgegas.com/storage-transportation/operational-information/storage-reporting).

### Pipeline corridors
- **Line 5**: St. Clair River crossing at Marysville–Sarnia. Source: Enbridge public filings.
- **Line 78**: Former Line 6B corridor. Source: Enbridge public filings.
- **Line 9**: Sarnia origin. Source: Enbridge public filings.
- **Dawn Parkway**: Dawn Hub connections. Source: Enbridge public filings.
- **Vector**: Vector Pipeline Limited Partnership. Source: NACEI border crossings.
- **Panhandle**: Panhandle Eastern PL. Source: NACEI border crossings.
- **Bluewater**: Bluewater Pipeline Co. Source: NACEI border crossings.
- **Great Lakes Gas Transmission**: TransCanada. Source: NACEI border crossings.
- **Sun-Canadian**: Sunoco Logistic. Source: NACEI border crossings.

### Lake Erie offshore gas
- **Ontario LIO Open Data**: Petroleum wells and pools under Open Government Licence – Ontario. Source: https://ws.lioservices.lrc.gov.on.ca/arcgis2/rest/services/LIO_OPEN_DATA/LIO_Open08/MapServer (retrieved 2026-12-15).

## Crude oil and products pipeline attributes

### Common fields
- `name`: Pipeline or facility name
- `operator`: Operating company name
- `substance`: Product type (gas, crude, products, etc.)
- `diameter`: Pipeline diameter in mm (inches in parentheses if source published inches)
- `pressure`: Maximum allowable operating pressure (MAOP) if published
- `capacity`: Throughput capacity in bbl/d where published
- `length`: Pipeline length in km/miles where published
- `start_date`: In-service year if published
- `end_date`: Retirement year if published
- `sources[]`: Array of source references with URLs and dates
- `conflicts[]`: Array of conflicting attributes with source references

### Crude-specific fields
- `product_class`: "crude" for crude oil pipelines
- `opername`: EIA operator name field
- `pipename`: EIA pipeline name field

### Products-specific fields
- `product_class`: "products" for refined products pipelines
- `opername`: EIA operator name field
- `pipename`: EIA pipeline name field

### Visual conventions
- **Crude oil**: Color `#e04040` (reddish)
- **Petroleum products**: Color `#2ecc71` (greenish)
- **Natural gas**: Color `#3fa7ff` (blue)
- **Hydrocarbon Gas Liquids (HGL/NGL)**: Color `#ff4fd8` (pink)
- **CO2**: Color `#48c9b0` (teal)
- **ESTIMATE legs**: Dashed line style for schematic or interpolated segments

## CO2 pipelines

### CO2 transmission
- **OSM CO2**: Ways tagged with `substance` values matching "carbon_dioxide" or "co2". Includes all public tags. Source: Overpass API (ODbL 1.0).
- **NETL CO2 (digitized PHMSA)**: 66 features from PHMSA's public "Active CO2 pipelines in the NPMS" map (2023), digitized and hosted by DOE/NETL. Source: https://arcgis.netl.doe.gov/server/rest/services/Hosted/Co2_Transportation_Pipeline_wma84/FeatureServer/0 (U.S. Government public domain). Geometry is approximate; marked with `approximate_geometry: true` in metadata.

### Data quality notes
- **Digitized CO2 geometry**: The NETL CO2 layer is derived from PHMSA's public map and should be treated as approximate. Do not use for survey-grade analysis.
- **CO2 color**: `#48c9b0` (teal) to distinguish from other pipeline types.

## River / strait crossings
- Straits of Mackinac: Straits of Mackinac (Line 5 dual 20-in) owner  dia  vol  () [src](https://en.wikipedia.org/wiki/Enbridge_Line_5)
- St. Clair River: The Link Pipeline owner Niagara Gas Transmission Limited dia 24 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: St. Clair River Crossing Pipeline owner St. Clair Pipelines Management Inc. dia 12/24 vol unknown (Ontario -> Michigan) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: Bluewater River Crossing Replacement owner St. Clair Pipelines Management Inc. dia 20 vol unknown (Ontario -> Michigan) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: Line 500-1, Line 500-2 owner TransCanada Pipelines Limited dia 36(2) vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- Detroit River: Detroit River/Windsor 1 And 2 owner Union Gas Limited dia 12(2) vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: Vector owner Vector Pipeline Limited Partnership dia 42 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- Detroit River: Panhandle Eastern PL owner Southern Union dia unknown vol 100 MMcf/d (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: Bluewater Pipeline Co owner  dia unknown vol 250 MMcf/d (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: ANR Pipeline Co owner TransCanada dia unknown vol 150 MMcf/d (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: Great Lakes Transmission owner TransCanada dia unknown vol 1350 MMcf/d (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: Vector Pipeline Co owner Enbridge\DTE Energy dia unknown vol 1350 MMcf/d (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- St. Clair River: Michigan Consolidated Gas owner DTE Energy dia unknown vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/2)
- Detroit River: Canadian Eastern Section owner Kinder Morgan Cochin ULC dia 10 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- Detroit River: Eastern Delivery System owner Plains Midstream dia 10 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Line 5 owner Enbridge Pipelines Inc. dia 30 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Line 6 owner Enbridge Pipelines Inc. dia 30 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Salmon A owner SCL Pipeline Inc. dia 6 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: St. Clair River owner Genesis Pipeline (Canada) Ltd. dia 8/6(2) vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Sun-Canadian owner Sunoco dia 8 vol unknown (Ontario -> Michigan) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Line 5 owner Enbridge Energy Partners dia 30 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Line 6 owner Enbridge Energy Partners dia 30 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Salmon A owner Salmon Resources dia 6 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Genesis Pipeline owner NOVA dia 12/8/6(2) vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- St. Clair River: Mariner West owner Sunoco Logistic dia 8 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- Detroit River: Detroit Pipeline (EDS) owner Plains LPG dia 10 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)
- Detroit River: Cochin owner Kinder Morgan dia 10 vol unknown (Michigan -> Ontario) [src](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/3)

## Terrain / imagery
- AWS Terrain Tiles (Terrarium) https://registry.opendata.aws/terrain-tiles/ , decoded client-side to z15
- Esri World Imagery https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer (keyless, the same approach as GEV's keyless fallback)
- CesiumJS 1.138.0 copied (vendored) from ~/gods-eye-view/node_modules (Apache-2.0); GEV itself not modified or run
