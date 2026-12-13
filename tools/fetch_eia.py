"""Download EIA pipeline layers (DOE/NETL-hosted EIA_pipeline_data FeatureServer) to GeoJSON at full resolution, with optional LOD simplification."""
import json, urllib.request, urllib.parse, sys, os, argparse
from datetime import datetime

BASE = "https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer"
LAYERS = {0: "us_hgl", 1: "us_products", 2: "us_crude", 3: "us_natgas"}
CO2_BASE = "https://arcgis.netl.doe.gov/server/rest/services/Hosted/Co2_Transportation_Pipeline_wma84/FeatureServer"
CO2_LID = 0
CO2_NAME = "us_co2"

def fetch_layer(base, lid, name, lod=False):
    """Fetch a single EIA layer at full resolution, optionally create LOD version."""
    out_file = f"data/gis/{name}.geojson"
    lod_file = f"data/gis/{name}_lod.geojson" if lod else None

    # Skip if output exists and not refreshing
    if not args.refresh and os.path.exists(out_file):
        print(f"Skipping {name} (exists)", file=sys.stderr)
        return

    feats, off = [], 0
    error_log = f"data/logs/{name}_errors.log"
    os.makedirs("data/logs", exist_ok=True)

    while True:
        # Full resolution: no maxAllowableOffset, higher precision
        q = dict(
            where="1=1",
            outFields="*",
            outSR=4326,
            f="geojson",
            resultOffset=off,
            resultRecordCount=2000,
            geometryPrecision=6  # Higher precision for full resolution
        )
        url = f"{base}/{lid}/query?" + urllib.parse.urlencode(q)
        try:
            d = json.load(urllib.request.urlopen(url, timeout=120))
            fs = d.get("features", [])
            feats += [f for f in fs if f.get("geometry")]
            off += len(fs)
            print(f"{name} fetched {off} features", file=sys.stderr)
            if len(fs) < 2000:
                break
        except Exception as e:
            error_msg = f"Error fetching {name}: {e}"
            print(error_msg, file=sys.stderr)
            with open(error_log, "a") as f:
                f.write(f"{datetime.now().isoformat()} - {error_msg}\n")
            if feats:  # Keep partial results if available
                break
            raise

    # Write full resolution file
    meta = {
        "type": "FeatureCollection",
        "name": name,
        "source_url": f"{base}/{lid}",
        "source": f"U.S. EIA pipeline layers, hosted by DOE/NETL; see https://www.eia.gov/maps/layer_info-m.php",
        "license": "U.S. Government public domain",
        "retrieved": datetime.now().strftime("%Y-%m-%d"),
        "features": feats,
        "product_class": "crude" if name == "us_crude" else "products" if name == "us_products" else "gas" if name in ["us_hgl", "us_natgas"] else None
    }
    json.dump(meta, open(out_file, "w"), separators=(",", ":"))

    # Write LOD version if requested
    if lod_file:
        lod_feats = []
        for f in feats:
            if f.get("geometry", {}).get("type") == "LineString":
                coords = f["geometry"]["coordinates"]
                # Simplify by reducing precision for display
                simplified = [[round(c[0], 4), round(c[1], 4)] for c in coords]
                f = dict(f)  # Make a copy
                f["geometry"] = {"type": "LineString", "coordinates": simplified}
                lod_feats.append(f)
            else:
                lod_feats.append(f)

        lod_meta = dict(meta)
        lod_meta["name"] = f"{name}_lod"
        lod_meta["features"] = lod_feats
        json.dump(lod_meta, open(lod_file, "w"), separators=(",", ":"))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch EIA pipeline layers")
    parser.add_argument("--refresh", action="store_true", help="Refresh existing files")
    parser.add_argument("--lod", action="store_true", help="Generate LOD versions")
    args = parser.parse_args()

    # Fetch all layers
    for lid, name in LAYERS.items():
        fetch_layer(BASE, lid, name, args.lod)

    # Fetch CO2 layer
    fetch_layer(CO2_BASE, CO2_LID, CO2_NAME, args.lod)
