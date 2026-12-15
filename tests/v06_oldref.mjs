// v0.6 prompt 07 checks (Old refineries layer + year slider), script-style like tests/v04.mjs. Usage: node tests/v06_oldref.mjs [base-url]   (uses ?nohome)
import { createRequire } from 'module'; const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || 'playwright');
const base = process.argv[2] || 'http://127.0.0.1:8770/?nohome';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const errs = [], fails = [], ok = (c, m) => { if (!c) { fails.push(m); console.log('  FAIL', m); } };
const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('pageerror', e => errs.push('pageerror ' + e.message));
await p.goto(base, { timeout: 180000, waitUntil: 'domcontentloaded' }); await p.waitForFunction(() => window.SWO && document.getElementById('banner').textContent.includes('Imagery'), null, { timeout: 300000 }); await p.waitForTimeout(1500);
const FIX = 'Sunoco Inc refinery, Westville, NJ (former)', CONV = 'Tesoro Refining & Marketing Co refinery, Martinez, CA (converted: renewable diesel)';
const r = await p.evaluate(([FIX, CONV]) => { const S = window.SWO, x = n => S.oldRefs.find(e => e.swo.x.name === n), f = x(FIX), c = x(CONV), op = [...(S.groups.refineries || []), ...(S.groups.fac || [])];
  const at = y => S.setOldYear(y); const out = { n: S.oldRefs.length, countries: [...new Set(S.oldRefs.map(e => e.swo.x.country || 'swo.json'))], fixYear: f?.swo.x.closure_year, fixOnOperating: op.some(o => o.swo?.x?.name === FIX),
    y2009: at(2009).includes(FIX), y2011: at(2011).includes(FIX), convStatus: c?.swo.x.status.value, convUse: c?.swo.x.current_use.value, convOnOperating: op.some(o => o.swo?.x?.name === CONV) };
  at(null); const cb = document.querySelector('#mapLegend div[data-c="old-refineries"] input'); cb.checked = false; cb.onchange();
  out.offHidden = S.oldRefs.every(e => !e.show); out.facStillShown = (S.groups.fac || []).some(o => o.show !== false); cb.checked = true; cb.onchange(); out.onShown = S.oldRefs.filter(e => e.show).length;
  S.goTo(S.searchIndex.find(s => s.label === FIX), true); const fp = document.getElementById('faceplate'); out.fp = fp.textContent; out.fpEia = [...fp.querySelectorAll('a')].some(a => /eia\.gov/.test(a.href));
  out.head = document.getElementById('top').offsetHeight + document.getElementById('kpis').offsetHeight; return out; }, [FIX, CONV]);
let reqs = 0; const seen = []; p.on('request', q => { if (/^(blob|data):/.test(q.url()) || /arcgisonline|terrain-tiles|amazonaws|\.(png|jpe?g|webp|terrain)(\?|$)/.test(q.url())) return; reqs++; seen.push(q.url()); });   // map tiles stream in from the render loop; only count data/app requests (blob:/data: are in-page, not network)
await p.evaluate(() => { const t = document.getElementById('oldYear'); for (const y of [1990, 2000, 2010, 2020, +t.max]) { t.value = y; t.oninput(); } }); const offlineReqs = reqs;
console.log('oldref', JSON.stringify({ ...r, fp: r.fp.slice(0, 160) }), 'slider requests:', offlineReqs, seen.slice(0, 3));
ok(r.n >= 100, 'old refineries layer has the NA-wide data (>= 100 sites)'); ok(r.fixYear === 2010 && !r.fixOnOperating, 'Table 13 fixture closed 2010 and absent from operating layer');
ok(r.y2009 && !r.y2011, 'Table 13 fixture shown in 2009, hidden after its shutdown year'); ok(/renewable diesel/i.test(r.convStatus || '') && /renewable diesel/i.test(r.convUse || '') && !r.convOnOperating, 'footnote (d) plant is converted');
ok(r.offHidden && r.facStillShown && r.onShown === r.n, 'Old refineries toggle hides only that layer'); ok(offlineReqs === 0, 'slider hits the network');
ok(/closure year2010/.test(r.fp) && /current use/.test(r.fp) && r.fpEia, 'fixture faceplate has closure year, current use and source URL'); ok(r.head / 720 < 0.2, 'header+KPIs take >= 20% of 720p height');
await b.close(); console.log('errors', errs.length, errs.slice(0, 3).join('\n'));
console.log('v06 oldref checks:', fails.length || errs.length ? 'FAIL ' + fails.join(', ') : 'PASS'); process.exit(fails.length || errs.length ? 1 : 0);
