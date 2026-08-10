import path from 'node:path';
import { fileURLToPath } from 'node:url';
import compression from 'compression';
import express from 'express';
import helmet from 'helmet';
import nunjucks from 'nunjucks';
import { createContentManifest, normalizeDocumentPath, readDocument } from './content.js';
import { renderMarkdown } from './markdown.js';

const moduleDirectory = path.dirname(fileURLToPath(import.meta.url));
const defaultViewsPath = path.resolve(moduleDirectory, '../views');
const defaultPublicPath = path.resolve(moduleDirectory, '../public');
const defaultIconsPath = path.resolve(moduleDirectory, '../node_modules/lucide-static/icons');

function setDocumentHeaders(response) {
  response.set('Cache-Control', 'no-store, max-age=0');
}

function markNavigation(manifest, currentDocument) {
  const activePath = currentDocument?.relativePath ?? null;
  const mark = (document) => ({
    ...document,
    active: document.relativePath === activePath,
  });

  return {
    home: manifest.home.map(mark),
    companies: manifest.companies.map((company) => ({
      ...company,
      active: [...company.documents, ...company.notes].some((document) => document.relativePath === activePath),
      documents: company.documents.map(mark),
      notes: company.notes.map(mark),
    })),
    templates: manifest.templates.map(mark),
    templatesActive: manifest.templates.some((document) => document.relativePath === activePath),
  };
}

function pageTitle(document) {
  if (!document) return 'FinanceYY';
  if (document.scope === 'root') return 'FinanceYY';
  return `${document.label} | FinanceYY`;
}

async function renderDocumentPage(request, response, manifest, document) {
  const source = await readDocument(document);
  const content = renderMarkdown(source, { currentDocument: document, manifest });
  setDocumentHeaders(response);
  response.render('document.njk', {
    pageTitle: pageTitle(document),
    document,
    content,
    navigation: markNavigation(manifest, document),
  });
}

async function renderErrorPage(response, statusCode, title, message, manifest = null) {
  setDocumentHeaders(response);
  response.status(statusCode).render('error.njk', {
    pageTitle: `${title} | FinanceYY`,
    errorTitle: title,
    errorMessage: message,
    navigation: manifest ? markNavigation(manifest, null) : null,
  });
}

export function createApp({
  contentRoot,
  viewsPath = defaultViewsPath,
  publicPath = defaultPublicPath,
  iconsPath = defaultIconsPath,
} = {}) {
  if (!contentRoot) {
    throw new Error('contentRoot is required');
  }

  const app = express();
  app.disable('x-powered-by');
  app.set('trust proxy', 'loopback');

  nunjucks.configure(viewsPath, {
    autoescape: true,
    express: app,
    noCache: process.env.NODE_ENV !== 'production',
  });
  app.set('view engine', 'njk');

  app.use(helmet({
    contentSecurityPolicy: {
      directives: {
        defaultSrc: ["'self'"],
        imgSrc: ["'self'", 'data:'],
        scriptSrc: ["'self'"],
        styleSrc: ["'self'"],
      },
    },
  }));
  app.use(compression());
  app.use('/assets', express.static(publicPath, {
    etag: true,
    immutable: process.env.NODE_ENV === 'production',
    maxAge: process.env.NODE_ENV === 'production' ? '7d' : 0,
  }));
  app.use('/icons', express.static(iconsPath, {
    etag: true,
    immutable: true,
    maxAge: '30d',
  }));

  app.get('/healthz', async (request, response) => {
    try {
      const manifest = await createContentManifest(contentRoot);
      response.set('Cache-Control', 'no-store');
      response.json({ status: 'ok', documents: manifest.documents.length });
    } catch (error) {
      response.status(503).json({ status: 'unavailable' });
    }
  });

  app.get('/', async (request, response, next) => {
    try {
      const manifest = await createContentManifest(contentRoot);
      if (!manifest.defaultDocument) {
        await renderErrorPage(response, 404, '暂无文档', '内容目录中没有可展示的 Markdown 文档。', manifest);
        return;
      }
      await renderDocumentPage(request, response, manifest, manifest.defaultDocument);
    } catch (error) {
      next(error);
    }
  });

  app.get(/^\/doc\/(.+)$/u, async (request, response, next) => {
    try {
      const manifest = await createContentManifest(contentRoot);
      const relativePath = normalizeDocumentPath(request.params[0]);
      const document = relativePath ? manifest.byPath.get(relativePath) : null;
      if (!document) {
        await renderErrorPage(response, 404, '文档未找到', '该文档不存在，或不在网站展示范围内。', manifest);
        return;
      }
      await renderDocumentPage(request, response, manifest, document);
    } catch (error) {
      next(error);
    }
  });

  app.use(async (request, response, next) => {
    try {
      const manifest = await createContentManifest(contentRoot);
      await renderErrorPage(response, 404, '页面未找到', '请求的页面不存在。', manifest);
    } catch (error) {
      next(error);
    }
  });

  app.use((error, request, response, next) => {
    console.error(error);
    if (response.headersSent) {
      next(error);
      return;
    }
    renderErrorPage(response, 500, '无法读取内容', '服务器暂时无法读取研究文档。').catch(next);
  });

  return app;
}
