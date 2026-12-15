import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');

const base = process.argv[2] || 'http://127.0.0.1:8770/?nohome';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const errs = [];
const fails = [];
const ok = (c, m) => { if (!c) { fails.push(m); console.log('  FAIL', m); } };

async function load(vp, hash = '') {
  const p = await b.newPage({ viewport: vp });
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  await p.goto(base + hash, { timeout: 180000, waitUntil: 'domcontentloaded' });
  await p.waitForFunction('window.SWO && window.SWO.D', { timeout: 180000 });
  return p;
}

async function checkSarniaLayer(p) {
  const D = await p.evaluate(() => window.SWO.D);
  ok(D.layers['sarnia'], 'Sarnia/Dawn hub layer exists');
  ok(D.layers['sarnia'].info, 'Sarnia layer has info');
  ok(D.layers['sarnia'].info.dawn, 'Dawn hub info exists');
  ok(D.layers['sarnia'].info.tecumseh, 'Tecumseh hub info exists');
  ok(D.layers['sarnia'].info.plants, 'Plants info exists');
  ok(D.layers['sarnia'].info.plants.imperial, 'Imperial Oil plant exists');
  ok(D.layers['sarnia'].info.plants.suncor, 'Suncor plant exists');
  ok(D.layers['sarnia'].info.plants.shell, 'Shell plant exists');
}

async function checkDawnAggregates(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const dawn = D.layers['sarnia'].info.dawn;
  ok(dawn.total > 0, 'Dawn total capacity > 0');
  ok(dawn.base > 0, 'Dawn base capacity > 0');
  ok(dawn.working > 0, 'Dawn working capacity > 0');
  ok(dawn.injection > 0, 'Dawn injection rate > 0');
  ok(dawn.withdrawal > 0, 'Dawn withdrawal rate > 0');
  ok(dawn.sources, 'Dawn has sources');
  ok(dawn.sources.includes('Enbridge Gas Storage Reporting'), 'Dawn sources include Enbridge');
}

async function checkTecumsehAggregates(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const tecumseh = D.layers['sarnia'].info.tecumseh;
  ok(tecumseh.total > 0, 'Tecumseh total capacity > 0');
  ok(tecumseh.base > 0, 'Tecumseh base capacity > 0');
  ok(tecumseh.working > 0, 'Tecumseh working capacity > 0');
  ok(tecumseh.injection > 0, 'Tecumseh injection rate > 0');
  ok(tecumseh.withdrawal > 0, 'Tecumseh withdrawal rate > 0');
  ok(tecumseh.sources, 'Tecumseh has sources');
  ok(tecumseh.sources.includes('Enbridge Gas Storage Reporting'), 'Tecumseh sources include Enbridge');
}

async function checkNamedPool(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const pools = D.layers['sarnia'].info.pools || [];
  ok(pools.length > 0, 'At least one named pool exists');
  const pool = pools[0];
  ok(pool.name, 'Pool has a name');
  ok(pool.total || pool.total === 0, 'Pool has total capacity');
  ok(pool.filing, 'Pool has filing reference');
  ok(pool.filing.includes('EB-'), 'Pool filing is OEB reference');
}

async function checkImperialPlant(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const imperial = D.layers['sarnia'].info.plants.imperial;
  ok(imperial.capacity > 0, 'Imperial capacity > 0');
  ok(imperial.operator === 'Imperial Oil', 'Imperial operator correct');
  ok(imperial.status === 'operating', 'Imperial status is operating');
  ok(imperial.sources, 'Imperial has sources');
  ok(imperial.sources.includes('imperialoil.ca'), 'Imperial sources include company page');
}

async function checkSuncorPlant(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const suncor = D.layers['sarnia'].info.plants.suncor;
  ok(suncor.capacity > 0, 'Suncor capacity > 0');
  ok(suncor.operator === 'Suncor', 'Suncor operator correct');
  ok(suncor.status === 'operating', 'Suncor status is operating');
  ok(suncor.sources, 'Suncor has sources');
  ok(suncor.sources.includes('suncor.com'), 'Suncor sources include company page');
}

async function checkShellPlant(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const shell = D.layers['sarnia'].info.plants.shell;
  ok(shell.capacity > 0, 'Shell capacity > 0');
  ok(shell.operator === 'Shell', 'Shell operator correct');
  ok(shell.status === 'operating', 'Shell status is operating');
  ok(shell.sources, 'Shell has sources');
  ok(shell.sources.includes('shell.ca') || shell.sources.includes('caer.com'), 'Shell sources include company page');
}

async function checkEstimatePreserved(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const pools = D.layers['sarnia'].info.pools || [];
  const hasEstimate = pools.some(p => p.estimate);
  ok(hasEstimate, 'At least one pool marked as ESTIMATE');
}

async function checkNoPrivateData(p) {
  const html = await p.content();
  ok(!html.includes('data/private'), 'No private data paths in HTML');
  ok(!html.includes('Gildner'), 'No Gildner reference');
  ok(!html.includes('B703'), 'No B703 reference');
  ok(!html.includes('52142G014'), 'No 52142G014 reference');
}

async function checkDeepLink(p) {
  await p.evaluate(() => {
    window.location.hash = '#view=sarnia';
    return new Promise(resolve => {
      setTimeout(() => {
        const view = window.SWO.D.view;
        resolve(view === 'sarnia');
      }, 500);
    });
  });
  const result = await p.evaluate(() => window.SWO.D.view === 'sarnia');
  ok(result, 'Deep link #view=sarnia works');
}

async function checkNoInterpolatedValves(p) {
  const D = await p.evaluate(() => window.SWO.D);
  const valves = D.layers['sarnia'].entities.filter(e => e.properties && e.properties.kind === 'valve');
  ok(valves.length === 0 || valves.every(v => v.properties.source || v.properties.osm_id),
     'Valves only from public sources');
}

async function main() {
  console.log('Testing Sarnia/Dawn hub layer...');

  // Load main page
  const p = await load({ width: 1280, height: 720 });

  // Run checks
  await checkSarniaLayer(p);
  await checkDawnAggregates(p);
  await checkTecumsehAggregates(p);
  await checkNamedPool(p);
  await checkImperialPlant(p);
  await checkSuncorPlant(p);
  await checkShellPlant(p);
  await checkEstimatePreserved(p);
  await checkNoPrivateData(p);
  await checkDeepLink(p);
  await checkNoInterpolatedValves(p);

  await p.close();
  await b.close();

  if (errs.length) {
    console.log('Errors:', errs);
    process.exit(1);
  }

  console.log(`OK ${fails.length ? 'with failures' : ''}`);
  process.exit(fails.length ? 1 : 0);
}

main().catch(e => {
  console.error('Test error:', e);
  process.exit(1);
});
