import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { resolve, extname, relative, isAbsolute } from 'node:path';
import { pathToFileURL } from 'node:url';
import { handleApi } from './api.mjs';

const root = resolve('dist');
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
export const createAppServer = () => createServer(async (req, res) => {
  try {
    if (await handleApi(req,res)) return;
    const path = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    let file = resolve(root, `.${path}`);
    const relativePath = relative(root,file);
    if (relativePath.startsWith('..') || isAbsolute(relativePath)) { res.writeHead(403).end(); return; }
    try { if (!(await stat(file)).isFile()) file = resolve(root, 'index.html'); }
    catch { file = resolve(root, 'index.html'); }
    const content = await readFile(file);
    res.writeHead(200, { 'Content-Type': types[extname(file)] || 'application/octet-stream', 'X-Content-Type-Options': 'nosniff', 'Cache-Control': 'no-cache' });
    res.end(content);
  } catch (error) {
    res.writeHead(error.code==='ENOENT' ? 503 : 400,{'Content-Type':'text/plain; charset=utf-8'});
    res.end(error.code==='ENOENT' ? 'Frontend not built yet. Run npm run build first. API endpoints are available at /api/demo and /api/analyze.' : 'Bad request');
  }
});

if (process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href) {
  createAppServer().listen(Number(process.env.PORT || 3000), '0.0.0.0', () => console.log(`Orbit listening on ${process.env.PORT || 3000}`));
}
