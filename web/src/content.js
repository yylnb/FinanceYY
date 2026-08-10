import { readdir, readFile, realpath, stat } from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const COMPANY_DIRECTORY = /^(US|HK|SH|SZ)\..+/u;
const NUMBERED_DOCUMENT = /^(0[1-9]|10)_.+\.md$/iu;
const MARKDOWN_DOCUMENT = /\.md$/iu;
const collator = new Intl.Collator('zh-CN', {
  numeric: true,
  sensitivity: 'base',
});

function toPosixPath(value) {
  return value.split(path.sep).join('/');
}

function byName(left, right) {
  return collator.compare(left.name, right.name);
}

function documentLabel(fileName, relativePath, scope) {
  if (fileName.toLowerCase() === 'readme.md') {
    return scope === 'root' ? 'README' : '概览';
  }

  const baseName = fileName.replace(/\.md$/iu, '');
  if (scope === 'templates') {
    const parent = path.posix.dirname(relativePath.replace(/^templates\//u, ''));
    return parent === '.' ? baseName : `${parent} / ${baseName}`;
  }

  return baseName;
}

export function encodeDocumentUrl(relativePath) {
  return `/doc/${relativePath.split('/').map(encodeURIComponent).join('/')}`;
}

export function normalizeDocumentPath(value) {
  if (typeof value !== 'string' || value.includes('\0')) {
    return null;
  }

  let decoded;
  try {
    decoded = decodeURIComponent(value);
  } catch {
    return null;
  }

  const normalized = path.posix.normalize(decoded.replaceAll('\\', '/')).replace(/^\.\//u, '');
  if (
    !normalized ||
    normalized === '.' ||
    path.posix.isAbsolute(normalized) ||
    normalized === '..' ||
    normalized.startsWith('../')
  ) {
    return null;
  }

  return normalized;
}

async function getRoot(contentRoot) {
  const absoluteRoot = path.resolve(contentRoot);
  const rootStats = await stat(absoluteRoot);
  if (!rootStats.isDirectory()) {
    throw new Error(`FINANCE_CONTENT_ROOT is not a directory: ${absoluteRoot}`);
  }
  return realpath(absoluteRoot);
}

async function makeDocument(root, absolutePath, scope, section = null) {
  const relativePath = toPosixPath(path.relative(root, absolutePath));
  const fileName = path.basename(absolutePath);
  return {
    absolutePath,
    relativePath,
    url: encodeDocumentUrl(relativePath),
    name: fileName,
    label: documentLabel(fileName, relativePath, scope),
    section,
    scope,
  };
}

async function readMarkdownFiles(directory, { recursive = false } = {}) {
  const entries = await readdir(directory, { withFileTypes: true });
  const files = [];

  for (const entry of entries.sort(byName)) {
    if (entry.isSymbolicLink() || entry.name.startsWith('.')) {
      continue;
    }

    const absolutePath = path.join(directory, entry.name);
    if (entry.isFile() && MARKDOWN_DOCUMENT.test(entry.name)) {
      files.push(absolutePath);
    } else if (recursive && entry.isDirectory()) {
      files.push(...await readMarkdownFiles(absolutePath, { recursive: true }));
    }
  }

  return files;
}

async function discoverRootDocuments(root) {
  const entries = await readdir(root, { withFileTypes: true });
  const files = entries
    .filter((entry) => entry.isFile() && MARKDOWN_DOCUMENT.test(entry.name))
    .sort((left, right) => {
      const leftReadme = left.name.toLowerCase() === 'readme.md';
      const rightReadme = right.name.toLowerCase() === 'readme.md';
      if (leftReadme !== rightReadme) return leftReadme ? -1 : 1;
      return byName(left, right);
    });

  return Promise.all(files.map((entry) => makeDocument(root, path.join(root, entry.name), 'root')));
}

async function discoverCompany(root, directoryEntry) {
  const companyPath = path.join(root, directoryEntry.name);
  const entries = await readdir(companyPath, { withFileTypes: true });
  const rootFiles = entries
    .filter((entry) => entry.isFile() && (
      entry.name.toLowerCase() === 'readme.md' || NUMBERED_DOCUMENT.test(entry.name)
    ))
    .sort((left, right) => {
      const leftReadme = left.name.toLowerCase() === 'readme.md';
      const rightReadme = right.name.toLowerCase() === 'readme.md';
      if (leftReadme !== rightReadme) return leftReadme ? -1 : 1;
      return byName(left, right);
    });

  const documents = await Promise.all(rootFiles.map((entry) => (
    makeDocument(root, path.join(companyPath, entry.name), 'company', 'research')
  )));

  const notesEntry = entries.find((entry) => entry.isDirectory() && !entry.isSymbolicLink() && entry.name === 'notes');
  const notes = notesEntry
    ? await Promise.all((await readMarkdownFiles(path.join(companyPath, 'notes'), { recursive: true }))
      .map((filePath) => makeDocument(root, filePath, 'company', 'notes')))
    : [];

  return {
    id: directoryEntry.name,
    name: directoryEntry.name,
    documents,
    notes,
  };
}

async function discoverCompanies(root) {
  const directories = (await readdir(root, { withFileTypes: true }))
    .filter((entry) => entry.isDirectory() && !entry.isSymbolicLink() && COMPANY_DIRECTORY.test(entry.name))
    .sort(byName);

  const companies = await Promise.all(directories.map((entry) => discoverCompany(root, entry)));
  return companies.filter((company) => company.documents.length > 0 || company.notes.length > 0);
}

async function discoverTemplates(root) {
  const templatesPath = path.join(root, 'templates');
  try {
    const files = await readMarkdownFiles(templatesPath, { recursive: true });
    return Promise.all(files.map((filePath) => makeDocument(root, filePath, 'templates')));
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
}

export async function createContentManifest(contentRoot) {
  const root = await getRoot(contentRoot);
  const [home, companies, templates] = await Promise.all([
    discoverRootDocuments(root),
    discoverCompanies(root),
    discoverTemplates(root),
  ]);

  const documents = [
    ...home,
    ...companies.flatMap((company) => [...company.documents, ...company.notes]),
    ...templates,
  ];
  const byPath = new Map(documents.map((document) => [document.relativePath, document]));
  const defaultDocument = home.find((document) => document.name.toLowerCase() === 'readme.md') ?? home[0] ?? documents[0] ?? null;

  return {
    root,
    home,
    companies,
    templates,
    documents,
    byPath,
    defaultDocument,
  };
}

export async function readDocument(document) {
  return readFile(document.absolutePath, 'utf8');
}

export function isDirectExecution(importMetaUrl) {
  return process.argv[1] && importMetaUrl === pathToFileURL(path.resolve(process.argv[1])).href;
}
