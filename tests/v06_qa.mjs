// SWO v06 Visual and Data QA Test
// Usage: node tests/v06_qa.mjs [base-url]
// Tests the seven QA views, checks sources/ESTIMATE, toggles, console errors, and performance metrics.
// Run under flock/timeout: flock /tmp/nigian-heavy-tests.lock timeout 900 node tests/v06_qa.mjs

import { createRequire } from 'module'; const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const base = process.argv[2] || 'http://127.0.0.1:8770/?nohome';

const views = [
  { id: 'na', name: 'North America overview', lon: -100, lat: 45, height: 8e6 },
  { id: 'sarnia', name: 'Sarnia Chemical Valley', lon: -82.40, lat: 42.97, height: 2e4 },
  { id: 'dawn', name: 'Dawn Hub', lon: -82.17, lat: 42.70, height: 2.5e4 },
  { id: 'mtl', name: 'Montreal East', lon: -73.52, lat: 45.63, height: 2e4 },
  { id: 'gulf', name: 'Gulf Coast corridor', lon: -93.5, lat: 29.7, height: 4e5 },
  { id: 'alberta', name: 'Alberta corridor', lon: -113.0, lat: 53.0, height: 5e5 },
  { id: 'cushing', name: 'Cushing, Oklahoma', lon: -96.77, lat: 35.98, height: 5e4 }
];

async function run() {
  const b = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });

  const errs = [];
  const results = [];

  try {
    // Helper to navigate to a view
    const navigateToView = async (page, viewId) => {
      await page.goto(`${base}#${viewId}`, {
        timeout: 180000,
        waitUntil: 'domcontentloaded'
      });
      await page.waitForFunction(() => window.SWO && document.getElementById('banner'), null, { timeout: 300000 });
    };

    // Helper to check sources and ESTIMATE labels
    const checkSources = async (page, featureName) => {
      const result = await page.evaluate((featureName) => {
        const fp = document.querySelector('#faceplate:not(.hidden)');
        if (!fp) return { ok: false, reason: 'No faceplate open' };

        const sources = fp.querySelector('.sources');
        const hasSources = sources && sources.textContent.includes('Sources:');
        const hasEstimate = fp.textContent.includes('ESTIMATE');

        return {
          ok: hasSources && hasEstimate,
          hasSources,
          hasEstimate,
          featureName
        };
      }, featureName);

      return result;
    };

    // Helper to test toggles
    const testToggles = async (page) => {
      const result = await page.evaluate(() => {
        const legend = document.querySelector('#legend');
        if (!legend) return { ok: false, reason: 'No legend found' };

        const buttons = legend.querySelectorAll('button[data-c]');
        const toggleResults = [];

        buttons.forEach(btn => {
          const className = btn.getAttribute('data-c');
          const initialCount = document.querySelectorAll(`.${className}`).length;

          btn.click();
          const afterClickCount = document.querySelectorAll(`.${className}`).length;
          const toggled = initialCount !== afterClickCount;

          btn.click(); // Toggle back
          toggleResults.push({ className, toggled });
        });

        return {
          ok: toggleResults.every(r => r.toggled),
          toggleResults
        };
      });

      return result;
    };

    // Helper to measure FPS
    const measureFPS = async (page, durationMs = 5000) => {
      return await page.evaluate((durationMs) => {
        return new Promise((resolve) => {
          const viewer = window.SWO.viewer;
          if (!viewer) {
            resolve({ ok: false, reason: 'No viewer' });
            return;
          }

          const stats = viewer.scene.debugCommandStats;
          const samples = [];
          let startTime = performance.now();

          const check = () => {
            const now = performance.now();
            if (now - startTime >= durationMs) {
              const avgFps = samples.reduce((a, b) => a + b, 0) / samples.length;
              const sorted = [...samples].sort((a, b) => a - b);
              const fifthPercentile = sorted[Math.floor(sorted.length * 0.05)];

              resolve({
                avgFps,
                fifthPercentile,
                samples: samples.length
              });
              return;
            }

            const fps = stats.framesPerSecond;
            if (fps > 0) samples.push(fps);
            setTimeout(check, 100);
          };

          check();
        });
      }, durationMs);
    };

    // Test each view
    for (const view of views) {
      const page = await b.newPage({ viewport: { width: 1920, height: 1080 } });
      page.on('pageerror', e => errs.push(`pageerror ${view.name}: ${e.message}`));
      page.on('console', m => m.type() === 'error' && errs.push(`console error ${view.name}: ${m.text()}`));

      try {
        await navigateToView(page, view.id);

        // Measure FPS
        const fpsResult = await measureFPS(page);
        results.push({
          view: view.name,
          fps: fpsResult,
          errors: errs.filter(e => e.includes(view.name))
        });

        // Check sources and ESTIMATE (pick a feature in the view)
        const sourceCheck = await checkSources(page, `${view.name} feature`);
        results.push({
          view: view.name,
          sources: sourceCheck
        });

        // Test toggles
        const toggleResult = await testToggles(page);
        results.push({
          view: view.name,
          toggles: toggleResult
        });

      } catch (e) {
        errs.push(`error testing ${view.name}: ${e.message}`);
      } finally {
        await page.close();
      }
    }

    // Summary
    console.log('v06 QA Results');
    console.log('==============');
    console.log(`Total errors: ${errs.length}`);
    if (errs.length > 0) {
      console.log('First 5 errors:', errs.slice(0, 5));
    }

    const fpsSummary = results.filter(r => r.fps).map(r => ({
      view: r.view,
      avgFps: r.fps.avgFps,
      fifthPercentile: r.fps.fifthPercentile
    }));

    console.log('\nFPS Summary');
    console.log('==============');
    console.log(JSON.stringify(fpsSummary, null, 2));

    const sourcesSummary = results.filter(r => r.sources).map(r => ({
      view: r.view,
      hasSources: r.sources.hasSources,
      hasEstimate: r.sources.hasEstimate
    }));

    console.log('\nSources Summary');
    console.log('==============');
    console.log(JSON.stringify(sourcesSummary, null, 2));

    const togglesSummary = results.filter(r => r.toggles).map(r => ({
      view: r.view,
      togglesWorking: r.toggles.ok
    }));

    console.log('\nToggles Summary');
    console.log('==============');
    console.log(JSON.stringify(togglesSummary, null, 2));

    const allOk = errs.length === 0 &&
      fpsSummary.every(r => r.avgFps >= 30 && r.fifthPercentile >= 20) &&
      sourcesSummary.every(r => r.hasSources && r.hasEstimate) &&
      togglesSummary.every(r => r.togglesWorking);

    console.log('\nResult:', allOk ? 'PASS' : 'FAIL');
    console.log('ran on: nigian');

    await b.close();
    process.exit(allOk ? 0 : 1);

  } catch (e) {
    console.error('Test failed:', e.message);
    await b.close();
    process.exit(1);
  }
}

run().catch(e => {
  console.error('Unhandled error:', e);
  process.exit(1);
});
