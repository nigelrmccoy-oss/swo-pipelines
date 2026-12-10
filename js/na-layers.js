// North America natural gas transmission layer
// Loads and renders EIA, OSM, NACEI, CER gas pipeline data
// Colour: #3fa7ff (locked)
// KW gas layer: #ff8c1a (orange)
// NGL/HGL layer: #ff4fd8 (pink)

const NA_GAS_COLOR = '#3fa7ff';
const NA_GAS_OPACITY = 0.7;
const NA_GAS_WIDTH = 2.5;

// KW gas layer constants
const KW_GAS_COLOR = '#ff8c1a';
const KW_GAS_OPACITY = 0.8;
const KW_GAS_WIDTH = 1.5;
const KW_STATION_SIZE = 6;

// NGL/HGL layer constants
const NGL_HGL_COLOR = '#ff4fd8';
const NGL_HGL_OPACITY = 0.7;
const NGL_HGL_WIDTH = 2.5;

// Zoom bands for LOD
const NA_GAS_LOD = {
  continent: 2.5e6,  // Display LOD
  regional: 2.5e5    // Full detail
};

// Refinery layer constants
const REFINERY_COLOR = '#ffd700';
const REFINERY_OPACITY = 0.8;
const REFINERY_SIZE = 8;

export async function loadNAGas(ctx) {
  const { C, viewer, pin, esc, srcLinks, safeUrl, J, add, searchIndex } = ctx;
  const { entities } = viewer;

  // Load datasets - prefer snapped versions when available
  let eiaData, osmData, naceiData, cerData, refineryData, kwGasData, ngLhglData;
  try { eiaData = await J('data/gis/snapped/us_natgas.geojson'); } catch { try { eiaData = await J('data/gis/us_natgas.geojson'); } catch {} }
  try { osmData = await J('data/gis/snapped/na_osm_gas.geojson'); } catch { try { osmData = await J('data/gis/na_osm_gas.geojson'); } catch {} }
  try { naceiData = await J('data/gis/na_nacei_crossings.geojson'); } catch {}
  try { cerData = await J('data/gis/ca_cer_attributes.json'); } catch {}
  try { refineryData = await J('data/refineries.json'); } catch {}
  try { kwGasData = await J('data/kw_gas.json'); } catch {}
  try { ngLhglData = await J('data/gis/na_ngl_hgl.geojson'); } catch {}

  // Merge and prepare features
  const features = [];
  if (eiaData?.features) features.push(...eiaData.features);
  if (osmData?.features) features.push(...osmData.features);

  // Add NACEI crossings as points
  if (naceiData?.features) {
    naceiData.features.forEach(f => {
      const p = f.properties || {};
      pin(`NACEI:${p.id || f.id}`, p.lon, p.lat, NA_GAS_COLOR, p.name || 'Gas crossing', {
        kind: 'gis',
        layer: 'na-gas',
        props: p,
        src: p.source_url,
        lic: p.license
      }, 'na-gas');
    });
  }

  // Add refineries as points
  if (refineryData?.refineries) {
    refineryData.refineries.forEach(r => {
      const id = r.id || `refinery-${refineryData.refineries.indexOf(r)}`;
      const name = r.name || r.operator || id;
      const label = r.status === 'operating' ? name : `${name} (${r.status})`;

      pin(`REFINERY:${id}`, r.lon, r.lat, REFINERY_COLOR, label, {
        kind: 'refinery',
        x: r,
        layer: 'refineries'
      }, 'refineries');
    });
  }

  // Add KW gas layer
  if (kwGasData) {
    // Add pipelines
    if (kwGasData.pipelines) {
      kwGasData.pipelines.forEach(p => {
        const g = p.geometry;
        if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

        const id = p.id || `kw-gas-${kwGasData.pipelines.indexOf(p)}`;
        const name = p.name || p.operator || id;
        const src = p.source_url;
        const lic = p.license;

        const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
        const entity = entities.add({
          id: `KW-GAS:${id}`,
          polyline: {
            positions,
            width: KW_GAS_WIDTH,
            material: C.Color.fromCssColorString(KW_GAS_COLOR).withAlpha(KW_GAS_OPACITY),
            clampToGround: true
          }
        });

        entity.swo = {
          kind: 'gis',
          layer: 'kw_gas',
          props: p,
          src,
          lic,
          name,
          operator: p.operator,
          product: p.product || 'natural gas',
          diameter: p.diameter,
          pressure: p.pressure,
          capacity: p.capacity,
          start_date: p.start_date,
          retired: p.retired,
          length: p.length,
          sources: [src].filter(Boolean)
        };

        add('kw_gas', entity);
      });
    }

    // Add stations/valves
    if (kwGasData.stations) {
      kwGasData.stations.forEach(s => {
        const id = s.id || `kw-station-${kwGasData.stations.indexOf(s)}`;
        const name = s.name || s.operator || id;
        const label = s.kind ? `${name} (${s.kind})` : name;

        pin(`KW-STATION:${id}`, s.lon, s.lat, KW_GAS_COLOR, label, {
          kind: 'gis',
          layer: 'kw_gas',
          props: s,
          src: s.source_url,
          lic: s.license
        }, 'kw_gas', KW_STATION_SIZE);
      });
    }
  }

  // Add NGL/HGL layer
  if (ngLhglData?.features) {
    ngLhglData.features.forEach(f => {
      const g = f.geometry;
      if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

      const p = f.properties || {};
      const id = p.id || `ngl-hgl-${ngLhglData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const src = p.source_url || f.source_url;
      const lic = p.license || f.license;

      // Determine material based on accuracy
      const accuracy = p.accuracy || (p.source_url?.includes('openstreetmap') ? 'osm' : 'estimate');
      const isDashed = accuracy === 'estimate';
      const material = isDashed
        ? new C.PolylineDashMaterialProperty({
            color: C.Color.fromCssColorString(NGL_HGL_COLOR).withAlpha(NGL_HGL_OPACITY),
            dashLength: 14
          })
        : C.Color.fromCssColorString(NGL_HGL_COLOR).withAlpha(NGL_HGL_OPACITY);

      const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
      const entity = entities.add({
        id: `NGL-HGL:${id}`,
        polyline: {
          positions,
          width: NGL_HGL_WIDTH,
          material,
          clampToGround: true
        }
      });

      entity.swo = {
        kind: 'gis',
        layer: 'ngl_hgl',
        props: p,
        src,
        lic,
        name,
        operator: p.operator,
        product: p.product || 'natural gas liquids',
        diameter: p.diameter,
        pressure: p.pressure,
        capacity: p.capacity,
        start_date: p.start_date,
        retired: p.retired,
        length: p.length,
        accuracy: accuracy,
        route_note: accuracy === 'osm' ? 'route follows OSM' : 'route estimated',
        sources: [src].filter(Boolean)
      };

      add('ngl_hgl', entity);
    });
  }

  // Create polyline entities
  const gasLines = [];
  features.forEach(f => {
    const g = f.geometry;
    if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

    const p = f.properties || {};
    const id = p.id || `na-gas-${features.indexOf(f)}`;
    const name = p.name || p.operator || id;
    const src = p.source_url || f.source_url;
    const lic = p.license || f.license;

    // Determine material based on accuracy
    const accuracy = p.accuracy || (p.source_url?.includes('openstreetmap') ? 'osm' : 'estimate');
    const isDashed = accuracy === 'estimate';
    const material = isDashed
      ? new C.PolylineDashMaterialProperty({
          color: C.Color.fromCssColorString(NA_GAS_COLOR).withAlpha(NA_GAS_OPACITY),
          dashLength: 14
        })
      : C.Color.fromCssColorString(NA_GAS_COLOR).withAlpha(NA_GAS_OPACITY);

    const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
    const entity = entities.add({
      id: `NA-GAS:${id}`,
      polyline: {
        positions,
        width: NA_GAS_WIDTH,
        material,
        clampToGround: true
      }
    });

    entity.swo = {
      kind: 'gis',
      layer: 'na-gas',
      props: p,
      src,
      lic,
      name,
      operator: p.operator,
      product: p.product || 'natural gas',
      diameter: p.diameter,
      pressure: p.pressure,
      capacity: p.capacity,
      start_date: p.start_date,
      retired: p.retired,
      length: p.length,
      accuracy: accuracy,
      route_note: accuracy === 'osm' ? 'route follows OSM' : 'route estimated',
      sources: [src].filter(Boolean)
    };

    gasLines.push(entity);
    add('na-gas', entity);
  });

  return {
    entities: gasLines,
    info: {
      features: features.length,
      eia: eiaData?.features?.length || 0,
      osm: osmData?.features?.length || 0,
      nacei: naceiData?.features?.length || 0,
      kw_gas: kwGasData ? (kwGasData.pipelines?.length || 0) + (kwGasData.stations?.length || 0) : 0,
      ngl_hgl: ngLhglData?.features?.length || 0
    }
  };
}

// Legend HTML for NA gas layer
export function naGasLegend() {
  return `<div data-c="na-gas"><i style="background:${NA_GAS_COLOR}"></i><label><input type="checkbox" checked> Natural gas transmission</label></div>`;
}

// Legend HTML for refineries layer
export function refineryLegend() {
  return `<div data-c="refineries"><i style="background:${REFINERY_COLOR}"></i><label><input type="checkbox" checked> Operating refineries</label></div>`;
}

// Legend HTML for KW gas layer
export function kwGasLegend() {
  return `<div data-c="kw_gas"><i style="background:${KW_GAS_COLOR}"></i><label><input type="checkbox" checked> KW gas transmission</label></div>`;
}

// Legend HTML for NGL/HGL layer
export function ngLhglLegend() {
  return `<div data-c="ngl_hgl"><i style="background:${NGL_HGL_COLOR}"></i><label><input type="checkbox" checked> NGL/HGL transmission</label></div>`;
}
