import assert from 'node:assert/strict';
import test from 'node:test';
import { renderMarkdown } from '../../src/markdown.js';

function fixtureManifest() {
  const currentDocument = {
    relativePath: 'US.TEST（测试）/04_财务分析.md',
  };
  const note = {
    relativePath: 'US.TEST（测试）/notes/时间线.md',
  };
  const manifest = {
    byPath: new Map([
      [currentDocument.relativePath, currentDocument],
      [note.relativePath, note],
    ]),
  };
  return { currentDocument, manifest };
}

test('renders the Markdown constructs used by the repository', () => {
  const fixture = fixtureManifest();
  const html = renderMarkdown(`
# 财务分析

> 研究结论

- [x] 已核验
- ~~旧结论~~

| 指标 | 数值 |
|---|---:|
| 收入 | 100 |

\`\`\`js
const value = 100;
\`\`\`
`, fixture);

  assert.match(html, /<blockquote>/u);
  assert.match(html, /task-list-item/u);
  assert.match(html, /<s>旧结论<\/s>/u);
  assert.match(html, /<div class="table-scroll"><table>/u);
  assert.match(html, /hljs-/u);
  assert.match(html, /class="heading-anchor"/u);
});

test('rewrites allowed relative documents and hardens external links', () => {
  const fixture = fixtureManifest();
  const html = renderMarkdown(`
[时间线](notes/时间线.md)
[SEC](https://www.sec.gov/filing)
[隐藏资料](data/secret.md)
`, fixture);

  assert.match(html, /href="\/doc\/US\.TEST%EF%BC%88%E6%B5%8B%E8%AF%95%EF%BC%89\/notes\/%E6%97%B6%E9%97%B4%E7%BA%BF\.md"/u);
  assert.match(html, /target="_blank"/u);
  assert.match(html, /rel="noopener noreferrer"/u);
  assert.match(html, /class="unavailable-link"/u);
  assert.match(html, /aria-disabled="true"/u);
});

test('renders table alignment with classes compatible with the content security policy', () => {
  const html = renderMarkdown('| Left | Center | Right |\n|:---|:---:|---:|\n| A | B | C |', fixtureManifest());
  for (const alignment of ['left', 'center', 'right']) {
    assert.match(html, new RegExp(`<th class="align-${alignment}">`, 'u'));
    assert.match(html, new RegExp(`<td class="align-${alignment}">`, 'u'));
  }
  assert.doesNotMatch(html, /style=/u);
});

test('does not render raw HTML from Markdown', () => {
  const fixture = fixtureManifest();
  const html = renderMarkdown('<script>alert("xss")</script>', fixture);
  assert.doesNotMatch(html, /<script>/u);
  assert.match(html, /&lt;script&gt;/u);
});

test('does not turn ticker-like text into an external domain', () => {
  const fixture = fixtureManifest();
  const html = renderMarkdown('代码：9988.HK', fixture);
  assert.doesNotMatch(html, /href=/u);
  assert.match(html, /9988\.HK/u);
});
