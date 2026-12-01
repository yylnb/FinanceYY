import path from 'node:path';
import hljs from 'highlight.js';
import MarkdownIt from 'markdown-it';
import markdownItAnchor from 'markdown-it-anchor';
import markdownItTaskLists from 'markdown-it-task-lists';
import { encodeDocumentUrl, normalizeDocumentPath } from './content.js';

function splitHref(href) {
  const hashIndex = href.indexOf('#');
  if (hashIndex === -1) return { pathname: href, hash: '' };
  return {
    pathname: href.slice(0, hashIndex),
    hash: href.slice(hashIndex),
  };
}

function isExternalLink(href) {
  return /^(https?:|mailto:|tel:|\/\/)/iu.test(href);
}

function rewriteDocumentLink(href, currentDocument, manifest) {
  if (!href || href.startsWith('#') || isExternalLink(href)) {
    return href;
  }

  const { pathname, hash } = splitHref(href);
  if (!/\.md$/iu.test(pathname)) {
    return href;
  }

  let decodedPath;
  try {
    decodedPath = decodeURIComponent(pathname);
  } catch {
    return href;
  }

  const resolved = normalizeDocumentPath(path.posix.join(
    path.posix.dirname(currentDocument.relativePath),
    decodedPath.replaceAll('\\', '/'),
  ));

  if (!resolved || !manifest.byPath.has(resolved)) {
    return null;
  }

  return `${encodeDocumentUrl(resolved)}${hash}`;
}

function createHighlighter() {
  return (source, language) => {
    if (language && hljs.getLanguage(language)) {
      return hljs.highlight(source, { language, ignoreIllegals: true }).value;
    }
    return hljs.highlightAuto(source).value;
  };
}

export function createMarkdownRenderer({ currentDocument, manifest }) {
  const markdown = new MarkdownIt({
    html: false,
    linkify: false,
    typographer: false,
    highlight: createHighlighter(),
  });

  markdown
    .use(markdownItAnchor, {
      permalink: markdownItAnchor.permalink.linkInsideHeader({
        symbol: '#',
        placement: 'after',
        ariaHidden: true,
        class: 'heading-anchor',
      }),
    })
    .use(markdownItTaskLists, {
      enabled: false,
      label: true,
      labelAfter: true,
    });

  const defaultLinkOpen = markdown.renderer.rules.link_open
    ?? ((tokens, index, options, env, self) => self.renderToken(tokens, index, options));

  markdown.renderer.rules.link_open = (tokens, index, options, env, self) => {
    const token = tokens[index];
    const href = token.attrGet('href') ?? '';

    if (isExternalLink(href)) {
      token.attrSet('target', '_blank');
      token.attrSet('rel', 'noopener noreferrer');
    } else {
      const rewritten = rewriteDocumentLink(href, currentDocument, manifest);
      if (rewritten === null) {
        token.attrSet('href', '#');
        token.attrSet('aria-disabled', 'true');
        token.attrJoin('class', 'unavailable-link');
        token.attrSet('title', '该文档不在网站展示范围内');
      } else {
        token.attrSet('href', rewritten);
      }
    }

    return defaultLinkOpen(tokens, index, options, env, self);
  };

  markdown.renderer.rules.table_open = () => '<div class="table-scroll"><table>\n';
  markdown.renderer.rules.table_close = () => '</table></div>\n';
  markdown.renderer.rules.th_open = markdown.renderer.rules.td_open = (tokens, index, options, env, self) => {
    const token = tokens[index];
    const styleIndex = token.attrIndex('style');
    if (styleIndex >= 0) {
      token.attrJoin('class', token.attrs[styleIndex][1].replace('text-align:', 'align-'));
      token.attrs.splice(styleIndex, 1);
    }
    return self.renderToken(tokens, index, options);
  };

  return markdown;
}

export function renderMarkdown(source, options) {
  return createMarkdownRenderer(options).render(source);
}
