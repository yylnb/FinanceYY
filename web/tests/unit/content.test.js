import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {
  createContentManifest,
  encodeDocumentUrl,
  normalizeDocumentPath,
} from '../../src/content.js';

async function createFixture(t) {
  const root = await mkdtemp(path.join(os.tmpdir(), 'financeyy-'));
  t.after(() => rm(root, { recursive: true, force: true }));

  const add = async (relativePath, content = `# ${relativePath}`) => {
    const absolutePath = path.join(root, ...relativePath.split('/'));
    await mkdir(path.dirname(absolutePath), { recursive: true });
    await writeFile(absolutePath, content, 'utf8');
  };

  return { root, add };
}

test('discovers only the configured public Markdown scope', async (t) => {
  const fixture = await createFixture(t);
  await Promise.all([
    fixture.add('README.md'),
    fixture.add('CHANGELOG.md'),
    fixture.add('US.TEST（测试公司）/README.md'),
    fixture.add('US.TEST（测试公司）/01_商业模式.md'),
    fixture.add('US.TEST（测试公司）/10_投资备忘录.md'),
    fixture.add('US.TEST（测试公司）/11_内部草稿.md'),
    fixture.add('US.TEST（测试公司）/notes/时间线.md'),
    fixture.add('US.TEST（测试公司）/notes/archive/旧记录.md'),
    fixture.add('US.TEST（测试公司）/data/secret.md'),
    fixture.add('docs/00_分析框架.md'),
    fixture.add('portfolio/watchlist.md'),
    fixture.add('templates/company/README.md'),
    fixture.add('templates/company/01_商业模式.md'),
  ]);

  const manifest = await createContentManifest(fixture.root);
  assert.deepEqual(manifest.documents.map((document) => document.relativePath), [
    'README.md',
    'CHANGELOG.md',
    'US.TEST（测试公司）/README.md',
    'US.TEST（测试公司）/01_商业模式.md',
    'US.TEST（测试公司）/10_投资备忘录.md',
    'US.TEST（测试公司）/notes/时间线.md',
    'US.TEST（测试公司）/notes/archive/旧记录.md',
    'templates/company/01_商业模式.md',
    'templates/company/README.md',
  ]);
  assert.equal(manifest.defaultDocument.relativePath, 'README.md');
  assert.equal(manifest.byPath.has('docs/00_分析框架.md'), false);
  assert.equal(manifest.byPath.has('portfolio/watchlist.md'), false);
  assert.equal(manifest.byPath.has('US.TEST（测试公司）/11_内部草稿.md'), false);
  assert.equal(manifest.byPath.has('US.TEST（测试公司）/data/secret.md'), false);
});

test('company and numbered documents use stable locale-aware ordering', async (t) => {
  const fixture = await createFixture(t);
  await Promise.all([
    fixture.add('README.md'),
    fixture.add('US.ZZZ（乙）/README.md'),
    fixture.add('US.ZZZ（乙）/10_结论.md'),
    fixture.add('US.ZZZ（乙）/02_行业.md'),
    fixture.add('HK.00001（甲）/README.md'),
  ]);

  const manifest = await createContentManifest(fixture.root);
  assert.deepEqual(manifest.companies.map((company) => company.name), [
    'HK.00001（甲）',
    'US.ZZZ（乙）',
  ]);
  assert.deepEqual(manifest.companies[1].documents.map((document) => document.name), [
    'README.md',
    '02_行业.md',
    '10_结论.md',
  ]);
});

test('normalizes safe document paths and rejects traversal', () => {
  assert.equal(normalizeDocumentPath('US.TEST%EF%BC%88%E6%B5%8B%E8%AF%95%EF%BC%89/README.md'), 'US.TEST（测试）/README.md');
  assert.equal(normalizeDocumentPath('notes\\timeline.md'), 'notes/timeline.md');
  assert.equal(normalizeDocumentPath('../README.md'), null);
  assert.equal(normalizeDocumentPath('%2e%2e%2fREADME.md'), null);
  assert.equal(normalizeDocumentPath('/etc/passwd'), null);
  assert.equal(normalizeDocumentPath('%E0%A4%A'), null);
  assert.equal(encodeDocumentUrl('US.TEST（测试）/README.md'), '/doc/US.TEST%EF%BC%88%E6%B5%8B%E8%AF%95%EF%BC%89/README.md');
});

test('rebuilding the manifest reflects runtime content changes', async (t) => {
  const fixture = await createFixture(t);
  await fixture.add('README.md');
  const first = await createContentManifest(fixture.root);
  assert.equal(first.documents.length, 1);

  await fixture.add('US.NEW（新增）/notes/时间线.md');
  const second = await createContentManifest(fixture.root);
  assert.equal(second.byPath.has('US.NEW（新增）/notes/时间线.md'), true);
});
