import { test } from 'node:test';
import assert from 'node:assert';
import fs from 'node:fs';
import path from 'node:path';

test('fetch_eia.py exists', () => {
  assert.strictEqual(
    fs.existsSync(path.join(process.cwd(), 'tools/fetch_eia.py')),
    true
  );
});

test('fetch_nacei.py exists', () => {
  assert.strictEqual(
    fs.existsSync(path.join(process.cwd(), 'tools/fetch_nacei.py')),
    true
  );
});

test('fetch_na_osm.py exists', () => {
  assert.strictEqual(
    fs.existsSync(path.join(process.cwd(), 'tools/fetch_na_osm.py')),
    true
  );
});

test('overpass.py exists', () => {
  assert.strictEqual(
    fs.existsSync(path.join(process.cwd(), 'tools/overpass.py')),
    true
  );
});

test('gitignore includes na_raw', () => {
  const gitignore = fs.readFileSync('.gitignore', 'utf8');
  assert.ok(gitignore.includes('data/ref/na_raw/'));
});

test('datasets.md includes v0.6 section', () => {
  const datasets = fs.readFileSync('docs/datasets.md', 'utf8');
  assert.ok(datasets.includes('## v0.6'));
  assert.ok(datasets.includes('fetch_eia.py'));
  assert.ok(datasets.includes('fetch_nacei.py'));
  assert.ok(datasets.includes('fetch_na_osm.py'));
});
