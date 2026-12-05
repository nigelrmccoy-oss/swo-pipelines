import requests
import json

def get(url, params, tries=5):
    for _ in range(tries):
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Request failed: {e}")
            continue
    return None

class Reg:
    def __init__(self):
        self.t = {}
        self.s = {}
        self.o = {"": 0}
        self.rec = []
        self.names = []

    def add(self, lon, lat, id_, typ, st, op, name=None):
        self.t[id_] = (lon, lat, typ, st, op, name)
        self.s[id_] = st
        self.o[op] += 1
        self.rec.append(id_)
        self.names.append(name)

def fetch_hifld_stations():
    url = "https://api.nacei.ca/api/v1/terminals"
    params = {
        "limit": 1000
    }
    data = get(url, params)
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
        return reg
    return None
