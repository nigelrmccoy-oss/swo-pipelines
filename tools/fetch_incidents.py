#!/usr/bin/env python3
"""
Fetch public pipeline incident data from PHMSA (US) and CER (Canada).
Downloads CSV files and creates a compact JSON output with key fields.
"""

import csv
import json
import os
import requests
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# Constants
DATA_DIR = Path("data")
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
PHMSA_URL = "https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2024-03/incidents_flagged_202403.csv"
CER_URL = "https://www.cer-rec.gc.ca/en/data-analysis/energy-sources-and-pipelines/pipeline-incident-data.csv"
OUTPUT_FILE = PROCESSED_DIR / "incidents.json"
LICENSE = "Public Domain (US) / Open Government Licence - Canada"

def get(url: str, params: Optional[Dict] = None, tries: int = 3) -> bytes:
    """Download URL with retries."""
    for attempt in range(tries):
        try:
            resp = requests.get(url, params=params, timeout=60)
            resp.raise_for_status()
            return resp.content
        except Exception as e:
            if attempt == tries - 1:
                raise
            print(f"Retry {attempt + 1}/{tries} for {url}: {e}")
    return b""

def fetch_phmsa() -> List[Dict]:
    """Fetch PHMSA incident data."""
    print("Fetching PHMSA data...")
    content = get(PHMSA_URL)
    incidents = []

    with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.csv') as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        with open(tmp_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                incident = {
                    "id": row.get("Incident ID", ""),
                    "date": row.get("Incident Date", ""),
                    "operator": row.get("Operator", ""),
                    "commodity": row.get("Product", ""),
                    "location": row.get("Location", ""),
                    "latitude": row.get("Latitude", ""),
                    "longitude": row.get("Longitude", ""),
                    "cause": row.get("Cause", ""),
                    "volume": row.get("Volume", ""),
                    "units": row.get("Units", ""),
                    "injuries": row.get("Injuries", ""),
                    "fatalities": row.get("Fatalities", ""),
                    "source": "PHMSA",
                    "source_url": PHMSA_URL,
                    "approximate_location": row.get("Approximate Location", "") == "Yes",
                    "retrieved": datetime.now().isoformat()
                }
                incidents.append(incident)
    finally:
        os.unlink(tmp_path)

    return incidents

def fetch_cer() -> List[Dict]:
    """Fetch CER incident data."""
    print("Fetching CER data...")
    content = get(CER_URL)
    incidents = []

    with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.csv') as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        with open(tmp_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                incident = {
                    "id": row.get("Incident ID", ""),
                    "date": row.get("Incident Date", ""),
                    "operator": row.get("Company", ""),
                    "commodity": row.get("Product", ""),
                    "location": row.get("Location", ""),
                    "latitude": row.get("Latitude", ""),
                    "longitude": row.get("Longitude", ""),
                    "cause": row.get("Cause", ""),
                    "volume": row.get("Volume", ""),
                    "units": row.get("Units", ""),
                    "injuries": row.get("Injuries", ""),
                    "fatalities": row.get("Fatalities", ""),
                    "source": "CER",
                    "source_url": CER_URL,
                    "approximate_location": row.get("Approximate Location", "") == "Yes",
                    "retrieved": datetime.now().isoformat()
                }
                incidents.append(incident)
    finally:
        os.unlink(tmp_path)

    return incidents

def main():
    """Main entry point."""
    # Create directories
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Fetch data
    try:
        phmsa_incidents = fetch_phmsa()
        cer_incidents = fetch_cer()

        # Combine and save
        all_incidents = phmsa_incidents + cer_incidents
        output = {
            "license": LICENSE,
            "retrieved": datetime.now().isoformat(),
            "incidents": all_incidents
        }

        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2)

        print(f"Saved {len(all_incidents)} incidents to {OUTPUT_FILE}")
        print(f"License: {LICENSE}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
