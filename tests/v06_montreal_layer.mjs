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

async function run() {
  const b = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });

  try {
    const page = await b.newPage();
    await page.goto(base, { waitUntil: 'networkidle' });

    // Wait for SWO to be ready
    await page.waitForFunction(() => typeof window.SWO !== 'undefined');

    const SWO = await page.evaluate(() => window.SWO);

    // Test 1: Suncor operating refinery exists and is not on Old refineries layer
    const suncor = SWO.D.sites.find(s => s.id === 'SuncorMontreal');
    ok(suncor && suncor.kind === 'fac' && suncor.groups.includes('refineries'),
      'Suncor operating refinery exists on refineries layer');
    ok(!suncor || !suncor.groups.includes('old-refineries'),
      'Suncor is not on Old refineries layer');

    // Test 2: Shell Montreal East closure year and current use
    const shell = SWO.D.sites.find(s => s.id === 'ShellMontrealEast');
    ok(shell && shell.props && shell.props.closed === '2010',
      'Shell Montreal East has 2010 closure year');
    ok(shell && shell.props && shell.props.current_site_use === 'terminal',
      'Shell Montreal East has current use "terminal"');

    // Test 3: At least one 1983-era closed plant
    const imperial = SWO.D.sites.find(s => s.id === 'ImperialMontrealEast');
    ok(imperial && imperial.props && imperial.props.closed &&
       (imperial.props.closed.includes('1983') || imperial.props.closed.includes('1982')),
      'Imperial Montreal East has 1980s closure year');

    // Test 4: PMPL laterals documented (24-inch operating, 12-inch and 18-inch deactivated)
    const pMPL = SWO.D.lines.find(l => l.id === 'PMPL');
    ok(pMPL && pMPL.props && pMPL.props.segments &&
       pMPL.props.segments.some(s => s.status === 'operating' && s.diameter === '24-inch'),
      'PMPL has 24-inch operating segment');
    ok(pMPL && pMPL.props && pMPL.props.segments &&
       pMPL.props.segments.some(s => s.status === 'deactivated' && s.diameter === '12-inch'),
      'PMPL has 12-inch deactivated segment');
    ok(pMPL && pMPL.props && pMPL.props.segments &&
       pMPL.props.segments.some(s => s.status === 'deactivated' && s.diameter === '18-inch'),
      'PMPL has 18-inch deactivated segment');

    // Test 5: No data/private references
    const hasPrivate = await page.evaluate(() => {
      return Array.from(document.querySelectorAll('a[href]')).some(a =>
        a.href.includes('/data/private/')
      );
    });
    ok(!hasPrivate, 'No references to data/private/');

    // Test 6: No interpolated valves (only public OSM valves)
    const valves = SWO.D.sites.filter(s => s.kind === 'valve');
    ok(!valves || valves.every(v => v.src && v.src.includes('osm.org') || v.src.includes('cer-rec.gc.ca')),
      'All valves have public sources');

    // Test 7: Montreal hub layer exists
    ok(SWO.D.layers.includes('mtl_hub'), 'Montreal hub layer exists');

    // Test 8: Deep link still works
    await page.goto('http://127.0.0.1:8770/?nohome&view=mtl', { waitUntil: 'networkidle' });
    await page.waitForFunction(() => typeof window.SWO !== 'undefined');
    const SWO2 = await page.evaluate(() => window.SWO);
    ok(SWO2 && SWO2.view === 'mtl', 'Deep link ?view=mtl works');

    console.log('\nAll tests completed.');
  } finally {
    await b.close();
  }

  process.exit(fails.length ? 1 : 0);
}

run().catch(err => {
  console.error('Test run failed:', err);
  process.exit(1);
});
