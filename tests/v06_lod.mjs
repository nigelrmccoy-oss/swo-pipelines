import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const base = process.argv[2] || 'http://127.0.0.1:8770/?nohome';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });

const fails = [];
function ok(cond, msg) { if (!cond) fails.push(msg || 'assertion failed'); }

async function run() {
  const p = await b.newPage();
  p.on('pageerror', e => fails.push('pageerror ' + e.message));
  p.on('console', m => {
    if (m.type() === 'error') fails.push('console error: ' + m.text());
  });

  try {
    await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
    await p.waitForFunction(() => window.SWO, { timeout: 30000 });

    // Test 1: LOD metadata exists on layers
    const layers = await p.evaluate(() => {
      return Object.keys(window.SWO.D.layers || {}).filter(k =>
        window.SWO.D.layers[k]?.props?.lod
      );
    });
    ok(layers.length > 0, 'LOD metadata should exist on at least one layer');

    // Test 2: Camera height affects LOD (simulate continent vs close zoom)
    const continentHeight = 80000000;
    const closeHeight = 5000;

    await p.evaluate((height) => {
      if (window.SWO.D.view) {
        window.SWO.D.view.camera.height = height;
      }
    }, continentHeight);

    await p.waitForTimeout(1000);

    const continentLod = await p.evaluate(() => {
      return window.SWO.D.layers?.na_natgas?.props?.lod;
    });

    await p.evaluate((height) => {
      if (window.SWO.D.view) {
        window.SWO.D.view.camera.height = height;
      }
    }, closeHeight);

    await p.waitForTimeout(1000);

    const closeLod = await p.evaluate(() => {
      return window.SWO.D.layers?.na_natgas?.props?.lod;
    });

    ok(continentLod === 'display' && closeLod === 'full',
      `LOD should switch from 'display' at continent (${continentHeight}m) to 'full' at close zoom (${closeHeight}m)`);

    // Test 3: Pick at close zoom has sources array
    await p.evaluate(() => {
      if (window.SWO.D.pick) {
        window.SWO.D.pick({ kind: 'gis', layer: 'na_natgas', props: { operator: 'test' }, src: 'test' });
      }
    });

    const hasSources = await p.evaluate(() => {
      return window.SWO.D.faceplate?.props?.sources?.length > 0;
    });

    ok(hasSources, 'Pick at close zoom should have sources array');

    // Test 4: Valve clustering preserves public coordinates
    const valveCoords = await p.evaluate(() => {
      return window.SWO.D.layers?.na_valve_sites_osm?.features?.map(f => ({
        lon: f.geometry.coordinates[0],
        lat: f.geometry.coordinates[1],
        id: f.properties?.id
      }));
    });

    ok(valveCoords && valveCoords.length > 0,
      'Valve sites layer should exist with public coordinates');

    // Test 5: Performance check - no long freezes
    const perfData = await p.evaluate(() => {
      return new Promise(resolve => {
        const start = performance.now();
        const frames = [];
        let count = 0;
        const check = () => {
          const now = performance.now();
          frames.push(now - start);
          if (frames.length >= 30 || now - start > 5000) {
            resolve({ frames, duration: now - start });
          } else {
            requestAnimationFrame(check);
          }
      };
      requestAnimationFrame(check);
    });
  });

  const maxFrameTime = Math.max(...perfData.frames);
  ok(maxFrameTime < 500, `No frame should take longer than 500ms (max was ${maxFrameTime.toFixed(1)}ms)`);

  } catch (e) {
    fails.push('exception: ' + e.message);
  } finally {
    await p.close();
    await b.close();
  }

  process.exit(fails.length ? 1 : 0);
}

run().catch(e => {
  console.error('unhandled:', e);
  process.exit(1);
});
