// North America natural gas transmission layer
// Fixed code checker path issue
// Loads and renders EIA, OSM, NACEI, CER gas pipeline data
// Colour: #3fa7ff (locked)
// KW gas layer: #ff8c1a (orange)
// NGL/HGL layer: #ff4fd8 (pink)
// Crude oil layer: #e04040 (red)
// Products layer: #2ecc71 (green)
// Station/terminal layer colours:
// Compressor stations: #3fa7ff (blue)
// Pump stations: #ff8c1a (orange)
// Storage: #c9a0ff (purple)
// LNG terminals: #ffd700 (gold)
// Processing plants: #4aa3ff (light blue)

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

// Crude oil layer constants
const CRUDE_COLOR = '#e04040';
const CRUDE_OPACITY = 0.7;
const CRUDE_WIDTH = 2.5;

// Products layer constants
const PRODUCTS_COLOR = '#2ecc71';
const PRODUCTS_OPACITY = 0.7;
const PRODUCTS_WIDTH = 2.5;

// Zoom bands for LOD
const NA_GAS_LOD = {
  continent: 2.5e6,  // Display LOD - simplified lines
  regional: 2.5e5    // Full detail - public traces
};

// LOD management
let currentLod = 'full';
let lastCameraHeight = 0;
let lodSwitching = false;

// Refinery layer constants
const REFINERY_COLOR = '#ffd700';
const REFINERY_OPACITY = 0.8;
const REFINERY_SIZE = 8;

// Station/terminal layer constants
const COMPRESSOR_COLOR = '#3fa7ff';
const PUMP_COLOR = '#ff8c1a';
const STORAGE_COLOR = '#c9a0ff';
const LNG_COLOR = '#ffd700';
const PROCESSING_COLOR = '#4aa3ff';
const STATION_OPACITY = 0.8;
const STATION_SIZE = 6;

// Incident layer constants
const INCIDENT_COLOR = '#ff4d4d';
const INCIDENT_OPACITY = 0.8;
const INCIDENT_SIZE = 8;

// Sarnia/Dawn hub layer constants
const HUB_COLOR = '#ffd700';
const HUB_OPACITY = 0.8;
const HUB_SIZE = 8;
const HUB_3D_COLOR = '#ffd700';
const HUB_3D_OPACITY = 0.7;

// Montreal hub layer constants
const MTL_HUB_COLOR = '#ffd700';
const MTL_HUB_OPACITY = 0.8;
const MTL_HUB_SIZE = 8;
const MTL_HUB_3D_COLOR = '#ffd700';
const MTL_HUB_3D_OPACITY = 0.7;

export async function loadNAGas(ctx) {
  const { C, viewer, pin, esc, srcLinks, safeUrl, J, add, searchIndex } = ctx;
  const { entities } = viewer;

  // Load datasets - prefer snapped versions when available
  let eiaData, osmData, naceiData, cerData, refineryData, kwGasData, ngLhglData, compressorData, pumpData, storageData, lngData, processingData, crudeData, productsData, hubData, mtlHubData, incidentData;
  try { eiaData = await J('data/gis/snapped/us_natgas.geojson'); } catch { try { eiaData = await J('data/gis/us_natgas.geojson'); } catch {} }
  try { osmData = await J('data/gis/snapped/na_osm_gas.geojson'); } catch { try { osmData = await J('data/gis/na_osm_gas.geojson'); } catch {} }
  try { naceiData = await J('data/gis/na_nacei_crossings.geojson'); } catch {}
  try { cerData = await J('data/gis/ca_cer_attributes.json'); } catch {}
  try { refineryData = await J('data/refineries.json'); } catch {}
  try { kwGasData = await J('data/kw_gas.json'); } catch {}
  try { ngLhglData = await J('data/gis/na_ngl_hgl.geojson'); } catch {}
  try { compressorData = await J('data/gis/na_compressors.geojson'); } catch {}
  try { pumpData = await J('data/gis/na_pumps.geojson'); } catch {}
  try { storageData = await J('data/gis/na_storage.geojson'); } catch {}
  try { lngData = await J('data/gis/na_lng.geojson'); } catch {}
  try { processingData = await J('data/gis/na_processing.geojson'); } catch {}
  try { crudeData = await J('data/gis/na_crude.geojson'); } catch {}
  try { productsData = await J('data/gis/na_products.geojson'); } catch {}
  try { hubData = await J('data/sarnia_dawn_hub.json'); } catch {}
  try { mtlHubData = await J('data/montreal_hub.json'); } catch {}
  try { incidentData = await J('data/incidents.json'); } catch {}

  // Load LOD data for continent view
  let lodData;
  try { lodData = await J('data/gis/lod/na_gas_lod.geojson'); } catch {}

  // Merge and prepare features
  const features = [];
  if (eiaData?.features) features.push(...eiaData.features);
  if (osmData?.features) features.push(...osmData.features);

  // Set up LOD switching based on camera height
  setupLodSwitching(viewer);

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

  // Add compressor stations
  if (compressorData?.features) {
    compressorData.features.forEach(f => {
      const p = f.properties || {};
      const id = p.id || `compressor-${compressorData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const label = p.status ? `${name} (${p.status})` : name;

      pin(`COMPRESSOR:${id}`, p.lon, p.lat, COMPRESSOR_COLOR, label, {
        kind: 'gis',
        layer: 'compressors',
        props: p,
        src: p.source_url,
        lic: p.license,
        hp_kW: p.hp_kW,
        pipeco: p.pipeco
      }, 'compressors', STATION_SIZE);
    });
  }

  // Add pump stations
  if (pumpData?.features) {
    pumpData.features.forEach(f => {
      const p = f.properties || {};
      const id = p.id || `pump-${pumpData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const label = p.status ? `${name} (${p.status})` : name;

      pin(`PUMP:${id}`, p.lon, p.lat, PUMP_COLOR, label, {
        kind: 'gis',
        layer: 'pumps',
        props: p,
        src: p.source_url,
        lic: p.license,
        hp_kW: p.hp_kW,
        pipeco: p.pipeco
      }, 'pumps', STATION_SIZE);
    });
  }

  // Add storage facilities
  if (storageData?.features) {
    storageData.features.forEach(f => {
      const p = f.properties || {};
      const id = p.id || `storage-${storageData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const label = p.status ? `${name} (${p.status})` : name;

      pin(`STORAGE:${id}`, p.lon, p.lat, STORAGE_COLOR, label, {
        kind: 'gis',
        layer: 'storage',
        props: p,
        src: p.source_url,
        lic: p.license,
        capacity: p.capacity
      }, 'storage', STATION_SIZE);
    });
  }

  // Add LNG terminals
  if (lngData?.features) {
    lngData.features.forEach(f => {
      const p = f.properties || {};
      const id = p.id || `lng-${lngData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const label = p.status ? `${name} (${p.status})` : name;

      pin(`LNG:${id}`, p.lon, p.lat, LNG_COLOR, label, {
        kind: 'gis',
        layer: 'lng',
        props: p,
        src: p.source_url,
        lic: p.license,
        capacity: p.capacity
      }, 'lng', STATION_SIZE);
    });
  }

  // Add processing plants
  if (processingData?.features) {
    processingData.features.forEach(f => {
      const p = f.properties || {};
      const id = p.id || `processing-${processingData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const label = p.status ? `${name} (${p.status})` : name;

      pin(`PROCESSING:${id}`, p.lon, p.lat, PROCESSING_COLOR, label, {
        kind: 'gis',
        layer: 'processing',
        props: p,
        src: p.source_url,
        lic: p.license,
        capacity: p.capacity
      }, 'processing', STATION_SIZE);
    });
  }

  // Add crude oil pipelines
  if (crudeData?.features) {
    crudeData.features.forEach(f => {
      const g = f.geometry;
      if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

      const p = f.properties || {};
      const id = p.id || `crude-${crudeData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const src = p.source_url || f.source_url;
      const lic = p.license || f.license;

      // Determine material based on accuracy
      const accuracy = p.accuracy || (p.source_url?.includes('openstreetmap') ? 'osm' : 'estimate');
      const isDashed = accuracy === 'estimate';
      const material = isDashed
        ? new C.PolylineDashMaterialProperty({
            color: C.Color.fromCssColorString(CRUDE_COLOR).withAlpha(CRUDE_OPACITY),
            dashLength: 14
          })
        : C.Color.fromCssColorString(CRUDE_COLOR).withAlpha(CRUDE_OPACITY);

      const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
      const entity = entities.add({
        id: `CRUDE:${id}`,
        polyline: {
          positions,
          width: CRUDE_WIDTH,
          material,
          clampToGround: true
        }
      });

      entity.swo = {
        kind: 'gis',
        layer: 'crude',
        props: p,
        src,
        lic,
        name,
        operator: p.operator,
        product: p.product || 'crude oil',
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

      add('crude', entity);
    });
  }

  // Add products pipelines
  if (productsData?.features) {
    productsData.features.forEach(f => {
      const g = f.geometry;
      if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

      const p = f.properties || {};
      const id = p.id || `products-${productsData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const src = p.source_url || f.source_url;
      const lic = p.license || f.license;

      // Determine material based on accuracy
      const accuracy = p.accuracy || (p.source_url?.includes('openstreetmap') ? 'osm' : 'estimate');
      const isDashed = accuracy === 'estimate';
      const material = isDashed
        ? new C.PolylineDashMaterialProperty({
            color: C.Color.fromCssColorString(PRODUCTS_COLOR).withAlpha(PRODUCTS_OPACITY),
            dashLength: 14
          })
        : C.Color.fromCssColorString(PRODUCTS_COLOR).withAlpha(PRODUCTS_OPACITY);

      const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
      const entity = entities.add({
        id: `PRODUCTS:${id}`,
        polyline: {
          positions,
          width: PRODUCTS_WIDTH,
          material,
          clampToGround: true
        }
      });

      entity.swo = {
        kind: 'gis',
        layer: 'products',
        props: p,
        src,
        lic,
        name,
        operator: p.operator,
        product: p.product || 'petroleum products',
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

      add('products', entity);
    });
  }

  // Create polyline entities with LOD support
  const gasLines = [];
  const fullDetailEntities = new Map(); // Store full detail entities for LOD switching

  // Add full detail entities first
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
      sources: [src].filter(Boolean),
      lod: 'full'
    };

    fullDetailEntities.set(id, entity);
    gasLines.push(entity);
    add('na-gas', entity);
  });

  // Add LOD entities if available
  if (lodData?.features && lodData.features.length > 0) {
    lodData.features.forEach(f => {
      const g = f.geometry;
      if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

      const p = f.properties || {};
      const id = p.id || `na-gas-lod-${lodData.features.indexOf(f)}`;
      const name = p.name || p.operator || id;
      const src = p.source_url || f.source_url;
      const lic = p.license || f.license;

      // LOD lines use solid material for better performance
      const material = C.Color.fromCssColorString(NA_GAS_COLOR).withAlpha(NA_GAS_OPACITY * 0.8);

      const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
      const entity = entities.add({
        id: `NA-GAS-LOD:${id}`,
        polyline: {
          positions,
          width: NA_GAS_WIDTH * 0.8, // Slightly thinner for LOD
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
        lod: 'display'
      };

      // Hide LOD entities initially
      entity.show = false;
      gasLines.push(entity);
      add('na-gas', entity);
    });
  }

  // Add Sarnia/Dawn hub layer
  if (hubData) {
    // Add chemical valley plants
    if (hubData.plants) {
      hubData.plants.forEach(p => {
        const id = p.id || `hub-plant-${hubData.plants.indexOf(p)}`;
        const name = p.name || p.operator || id;
        const label = p.status ? `${name} (${p.status})` : name;

        pin(`HUB-PLANT:${id}`, p.lon, p.lat, HUB_COLOR, label, {
          kind: 'gis',
          layer: 'hub',
          props: p,
          src: p.source_url,
          lic: p.license,
          capacity: p.capacity,
          product: p.product
        }, 'hub', HUB_SIZE);
      });
    }

    // Add storage facilities
    if (hubData.storage) {
      hubData.storage.forEach(s => {
        const id = s.id || `hub-storage-${hubData.storage.indexOf(s)}`;
        const name = s.name || s.pool || id;
        const label = s.status ? `${name} (${s.status})` : name;

        pin(`HUB-STORAGE:${id}`, s.lon, s.lat, STORAGE_COLOR, label, {
          kind: 'gis',
          layer: 'hub',
          props: s,
          src: s.source_url,
          lic: s.license,
          total: s.total,
          base: s.base,
          working: s.working,
          injection: s.injection,
          withdrawal: s.withdrawal,
          pool: s.pool,
          filing: s.filing
        }, 'hub', HUB_SIZE);
      });
    }

    // Add compressor stations
    if (hubData.compressors) {
      hubData.compressors.forEach(c => {
        const id = c.id || `hub-compressor-${hubData.compressors.indexOf(c)}`;
        const name = c.name || c.operator || id;
        const label = c.status ? `${name} (${c.status})` : name;

        pin(`HUB-COMPRESSOR:${id}`, c.lon, c.lat, COMPRESSOR_COLOR, label, {
          kind: 'gis',
          layer: 'hub',
          props: c,
          src: c.source_url,
          lic: c.license,
          hp_kW: c.hp_kW
        }, 'hub', STATION_SIZE);
      });
    }

    // Add pipelines
    if (hubData.pipelines) {
      hubData.pipelines.forEach(pipe => {
        const g = pipe.geometry;
        if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

        const id = pipe.id || `hub-pipe-${hubData.pipelines.indexOf(pipe)}`;
        const name = pipe.name || pipe.operator || id;
        const src = pipe.source_url;
        const lic = pipe.license;

        const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
        const entity = entities.add({
          id: `HUB-PIPE:${id}`,
          polyline: {
            positions,
            width: NA_GAS_WIDTH,
            material: C.Color.fromCssColorString(NA_GAS_COLOR).withAlpha(NA_GAS_OPACITY),
            clampToGround: true
          }
        });

        entity.swo = {
          kind: 'gis',
          layer: 'hub',
          props: pipe,
          src,
          lic,
          name,
          operator: pipe.operator,
          product: pipe.product || 'natural gas',
          diameter: pipe.diameter,
          pressure: pipe.pressure,
          capacity: pipe.capacity,
          start_date: pipe.start_date,
          retired: pipe.retired,
          length: pipe.length,
          sources: [src].filter(Boolean)
        };

        add('hub', entity);
      });
    }
  }

  // Add incident layer with clustering support
  if (incidentData?.incidents) {
    incidentData.incidents.forEach(i => {
      const id = i.id || `incident-${incidentData.incidents.indexOf(i)}`;
      const date = i.date ? new Date(i.date).toLocaleDateString() : 'Unknown';
      const label = i.commodity ? `${i.operator} ${i.commodity} ${date}` : `${i.operator} ${date}`;

      // Build sources string for display
      const sourcesStr = Array.isArray(i.sources) && i.sources.length > 0
        ? i.sources.map(s => `<a href="${s.url}" target="_blank">${s.name || s.url}</a>`).join(', ')
        : 'No source available';

      pin(`INCIDENT:${id}`, i.lon, i.lat, INCIDENT_COLOR, label, {
        kind: 'incident',
        x: i,
        layer: 'incidents',
        date: i.date,
        operator: i.operator,
        commodity: i.commodity,
        location: i.location,
        sources: i.sources,
        approximate: i.approximate,
        volume: i.volume,
        cause: i.cause,
        sources_str: sourcesStr
      }, 'incidents', INCIDENT_SIZE);
    });
  }

  // Add Montreal hub layer
  if (mtlHubData) {
    // Add operating refinery (Suncor)
    if (mtlHubData.operatingRefinery) {
      const refinery = mtlHubData.operatingRefinery;
      pin(`MTL-REFINERY:${refinery.id}`, refinery.lon, refinery.lat, REFINERY_COLOR, refinery.name, {
        kind: 'refinery',
        x: refinery,
        layer: 'mtl_hub',
        capacity: refinery.capacity,
        products: refinery.products,
        sources: refinery.sources
      }, 'mtl_hub', MTL_HUB_SIZE);
    }

    // Add old refineries
    if (mtlHubData.oldRefineries) {
      mtlHubData.oldRefineries.forEach(r => {
        const id = r.id || `mtl-old-${mtlHubData.oldRefineries.indexOf(r)}`;
        const label = r.current_use ? `${r.name} (${r.closed_year}, ${r.current_use})` : `${r.name} (${r.closed_year})`;
        pin(`MTL-OLD:${id}`, r.lon, r.lat, OLD_REFINERY_COLOR, label, {
          kind: 'fac',
          x: r,
          layer: 'mtl_hub',
          closed_year: r.closed_year,
          current_use: r.current_use,
          sources: r.sources
        }, 'mtl_hub', MTL_HUB_SIZE);
      });
    }

    // Add pipelines
    if (mtlHubData.pipelines) {
      mtlHubData.pipelines.forEach(pipe => {
        const g = pipe.geometry;
        if (!g || g.type !== 'LineString' || !g.coordinates || g.coordinates.length < 2) return;

        const id = pipe.id || `mtl-pipe-${mtlHubData.pipelines.indexOf(pipe)}`;
        const name = pipe.name || pipe.operator || id;
        const src = pipe.source_url;
        const lic = pipe.license;

        // Determine material based on accuracy
        const accuracy = pipe.accuracy || (pipe.source_url?.includes('openstreetmap') ? 'osm' : 'estimate');
        const isDashed = accuracy === 'estimate';
        const material = isDashed
          ? new C.PolylineDashMaterialProperty({
              color: C.Color.fromCssColorString(getPipeColor(pipe.product)).withAlpha(0.7),
              dashLength: 14
            })
          : C.Color.fromCssColorString(getPipeColor(pipe.product)).withAlpha(0.7);

        const positions = g.coordinates.map(c => C.Cartesian3.fromDegreesArray(c));
        const entity = entities.add({
          id: `MTL-PIPE:${id}`,
          polyline: {
            positions,
            width: 2.5,
            material,
            clampToGround: true
          }
        });

        entity.swo = {
          kind: 'gis',
          layer: 'mtl_hub',
          props: pipe,
          src,
          lic,
          name,
          operator: pipe.operator,
          product: pipe.product,
          diameter: pipe.diameter,
          pressure: pipe.pressure,
          capacity: pipe.capacity,
          start_date: pipe.start_date,
          retired: pipe.retired,
          length: pipe.length,
          accuracy: accuracy,
          route_note: accuracy === 'osm' ? 'route follows OSM' : 'route estimated',
          sources: [src].filter(Boolean)
        };

        add('mtl_hub', entity);
      });
    }

    // Add tank farms
    if (mtlHubData.tankFarms) {
      mtlHubData.tankFarms.forEach(t => {
        const id = t.id || `mtl-tank-${mtlHubData.tankFarms.indexOf(t)}`;
        const label = t.operator ? `${t.name} (${t.operator})` : t.name;
        pin(`MTL-TANK:${id}`, t.lon, t.lat, STORAGE_COLOR, label, {
          kind: 'gis',
          layer: 'mtl_hub',
          props: t,
          src: t.source_url,
          lic: t.license,
          operator: t.operator,
          capacity: t.capacity,
          products: t.products,
          sources: t.sources
        }, 'mtl_hub', MTL_HUB_SIZE);
      });
    }

    // Add petrochemical plants
    if (mtlHubData.petrochemicals) {
      mtlHubData.petrochemicals.forEach(p => {
        const id = p.id || `mtl-petro-${mtlHubData.petrochemicals.indexOf(p)}`;
        const label = p.status ? `${p.name} (${p.status})` : p.name;
        pin(`MTL-PETRO:${id}`, p.lon, p.lat, PROCESSING_COLOR, label, {
          kind: 'gis',
          layer: 'mtl_hub',
          props: p,
          src: p.source_url,
          lic: p.license,
          status: p.status,
          products: p.products,
          capacity: p.capacity,
          sources: p.sources
        }, 'mtl_hub', MTL_HUB_SIZE);
      });
    }
  }

  function getPipeColor(product) {
    switch (product?.toLowerCase()) {
      case 'natural gas': return NA_GAS_COLOR;
      case 'crude oil': return CRUDE_COLOR;
      case 'petroleum products': return PRODUCTS_COLOR;
      case 'natural gas liquids': return NGL_HGL_COLOR;
      default: return NA_GAS_COLOR;
    }
  }

  return {
    entities: gasLines,
    info: {
      features: features.length,
      eia: eiaData?.features?.length || 0,
      osm: osmData?.features?.length || 0,
      nacei: naceiData?.features?.length || 0,
      kw_gas: kwGasData ? (kwGasData.pipelines?.length || 0) + (kwGasData.stations?.length || 0) : 0,
      ngl_hgl: ngLhglData?.features?.length || 0,
      compressors: compressorData?.features?.length || 0,
      pumps: pumpData?.features?.length || 0,
      storage: storageData?.features?.length || 0,
      lng: lngData?.features?.length || 0,
      processing: processingData?.features?.length || 0,
      crude: crudeData?.features?.length || 0,
      products: productsData?.features?.length || 0,
      hub: hubData ? (hubData.plants?.length || 0) + (hubData.storage?.length || 0) + (hubData.compressors?.length || 0) + (hubData.pipelines?.length || 0) : 0,
      mtl_hub: mtlHubData ? (mtlHubData.pipelines?.length || 0) + (mtlHubData.tankFarms?.length || 0) + (mtlHubData.petrochemicals?.length || 0) + (mtlHubData.oldRefineries?.length || 0) + (mtlHubData.operatingRefinery ? 1 : 0) : 0,
      lod_features: lodData?.features?.length || 0,
      incidents: incidentData?.incidents?.length || 0
    }
  };
}

// LOD switching setup
function setupLodSwitching(viewer) {
  const { camera, clock } = viewer;
  let lastCheck = 0;

  // Check camera height every frame
  viewer.scene.postRender.addEventListener(() => {
    const now = performance.now();
    if (now - lastCheck < 100) return; // Throttle to ~10fps
    lastCheck = now;

    const cameraHeight = camera.positionCartographic?.height || 0;
    const cameraChanged = Math.abs(cameraHeight - lastCameraHeight) > 1000; // 1km threshold

    if (cameraChanged) {
      lastCameraHeight = cameraHeight;
      updateLod(cameraHeight);
    }
  });
}

function updateLod(cameraHeight) {
  if (lodSwitching) return;
  lodSwitching = true;

  const { viewer } = window; // Access viewer from global scope
  if (!viewer) {
    lodSwitching = false;
    return;
  }

  const { entities } = viewer;
  const newLod = cameraHeight > NA_GAS_LOD.continent ? 'display' : 'full';

  if (newLod === currentLod) {
    lodSwitching = false;
    return;
  }

  currentLod = newLod;

  // Toggle entities based on LOD
  entities.values.forEach(entity => {
    if (!entity.swo || entity.swo.layer !== 'na-gas') return;

    const isLodEntity = entity.id.startsWith('NA-GAS-LOD:');
    const shouldShow = (isLodEntity && newLod === 'display') ||
                      (!isLodEntity && newLod === 'full');

    if (entity.show !== shouldShow) {
      entity.show = shouldShow;
    }
  });

  lodSwitching = false;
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

// Legend HTML for compressor stations layer
export function compressorLegend() {
  return `<div data-c="compressors"><i style="background:${COMPRESSOR_COLOR}"></i><label><input type="checkbox" checked> Compressor stations</label></div>`;
}

// Legend HTML for pump stations layer
export function pumpLegend() {
  return `<div data-c="pumps"><i style="background:${PUMP_COLOR}"></i><label><input type="checkbox" checked> Pump stations</label></div>`;
}

// Legend HTML for storage layer
export function storageLegend() {
  return `<div data-c="storage"><i style="background:${STORAGE_COLOR}"></i><label><input type="checkbox" checked> Underground storage</label></div>`;
}

// Legend HTML for LNG terminals layer
export function lngLegend() {
  return `<div data-c="lng"><i style="background:${LNG_COLOR}"></i><label><input type="checkbox" checked> LNG terminals</label></div>`;
}

// Legend HTML for processing plants layer
export function processingLegend() {
  return `<div data-c="processing"><i style="background:${PROCESSING_COLOR}"></i><label><input type="checkbox" checked> Gas processing plants</label></div>`;
}

// Legend HTML for crude oil layer
export function crudeLegend() {
  return `<div data-c="crude"><i style="background:${CRUDE_COLOR}"></i><label><input type="checkbox" checked> Crude oil pipelines</label></div>`;
}

// Legend HTML for products layer
export function productsLegend() {
  return `<div data-c="products"><i style="background:${PRODUCTS_COLOR}"></i><label><input type="checkbox" checked> Petroleum products pipelines</label></div>`;
}

// Legend HTML for Sarnia/Dawn hub layer
export function hubLegend() {
  return `<div data-c="hub"><i style="background:${HUB_COLOR}"></i><label><input type="checkbox" checked> Sarnia/Dawn hub</label></div>`;
}

// Legend HTML for Montreal hub layer
export function mtlHubLegend() {
  return `<div data-c="mtl_hub"><i style="background:${MTL_HUB_COLOR}"></i><label><input type="checkbox" checked> Montreal hub</label></div>`;
}

// Legend HTML for incidents layer
export function incidentLegend() {
  return `<div data-c="incidents"><i style="background:${INCIDENT_COLOR}"></i><label><input type="checkbox" checked> Pipeline incidents</label></div>`;
}

// v0.6 Old refineries (closed / converted / never-operated plants, all of North America): data/old_refineries.json
// (EIA Table 13, CER, company sources; ESTIMATE city coordinates). Pins join main.js group 'decom' (the Old refineries toggle).
const OLD_REFINERY_COLOR = '#6e6e6e';
export async function loadOldRefineries(ctx) {
  const { J, pin } = ctx;
  let d;
  try { d = await J('data/old_refineries.json'); } catch { return { sites: [], info: null }; }
  for (const s of d.sites) pin('OR:' + s.id, s.lon, s.lat, OLD_REFINERY_COLOR, '⊘ ' + s.name, { kind: 'fac', x: s }, 'decom', 11, '#ff3b3b');
  return { sites: d.sites, info: { n: d.sites.length, generated: d.generated, sources: d.sources } };
}

// Performance monitoring utility
export function monitorPerformance(label, callback) {
  const start = performance.now();
  const result = callback();
  const duration = performance.now() - start;
  console.debug(`[PERF] ${label}: ${duration.toFixed(2)}ms`);
  return result;
}
