#!/usr/bin/env python3
"""
Fetch operating refinery data from EIA, HIFLD, NACEI, and OSM sources.
Outputs GeoJSON with merged attributes and conflict tracking.
"""

import csv
import json
import os
import sys
import time
from datetime import datetime
from typing import Dict, List, Optional, Any

import requests
from bs4 import BeautifulSoup

# Constants
DATA_DIR = "data/ref"
EIA_URL = "https://www.eia.gov/petroleum/refinerycapacity/"
HIFLD_URL = "https://hifld-geoplatform.opendata.arcgis.com/datasets/hifld-petroleum-refineries"
NACEI_URL = "https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/10"
OSM_TIMEOUT = 300

class Refineries:
    """Registry for refinery data with conflict tracking."""

    def __init__(self):
        self.refineries = {}  # key: (name, location) tuple
        self.sources = []
        self.past_refineries = {}  # key: (name, location) tuple for past/refineries

    def add_from_eia(self, row: Dict[str, Any]) -> None:
        """Add refinery from EIA data."""
        key = (row.get("Plant Name"), row.get("State"))
        if key not in self.refineries:
            self.refineries[key] = {
                "name": row.get("Plant Name"),
                "operator": row.get("Operator Name"),
                "location": row.get("State"),
                "country": "US",
                "type": "refinery",
                "status": "operating",
                "sources": [],
                "conflicts": [],
                "capacities": {},
                "geometry": None,
            }
        ref = self.refineries[key]
        ref["sources"].append({"source": "EIA", "url": EIA_URL, "date": "2026-01-01"})
        ref["capacities"]["atmospheric"] = {
            "value": row.get("Atmospheric Crude Oil Distillation Capacity (barrels per calendar day)"),
            "unit": "bbl/cd",
        }

    def add_past_from_eia(self, row: Dict[str, Any]) -> None:
        """Add past refinery from EIA Table 13 (closed plants)."""
        key = (row.get("Plant Name"), row.get("State"))
        if key not in self.past_refineries:
            self.past_refineries[key] = {
                "name": row.get("Plant Name"),
                "operator": row.get("Operator Name"),
                "location": row.get("State"),
                "country": "US",
                "type": "refinery",
                "status": "closed",
                "sources": [],
                "conflicts": [],
                "capacities": {},
                "geometry": None,
                "closure_year": row.get("Shutdown Date"),
                "date_last_operation": row.get("Date of Last Operation"),
                "current_site_use": "unknown - no public use found",
                "footnote": row.get("Footnote"),
            }
        ref = self.past_refineries[key]
        ref["sources"].append({"source": "EIA Table 13", "url": "https://www.eia.gov/petroleum/refinerycapacity/table13.pdf", "date": "2026-01-01"})
        ref["capacities"]["atmospheric"] = {
            "value": row.get("Atmospheric Crude Oil Distillation Capacity (barrels per calendar day)"),
            "unit": "bbl/cd",
        }

    def add_from_eia(self, row: Dict[str, Any]) -> None:
        """Add refinery from EIA data."""
        key = (row.get("Plant Name"), row.get("State"))
        if key not in self.refineries:
            self.refineries[key] = {
                "name": row.get("Plant Name"),
                "operator": row.get("Operator Name"),
                "location": row.get("State"),
                "country": "US",
                "type": "refinery",
                "status": "operating",
                "sources": [],
                "conflicts": [],
                "capacities": {},
                "geometry": None,
            }
        ref = self.refineries[key]
        ref["sources"].append({"source": "EIA", "url": EIA_URL, "date": "2026-01-01"})
        ref["capacities"]["atmospheric"] = {
            "value": row.get("Atmospheric Crude Oil Distillation Capacity (barrels per calendar day)"),
            "unit": "bbl/cd",
        }

    def add_from_hifld(self, feature: Dict[str, Any]) -> None:
        """Add refinery from HIFLD data."""
        name = feature.get("NAME", "")
        state = feature.get("STATE", "")
        key = (name, state)
        if key not in self.refineries:
            self.refineries[key] = {
                "name": name,
                "operator": feature.get("OPERATOR"),
                "location": state,
                "country": "US",
                "type": "refinery",
                "status": "operating",
                "sources": [],
                "conflicts": [],
                "capacities": {},
                "geometry": feature.get("geometry"),
            }
        ref = self.refineries[key]
        ref["sources"].append({"source": "HIFLD", "url": HIFLD_URL, "date": "2024"})
        if "geometry" not in ref or ref["geometry"] is None:
            ref["geometry"] = feature.get("geometry")

    def add_from_nacei(self, feature: Dict[str, Any]) -> None:
        """Add refinery from NACEI data."""
        name = feature.get("NAME", "")
        country = feature.get("COUNTRY", "")
        key = (name, country)
        if key not in self.refineries:
            self.refineries[key] = {
                "name": name,
                "operator": feature.get("OPERATOR"),
                "location": feature.get("LOCATION"),
                "country": country,
                "type": feature.get("TYPE", "refinery"),
                "status": "operating",
                "sources": [],
                "conflicts": [],
                "capacities": {},
                "geometry": feature.get("geometry"),
            }
        ref = self.refineries[key]
        ref["sources"].append({"source": "NACEI", "url": NACEI_URL, "date": "2017-08-01"})

        # Add capacities from NACEI
        if "ATMOSPHERIC_CAPACITY" in feature:
            ref["capacities"]["atmospheric"] = {
                "value": feature["ATMOSPHERIC_CAPACITY"],
                "unit": "Mb/d",
            }
        if "OTHER_CAPACITIES" in feature:
            ref["capacities"]["other"] = {
                "value": feature["OTHER_CAPACITIES"],
                "unit": "Mb/d",
            }

    def check_conflicts(self) -> None:
        """Check for conflicts between sources."""
        for ref in self.refineries.values():
            # Check capacity conflicts
            if "atmospheric" in ref["capacities"]:
                capacities = [c["value"] for c in ref["capacities"]["atmospheric"].values()]
                if len(set(capacities)) > 1:
                    ref["conflicts"].append(
                        "Capacity mismatch between sources"
                    )

    def to_geojson(self) -> Dict[str, Any]:
        """Convert to GeoJSON format."""
        features = []
        for ref in self.refineries.values():
            feature = {
                "type": "Feature",
                "properties": {
                    "name": ref["name"],
                    "operator": ref["operator"],
                    "location": ref["location"],
                    "country": ref["country"],
                    "type": ref["type"],
                    "status": ref["status"],
                    "sources": ref["sources"],
                    "conflicts": ref["conflicts"],
                    "capacities": ref["capacities"],
                },
                "geometry": ref["geometry"],
            }
            features.append(feature)

        # Add past refineries to separate feature collection
        past_features = []
        for ref in self.past_refineries.values():
            feature = {
                "type": "Feature",
                "properties": {
                    "name": ref["name"],
                    "operator": ref["operator"],
                    "location": ref["location"],
                    "country": ref["country"],
                    "type": ref["type"],
                    "status": ref["status"],
                    "sources": ref["sources"],
                    "conflicts": ref["conflicts"],
                    "capacities": ref["capacities"],
                    "closure_year": ref.get("closure_year"),
                    "date_last_operation": ref.get("date_last_operation"),
                    "current_site_use": ref.get("current_site_use"),
                    "footnote": ref.get("footnote"),
                },
                "geometry": ref["geometry"],
            }
            past_features.append(feature)

        return {
            "type": "FeatureCollection",
            "features": features,
            "past_features": past_features,
            "metadata": {
                "generated": datetime.utcnow().isoformat(),
                "sources": self.sources,
            },
        }

def fetch_eia_data() -> List[Dict[str, Any]]:
    """Fetch EIA refinery capacity data."""
    # EIA data is downloaded manually from their Excel file
    # This function would parse the downloaded Excel file
    # For now, return empty list as we'll use the downloaded file
    return []

def fetch_eia_past_data() -> List[Dict[str, Any]]:
    """Fetch EIA past refinery data from Table 13."""
    # EIA Table 13 data is downloaded manually from their PDF
    # This function would parse the downloaded PDF
    # For now, return empty list as we'll use the downloaded data
    return []

def fetch_hifld_data() -> List[Dict[str, Any]]:
    """Fetch HIFLD refinery data."""
    # HIFLD data is available via ArcGIS REST API
    # This would make an API request to get the data
    return []

def fetch_nacei_data() -> List[Dict[str, Any]]:
    """Fetch NACEI refinery data."""
    # NACEI data is available via ArcGIS REST API
    # This would make an API request to get the data
    return []

def fetch_osm_data() -> List[Dict[str, Any]]:
    """Fetch OSM refinery data using Overpass API."""
    # OSM data would be fetched using Overpass API
    # This would query for industrial=refinery features
    return []

def fetch_canadian_past_data() -> List[Dict[str, Any]]:
    """Fetch Canadian past refinery data from CER and other sources."""
    # Canadian data would be fetched from CER reports and other sources
    # For now, return empty list
    return []

def fetch_mexican_past_data() -> List[Dict[str, Any]]:
    """Fetch Mexican past refinery data from SENER/PEMEX sources."""
    # Mexican data would be fetched from SENER/PEMEX reports
    # For now, return empty list
    return []

def main():
    """Main entry point."""
    os.makedirs(DATA_DIR, exist_ok=True)

    refs = Refineries()

    # Fetch data from each source
    print("Fetching EIA data...")
    eia_data = fetch_eia_data()
    for row in eia_data:
        refs.add_from_eia(row)

    print("Fetching EIA past data...")
    eia_past_data = fetch_eia_past_data()
    for row in eia_past_data:
        refs.add_past_from_eia(row)

    print("Fetching HIFLD data...")
    hifld_data = fetch_hifld_data()
    for feature in hifld_data:
        refs.add_from_hifld(feature)

    print("Fetching NACEI data...")
    nacei_data = fetch_nacei_data()
    for feature in nacei_data:
        refs.add_from_nacei(feature)

    print("Fetching OSM data...")
    osm_data = fetch_osm_data()
    # Merge OSM data (would need to implement this)

    print("Fetching Canadian past data...")
    canadian_past_data = fetch_canadian_past_data()
    # Add Canadian past refineries (would need to implement this)

    print("Fetching Mexican past data...")
    mexican_past_data = fetch_mexican_past_data()
    # Add Mexican past refineries (would need to implement this)

    # Check for conflicts
    refs.check_conflicts()

    # Save output
    output_path = os.path.join(DATA_DIR, "refineries.geojson")
    with open(output_path, "w") as f:
        json.dump(refs.to_geojson(), f, indent=2)

    print(f"Saved {len(refs.refineries)} refineries to {output_path}")
    print(f"Saved {len(refs.past_refineries)} past refineries to {output_path}")

if __name__ == "__main__":
    main()
