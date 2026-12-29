// The storyboard, on this Mac only:  node serve.mjs   then http://localhost:4330
// The finished assets are read from where they lie; nothing in "earlier versions" is changed.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const here = import.meta.dirname, top = path.join(here, '../..'), old = path.join(top, 'earlier versions'), port = +process.env.PORT || 4330;
const mounts = { nsu: path.join(old, 'nsu-campus/web'), places: path.join(old, 'before the diary/render/out'), char: path.join(top, 'campus/characters'), three: path.join(top, 'campus/site/node_modules/three'), photos: path.join(top, 'campus/site/photos'), fonts: path.join(top, 'campus/site/node_modules/@fontsource') };
const type = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', jpg: 'image/jpeg', png: 'image/png', svg: 'image/svg+xml', bin: 'application/octet-stream', mp4: 'video/mp4', woff2: 'font/woff2' };
http.createServer((q, r) => {
  let p; try { p = path.normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)); } catch { return void r.writeHead(400).end(); }
  if (p.endsWith('/')) p += 'index.html'; const [, a, ...rest] = p.split('/'), root = mounts[a] ?? here, f = mounts[a] ? path.join(root, ...rest) : path.join(here, p);
  if (!f.startsWith(root + path.sep)) return void r.writeHead(403).end();
  fs.stat(f, (e, s) => { if (e || !s.isFile()) return void r.writeHead(404).end();
    const h = { 'Content-Type': type[path.extname(f).slice(1)] || 'application/octet-stream', 'Cache-Control': 'no-cache', 'Last-Modified': s.mtime.toUTCString(), 'Accept-Ranges': 'bytes' };
    if (q.headers['if-modified-since'] === h['Last-Modified'] && !q.headers.range) return void r.writeHead(304, h).end();
    const m = /bytes=(\d*)-(\d*)/.exec(q.headers.range || '');
    if (m) { const a = m[1] ? +m[1] : s.size - +m[2], b = m[1] && m[2] ? Math.min(+m[2], s.size - 1) : s.size - 1; r.writeHead(206, { ...h, 'Content-Range': `bytes ${a}-${b}/${s.size}`, 'Content-Length': b - a + 1 }); fs.createReadStream(f, { start: a, end: b }).pipe(r); }
    else { r.writeHead(200, { ...h, 'Content-Length': s.size }); q.method === 'HEAD' ? r.end() : fs.createReadStream(f).pipe(r); } });
}).listen(port, '127.0.0.1', () => console.log(`http://localhost:${port}`));
