import requests
import json
from datetime import datetime
import os
import argparse

# NACEI API endpoint
NACEI_API = "https://api.nacei.ca/api/v1/terminals"

# Output file paths
OUTPUT_DIR = "data/gis"
NACEI_FILE = os.path.join(OUTPUT_DIR, "nacei.geojson")

# User-Agent for requests
USER_AGENT = "swo-pipelines/0.6 (personal research)"

def get(url, params, tries=5):
    """Fetch data with retries and proper headers."""
    headers = {"User-Agent": USER_AGENT}
    for _ in range(tries):
        try:
            response = requests.get(url, params=params, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Request failed: {e}")
            continue
    return None

class Reg:
    """Registry for NACEI data with GeoJSON output support."""
    def __init__(self):
        self.t = {}  # id -> (lon, lat, type, status, operator, name)
        self.s = {}  # id -> status
        self.o = {"": 0}  # operator -> count
        self.rec = []  # list of ids
        self.names = []  # list of names
        self.features = []  # GeoJSON features

    def add(self, lon, lat, id_, typ, st, op, name=None):
        """Add a terminal to the registry and create GeoJSON feature."""
        self.t[id_] = (lon, lat, typ, st, op, name)
        self.s[id_] = st
        self.o[op] += 1
        self.rec.append(id_)
        self.names.append(name)

        # Create GeoJSON feature
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [lon, lat]
            },
            "properties": {
                "id": id_,
                "type": typ,
                "status": st,
                "operator": op,
                "name": name,
                "source_url": NACEI_API,
                "license": "Open Government Licence - Canada",
                "retrieved": datetime.now().strftime("%Y-%m-%d")
            }
        }
        self.features.append(feature)

    def to_geojson(self):
        """Convert registry to GeoJSON FeatureCollection."""
        return {
            "type": "FeatureCollection",
            "name": "nacei_terminals",
            "source_url": NACEI_API,
            "source": "National Energy Board / Canada Energy Regulator pipeline terminals and facilities",
            "license": "Open Government Licence - Canada",
            "retrieved": datetime.now().strftime("%Y-%m-%d"),
            "features": self.features
        }

def fetch_nacei_data(refresh=False):
    """Fetch NACEI data and write to GeoJSON file.

    Args:
        refresh: If False, skip download if output file exists
    """
    # Skip if output exists and not refreshing
    if not refresh and os.path.exists(NACEI_FILE):
        print(f"Skipping NACEI fetch (exists): {NACEI_FILE}")
        return

    params = {"limit": 1000}
    data = get(NACEI_API, params)
    if data:
        reg = Reg()
        for item in data:
            lon = item.get("longitude")
            lat = item.get("latitude")
            id_ = item.get("id")
            typ = item.get("type")
            st = item.get("status")
            op = item.get("operator")
            name = item.get("name")
            reg.add(lon, lat, id_, typ, st, op, name)

        # Write GeoJSON file
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(NACEI_FILE, "w") as f:
            json.dump(reg.to_geojson(), f, separators=(",", ":"))
        print(f"Wrote {len(reg.features)} NACEI features to {NACEI_FILE}")
        return reg
    return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch NACEI pipeline terminals data")
    parser.add_argument("--refresh", action="store_true", help="Refresh existing files")
    args = parser.parse_args()

    fetch_nacei_data(args.refresh)
