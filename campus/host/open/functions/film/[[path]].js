// The open site (no password). Only films pass through here: Safari plays one only when it can ask for a part of it.
export async function onRequest({ request, next }) {
  const r = await next(), h = new Headers(r.headers); h.set('X-Robots-Tag', 'noindex, nofollow, noimageindex'); h.set('Referrer-Policy', 'no-referrer'); if (r.status === 200) h.set('Cache-Control', 'public, max-age=604800');
  const part = /^bytes=(\d+)-(\d*)$/.exec(request.headers.get('Range') || ''); if (!part || r.status !== 200) return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
  const b = await r.arrayBuffer(), a = +part[1], z = Math.min(part[2] ? +part[2] : Infinity, b.byteLength - 1); if (a > z) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${b.byteLength}` } });
  h.set('Content-Range', `bytes ${a}-${z}/${b.byteLength}`); h.set('Accept-Ranges', 'bytes'); h.set('Content-Length', String(z - a + 1)); return new Response(b.slice(a, z + 1), { status: 206, headers: h });
}
