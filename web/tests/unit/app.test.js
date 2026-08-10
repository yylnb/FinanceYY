import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import request from 'supertest';
import { createApp } from '../../src/app.js';
import { encodeDocumentUrl } from '../../src/content.js';

async function createFixture(t) {
  const root = await mkdtemp(path.join(os.tmpdir(), 'finance-app-'));
  t.after(() => rm(root, { recursive: true, force: true }));

  const add = async (relativePath, content) => {
    const absolutePath = path.join(root, ...relativePath.split('/'));
    await mkdir(path.dirname(absolutePath), { recursive: true });
    await writeFile(absolutePath, content, 'utf8');
  };

  await add('README.md', '# Finance 首页\n\n欢迎。');
  await add('US.TEST（测试）/README.md', '# 测试公司');
  await add('US.TEST（测试）/01_商业模式.md', '# 商业模式\n\n| 项目 | 内容 |\n|---|---|\n| 收入 | 订阅 |');
  await add('docs/secret.md', '# 不应公开');

  return { root, add, app: createApp({ contentRoot: root }) };
}

test('serves the home page and health endpoint without caching documents', async (t) => {
  const fixture = await createFixture(t);
  const home = await request(fixture.app).get('/').expect(200);
  assert.match(home.text, /Finance 首页/u);
  assert.match(home.text, /financeyy-favicon\.png/u);
  assert.match(home.text, /apple-touch-icon[^>]+financeyy-icon\.png/u);
  assert.match(home.headers['cache-control'], /no-store/u);

  const health = await request(fixture.app).get('/healthz').expect(200);
  assert.equal(health.body.status, 'ok');
  assert.equal(health.body.documents, 3);
});

test('serves encoded Chinese document routes and rejects excluded paths', async (t) => {
  const fixture = await createFixture(t);
  const documentUrl = encodeDocumentUrl('US.TEST（测试）/01_商业模式.md');
  const document = await request(fixture.app).get(documentUrl).expect(200);
  assert.match(document.text, /商业模式/u);
  assert.match(document.text, /table-scroll/u);

  await request(fixture.app).get('/doc/docs/secret.md').expect(404);
  await request(fixture.app).get('/doc/%2e%2e%2fREADME.md').expect(404);
});

test('sees a newly added allowed document on the next request', async (t) => {
  const fixture = await createFixture(t);
  const relativePath = 'US.TEST（测试）/notes/新增记录.md';
  await request(fixture.app).get(encodeDocumentUrl(relativePath)).expect(404);

  await fixture.add(relativePath, '# 新增记录');
  const response = await request(fixture.app).get(encodeDocumentUrl(relativePath)).expect(200);
  assert.match(response.text, /新增记录/u);
});
