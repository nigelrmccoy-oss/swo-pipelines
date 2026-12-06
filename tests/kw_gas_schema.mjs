const fs = require('fs');
const path = require('path');

const KW_GAS_PATH = path.join(__dirname, '..', 'data', 'kw_gas.json');

function isGeoJSONFeatureCollection(obj) {
  return (
    obj.type === 'FeatureCollection' &&
    Array.isArray(obj.features) &&
    obj.features.every(feature => {
      return (
        feature.type === 'Feature' &&
        feature.geometry &&
        feature.properties &&
        ['osm_id', 'kind', 'source_url', 'license'].every(prop => prop in feature.properties)
      );
    })
  );
}

function isCoordinateWithinRange(coord, minLat, maxLat, minLon, maxLon) {
  return coord[1] >= minLat && coord[1] <= maxLat && coord[0] >= minLon && coord[0] <= maxLon;
}

async function runSchemaCheck() {
  if (!fs.existsSync(KW_GAS_PATH)) {
    console.log('kw_gas: not fetched yet');
    process.exit(0);
  }

  try {
    const data = JSON.parse(fs.readFileSync(KW_GAS_PATH, 'utf8'));
    if (!isGeoJSONFeatureCollection(data)) {
      console.error('Invalid GeoJSON FeatureCollection');
      process.exit(1);
    }

    const kindCounts = {};
    data.features.forEach(feature => {
      const kind = feature.properties.kind;
      kindCounts[kind] = (kindCounts[kind] || 0) + 1;
    });

    Object.entries(kindCounts).forEach(([kind, count]) => {
      console.log(`${kind}: ${count}`);
    });

    process.exit(0);
  } catch (error) {
    console.error('Error parsing kw_gas.json:', error);
    process.exit(1);
  }
}

runSchemaCheck();
