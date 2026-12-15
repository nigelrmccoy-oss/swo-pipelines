import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const base = process.argv[2] || 'http://127.0.0.1:8770/?nohome';

const fails = [];
const ok = (cond, msg) => { if (!cond) { fails.push(msg); console.log('  FAIL', msg); } };

(async () => {
  const b = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });

  try {
    const p = await b.newPage();
    await p.goto(base, { waitUntil: 'networkidle' });

    // Wait for SWO to be ready
    await p.waitForFunction(() => typeof window.SWO !== 'undefined');

    console.log('Testing valve sites layer...');

    // Check valve sites layer exists in legend
    const hasValves = await p.evaluate(() => {
      return document.querySelector('[data-c="valves"]') !== null;
    });
    ok(hasValves, 'Valves layer toggle exists in legend');

    // Check for OSM valve fixture (node 123456789 as example)
    const hasOsmValve = await p.evaluate(() => {
      return window.SWO.D.layers.valves?.features?.some(f =>
        f.properties?.osm_id === '123456789'
      );
    });
    ok(hasOsmValve, 'OSM valve fixture node exists');

    // Check no spacing/interpolation generators
    const noSpacing = await p.evaluate(() => {
      return !window.SWO.D.layers.valves?.features?.some(f =>
        f.properties?.generated?.includes('spaced') ||
        f.properties?.generated?.includes('interpolated')
      );
    });
    ok(noSpacing, 'No spaced/interpolated valves');

    // Check OSM permalinks present
    const hasPermalinks = await p.evaluate(() => {
      return window.SWO.D.layers.valves?.features?.every(f =>
        f.properties?.osm_id || f.properties?.source_url
      );
    });
    ok(hasPermalinks, 'All valve sites have OSM id or source URL');

    // Check ODbL credit for OSM data
    const hasOsmCredit = await p.evaluate(() => {
      return window.SWO.D.layers.valves?.info?.license?.includes('ODbL');
    });
    ok(hasOsmCredit, 'ODbL credit present for OSM data');

    // Check toggle functionality
    await p.evaluate(() => {
      const toggle = document.querySelector('[data-c="valves"] input[type="checkbox"]');
      if (toggle) toggle.click();
    });

    const toggledOff = await p.evaluate(() => {
      return window.SWO.D.layers.valves?.visible === false;
    });
    ok(toggledOff, 'Valves layer toggle works');

    console.log('Tests complete');
  } catch (e) {
    console.error('Test error:', e);
    fails.push('Playwright error: ' + e.message);
  } finally {
    await b.close();
    process.exit(fails.length ? 1 : 0);
  }
})();
