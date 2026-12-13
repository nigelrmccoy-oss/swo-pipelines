// v06 tests: North America natural gas transmission layer
import { test, expect } from 'playwright/test';
import { base, errs, b } from './smoke.mjs';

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

test('v06: crude layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.crude !== undefined);
  const crude = await p.evaluate(() => window.D.layers.crude);
  expect(crude).toBeDefined();
  expect(crude.features).toHaveLengthGreaterThan(0);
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

test('v06: crude legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find crude toggle and click it
  await p.click('text=Crude oil');
  const hidden = await p.evaluate(() => {
    const crude = window.D.layers.crude;
    return crude?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Crude oil');
  const shown = await p.evaluate(() => {
    const crude = window.D.layers.crude;
    return !(crude?.hidden);
  });

  expect(shown).toBe(true);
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

test('v06: products layer loads', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.D?.layers?.products !== undefined);
  const products = await p.evaluate(() => window.D.layers.products);
  expect(products).toBeDefined();
  expect(products.features).toHaveLengthGreaterThan(0);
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

test('v06: products legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find products toggle and click it
  await p.click('text=Petroleum products');
  const hidden = await p.evaluate(() => {
    const products = window.D.layers.products;
    return products?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Petroleum products');
  const shown = await p.evaluate(() => {
    const products = window.D.layers.products;
    return !(products?.hidden);
  });

  expect(shown).toBe(true);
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

test('v06: Line 5 fixture still present', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  const hasLine5 = await p.evaluate(() => {
    // Check if Line 5 exists in either crude or products layer
    const crude = window.D.layers.crude;
    const products = window.D.layers.products;

    if (crude) {
      for (const f of crude.features) {
        const props = f.properties || {};
        if (props.name?.includes('Line 5') || props.ref?.includes('Line 5')) {
          return true;
        }
      }
    }

    if (products) {
      for (const f of products.features) {
        const props = f.properties || {};
        if (props.name?.includes('Line 5') || props.ref?.includes('Line 5')) {
          return true;
        }
      }
    }

    return false;
  });

  expect(hasLine5).toBe(true);
});

test('v06: crude legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find crude toggle and click it
  await p.click('text=Crude oil');
  const hidden = await p.evaluate(() => {
    const crude = window.D.layers.crude;
    return crude?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Crude oil');
  const shown = await p.evaluate(() => {
    const crude = window.D.layers.crude;
    return !(crude?.hidden);
  });

  expect(shown).toBe(true);
});

test('v06: products legend toggle works', async () => {
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });

  // Find products toggle and click it
  await p.click('text=Petroleum products');
  const hidden = await p.evaluate(() => {
    const products = window.D.layers.products;
    return products?.hidden || false;
  });

  expect(hidden).toBe(true);

  // Click again to show
  await p.click('text=Petroleum products');
  const shown = await p.evaluate(() => {
    const products = window.D.layers.products;
    return !(products?.hidden);
  });

  expect(shown).toBe(true);
});
