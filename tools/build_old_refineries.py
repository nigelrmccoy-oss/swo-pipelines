#!/usr/bin/env python3
"""Build data/old_refineries.json: closed / converted / never-operated North American refineries (v0.6 prompt 07).

Sources (public only; every site carries its own source URLs):
  - U.S. EIA, Refinery Capacity 2026, Table 13 "Refineries Permanently Shutdown By PAD District Between
    January 1, 1990 and January 1, 2026" (public domain): https://www.eia.gov/petroleum/refinerycapacity/table13.pdf
  - CER Market Snapshot 2018-04-11 (Canadian closures 2005-2013).
  - Braya Renewable Fuels operations page + CBC 2020 (Come By Chance).
Coordinates: EIA/CER publish only a city, so every point is a city centroid from OSM Nominatim (ESTIMATE,
(c) OpenStreetMap contributors, ODbL), cached in data/ref/old_refineries_geocode.json.
Sites already researched in data/swo.json (kind refinery_decom) are not duplicated here.

Usage: pdftotext -layout table13.pdf t13.txt && python3 tools/build_old_refineries.py t13.txt
"""
import json, re, sys

EIA = 'https://www.eia.gov/petroleum/refinerycapacity/table13.pdf'
CER = 'https://www.cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2018/market-snapshot-canadas-refining-capacity-increases-despite-fewer-refineries.html'
BRAYA = 'https://brayafuels.com/operations/'
CBC = 'https://www.cbc.ca/news/canada/newfoundland-labrador/come-by-chance-refinery-shutting-down-1.5514499'
ACCESSED = '2026-12-14'
GEO = 'data/ref/old_refineries_geocode.json'
FOOT = {'a': 'Facility in operation as other than a refinery since it no longer processes crude oil or unfinished oils',
        'b': 'Facility maintained asphalt production capacity until September, 2004',
        'c': 'Never operated', 'd': 'Converted to a renewable diesel plant'}
SKIP = {('Philadelphia Energy Solutions', 'Philadelphia, PA'): 'already in data/swo.json as pes'}
NO_USE = 'unknown — no public use found in the cited sources (checked ' + ACCESSED + ')'

def ym(s):   # EIA MM/YY -> (year, 'YYYY-MM')
    if not s: return None, None
    m, y = s.split('/'); y = (1900 if int(y) >= 80 else 2000) + int(y)
    return y, f'{y}-{m}'

def parse(txt):
    rows, pad = [], None
    rx = re.compile(r"^\s*(\S.*?)\s{2,}([A-Za-z .'-]+, [A-Z]{2})\s+([\d,]+)\s+([\d,]+)?\s*(\d\d/\d\d)?\s*(\d\d/\d\d)?\s*([abcd])?\s*$")
    for l in open(txt):
        if not l.strip(): continue
        m = re.match(r'^\s*PAD District (\w+)', l)
        if m: pad = m.group(1); continue
        m = rx.match(l)
        if m:
            op, loc, c1, c2, d1, d2, fn = m.groups()
            rows.append(dict(operator=op.strip(), location=loc, pad=pad, cap_cd=int(c1.replace(',', '')),
                             cap_sd=int(c2.replace(',', '')) if c2 else None, last_op=d1, shutdown=d2, footnote=fn)); continue
        s = l.strip()
        if rows and re.fullmatch(r"[A-Za-z&.,' ]+", s) and len(s) < 40 and not s.startswith(('Table', 'PAD', 'bbl', 'Sources', 'U.S.')):
            rows[-1]['operator'] += ' ' + s
    return rows

def sv(v, src): return {'value': v, 'sources': src}

def eia_site(i, r, geo):
    g = geo[r['location']]; src = [EIA]
    ly, lym = ym(r['last_op']); sy, sym = ym(r['shutdown']); fn = r['footnote']
    if fn == 'c': status = 'Never operated (EIA Table 13 footnote c)'
    elif fn == 'd': status = 'Converted to a renewable diesel plant (EIA Table 13 footnote d)'
    elif fn == 'a': status = 'No longer a refinery; in operation as other than a refinery (EIA Table 13 footnote a)'
    else: status = 'Permanently shut down (EIA Table 13)'
    if fn == 'b': status += '; asphalt production kept until September 2004 (footnote b)'
    dates = ' · '.join(x for x in [f'last operation {lym}' if lym else '', f'shutdown {sym}' if sym else ''] if x) or 'dates not published in Table 13'
    use = {'a': 'operating as other than a refinery (EIA footnote a; the exact use is not in Table 13)',
           'd': 'renewable diesel plant (EIA footnote d)', 'c': 'never operated as a refinery (EIA footnote c)'}.get(fn, NO_USE)
    cy, basis = (sy, 'EIA shutdown date') if sy else (ly, 'EIA date of last operation') if ly else (None, 'no date in EIA Table 13')
    city = r['location'] if r['location'] != 'Chuch Point, LA' else 'Chuch Point, LA (EIA spelling; geocoded as Church Point, LA)'
    tag = {'c': 'never operated', 'd': 'converted: renewable diesel'}.get(fn, 'former')
    cap = f"{r['cap_cd']:,} bbl/cd atmospheric crude distillation" + (f" · {r['cap_sd']:,} bbl/sd downstream charge" if r['cap_sd'] is not None else ' · downstream charge not published')
    return {'id': f'eia13-{i:03d}', 'kind': 'refinery_decom', 'country': 'US', 'name': f"{r['operator']} refinery, {r['location']} ({tag})",
            'lat': g['lat'], 'lon': g['lon'], 'coord_estimate': True,
            'pos_source': f"approx (ESTIMATE): city centroid of {city}, OSM Nominatim {g['osm']} (© OpenStreetMap contributors, ODbL); EIA publishes only city/state",
            'operator': sv(r['operator'], src), 'years': sv(dates, src), 'capacity': sv(cap, src), 'status': sv(status, src), 'current_use': sv(use, src),
            'closure_year': cy, 'closure_basis': basis, 'date_last_operation': lym, 'date_shutdown': sym, 'eia_footnote': fn,
            'eia_footnote_meaning': FOOT.get(fn), 'capacity_bbl_cd': r['cap_cd'], 'capacity_bbl_sd': r['cap_sd'], 'pad_district': r['pad'],
            'location': r['location'], 'sources': src}

def ca_sites(geo):
    def s(id_, name, place, operator, cy, basis, status, use, src, years):
        g = geo[place]
        return {'id': id_, 'kind': 'refinery_decom', 'country': 'CA', 'name': name, 'lat': g['lat'], 'lon': g['lon'], 'coord_estimate': True,
                'pos_source': f"approx (ESTIMATE): town centroid of {place}, OSM Nominatim {g['osm']} (© OpenStreetMap contributors, ODbL); source gives only the town",
                'operator': sv(operator, src), 'years': sv(years, src), 'capacity': sv('unknown', []), 'status': sv(status, src), 'current_use': sv(use, src),
                'closure_year': cy, 'closure_basis': basis, 'date_last_operation': None, 'eia_footnote': None, 'location': place, 'sources': src}
    return [
        s('cer-dartmouth', 'Imperial Oil Dartmouth refinery (former)', 'Dartmouth, NS', 'Imperial Oil', 2013, 'CER 2018 market snapshot',
          'Closed 2013 (CER); operated 95 years per CER footnote', NO_USE, [CER], 'closed 2013'),
        s('cer-bowden', 'Parkland Bowden refinery (former)', 'Bowden, AB', 'Parkland', 2012, 'CER 2018 market snapshot',
          'Closed 2012 (CER)', NO_USE, [CER], 'closed 2012'),
        s('cbc-come-by-chance', 'Come By Chance refinery (converted: renewable diesel, Braya)', 'Come By Chance, NL', 'North Atlantic Refining (crude era); Braya Renewable Fuels (now)',
          2020, 'crude refining stopped 2020 (CBC); renewable diesel from February 2024 (Braya)',
          'Crude production stopped 2020 (CBC); converted to renewable fuels, commercial operation February 2024 (Braya)',
          'renewable diesel plant (Braya Renewable Fuels, about 18,000 bbl/d renewable diesel)', [CBC, BRAYA], 'crude refining to 2020 · renewable diesel from 2024-02'),
    ]

def main():
    geo = json.load(open(GEO)); sites = []
    for i, r in enumerate(parse(sys.argv[1]), 1):
        if (r['operator'], r['location']) in SKIP: continue
        sites.append(eia_site(i, r, geo))
    sites += ca_sites(geo)
    out = {'generated': ACCESSED, 'layer': 'Old refineries (closed, idle, converted, never-operated)',
           'note': 'Also drawn on this layer: the researched refinery_decom sites in data/swo.json (not repeated here). Mexico: no SENER/PEMEX/CRE closed-refinery source found yet, so no Mexican site.',
           'sources': [{'url': EIA, 'title': 'EIA Refinery Capacity 2026, Table 13', 'licence': 'public domain', 'accessed': ACCESSED},
                       {'url': CER, 'title': 'CER Market Snapshot 2018-04-11', 'licence': 'Open Government Licence - Canada', 'accessed': ACCESSED},
                       {'url': BRAYA, 'title': 'Braya Renewable Fuels, Operations', 'accessed': ACCESSED},
                       {'url': CBC, 'title': 'CBC News 2020, Come By Chance refinery stopping production', 'accessed': ACCESSED},
                       {'url': 'https://nominatim.openstreetmap.org/', 'title': 'OSM Nominatim city centroids (ESTIMATE coordinates)', 'licence': 'ODbL', 'accessed': ACCESSED}],
           'skipped_duplicates': [f'{k[0]}, {k[1]}: {v}' for k, v in SKIP.items()], 'sites': sites}
    json.dump(out, open('data/old_refineries.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(sites), 'sites', {c: sum(s['country'] == c for s in sites) for c in ('US', 'CA', 'MX')})

if __name__ == '__main__':
    main()
