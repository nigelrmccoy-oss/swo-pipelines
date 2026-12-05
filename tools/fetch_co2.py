"""Download CO2 pipeline layers from the specified URL to GeoJSON, simplified, with source URL recorded."""
import json, urllib.request, urllib.parse, sys
from datetime import datetime

BASE = "https://arcgis.netl.doe.gov/server/rest/services/Hosted/Co2_Transportation_Pipeline_wma84/FeatureServer"
LID = 0
NAME = "us_co2"

q = dict(where="1=1", outFields="*", outSR=4326, f="geojson", resultOffset=0, resultRecordCount=2000, maxAllowableOffset=0.003, geometryPrecision=4)
url = f"{BASE}/{LID}/query?" + urllib.parse.urlencode(q)
d = json.load(urllib.request.urlopen(url, timeout=120)); fs = d.get("features", [])

json.dump({
    "type": "FeatureCollection",
    "name": NAME,
    "source_url": f"{BASE}/{LID}",
    "source": "U.S. CO2 pipeline layers, hosted by DOE/NETL (Co2_Transportation_Pipeline_wma84 FeatureServer); see https://www.phmsa.dot.gov/npms-data-public/active-co2-pipelines-npms",
    "license": "U.S. Government public domain",
    "retrieved": datetime.now().strftime("%Y-%m-%d"),
    "features": fs
}, open(f"data/gis/{NAME}.geojson", "w"), separators=(",", ":"))
