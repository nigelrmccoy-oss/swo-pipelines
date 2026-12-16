"""Fetch North American natural gas transmission pipelines from OSM using tiled queries."""
import json, sys, os, argparse
from datetime import datetime
from tools.overpass import query_overpass

# Bounding box for North America (Canada, US, Mexico)
# Split into tiles: 10° lat x 10° lon
NA_TILES = [
    # Canada tiles
    ("40,-130,50,-120", "canada_west"),
    ("40,-120,50,-110", "canada_west_central"),
    ("40,-110,50,-100", "canada_central"),
    ("40,-100,50,-90", "canada_east"),
    ("50,-130,60,-120", "canada_northwest"),
    ("50,-120,60,-110", "canada_north_central"),
    ("50,-110,60,-100", "canada_north_east"),
    # US tiles
    ("25,-130,35,-120", "us_west"),
    ("25,-120,35,-110", "us_west_central"),
    ("25,-110,35,-100", "us_central"),
    ("25,-100,35,-90", "us_east"),
    ("35,-130,45,-120", "us_northwest"),
    ("35,-120,45,-110", "us_north_central"),
    ("35,-110,45,-100", "us_north_east"),
    ("35,-100,45,-90", "us_northeast"),
    # Mexico tiles
    ("15,-130,25,-120", "mexico_west"),
    ("15,-120,25,-110", "mexico_central"),
    ("15,-110,25,-100", "mexico_east"),
]

# Focused Sarnia/Dawn/Chemical Valley bounding box for high-detail extract
SARNIA_BBOX = "42.2,-83.2,43.0,-81.8"

# Focused Montreal hub bounding box for high-detail extract
MONTREAL_BBOX = "45.4,-73.8,45.8,-73.2"

# Pipeline Saint-Laurent corridor to Lévis
SAINT_LAURENT_BBOX = "46.3,-73.2,46.8,-71.5"

# Query for natural gas, crude oil, and petroleum products transmission pipelines and midstream infrastructure
QUERY_TEMPLATE = """
[out:json][timeout:120];
(
  -- Natural gas pipelines
  way["man_made"="pipeline"]["usage"="transmission"]["substance"~"gas|natural_gas"]({bbox});
  way["man_made"="pipeline"]["substance"~"gas|natural_gas"]({bbox});
  way["man_made"="pipeline"]["usage"="transmission"]({bbox});
  way["man_made"="pipeline"]["substance"~"gas|natural_gas|hydrocarbon"]({bbox});

  -- Crude oil pipelines
  way["man_made"="pipeline"]["usage"="transmission"]["substance"~"oil|crude|petroleum"]({bbox});
  way["man_made"="pipeline"]["substance"~"oil|crude|petroleum"]({bbox});
  way["man_made"="pipeline"]["usage"="transmission"]["product"~"crude"]({bbox});
  way["man_made"="pipeline"]["product"~"crude"]({bbox});

  -- Petroleum products pipelines
  way["man_made"="pipeline"]["usage"="transmission"]["substance"~"fuel|gasoline|diesel|jet.*fuel|kerosene|petrol"]({bbox});
  way["man_made"="pipeline"]["substance"~"fuel|gasoline|diesel|jet.*fuel|kerosene|petrol"]({bbox});
  way["man_made"="pipeline"]["usage"="transmission"]["product"~"refined.*product|fuel|gasoline|diesel|jet.*fuel|kerosene|petrol"]({bbox});
  way["man_made"="pipeline"]["product"~"refined.*product|fuel|gasoline|diesel|jet.*fuel|kerosene|petrol"]({bbox});

  -- Midstream infrastructure (common to all types)
  node["man_made"="compressor_station"]({bbox});
  node["man_made"="pumping_station"]({bbox});
  node["pipeline"="substation"]({bbox});
  node["man_made"="storage_tank"]({bbox});
  node["man_made"="gasometer"]({bbox});
  node["man_made"="processing_plant"]({bbox});
  node["man_made"="lng_plant"]({bbox});
  node["man_made"="lng_tank"]({bbox});
  node["pipeline"="valve"]({bbox});
  node["man_made"="refinery"]({bbox});
  node["industrial"]({bbox});
  way["industrial"]({bbox});
  way["landuse"="industrial"]({bbox});
  way["building"~"industrial|warehouse|factory"]({bbox});
);
out body;
>;
out skel qt;
"""

# High-detail Sarnia/Dawn/Chemical Valley query for close-zoom features
SARNIA_QUERY = """
[out:json][timeout:120];
(
  -- Pipelines and infrastructure
  way["man_made"="pipeline"]({bbox});
  node["man_made"="compressor_station"]({bbox});
  node["man_made"="pumping_station"]({bbox});
  node["pipeline"="substation"]({bbox});
  node["man_made"="storage_tank"]({bbox});
  node["man_made"="gasometer"]({bbox});
  node["man_made"="processing_plant"]({bbox});
  node["man_made"="lng_plant"]({bbox});
  node["man_made"="lng_tank"]({bbox});
  node["pipeline"="valve"]({bbox});
  node["man_made"="refinery"]({bbox});

  -- Industrial buildings and landuse
  way["industrial"]({bbox});
  way["landuse"="industrial"]({bbox});
  way["building"~"industrial|warehouse|factory|plant"]({bbox});
  node["building"~"industrial|warehouse|factory|plant"]({bbox});

  -- Storage tanks and flares
  way["man_made"="storage_tank"]({bbox});
  node["man_made"="storage_tank"]({bbox});
  way["man_made"="flare_stack"]({bbox});
  node["man_made"="flare_stack"]({bbox});

  -- Process units and infrastructure
  way["man_made"="processing_plant"]({bbox});
  node["man_made"="processing_plant"]({bbox});
  way["man_made"="petrochemical_plant"]({bbox});
  node["man_made"="petrochemical_plant"]({bbox});
);
out body;
>;
out skel qt;
"""

# High-detail Montreal hub query for close-zoom features
MONTREAL_QUERY = """
[out:json][timeout:120];
(
  -- Pipelines and infrastructure
  way["man_made"="pipeline"]({bbox});
  node["man_made"="compressor_station"]({bbox});
  node["man_made"="pumping_station"]({bbox});
  node["pipeline"="substation"]({bbox});
  node["man_made"="storage_tank"]({bbox});
  node["man_made"="gasometer"]({bbox});
  node["man_made"="processing_plant"]({bbox});
  node["man_made"="lng_plant"]({bbox});
  node["man_made"="lng_tank"]({bbox});
  node["pipeline"="valve"]({bbox});
  node["man_made"="refinery"]({bbox});

  -- Industrial buildings and landuse
  way["industrial"]({bbox});
  way["landuse"="industrial"]({bbox});
  way["building"~"industrial|warehouse|factory|plant"]({bbox});
  node["building"~"industrial|warehouse|factory|plant"]({bbox});

  -- Storage tanks and flares
  way["man_made"="storage_tank"]({bbox});
  node["man_made"="storage_tank"]({bbox});
  way["man_made"="flare_stack"]({bbox});
  node["man_made"="flare_stack"]({bbox});

  -- Process units and infrastructure
  way["man_made"="processing_plant"]({bbox});
  node["man_made"="processing_plant"]({bbox});
  way["man_made"="petrochemical_plant"]({bbox});
  node["man_made"="petrochemical_plant"]({bbox});
);
out body;
>;
out skel qt;
"""

# Pipeline Saint-Laurent corridor query
SAINT_LAURENT_QUERY = """
[out:json][timeout:120];
(
  -- Pipelines and infrastructure
  way["man_made"="pipeline"]({bbox});
  node["man_made"="compressor_station"]({bbox});
  node["man_made"="pumping_station"]({bbox});
  node["pipeline"="substation"]({bbox});
  node["man_made"="storage_tank"]({bbox});
  node["man_made"="gasometer"]({bbox});
  node["man_made"="processing_plant"]({bbox});
  node["man_made"="lng_plant"]({bbox});
  node["man_made"="lng_tank"]({bbox});
  node["pipeline"="valve"]({bbox});
  node["man_made"="refinery"]({bbox});

  -- Industrial buildings and landuse
  way["industrial"]({bbox});
  way["landuse"="industrial"]({bbox});
  way["building"~"industrial|warehouse|factory|plant"]({bbox});
  node["building"~"industrial|warehouse|factory|plant"]({bbox});

  -- Storage tanks and flares
  way["man_made"="storage_tank"]({bbox});
  node["man_made"="storage_tank"]({bbox});
  way["man_made"="flare_stack"]({bbox});
  node["man_made"="flare_stack"]({bbox});

  -- Process units and infrastructure
  way["man_made"="processing_plant"]({bbox});
  node["man_made"="processing_plant"]({bbox});
  way["man_made"="petrochemical_plant"]({bbox});
  node["man_made"="petrochemical_plant"]({bbox});
);
out body;
>;
out skel qt;
"""

def fetch_osm_pipelines(refresh=False):
    """Fetch OSM pipeline data using tiled queries and save as GeoJSON."""
    output_file = 'data/gis/na_pipelines_osm.geojson'
    raw_dir = 'data/ref/na_raw/'

    # Skip if output exists and not refreshing
    if not refresh and os.path.exists(output_file):
        print(f"Skipping NA OSM fetch (exists)", file=sys.stderr)
        return None

    # Create raw directory if needed
    os.makedirs(raw_dir, exist_ok=True)

    all_features = []
    failed_tiles = []

    # Process each tile
    for bbox, tile_name in NA_TILES:
        query = QUERY_TEMPLATE.format(bbox=bbox)
        raw_file = os.path.join(raw_dir, f'na_pipelines_{tile_name}.geojson')

        # Skip if raw file exists and not refreshing
        if not refresh and os.path.exists(raw_file):
            print(f"Skipping tile {tile_name} (exists)", file=sys.stderr)
            try:
                with open(raw_file, 'r') as f:
                    tile_data = json.load(f)
                    all_features.extend(tile_data.get('features', []))
                continue
            except Exception as e:
                print(f"Error reading {raw_file}: {e}", file=sys.stderr)
                failed_tiles.append(tile_name)

        # Query Overpass
        try:
            data, endpoint = query_overpass(query)
            if data is None:
                print(f"Failed to fetch tile {tile_name}", file=sys.stderr)
                failed_tiles.append(tile_name)
                continue

            features = []
            for element in data.get('elements', []):
                if element.get('type') == 'way' and 'geometry' in element:
                    # Convert OSM way to GeoJSON LineString
                    coords = [(node['lon'], node['lat']) for node in element['nodes']]
                    if len(coords) >= 2:
                        feature = {
                            "type": "Feature",
                            "geometry": {
                                "type": "LineString",
                                "coordinates": coords
                            },
                            "properties": {
                                "osm_id": element.get('id'),
                                "osm_type": "way",
                                "operator": element.get('tags', {}).get('operator'),
                                "name": element.get('tags', {}).get('name'),
                                "diameter": element.get('tags', {}).get('diameter'),
                                "pressure": element.get('tags', {}).get('pressure'),
                                "start_date": element.get('tags', {}).get('start_date'),
                                "end_date": element.get('tags', {}).get('end_date'),
                                "ref": element.get('tags', {}).get('ref'),
                                "location": element.get('tags', {}).get('location'),
                                "substance": element.get('tags', {}).get('substance'),
                                "product": element.get('tags', {}).get('product'),
                                "usage": element.get('tags', {}).get('usage'),
                                "capacity": element.get('tags', {}).get('capacity'),
                                "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                                "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                                "source": "OpenStreetMap",
                                "license": "© OpenStreetMap contributors (ODbL)",
                                "tile": tile_name
                            }
                        }
                        features.append(feature)
                elif element.get('type') == 'node':
                    # Convert OSM node to GeoJSON Point
                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": "Point",
                            "coordinates": [element.get('lon'), element.get('lat')]
                        },
                        "properties": {
                            "osm_id": element.get('id'),
                            "osm_type": "node",
                            "operator": element.get('tags', {}).get('operator'),
                            "name": element.get('tags', {}).get('name'),
                            "start_date": element.get('tags', {}).get('start_date'),
                            "end_date": element.get('tags', {}).get('end_date'),
                            "ref": element.get('tags', {}).get('ref'),
                            "location": element.get('tags', {}).get('location'),
                            "substance": element.get('tags', {}).get('substance'),
                            "product": element.get('tags', {}).get('product'),
                            "man_made": element.get('tags', {}).get('man_made'),
                            "pipeline": element.get('tags', {}).get('pipeline'),
                            "capacity": element.get('tags', {}).get('capacity'),
                            "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                            "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                            "hp": element.get('tags', {}).get('hp'),
                            "hp_kW": element.get('tags', {}).get('hp_kW'),
                            "source": "OpenStreetMap",
                            "license": "© OpenStreetMap contributors (ODbL)",
                            "tile": tile_name
                        }
                    }
                    features.append(feature)

            # Save raw tile data
            tile_output = {
                "type": "FeatureCollection",
                "name": f"na_pipelines_{tile_name}",
                "source_url": endpoint or "unknown",
                "source": "OpenStreetMap natural gas, crude oil, and petroleum products transmission pipelines and midstream infrastructure",
                "license": "© OpenStreetMap contributors (ODbL)",
                "retrieved": datetime.now().strftime("%Y-%m-%d"),
                "features": features
            }

            with open(raw_file, 'w') as f:
                json.dump(tile_output, f, separators=(',', ':'))

            all_features.extend(features)
            print(f"Fetched {len(features)} features for tile {tile_name}", file=sys.stderr)

        except Exception as e:
            print(f"Error fetching tile {tile_name}: {e}", file=sys.stderr)
            failed_tiles.append(tile_name)

    # Stop if too many tiles failed
    if len(failed_tiles) >= 3:
        print(f"Failed to fetch {len(failed_tiles)} tiles: {', '.join(failed_tiles)}", file=sys.stderr)
        return None

    # Save merged output
    output = {
        "type": "FeatureCollection",
        "name": "na_pipelines_osm",
        "source_url": "http://127.0.0.1:12346/api/interpreter",
        "source": "OpenStreetMap natural gas, crude oil, and petroleum products transmission pipelines and midstream infrastructure",
        "license": "© OpenStreetMap contributors (ODbL)",
        "retrieved": datetime.now().strftime("%Y-%m-%d"),
        "features": all_features
    }

    os.makedirs('data/gis', exist_ok=True)
    with open(output_file, 'w') as f:
        json.dump(output, f, separators=(',', ':'))

    print(f"Saved {len(all_features)} OSM features to {output_file}", file=sys.stderr)
    if failed_tiles:
        print(f"Warning: {len(failed_tiles)} tiles failed: {', '.join(failed_tiles)}", file=sys.stderr)
    return output

def fetch_sarnia_hub(refresh=False):
    """Fetch high-detail Sarnia/Dawn/Chemical Valley OSM data for close-zoom rendering."""
    output_file = 'data/gis/sarnia_hub_osm.geojson'
    raw_file = 'data/ref/na_raw/sarnia_hub.geojson'

    # Skip if output exists and not refreshing
    if not refresh and os.path.exists(output_file):
        print(f"Skipping Sarnia hub fetch (exists)", file=sys.stderr)
        return None

    # Create raw directory if needed
    os.makedirs('data/ref/na_raw', exist_ok=True)

    # Query Overpass for Sarnia hub
    try:
        query = SARNIA_QUERY.format(bbox=SARNIA_BBOX)
        data, endpoint = query_overpass(query)
        if data is None:
            print(f"Failed to fetch Sarnia hub data", file=sys.stderr)
            return None

        features = []
        for element in data.get('elements', []):
            if element.get('type') == 'way' and 'geometry' in element:
                # Convert OSM way to GeoJSON LineString or Polygon
                coords = [(node['lon'], node['lat']) for node in element['nodes']]
                if len(coords) >= 2:
                    geom_type = 'LineString'
                    if element.get('tags', {}).get('area') == 'yes' or element.get('tags', {}).get('building'):
                        geom_type = 'Polygon'
                        if coords[0] != coords[-1]:
                            coords.append(coords[0])

                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": geom_type,
                            "coordinates": [coords] if geom_type == 'Polygon' else coords
                        },
                        "properties": {
                            "osm_id": element.get('id'),
                            "osm_type": "way",
                            "operator": element.get('tags', {}).get('operator'),
                            "name": element.get('tags', {}).get('name'),
                            "diameter": element.get('tags', {}).get('diameter'),
                            "pressure": element.get('tags', {}).get('pressure'),
                            "start_date": element.get('tags', {}).get('start_date'),
                            "end_date": element.get('tags', {}).get('end_date'),
                            "ref": element.get('tags', {}).get('ref'),
                            "location": element.get('tags', {}).get('location'),
                            "substance": element.get('tags', {}).get('substance'),
                            "product": element.get('tags', {}).get('product'),
                            "usage": element.get('tags', {}).get('usage'),
                            "capacity": element.get('tags', {}).get('capacity'),
                            "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                            "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                            "building": element.get('tags', {}).get('building'),
                            "industrial": element.get('tags', {}).get('industrial'),
                            "landuse": element.get('tags', {}).get('landuse'),
                            "man_made": element.get('tags', {}).get('man_made'),
                            "height": element.get('tags', {}).get('height'),
                            "source": "OpenStreetMap",
                            "license": "© OpenStreetMap contributors (ODbL)",
                            "hub": "sarnia"
                        }
                    }
                    features.append(feature)
            elif element.get('type') == 'node':
                # Convert OSM node to GeoJSON Point
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [element.get('lon'), element.get('lat')]
                    },
                    "properties": {
                        "osm_id": element.get('id'),
                        "osm_type": "node",
                        "operator": element.get('tags', {}).get('operator'),
                        "name": element.get('tags', {}).get('name'),
                        "start_date": element.get('tags', {}).get('start_date'),
                        "end_date": element.get('tags', {}).get('end_date'),
                        "ref": element.get('tags', {}).get('ref'),
                        "location": element.get('tags', {}).get('location'),
                        "substance": element.get('tags', {}).get('substance'),
                        "product": element.get('tags', {}).get('product'),
                        "man_made": element.get('tags', {}).get('man_made'),
                        "pipeline": element.get('tags', {}).get('pipeline'),
                        "capacity": element.get('tags', {}).get('capacity'),
                        "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                        "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                        "hp": element.get('tags', {}).get('hp'),
                        "hp_kW": element.get('tags', {}).get('hp_kW'),
                        "building": element.get('tags', {}).get('building'),
                        "industrial": element.get('tags', {}).get('industrial'),
                        "landuse": element.get('tags', {}).get('landuse'),
                        "height": element.get('tags', {}).get('height'),
                        "source": "OpenStreetMap",
                        "license": "© OpenStreetMap contributors (ODbL)",
                        "hub": "sarnia"
                    }
                }
                features.append(feature)

        # Save raw data
        raw_output = {
            "type": "FeatureCollection",
            "name": "sarnia_hub",
            "source_url": endpoint or "unknown",
            "source": "OpenStreetMap Sarnia/Dawn/Chemical Valley high-detail extract",
            "license": "© OpenStreetMap contributors (ODbL)",
            "retrieved": datetime.now().strftime("%Y-%m-%d"),
            "features": features
        }

        with open(raw_file, 'w') as f:
            json.dump(raw_output, f, separators=(',', ':'))

        # Save final output
        output = {
            "type": "FeatureCollection",
            "name": "sarnia_hub_osm",
            "source_url": "http://127.0.0.1:12346/api/interpreter",
            "source": "OpenStreetMap Sarnia/Dawn/Chemical Valley high-detail extract",
            "license": "© OpenStreetMap contributors (ODbL)",
            "retrieved": datetime.now().strftime("%Y-%m-%d"),
            "features": features
        }

        os.makedirs('data/gis', exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(output, f, separators=(',', ':'))

        print(f"Saved {len(features)} Sarnia hub features to {output_file}", file=sys.stderr)
        return output

    except Exception as e:
        print(f"Error fetching Sarnia hub: {e}", file=sys.stderr)
        return None

def fetch_montreal_hub(refresh=False):
    """Fetch high-detail Montreal hub OSM data for close-zoom rendering."""
    output_file = 'data/gis/montreal_hub_osm.geojson'
    raw_file = 'data/ref/na_raw/montreal_hub.geojson'

    # Skip if output exists and not refreshing
    if not refresh and os.path.exists(output_file):
        print(f"Skipping Montreal hub fetch (exists)", file=sys.stderr)
        return None

    # Create raw directory if needed
    os.makedirs('data/ref/na_raw', exist_ok=True)

    # Query Overpass for Montreal hub
    try:
        query = MONTREAL_QUERY.format(bbox=MONTREAL_BBOX)
        data, endpoint = query_overpass(query)
        if data is None:
            print(f"Failed to fetch Montreal hub data", file=sys.stderr)
            return None

        features = []
        for element in data.get('elements', []):
            if element.get('type') == 'way' and 'geometry' in element:
                # Convert OSM way to GeoJSON LineString or Polygon
                coords = [(node['lon'], node['lat']) for node in element['nodes']]
                if len(coords) >= 2:
                    geom_type = 'LineString'
                    if element.get('tags', {}).get('area') == 'yes' or element.get('tags', {}).get('building'):
                        geom_type = 'Polygon'
                        if coords[0] != coords[-1]:
                            coords.append(coords[0])

                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": geom_type,
                            "coordinates": [coords] if geom_type == 'Polygon' else coords
                        },
                        "properties": {
                            "osm_id": element.get('id'),
                            "osm_type": "way",
                            "operator": element.get('tags', {}).get('operator'),
                            "name": element.get('tags', {}).get('name'),
                            "diameter": element.get('tags', {}).get('diameter'),
                            "pressure": element.get('tags', {}).get('pressure'),
                            "start_date": element.get('tags', {}).get('start_date'),
                            "end_date": element.get('tags', {}).get('end_date'),
                            "ref": element.get('tags', {}).get('ref'),
                            "location": element.get('tags', {}).get('location'),
                            "substance": element.get('tags', {}).get('substance'),
                            "product": element.get('tags', {}).get('product'),
                            "usage": element.get('tags', {}).get('usage'),
                            "capacity": element.get('tags', {}).get('capacity'),
                            "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                            "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                            "building": element.get('tags', {}).get('building'),
                            "industrial": element.get('tags', {}).get('industrial'),
                            "landuse": element.get('tags', {}).get('landuse'),
                            "man_made": element.get('tags', {}).get('man_made'),
                            "height": element.get('tags', {}).get('height'),
                            "source": "OpenStreetMap",
                            "license": "© OpenStreetMap contributors (ODbL)",
                            "hub": "montreal"
                        }
                    }
                    features.append(feature)
            elif element.get('type') == 'node':
                # Convert OSM node to GeoJSON Point
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [element.get('lon'), element.get('lat')]
                    },
                    "properties": {
                        "osm_id": element.get('id'),
                        "osm_type": "node",
                        "operator": element.get('tags', {}).get('operator'),
                        "name": element.get('tags', {}).get('name'),
                        "start_date": element.get('tags', {}).get('start_date'),
                        "end_date": element.get('tags', {}).get('end_date'),
                        "ref": element.get('tags', {}).get('ref'),
                        "location": element.get('tags', {}).get('location'),
                        "substance": element.get('tags', {}).get('substance'),
                        "product": element.get('tags', {}).get('product'),
                        "man_made": element.get('tags', {}).get('man_made'),
                        "pipeline": element.get('tags', {}).get('pipeline'),
                        "capacity": element.get('tags', {}).get('capacity'),
                        "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                        "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                        "hp": element.get('tags', {}).get('hp'),
                        "hp_kW": element.get('tags', {}).get('hp_kW'),
                        "building": element.get('tags', {}).get('building'),
                        "industrial": element.get('tags', {}).get('industrial'),
                        "landuse": element.get('tags', {}).get('landuse'),
                        "height": element.get('tags', {}).get('height'),
                        "source": "OpenStreetMap",
                        "license": "© OpenStreetMap contributors (ODbL)",
                        "hub": "montreal"
                    }
                }
                features.append(feature)

        # Save raw data
        raw_output = {
            "type": "FeatureCollection",
            "name": "montreal_hub",
            "source_url": endpoint or "unknown",
            "source": "OpenStreetMap Montreal hub high-detail extract",
            "license": "© OpenStreetMap contributors (ODbL)",
            "retrieved": datetime.now().strftime("%Y-%m-%d"),
            "features": features
        }

        with open(raw_file, 'w') as f:
            json.dump(raw_output, f, separators=(',', ':'))

        # Save final output
        output = {
            "type": "FeatureCollection",
            "name": "montreal_hub_osm",
            "source_url": "http://127.0.0.1:12346/api/interpreter",
            "source": "OpenStreetMap Montreal hub high-detail extract",
            "license": "© OpenStreetMap contributors (ODbL)",
            "retrieved": datetime.now().strftime("%Y-%m-%d"),
            "features": features
        }

        os.makedirs('data/gis', exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(output, f, separators=(',', ':'))

        print(f"Saved {len(features)} Montreal hub features to {output_file}", file=sys.stderr)
        return output

    except Exception as e:
        print(f"Error fetching Montreal hub: {e}", file=sys.stderr)
        return None

def fetch_saint_laurent(refresh=False):
    """Fetch Pipeline Saint-Laurent corridor OSM data."""
    output_file = 'data/gis/saint_laurent_osm.geojson'
    raw_file = 'data/ref/na_raw/saint_laurent.geojson'

    # Skip if output exists and not refreshing
    if not refresh and os.path.exists(output_file):
        print(f"Skipping Saint-Laurent fetch (exists)", file=sys.stderr)
        return None

    # Create raw directory if needed
    os.makedirs('data/ref/na_raw', exist_ok=True)

    # Query Overpass for Saint-Laurent corridor
    try:
        query = SAINT_LAURENT_QUERY.format(bbox=SAINT_LAURENT_BBOX)
        data, endpoint = query_overpass(query)
        if data is None:
            print(f"Failed to fetch Saint-Laurent corridor data", file=sys.stderr)
            return None

        features = []
        for element in data.get('elements', []):
            if element.get('type') == 'way' and 'geometry' in element:
                # Convert OSM way to GeoJSON LineString or Polygon
                coords = [(node['lon'], node['lat']) for node in element['nodes']]
                if len(coords) >= 2:
                    geom_type = 'LineString'
                    if element.get('tags', {}).get('area') == 'yes' or element.get('tags', {}).get('building'):
                        geom_type = 'Polygon'
                        if coords[0] != coords[-1]:
                            coords.append(coords[0])

                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": geom_type,
                            "coordinates": [coords] if geom_type == 'Polygon' else coords
                        },
                        "properties": {
                            "osm_id": element.get('id'),
                            "osm_type": "way",
                            "operator": element.get('tags', {}).get('operator'),
                            "name": element.get('tags', {}).get('name'),
                            "diameter": element.get('tags', {}).get('diameter'),
                            "pressure": element.get('tags', {}).get('pressure'),
                            "start_date": element.get('tags', {}).get('start_date'),
                            "end_date": element.get('tags', {}).get('end_date'),
                            "ref": element.get('tags', {}).get('ref'),
                            "location": element.get('tags', {}).get('location'),
                            "substance": element.get('tags', {}).get('substance'),
                            "product": element.get('tags', {}).get('product'),
                            "usage": element.get('tags', {}).get('usage'),
                            "capacity": element.get('tags', {}).get('capacity'),
                            "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                            "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                            "building": element.get('tags', {}).get('building'),
                            "industrial": element.get('tags', {}).get('industrial'),
                            "landuse": element.get('tags', {}).get('landuse'),
                            "man_made": element.get('tags', {}).get('man_made'),
                            "height": element.get('tags', {}).get('height'),
                            "source": "OpenStreetMap",
                            "license": "© OpenStreetMap contributors (ODbL)",
                            "corridor": "saint_laurent"
                        }
                    }
                    features.append(feature)
            elif element.get('type') == 'node':
                # Convert OSM node to GeoJSON Point
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [element.get('lon'), element.get('lat')]
                    },
                    "properties": {
                        "osm_id": element.get('id'),
                        "osm_type": "node",
                        "operator": element.get('tags', {}).get('operator'),
                        "name": element.get('tags', {}).get('name'),
                        "start_date": element.get('tags', {}).get('start_date'),
                        "end_date": element.get('tags', {}).get('end_date'),
                        "ref": element.get('tags', {}).get('ref'),
                        "location": element.get('tags', {}).get('location'),
                        "substance": element.get('tags', {}).get('substance'),
                        "product": element.get('tags', {}).get('product'),
                        "man_made": element.get('tags', {}).get('man_made'),
                        "pipeline": element.get('tags', {}).get('pipeline'),
                        "capacity": element.get('tags', {}).get('capacity'),
                        "capacity_bbl": element.get('tags', {}).get('capacity_bbl'),
                        "capacity_m3": element.get('tags', {}).get('capacity_m3'),
                        "hp": element.get('tags', {}).get('hp'),
                        "hp_kW": element.get('tags', {}).get('hp_kW'),
                        "building": element.get('tags', {}).get('building'),
                        "industrial": element.get('tags', {}).get('industrial'),
                        "landuse": element.get('tags', {}).get('landuse'),
                        "height": element.get('tags', {}).get('height'),
                        "source": "OpenStreetMap",
                        "license": "© OpenStreetMap contributors (ODbL)",
                        "corridor": "saint_laurent"
                    }
                }
                features.append(feature)

        # Save raw data
        raw_output = {
            "type": "FeatureCollection",
            "name": "saint_laurent",
            "source_url": endpoint or "unknown",
            "source": "OpenStreetMap Pipeline Saint-Laurent corridor extract",
            "license": "© OpenStreetMap contributors (ODbL)",
            "retrieved": datetime.now().strftime("%Y-%m-%d"),
            "features": features
        }

        with open(raw_file, 'w') as f:
            json.dump(raw_output, f, separators=(',', ':'))

        # Save final output
        output = {
            "type": "FeatureCollection",
            "name": "saint_laurent_osm",
            "source_url": "http://127.0.0.1:12346/api/interpreter",
            "source": "OpenStreetMap Pipeline Saint-Laurent corridor extract",
            "license": "© OpenStreetMap contributors (ODbL)",
            "retrieved": datetime.now().strftime("%Y-%m-%d"),
            "features": features
        }

        os.makedirs('data/gis', exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(output, f, separators=(',', ':'))

        print(f"Saved {len(features)} Saint-Laurent corridor features to {output_file}", file=sys.stderr)
        return output

    except Exception as e:
        print(f"Error fetching Saint-Laurent corridor: {e}", file=sys.stderr)
        return None

VALVE_OUTPUT = 'data/gis/na_valve_sites_osm.geojson'
VALVE_TAGS = ('valve', 'location', 'diameter', 'operator', 'manufacturer', 'ref', 'start_date', 'turn_to_close', 'name', 'substance')

VALVE_QUERY_TEMPLATE = """
[out:json][timeout:120];
node["pipeline"="valve"]({bbox});
out body;
"""

def valve_feature(element):
    """Return a GeoJSON Feature for a pipeline=valve node, or None if not a valve."""
    if element.get('type') != 'node':
        return None
    tags = element.get('tags') or {}
    if tags.get('pipeline') != 'valve':
        return None
    lon = element.get('lon')
    lat = element.get('lat')
    if lon is None or lat is None:
        return None

    props = {tag: tags.get(tag) for tag in VALVE_TAGS}
    props.update({
        'osm_id': element.get('id'),
        'osm_type': 'node',
        'url': 'https://www.openstreetmap.org/node/' + str(element.get('id')),
        'source': 'OpenStreetMap',
        'license': '© OpenStreetMap contributors (ODbL)'
    })

    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": props
    }

def fetch_valve_sites(refresh=False):
    """Fetch OSM pipeline=valve nodes using tiled queries and save as GeoJSON."""
    # Skip if output exists and not refreshing
    if not refresh and os.path.exists(VALVE_OUTPUT):
        print(f"Skipping valve sites fetch (exists)", file=sys.stderr)
        return None

    failed_tiles = []
    features = []
    last_endpoint = "unknown"

    # Process each tile
    for bbox, tile_name in NA_TILES:
        query = VALVE_QUERY_TEMPLATE.format(bbox=bbox)
        try:
            data, endpoint = query_overpass(query)
            last_endpoint = endpoint or last_endpoint
            if data is None:
                print(f"Failed to fetch tile {tile_name}", file=sys.stderr)
                failed_tiles.append(tile_name)
                continue

            for element in data.get('elements', []):
                feat = valve_feature(element)
                if feat is not None:
                    features.append(feat)

        except Exception as e:
            print(f"Error fetching tile {tile_name}: {e}", file=sys.stderr)
            failed_tiles.append(tile_name)

    # Deduplicate by osm_id
    seen = set()
    deduped = []
    for f in features:
        osm_id = f["properties"].get("osm_id")
        if osm_id is not None and osm_id not in seen:
            seen.add(osm_id)
            deduped.append(f)
    features = deduped

    # Save output
    output = {
        "type": "FeatureCollection",
        "name": "na_valve_sites_osm",
        "source_url": last_endpoint,
        "source": "OpenStreetMap pipeline=valve nodes only",
        "license": "© OpenStreetMap contributors (ODbL)",
        "retrieved": datetime.now().strftime("%Y-%m-%d"),
        "note": "Only points already tagged pipeline=valve in OSM; none inferred, interpolated or spaced; sparse regions stay sparse",
        "failed_tiles": failed_tiles,
        "features": features
    }

    os.makedirs('data/gis', exist_ok=True)
    with open(VALVE_OUTPUT, 'w') as f:
        json.dump(output, f, separators=(',', ':'))

    print(f"Saved {len(features)} valve site features to {VALVE_OUTPUT}", file=sys.stderr)
    return output

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Fetch North American OSM pipeline data")
    parser.add_argument("--refresh", action="store_true", help="Refresh existing files")
    parser.add_argument("--sarnia", action="store_true", help="Fetch Sarnia/Dawn/Chemical Valley hub data")
    parser.add_argument("--montreal", action="store_true", help="Fetch Montreal hub data")
    parser.add_argument("--saint-laurent", action="store_true", help="Fetch Pipeline Saint-Laurent corridor data")
    parser.add_argument("--valves", action="store_true", help="Fetch public OSM pipeline=valve sites")
    args = parser.parse_args()

    if args.sarnia:
        fetch_sarnia_hub(refresh=args.refresh)
    elif args.montreal:
        fetch_montreal_hub(refresh=args.refresh)
    elif args.saint_laurent:
        fetch_saint_laurent(refresh=args.refresh)
    elif args.valves:
        fetch_valve_sites(refresh=args.refresh)
    else:
        fetch_osm_pipelines(refresh=args.refresh)
