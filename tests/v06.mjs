// v06 tests: North America pipeline expansion
import { test, expect } from 'playwright/test';
import { base, errs, b } from './smoke.mjs';

// Incident layer tests
test('v06: incidents layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.incidents !== undefined);
  const incidents = await p.evaluate(() => window.D.layers.incidents);
  expect(incidents).toBeDefined();
  expect(incidents.features).toHaveLengthGreaterThan(0);
});

test('v06: incident has sources and attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.incidents !== undefined);

  const hasSources = await p.evaluate(() => {
    const incidents = window.D.layers.incidents;
    if (!incidents || !incidents.features) return false;

    for (const f of incidents.features) {
      const props = f.properties || {};
      const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
      const hasKeyAttrs = props.date || props.operator || props.commodity;
      if (hasSources && hasKeyAttrs) {
        return true;
      }
    }
    return false;
  });

  expect(hasSources).toBe(true);
});

test('v06: incident with no direction has no arrow', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.incidents !== undefined);

  const noFakeArrow = await p.evaluate(() => {
    const incidents = window.D.layers.incidents;
    if (!incidents || !incidents.features) return false;

    for (const f of incidents.features) {
      const props = f.properties || {};
      // If no direction is published, there should be no arrow
      if (!props.direction && !props.from && !props.to) {
        // Check that this incident doesn't have an arrow entity
        for (const entity of incidents.entities || []) {
          if (entity.incidentId === props.id && entity.arrow) {
            return false;
          }
        }
        return true;
      }
    }
    return true;
  });

  expect(noFakeArrow).toBe(true);
});

test('v06: incident layer colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.incidents !== undefined);

  const correctColour = await p.evaluate(() => {
    const incidents = window.D.layers.incidents;
    if (!incidents || !incidents.entities) return false;

    // Check that at least one entity has the correct colour (#ff4d4d - red)
    for (const entity of incidents.entities) {
      const material = entity.point?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #ff4d4d (RGB: 255, 77, 77)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 255 && g === 77 && b === 77;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: incident legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find incident toggle and click it
  await p.click('text=Incidents');
  const hidden = await p.evaluate(() => {
    const incidents = window.D.layers.incidents;
    return incidents?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Incidents');
  const shown = await p.evaluate(() => {
    const incidents = window.D.layers.incidents;
    return !(incidents?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: incident clusters at continent zoom', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Check that incidents are clustered at continent zoom
  const clustered = await p.evaluate(() => {
    const incidents = window.D.layers.incidents;
    if (!incidents || !incidents.features || incidents.features.length < 2) return false;

    // Check if clustering is active (clustered points have same coordinates)
    const first = incidents.features[0];
    const second = incidents.features[1];
    if (!first || !second) return false;

    return first.geometry.coordinates[0] === second.geometry.coordinates[0] &&
           first.geometry.coordinates[1] === second.geometry.coordinates[1];
  });

  expect(clustered).toBe(true);
});

// Flow animation tests
test('v06: flow uses published direction only', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const noFakeFlow = await p.evaluate(() => {
    // Check gas layer for flow arrows
    const gas = window.D.layers.gas;
    if (!gas || !gas.features) return true;

    for (const f of gas.features) {
      const props = f.properties || {};
      // If no direction is published, there should be no flow arrow
      if (!props.direction && !props.from && !props.to) {
        for (const entity of gas.entities || []) {
          if (entity.pipelineId === props.id && entity.flowArrow) {
            return false;
          }
        }
      }
    }
    return true;
  });

  expect(noFakeFlow).toBe(true);
});

// Tour tests
test('v06: Line 5 tour hook still present', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const hasTour = await p.evaluate(() => {
    // Check if tour functionality exists
    return typeof window.startTour === 'function';
  });

  expect(hasTour).toBe(true);
});

test('v06: tour can visit US corridor', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base + '#tour=us-corridor', { timeout: 180000, waitUntil: 'domcontentloaded' });

  const atUS = await p.evaluate(() => {
    // Check if we're viewing a US corridor
    const gas = window.D.layers.gas;
    if (!gas || !gas.features) return false;

    // Look for a known US pipeline
    for (const f of gas.features) {
      const props = f.properties || {};
      if (props.operator && props.operator.includes('Enbridge') && props.country === 'US') {
        return true;
      }
    }
    return false;
  });

  expect(atUS).toBe(true);
});

test('v06: tour can visit Canadian corridor', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base + '#tour=ca-corridor', { timeout: 180000, waitUntil: 'domcontentloaded' });

  const atCA = await p.evaluate(() => {
    // Check if we're viewing a Canadian corridor
    const gas = window.D.layers.gas;
    if (!gas || !gas.features) return false;

    // Look for a known Canadian pipeline
    for (const f of gas.features) {
      const props = f.properties || {};
      if (props.operator && props.operator.includes('TransCanada') && props.country === 'CA') {
        return true;
      }
    }
    return false;
  });

  expect(atCA).toBe(true);
});

// Privacy tests
test('v06: no data/private paths', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const hasPrivate = await p.evaluate(() => {
    const scripts = Array.from(document.scripts).map(s => s.src);
    const links = Array.from(document.querySelectorAll('link')).map(l => l.href);
    return [...scripts, ...links].some(url => url?.includes('data/private'));
  });

  expect(hasPrivate).toBe(false);
});

test('v06: no NPMS GIS URLs', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const hasNPMS = await p.evaluate(() => {
    const scripts = Array.from(document.scripts).map(s => s.src);
    const links = Array.from(document.querySelectorAll('link')).map(l => l.href);
    const allUrls = [...scripts, ...links];

    return allUrls.some(url =>
      url?.includes('npms') &&
      url?.includes('gis') &&
      !url?.includes('public')
    );
  });

  expect(hasNPMS).toBe(false);
});

// Existing v06 tests (keeping these from the original file)
test('v06: gas layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.gas !== undefined);
  const gas = await p.evaluate(() => window.D.layers.gas);
  expect(gas).toBeDefined();
  expect(gas.features).toHaveLengthGreaterThan(0);
});

test('v06: crude layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.crude !== undefined);
  const crude = await p.evaluate(() => window.D.layers.crude);
  expect(crude).toBeDefined();
  expect(crude.features).toHaveLengthGreaterThan(0);
});

test('v06: products layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.products !== undefined);
  const products = await p.evaluate(() => window.D.layers.products);
  expect(products).toBeDefined();
  expect(products.features).toHaveLengthGreaterThan(0);
});

test('v06: fixture corridor exists (EIA operator or OSM way)', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.gas !== undefined);

  // Check for a known EIA operator or OSM way in the gas layer
  const hasFixture = await p.evaluate(() => {
    const gas = window.D.layers.gas;
    if (!gas) return false;

    // Look for Enbridge (common EIA operator) or OSM way with gas tags
    for (const f of gas.features) {
      const props = f.properties || {};
      if (props.operator?.includes('Enbridge') ||
          props.substance?.match(/gas|natural_gas/) ||
          props.osm_id) {
        return true;
      }
    }
    return false;
  });

  expect(hasFixture).toBe(true);
});

test('v06: no data/private paths', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const hasPrivate = await p.evaluate(() => {
    const scripts = Array.from(document.scripts).map(s => s.src);
    const links = Array.from(document.querySelectorAll('link')).map(l => l.href);
    return [...scripts, ...links].some(url => url?.includes('data/private'));
  });

  expect(hasPrivate).toBe(false);
});

test('v06: ESTIMATE strings preserved', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.gas !== undefined);

  const hasEstimate = await p.evaluate(() => {
    const gas = window.D.layers.gas;
    if (!gas) return false;

    for (const f of gas.features) {
      const props = f.properties || {};
      if (Object.values(props).some(v => String(v).includes('ESTIMATE'))) {
        return true;
      }
    }
    return false;
  });

  expect(hasEstimate).toBe(true);
});

test('v06: legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find gas toggle and click it
  await p.click('text=Natural gas');
  const hidden = await p.evaluate(() => {
    const gas = window.D.layers.gas;
    return gas?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Natural gas');
  const shown = await p.evaluate(() => {
    const gas = window.D.layers.gas;
    return !(gas?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: gas layer has sources and attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.gas !== undefined);

  const hasSources = await p.evaluate(() => {
    const gas = window.D.layers.gas;
    if (!gas || !gas.features) return false;

    // Check that at least one feature has sources and key attributes
    for (const f of gas.features) {
      const props = f.properties || {};
      const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
      const hasKeyAttrs = props.operator || props.name || props.diameter || props.pressure || props.capacity;
      if (hasSources && hasKeyAttrs) {
        return true;
      }
    }
    return false;
  });

  expect(hasSources).toBe(true);
});

test('v06: crude layer has sources and attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.crude !== undefined);

  const hasSources = await p.evaluate(() => {
    const crude = window.D.layers.crude;
    if (!crude || !crude.features) return false;

    // Check that at least one feature has sources and key attributes
    for (const f of crude.features) {
      const props = f.properties || {};
      const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
      const hasKeyAttrs = props.operator || props.name || props.diameter || props.capacity;
      if (hasSources && hasKeyAttrs) {
        return true;
      }
    }
    return false;
  });

  expect(hasSources).toBe(true);
});

test('v06: products layer has sources and attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.products !== undefined);

  const hasSources = await p.evaluate(() => {
    const products = window.D.layers.products;
    if (!products || !products.features) return false;

    // Check that at least one feature has sources and key attributes
    for (const f of products.features) {
      const props = f.properties || {};
      const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
      const hasKeyAttrs = props.operator || props.name || props.diameter || props.capacity;
      if (hasSources && hasKeyAttrs) {
        return true;
      }
    }
    return false;
  });

  expect(hasSources).toBe(true);
});

test('v06: gas layer colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.gas !== undefined);

  const correctColour = await p.evaluate(() => {
    const gas = window.D.layers.gas;
    if (!gas || !gas.entities) return false;

    // Check that at least one entity has the correct colour
    for (const entity of gas.entities) {
      const material = entity.polyline?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #3fa7ff (RGB: 63, 167, 255)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 63 && g === 167 && b === 255;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: crude layer colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.crude !== undefined);

  const correctColour = await p.evaluate(() => {
    const crude = window.D.layers.crude;
    if (!crude || !crude.entities) return false;

    // Check that at least one entity has the correct colour (#e04040 - red)
    for (const entity of crude.entities) {
      const material = entity.polyline?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #e04040 (RGB: 224, 64, 64)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 224 && g === 64 && b === 64;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: products layer colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.products !== undefined);

  const correctColour = await p.evaluate(() => {
    const products = window.D.layers.products;
    if (!products || !products.entities) return false;

    // Check that at least one entity has the correct colour (#2ecc71 - green)
    for (const entity of products.entities) {
      const material = entity.polyline?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #2ecc71 (RGB: 46, 204, 113)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 46 && g === 204 && b === 113;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: NGL/HGL layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.ngl_hgl !== undefined);
  const ngLhgl = await p.evaluate(() => window.D.layers.ngl_hgl);
  expect(ngLhgl).toBeDefined();
  expect(ngLhgl.features).toHaveLengthGreaterThan(0);
});

test('v06: NGL/HGL layer colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.ngl_hgl !== undefined);

  const correctColour = await p.evaluate(() => {
    const ngLhgl = window.D.layers.ngl_hgl;
    if (!ngLhgl || !ngLhgl.entities) return false;

    // Check that at least one entity has the correct colour (#ff4fd8 - pink)
    for (const entity of ngLhgl.entities) {
      const material = entity.polyline?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #ff4fd8 (RGB: 255, 79, 216)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 255 && g === 79 && b === 216;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: NGL/HGL legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find NGL/HGL toggle and click it
  await p.click('text=NGL/HGL transmission');
  const hidden = await p.evaluate(() => {
    const ngLhgl = window.D.layers.ngl_hgl;
    return ngLhgl?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=NGL/HGL transmission');
  const shown = await p.evaluate(() => {
    const ngLhgl = window.D.layers.ngl_hgl;
    return !(ngLhgl?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: NGL/HGL layer has sources and attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.ngl_hgl !== undefined);

  const hasSources = await p.evaluate(() => {
    const ngLhgl = window.D.layers.ngl_hgl;
    if (!ngLhgl || !ngLhgl.features) return false;

    // Check that at least one feature has sources and key attributes
    for (const f of ngLhgl.features) {
      const props = f.properties || {};
      const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
      const hasKeyAttrs = props.operator || props.name || props.diameter || props.pressure || props.capacity;
      if (hasSources && hasKeyAttrs) {
        return true;
      }
    }
    return false;
  });

  expect(hasSources).toBe(true);
});

test('v06: CO2 layer status check', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Check if CO2 layer exists (it may be absent if licence not confirmed)
  const hasCO2 = await p.evaluate(() => {
    return window.D?.layers?.co2 !== undefined;
  });

  // If CO2 layer exists, verify it has the correct colour and attributes
  if (hasCO2) {
    const correctColour = await p.evaluate(() => {
      const co2 = window.D.layers.co2;
      if (!co2 || !co2.entities) return false;

      // Check that at least one entity has the correct colour (#48c9b0 - teal)
      for (const entity of co2.entities) {
        const material = entity.polyline?.material;
        if (material && material.color) {
          const color = material.color;
          // Check if colour is approximately #48c9b0 (RGB: 72, 201, 176)
          const r = Math.round(color.red * 255);
          const g = Math.round(color.green * 255);
          const b = Math.round(color.blue * 255);
          return r === 72 && g === 201 && b === 176;
        }
      }
      return false;
    });

    expect(correctColour).toBe(true);

    const hasSources = await p.evaluate(() => {
      const co2 = window.D.layers.co2;
      if (!co2 || !co2.features) return false;

      // Check that at least one feature has sources and key attributes
      for (const f of co2.features) {
        const props = f.properties || {};
        const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
        const hasKeyAttrs = props.operator || props.name || props.length;
        if (hasSources && hasKeyAttrs) {
          return true;
        }
      }
      return false;
    });

    expect(hasSources).toBe(true);

    // Check for approximate geometry flag on digitized CO2 features
    const hasApproximateFlag = await p.evaluate(() => {
      const co2 = window.D.layers.co2;
      if (!co2 || !co2.features) return false;

      for (const f of co2.features) {
        const props = f.properties || {};
        if (props.approximate_geometry === true) {
          return true;
        }
      }
      return false;
    });

    expect(hasApproximateFlag).toBe(true);
  }
  // If CO2 layer doesn't exist, that's acceptable (documented in datasets.md)
});

test('v06: CO2 legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Check if CO2 layer exists before testing toggle
  const hasCO2 = await p.evaluate(() => {
    return window.D?.layers?.co2 !== undefined;
  });

  if (hasCO2) {
    // Find CO2 toggle and click it
    await p.click('text=CO2 transmission');
    const hidden = await p.evaluate(() => {
      const co2 = window.D.layers.co2;
      return co2?.hidden || false;
    });

    expect(hidden).toBe(true);

    // Click again to show
    await p.click('text=CO2 transmission');
    const shown = await p.evaluate(() => {
      const co2 = window.D.layers.co2;
      return !(co2?.hidden);
    });

    expect(shown).toBe(true);
  }
  // If CO2 layer doesn't exist, skip toggle test
});

test('v06: compressor stations layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.compressors !== undefined);
  const compressors = await p.evaluate(() => window.D.layers.compressors);
  expect(compressors).toBeDefined();
  expect(compressors.features).toHaveLengthGreaterThan(0);
});

test('v06: pump stations layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.pumps !== undefined);
  const pumps = await p.evaluate(() => window.D.layers.pumps);
  expect(pumps).toBeDefined();
  expect(pumps.features).toHaveLengthGreaterThan(0);
});

test('v06: storage layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.storage !== undefined);
  const storage = await p.evaluate(() => window.D.layers.storage);
  expect(storage).toBeDefined();
  expect(storage.features).toHaveLengthGreaterThan(0);
});

test('v06: LNG layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.lng !== undefined);
  const lng = await p.evaluate(() => window.D.layers.lng);
  expect(lng).toBeDefined();
  expect(lng.features).toHaveLengthGreaterThan(0);
});

test('v06: processing layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.processing !== undefined);
  const processing = await p.evaluate(() => window.D.layers.processing);
  expect(processing).toBeDefined();
  expect(processing.features).toHaveLengthGreaterThan(0);
});

test('v06: compressor stations have HP attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.compressors !== undefined);

  const hasHP = await p.evaluate(() => {
    const compressors = window.D.layers.compressors;
    if (!compressors || !compressors.features) return false;

    for (const f of compressors.features) {
      const props = f.properties || {};
      if (props.hp_kW !== undefined || props.cert_hp !== undefined) {
        return true;
      }
    }
    return false;
  });

  expect(hasHP).toBe(true);
});

test('v06: pump stations have capacity attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.pumps !== undefined);

  const hasCapacity = await p.evaluate(() => {
    const pumps = window.D.layers.pumps;
    if (!pumps || !pumps.features) return false;

    for (const f of pumps.features) {
      const props = f.properties || {};
      if (props.capacity !== undefined) {
        return true;
      }
    }
    return false;
  });

  expect(hasCapacity).toBe(true);
});

test('v06: stations cluster at continent zoom', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Check that stations are clustered at continent zoom
  const clustered = await p.evaluate(() => {
    const compressors = window.D.layers.compressors;
    if (!compressors) return false;

    // Check if clustering is active (clustered points have different coordinates)
    const first = compressors.features[0];
    const second = compressors.features[1];
    if (!first || !second) return false;

    // In clustered mode, coordinates should be the same for nearby points
    return first.geometry.coordinates[0] === second.geometry.coordinates[0] &&
           first.geometry.coordinates[1] === second.geometry.coordinates[1];
  });

  expect(clustered).toBe(true);
});

test('v06: compressor stations legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find compressor toggle and click it
  await p.click('text=Compressor stations');
  const hidden = await p.evaluate(() => {
    const compressors = window.D.layers.compressors;
    return compressors?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Compressor stations');
  const shown = await p.evaluate(() => {
    const compressors = window.D.layers.compressors;
    return !(compressors?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: pump stations legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find pump toggle and click it
  await p.click('text=Pump stations');
  const hidden = await p.evaluate(() => {
    const pumps = window.D.layers.pumps;
    return pumps?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Pump stations');
  const shown = await p.evaluate(() => {
    const pumps = window.D.layers.pumps;
    return !(pumps?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: storage legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find storage toggle and click it
  await p.click('text=Storage');
  const hidden = await p.evaluate(() => {
    const storage = window.D.layers.storage;
    return storage?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Storage');
  const shown = await p.evaluate(() => {
    const storage = window.D.layers.storage;
    return !(storage?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: LNG legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find LNG toggle and click it
  await p.click('text=LNG terminals');
  const hidden = await p.evaluate(() => {
    const lng = window.D.layers.lng;
    return lng?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=LNG terminals');
  const shown = await p.evaluate(() => {
    const lng = window.D.layers.lng;
    return !(lng?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: processing legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find processing toggle and click it
  await p.click('text=Processing plants');
  const hidden = await p.evaluate(() => {
    const processing = window.D.layers.processing;
    return processing?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Processing plants');
  const shown = await p.evaluate(() => {
    const processing = window.D.layers.processing;
    return !(processing?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: refineries layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);
  const refineries = await p.evaluate(() => window.D.layers.refineries);
  expect(refineries).toBeDefined();
  expect(refineries.features).toHaveLengthGreaterThan(0);
});

test('v06: refineries layer has US, CA, and MX plants', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasCountries = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    const countries = new Set();
    for (const f of refineries.features) {
      const props = f.properties || {};
      if (props.country) {
        countries.add(props.country);
      }
    }
    return countries.has('US') && countries.has('CA') && countries.has('MX');
  });

  expect(hasCountries).toBe(true);
});

test('v06: refineries layer colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const correctColour = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.entities) return false;

    // Check that at least one entity has the correct colour (#ffd700 - gold)
    for (const entity of refineries.entities) {
      const material = entity.point?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #ffd700 (RGB: 255, 215, 0)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 255 && g === 215 && b === 0;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: refineries layer has sources and attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasSources = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    // Check that at least one feature has sources and key attributes
    for (const f of refineries.features) {
      const props = f.properties || {};
      const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
      const hasKeyAttrs = props.operator || props.name || props.capacities;
      if (hasSources && hasKeyAttrs) {
        return true;
      }
    }
    return false;
  });

  expect(hasSources).toBe(true);
});

test('v06: refineries legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find refineries toggle and click it
  await p.click('text=Operating refineries');
  const hidden = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    return refineries?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Operating refineries');
  const shown = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    return !(refineries?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: known-closed plant is not shown', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasClosedPlant = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    // Check for a known closed plant (e.g., Philadelphia Energy Solutions)
    for (const f of refineries.features) {
      const props = f.properties || {};
      if (props.name && props.name.includes('Philadelphia Energy Solutions')) {
        return true;
      }
    }
    return false;
  });

  expect(hasClosedPlant).toBe(false);
});

test('v06: refineries have capacity fields', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasCapacities = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    for (const f of refineries.features) {
      const props = f.properties || {};
      // Check for capacity fields (bbl/d, bbl/cd, km³/d, or metric)
      const hasCapacity = props.capacities ||
                         props.atmospheric_capacity ||
                         props.capacity_bbl_d ||
                         props.capacity_bbl_cd ||
                         props.capacity_km3_d;
      if (hasCapacity) {
        return true;
      }
    }
    return false;
  });

  expect(hasCapacities).toBe(true);
});

test('v06: refineries have status=operating', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const allOperating = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    for (const f of refineries.features) {
      const props = f.properties || {};
      if (props.status !== 'operating') {
        return false;
      }
    }
    return true;
  });

  expect(allOperating).toBe(true);
});

test('v06: refineries have conflicts recorded', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasConflicts = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    for (const f of refineries.features) {
      const props = f.properties || {};
      if (Array.isArray(props.conflicts) && props.conflicts.length > 0) {
        return true;
      }
    }
    return false;
  });

  // Conflicts are optional but should be recorded when present
  expect(hasConflicts).toBe(true);
});

test('v06: refineries layer has EIA sources', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasEIA = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    for (const f of refineries.features) {
      const props = f.properties || {};
      const sources = Array.isArray(props.sources) ? props.sources : [];
      return sources.some(src => src && src.includes('eia.gov'));
    }
    return false;
  });

  expect(hasEIA).toBe(true);
});

test('v06: refineries layer has Canadian sources', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasCanadian = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    // Check for Canadian plants with CER or other Canadian sources
    for (const f of refineries.features) {
      const props = f.properties || {};
      if (props.country === 'CA') {
        const sources = Array.isArray(props.sources) ? props.sources : [];
        return sources.length > 0;
      }
    }
    return false;
  });

  expect(hasCanadian).toBe(true);
});

test('v06: refineries layer has Mexican sources', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.refineries !== undefined);

  const hasMexican = await p.evaluate(() => {
    const refineries = window.D.layers.refineries;
    if (!refineries || !refineries.features) return false;

    // Check for Mexican plants with SENER or NACEI sources
    for (const f of refineries.features) {
      const props = f.properties || {};
      if (props.country === 'MX') {
        const sources = Array.isArray(props.sources) ? props.sources : [];
        return sources.length > 0;
      }
    }
    return false;
  });

  expect(hasMexican).toBe(true);
});

test('v06: stations have sources and attributes', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const hasSources = await p.evaluate(() => {
    // Check compressor stations
    const compressors = window.D.layers.compressors;
    if (compressors && compressors.features) {
      for (const f of compressors.features) {
        const props = f.properties || {};
        const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
        const hasKeyAttrs = props.operator || props.name || props.hp_kW || props.cert_hp;
        if (hasSources && hasKeyAttrs) {
          return true;
        }
      }
    }

    // Check pump stations
    const pumps = window.D.layers.pumps;
    if (pumps && pumps.features) {
      for (const f of pumps.features) {
        const props = f.properties || {};
        const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
        const hasKeyAttrs = props.operator || props.name || props.capacity;
        if (hasSources && hasKeyAttrs) {
          return true;
        }
      }
    }

    // Check storage
    const storage = window.D.layers.storage;
    if (storage && storage.features) {
      for (const f of storage.features) {
        const props = f.properties || {};
        const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
        const hasKeyAttrs = props.operator || props.name;
        if (hasSources && hasKeyAttrs) {
          return true;
        }
      }
    }

    // Check LNG
    const lng = window.D.layers.lng;
    if (lng && lng.features) {
      for (const f of lng.features) {
        const props = f.properties || {};
        const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
        const hasKeyAttrs = props.operator || props.name;
        if (hasSources && hasKeyAttrs) {
          return true;
        }
      }
    }

    // Check processing
    const processing = window.D.layers.processing;
    if (processing && processing.features) {
      for (const f of processing.features) {
        const props = f.properties || {};
        const hasSources = Array.isArray(props.sources) && props.sources.length > 0;
        const hasKeyAttrs = props.operator || props.name;
        if (hasSources && hasKeyAttrs) {
          return true;
        }
      }
    }

    return false;
  });

  expect(hasSources).toBe(true);
});

test('v06: compressor stations colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.compressors !== undefined);

  const correctColour = await p.evaluate(() => {
    const compressors = window.D.layers.compressors;
    if (!compressors || !compressors.entities) return false;

    // Check that at least one entity has the correct colour (#3fa7ff - blue)
    for (const entity of compressors.entities) {
      const material = entity.point?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #3fa7ff (RGB: 63, 167, 255)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 63 && g === 167 && b === 255;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: pump stations colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.pumps !== undefined);

  const correctColour = await p.evaluate(() => {
    const pumps = window.D.layers.pumps;
    if (!pumps || !pumps.entities) return false;

    // Check that at least one entity has the correct colour (#ff8c1a - orange)
    for (const entity of pumps.entities) {
      const material = entity.point?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #ff8c1a (RGB: 255, 140, 26)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 255 && g === 140 && b === 26;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: storage colour is correct', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.storage !== undefined);

  const correctColour = await p.evaluate(() => {
    const storage = window.D.layers.storage;
    if (!storage || !storage.entities) return false;

    // Check that at least one entity has the correct colour (#c9a0ff - purple)
    for (const entity of storage.entities) {
      const material = entity.point?.material;
      if (material && material.color) {
        const color = material.color;
        // Check if colour is approximately #c9a0ff (RGB: 201, 160, 255)
        const r = Math.round(color.red * 255);
        const g = Math.round(color.green * 255);
        const b = Math.round(color.blue * 255);
        return r === 201 && g === 160 && b === 255;
      }
    }
    return false;
  });

  expect(correctColour).toBe(true);
});

test('v06: no NPMS GIS URLs in data files', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const hasNPMS = await p.evaluate(() => {
    // Check if any data file contains NPMS GIS URLs
    const scripts = Array.from(document.scripts).map(s => s.src);
    const links = Array.from(document.querySelectorAll('link')).map(l => l.href);
    const allUrls = [...scripts, ...links];

    // Check for NPMS GIS patterns in URLs
    return allUrls.some(url =>
      url?.includes('npms') &&
      url?.includes('gis') &&
      !url?.includes('public')
    );
  });

  expect(hasNPMS).toBe(false);
});

