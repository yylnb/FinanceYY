import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createApp } from './app.js';
import { createContentManifest } from './content.js';

const moduleDirectory = path.dirname(fileURLToPath(import.meta.url));
const contentRoot = path.resolve(process.env.FINANCE_CONTENT_ROOT ?? path.join(moduleDirectory, '../..'));
const host = process.env.HOST ?? '127.0.0.1';
const port = Number.parseInt(process.env.PORT ?? '3001', 10);

if (!Number.isInteger(port) || port < 1 || port > 65535) {
  throw new Error(`Invalid PORT: ${process.env.PORT}`);
}

const manifest = await createContentManifest(contentRoot);
if (!manifest.defaultDocument) {
  throw new Error(`No displayable Markdown documents found in ${contentRoot}`);
}

const app = createApp({ contentRoot });
const server = app.listen(port, host, () => {
  console.log(`FinanceYY is running at http://${host}:${port}`);
  console.log(`Reading ${manifest.documents.length} documents from ${manifest.root}`);
});

function shutdown(signal) {
  console.log(`${signal} received, shutting down.`);
  server.close((error) => {
    if (error) {
      console.error(error);
      process.exitCode = 1;
    }
  });
}

process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));
