"""Fetch North American natural gas transmission pipelines from OSM."""
import json, urllib.request, urllib.parse, sys, os
from datetime import datetime

# Overpass endpoint - prefer local if available
OVERPASS_URL = os.environ.get('OVERPASS_URL', 'http://127.0.0.1:12346/api/interpreter')

# Bounding box for North America (Canada, US, Mexico)
NA_BBOX = "15,-130,75,-50"  # min_lat,min_lon,max_lat,max_lon

# Query for natural gas transmission pipelines and midstream infrastructure
QUERY = f"""
[out:json][timeout:120];
(
  way["man_made"="pipeline"]["usage"="transmission"]["substance"~"gas|natural_gas"]({NA_BBOX});
  way["man_made"="pipeline"]["substance"~"gas|natural_gas"]({NA_BBOX});
  node["man_made"="compressor_station"]({NA_BBOX});
  node["man_made"="pumping_station"]({NA_BBOX});
  node["pipeline"="substation"]({NA_BBOX});
  node["man_made"="storage_tank"]({NA_BBOX});
  node["man_made"="gasometer"]({NA_BBOX});
  node["man_made"="processing_plant"]({NA_BBOX});
  node["man_made"="lng_plant"]({NA_BBOX});
  node["man_made"="lng_tank"]({NA_BBOX});
);
out body;
>;
out skel qt;
"""

def fetch_osm_pipelines():
    """Fetch OSM pipeline data and save as GeoJSON."""
    url = f"{OVERPASS_URL}?data=" + urllib.parse.quote(QUERY)
    print(f"Fetching OSM pipelines from {url}", file=sys.stderr)

    try:
        response = urllib.request.urlopen(url, timeout=180)
        data = json.load(response)
    except Exception as e:
        print(f"Error fetching OSM data: {e}", file=sys.stderr)
        return None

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
                        "ref": element.get('tags', {}).get('ref'),
                        "location": element.get('tags', {}).get('location'),
                        "substance": element.get('tags', {}).get('substance'),
                        "usage": element.get('tags', {}).get('usage'),
                        "source": "OpenStreetMap",
                        "license": "© OpenStreetMap contributors (ODbL)"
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
                    "ref": element.get('tags', {}).get('ref'),
                    "location": element.get('tags', {}).get('location'),
                    "substance": element.get('tags', {}).get('substance'),
                    "man_made": element.get('tags', {}).get('man_made'),
                    "pipeline": element.get('tags', {}).get('pipeline'),
                    "capacity": element.get('tags', {}).get('capacity'),
                    "hp": element.get('tags', {}).get('hp'),
                    "hp_kW": element.get('tags', {}).get('hp_kW'),
                    "source": "OpenStreetMap",
                    "license": "© OpenStreetMap contributors (ODbL)"
                }
            }
            features.append(feature)

    # Save to file
    output = {
        "type": "FeatureCollection",
        "name": "na_natgas_osm",
        "source_url": OVERPASS_URL,
        "source": "OpenStreetMap natural gas transmission pipelines and midstream infrastructure",
        "license": "© OpenStreetMap contributors (ODbL)",
        "retrieved": datetime.now().strftime("%Y-%m-%d"),
        "features": features
    }

    os.makedirs('data/gis', exist_ok=True)
    with open('data/gis/na_natgas_osm.geojson', 'w') as f:
        json.dump(output, f, separators=(',', ':'))

    print(f"Saved {len(features)} OSM features to data/gis/na_natgas_osm.geojson", file=sys.stderr)
    return output

if __name__ == '__main__':
    fetch_osm_pipelines()
