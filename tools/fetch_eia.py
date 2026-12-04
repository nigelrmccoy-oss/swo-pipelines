"""Download EIA pipeline layers (DOE/NETL-hosted EIA_pipeline_data FeatureServer) to GeoJSON, simplified, with source URL recorded."""
import json, urllib.request, urllib.parse, sys
from datetime import datetime

BASE = "https://arcgis.netl.doe.gov/server/rest/services/Hosted/EIA_pipeline_data/FeatureServer"
LAYERS = {0: "us_hgl", 1: "us_products", 2: "us_crude", 3: "us_natgas"}

for lid, name in LAYERS.items():
    feats, off = [], 0
    while True:
        q = dict(where="1=1", outFields="*", outSR=4326, f="geojson", resultOffset=off, resultRecordCount=2000, maxAllowableOffset=0.003, geometryPrecision=4)
        url = f"{BASE}/{lid}/query?" + urllib.parse.urlencode(q)
        d = json.load(urllib.request.urlopen(url, timeout=120)); fs = d.get("features", [])
        feats += [f for f in fs if f.get("geometry")]; off += len(fs)
        print(name, off, file=sys.stderr)
        if len(fs) < 2000: break

    json.dump({
        "type": "FeatureCollection",
        "name": name,
        "source_url": f"{BASE}/{lid}",
        "source": "U.S. EIA pipeline layers, hosted by DOE/NETL (EIA_pipeline_data FeatureServer); see https://www.eia.gov/maps/layer_info-m.php",
        "license": "U.S. Government public domain",
        "retrieved": datetime.now().strftime("%Y-%m-%d"),
        "features": feats
    }, open(f"data/gis/{name}.geojson", "w"), separators=(",", ":"))

# Fetch CO2 layer
CO2_BASE = "https://arcgis.netl.doe.gov/server/rest/services/Hosted/Co2_Transportation_Pipeline_wma84/FeatureServer"
CO2_LID = 0
CO2_NAME = "us_co2"
CO2_FEATS, CO2_OFF = [], 0
while True:
    q = dict(where="1=1", outFields="*", outSR=4326, f="geojson", resultOffset=CO2_OFF, resultRecordCount=2000, maxAllowableOffset=0.003, geometryPrecision=4)
    url = f"{CO2_BASE}/{CO2_LID}/query?" + urllib.parse.urlencode(q)
    d = json.load(urllib.request.urlopen(url, timeout=120)); fs = d.get("features", [])
    CO2_FEATS += [f for f in fs if f.get("geometry")]; CO2_OFF += len(fs)
    print(CO2_NAME, CO2_OFF, file=sys.stderr)
    if len(fs) < 2000: break

json.dump({
    "type": "FeatureCollection",
    "name": CO2_NAME,
    "source_url": f"{CO2_BASE}/{CO2_LID}",
    "source": "U.S. CO2 pipeline layers, hosted by DOE/NETL (Co2_Transportation_Pipeline_wma84 FeatureServer); see https://www.phmsa.dot.gov/npms-data-public/active-co2-pipelines-npms",
    "license": "U.S. Government public domain",
    "retrieved": datetime.now().strftime("%Y-%m-%d"),
    "features": CO2_FEATS
}, open(f"data/gis/{CO2_NAME}.geojson", "w"), separators=(",", ":"))
