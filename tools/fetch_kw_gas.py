"""Fetch Kitchener-Waterloo gas infrastructure from OSM."""
import json
import os
import sys
from tools.overpass import query_overpass

# Kitchener-Waterloo bbox (43.30,-80.75,43.65,-80.20)
BW = "43.30,-80.75,43.65,-80.20"

def fetch_kw_gas():
    """Query OSM for gas infrastructure in KW region."""
    query = f"""
    [out:json][timeout:240];
    (
      nwr["man_made"="pipeline"]["substance"="gas"]({BW});
      nwr["pipeline"="substation"]({BW});
      nwr["pipeline"="valve"]({BW});
      nwr["pipeline"="marker"]({BW});
      nwr["amenity"="compressed_air"]({BW});
      nwr["man_made"="gas_regulator"]({BW});
      nwr["man_made"="gas_gate"]({BW});
      nwr["utility"="gas"]({BW});
    );
    out tags center;
    """

    try:
        # Query Overpass API with error handling
        data, endpoint = query_overpass(query)

        if data is None:
            print("Error: Failed to fetch data from Overpass API", file=sys.stderr)
            sys.exit(1)

        # Convert to GeoJSON FeatureCollection
        features = []
        for element in data.get("elements", []):
            if "lat" not in element or "lon" not in element:
                continue

            props = {
                "osm_id": element.get("id"),
                "name": element.get("tags", {}).get("name"),
                "operator": element.get("tags", {}).get("operator"),
                "kind": element.get("tags", {}).get("man_made") or element.get("tags", {}).get("pipeline"),
                "source_url": endpoint,
                "license": "ODbL 1.0 (c) OpenStreetMap contributors"
            }

            features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [element["lon"], element["lat"]]
                },
                "properties": props
            })

        # Save to file
        os.makedirs("data", exist_ok=True)
        output_path = "data/kw_gas.json"
        with open(output_path, "w") as f:
            json.dump({
                "type": "FeatureCollection",
                "features": features
            }, f, indent=2)

        print(f"Saved {len(features)} features to {output_path}")
        return len(features)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    fetch_kw_gas()
