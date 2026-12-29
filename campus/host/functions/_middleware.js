// Stands before every file of the site (Cloudflare Pages Function). Without the password nothing is served, not even a picture.
// The password is the secret PASSWORD of the Pages project. It is never written in these files; without it the site stays shut.
const enc = new TextEncoder(), plain = (s) => String(s ?? '').normalize('NFKC').trim().replace(/\s+/g, ' ').toLowerCase();
async function mark(word) { const k = await crypto.subtle.importKey('raw', enc.encode(word), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']); return [...new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode('ajra-tashfeen-1')))].map((b) => b.toString(16).padStart(2, '0')).join(''); }
const same = (a, b) => { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const HEAD = { 'X-Robots-Tag': 'noindex, nofollow, noimageindex', 'Referrer-Policy': 'no-referrer', 'X-Content-Type-Options': 'nosniff', 'Content-Security-Policy': "frame-ancestors 'self'" };
const door = (wrong, shut) => new Response(`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Ajra &amp; Tashfeen</title><style>
*{box-sizing:border-box;margin:0}body{min-height:100dvh;display:grid;place-items:center;padding:24px;background:#5b3520 radial-gradient(circle at 30% 15%,#a8693c,#5b3520 60%,#38200f);font:500 17px/1.4 "Avenir Next","Segoe UI",system-ui,sans-serif;color:#2b2635}
main{width:min(400px,100%);background:#fbf5e8;padding:44px 34px 36px;border-radius:4px;box-shadow:0 24px 60px #1c0d0599,0 2px 5px #1c0d0566;transform:rotate(-1deg)}h1{font:italic 400 34px/1.15 Georgia,serif;margin-bottom:26px}
label{display:block;margin-bottom:8px}input{width:100%;font:inherit;font-size:18px;padding:11px 12px;border:1.5px solid #8c7d6b;border-radius:4px;background:#fff;color:inherit}button{margin-top:16px;font:inherit;padding:11px 26px;border:0;border-radius:4px;background:#2b2f52;color:#fff;cursor:pointer}:is(input,button):focus-visible{outline:3px solid #e09a2b;outline-offset:2px}p{margin-top:14px}</style></head>
<body><main><h1>Ajra &amp; Tashfeen</h1>${shut ? '<p>This page is not open yet.</p>' : `<form method="post" action="/"><label for="w">Password</label><input id="w" name="word" type="password" autocomplete="current-password" required autofocus${wrong ? ' aria-invalid="true" aria-describedby="e"' : ''}><button>Open</button>${wrong ? '<p id="e" role="alert">That is not the password. Try again.</p>' : ''}</form>`}</main></body></html>`, { status: shut ? 503 : 401, headers: { ...HEAD, 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } });
export async function onRequest({ request, env, next }) {
  const word = plain(env.PASSWORD), url = new URL(request.url); if (word.length < 8) return door(false, true); const want = await mark(word);
  if (request.method === 'POST') {
    const got = plain((await request.formData().catch(() => new FormData())).get('word')); if (!same(await mark(got || '-'), want)) { await new Promise((r) => setTimeout(r, 900)); return door(true); }
    return new Response(null, { status: 303, headers: { ...HEAD, Location: '/', 'Cache-Control': 'no-store', 'Set-Cookie': `open=${want}; Path=/; Max-Age=15552000; HttpOnly; Secure; SameSite=Lax` } });
  }
  if (!same(/(?:^|;\s*)open=([0-9a-f]{64})/.exec(request.headers.get('Cookie') || '')?.[1] || '', want)) return door(false);
  const r = await next(), h = new Headers(r.headers); for (const k in HEAD) h.set(k, HEAD[k]);
  h.set('Cache-Control', /\.(jpg|webp|png|bin|glb|m4a|mp4|woff2)$/.test(url.pathname) ? 'private, max-age=604800' : 'private, no-cache');   // pictures stay a week in one's own browser, the code is asked for each time
  // Safari plays a film only when it can ask for a part of it
  const part = /^bytes=(\d+)-(\d*)$/.exec(request.headers.get('Range') || ''); if (part && r.status === 200 && url.pathname.endsWith('.mp4')) { const b = await r.arrayBuffer(), a = +part[1], z = Math.min(part[2] ? +part[2] : Infinity, b.byteLength - 1); if (a > z) { return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${b.byteLength}` } }); } h.set('Content-Range', `bytes ${a}-${z}/${b.byteLength}`); h.set('Accept-Ranges', 'bytes'); h.set('Content-Length', String(z - a + 1)); return new Response(b.slice(a, z + 1), { status: 206, headers: h }); }
  return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
}
