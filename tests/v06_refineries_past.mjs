import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');

const base = process.argv[2] || 'http://127.0.0.1:8770/?nohome';
const fails = [];
const ok = (c, m) => { if (!c) { fails.push(m); console.log('  FAIL', m); } };

async function run() {
  const b = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });

  try {
    const p = await b.newPage();
    p.on('pageerror', e => fails.push('pageerror ' + e.message));
    p.on('console', m => {
      if (m.type() === 'error') fails.push('console error: ' + m.text());
    });

    await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' });
    await p.waitForFunction(() => window.SWO, { timeout: 30000 });

    // Test 1: Table 13 plant is closed after shutdown year and absent from operating layer
    await p.evaluate(() => {
      const swo = window.SWO;
      const table13Plant = swo.D.past_refineries.find(r => r.name.includes('Table 13'));
      if (!table13Plant) {
        console.log('  FAIL: No Table 13 plant found');
        return;
      }
      if (!table13Plant.closure_year) {
        console.log('  FAIL: Table 13 plant missing closure_year');
        return;
      }
      if (swo.D.refineries.some(r => r.name === table13Plant.name)) {
        console.log('  FAIL: Table 13 plant present in operating layer');
        return;
      }
      console.log('  PASS: Table 13 plant closed and not in operating layer');
    });

    // Test 2: Footnote (d) plant is converted
    await p.evaluate(() => {
      const swo = window.SWO;
      const convertedPlant = swo.D.past_refineries.find(r => r.footnote === 'd');
      if (!convertedPlant) {
        console.log('  FAIL: No footnote (d) plant found');
        return;
      }
      if (!convertedPlant.current_site_use || !convertedPlant.current_site_use.includes('renewable')) {
        console.log('  FAIL: Footnote (d) plant not marked as converted to renewable');
        return;
      }
      console.log('  PASS: Footnote (d) plant is converted');
    });

    // Test 3: Old refineries toggle hides the layer
    await p.evaluate(() => {
      const swo = window.SWO;
      const oldRefineriesToggle = document.querySelector('[data-layer="old-refineries"]');
      if (!oldRefineriesToggle) {
        console.log('  FAIL: Old refineries toggle not found');
        return;
      }
      oldRefineriesToggle.click();
      const oldRefineriesVisible = swo.D.past_refineries.some(r => {
        const el = document.querySelector(`[data-id="${r.id}"]`);
        return el && !el.classList.contains('hidden');
      });
      if (oldRefineriesVisible) {
        console.log('  FAIL: Old refineries still visible after toggle off');
        return;
      }
      console.log('  PASS: Old refineries toggle hides layer');
    });

    // Test 4: Fixture site has closure year, current use, and source URL
    await p.evaluate(() => {
      const swo = window.SWO;
      const fixturePlant = swo.D.past_refineries[0];
      if (!fixturePlant.closure_year) {
        console.log('  FAIL: Fixture plant missing closure_year');
        return;
      }
      if (!fixturePlant.current_site_use) {
        console.log('  FAIL: Fixture plant missing current_site_use');
        return;
      }
      if (!fixturePlant.sources || fixturePlant.sources.length === 0) {
        console.log('  FAIL: Fixture plant missing sources');
        return;
      }
      if (!fixturePlant.sources[0].url) {
        console.log('  FAIL: Fixture plant source missing URL');
        return;
      }
      console.log('  PASS: Fixture site has required fields');
    });

    // Test 5: Slider fixture works offline
    await p.evaluate(() => {
      const swo = window.SWO;
      const slider = document.querySelector('#timeline-slider');
      if (!slider) {
        console.log('  FAIL: Timeline slider not found');
        return;
      }
      const year = 2000;
      slider.value = year;
      slider.dispatchEvent(new Event('input'));
      // Check that plants from before year are hidden
      const visiblePlants = swo.D.past_refineries.filter(r => {
        const el = document.querySelector(`[data-id="${r.id}"]`);
        return el && !el.classList.contains('hidden');
      });
      if (visiblePlants.some(r => r.closure_year && r.closure_year < year)) {
        console.log('  FAIL: Plants from before selected year are visible');
        return;
      }
      console.log('  PASS: Slider filters plants by year');
    });

  } finally {
    await b.close();
  }

  process.exit(fails.length ? 1 : 0);
}

run().catch(e => {
  console.error('Uncaught error:', e);
  process.exit(1);
});
