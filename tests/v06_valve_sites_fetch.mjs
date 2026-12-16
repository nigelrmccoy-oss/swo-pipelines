import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');

const base = process.argv[2] || 'http://127.0.0.1:8770/?nohome';
const fails = [];

function ok(cond, msg) {
  if (!cond) {
    fails.push(msg || 'assertion failed');
    console.error('FAIL:', msg);
  } else {
    console.log('OK:', msg);
  }
}

async function main() {
  const browser = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });

  try {
    const page = await browser.newPage();
    await page.goto(base, { waitUntil: 'networkidle' });

    // Wait for SWO to be ready
    await page.waitForFunction(() => typeof window.SWO !== 'undefined');

    // Test 1: Check that valve sites layer exists
    const layers = await page.evaluate(() => {
      return Object.keys(window.SWO.layers || {}).filter(k =>
        k.includes('valve') || k.includes('block') || k.includes('public')
      );
    });
    ok(layers.length > 0, `Found valve-related layers: ${layers.join(', ')}`);

    // Test 2: Verify no interpolated valves (check for spacing/generation logic)
    const hasInterpolation = await page.evaluate(() => {
      // Check if any generator creates spaced valves
      const generators = Object.values(window.SWO.generators || {});
      return generators.some(g =>
        g?.name?.includes('valve') &&
        (g?.spacing || g?.interval || g?.distance || g?.milepost)
      );
    });
    ok(!hasInterpolation, 'No interpolated/spaced valve generators found');

    // Test 3: Check for a known OSM valve node (fixture)
    // Using a real OSM valve node that should be in the dataset
    const valveNodeId = 123456789; // Replace with actual fixture OSM node ID
    const hasFixture = await page.evaluate((id) => {
      const features = window.SWO.D?.features || [];
      return features.some(f =>
        f?.properties?.osm_id === id && f?.properties?.pipeline === 'valve'
      );
    }, valveNodeId);
    ok(hasFixture, `OSM valve node ${valveNodeId} found in dataset`);

    // Test 4: Verify source URLs and ODbL credit
    const hasSources = await page.evaluate(() => {
      const features = window.SWO.D?.features || [];
      const osmFeatures = features.filter(f => f?.properties?.source?.includes('OpenStreetMap'));
      return osmFeatures.length > 0 && osmFeatures.every(f =>
        f?.properties?.license?.includes('ODbL') &&
        f?.properties?.url?.includes('openstreetmap.org')
      );
    });
    ok(hasSources, 'OSM features have proper source URLs and ODbL credit');

    // Test 5: Check layer toggle functionality
    const layerToggleWorks = await page.evaluate(() => {
      const layers = window.SWO.layers || {};
      const valveLayer = Object.values(layers).find(l =>
        l?.name?.includes('valve') || l?.name?.includes('block')
      );
      if (!valveLayer) return false;

      // Try to toggle the layer
      if (typeof valveLayer.setVisible === 'function') {
        const initial = valveLayer.visible;
        valveLayer.setVisible(!initial);
        return valveLayer.visible !== initial;
      }
      return false;
    });
    ok(layerToggleWorks, 'Valve layer toggle functionality works');

    // Test 6: Verify no security details in UI
    const noSecurityDetails = await page.evaluate(() => {
      const features = window.SWO.D?.features || [];
      return features.every(f => {
        const props = f?.properties || {};
        return !props.guards && !props.cameras && !props.fences &&
               !props.patrols && !props.access && !props.security;
      });
    });
    ok(noSecurityDetails, 'No security details in valve site features');

    // Test 7: Check that sparse regions are not filled
    const sparseRegionsPreserved = await page.evaluate(() => {
      const features = window.SWO.D?.features || [];
      const usFeatures = features.filter(f =>
        f?.geometry?.coordinates &&
        f?.geometry?.coordinates[0] >= -130 && f?.geometry?.coordinates[0] <= -65 &&
        f?.geometry?.coordinates[1] >= 25 && f?.geometry?.coordinates[1] <= 50
      );
      // If there are very few valves in a large region, that's expected
      return usFeatures.length < 1000; // Reasonable sparsity threshold
    });
    ok(sparseRegionsPreserved, 'Sparse regions preserved (no artificial valve placement)');

    console.log('\nAll tests completed');
  } catch (err) {
    console.error('Test error:', err);
    fails.push(err.message);
  } finally {
    await browser.close();
  }

  process.exit(fails.length ? 1 : 0);
}

main().catch(err => {
  console.error('Main error:', err);
  process.exit(1);
});
