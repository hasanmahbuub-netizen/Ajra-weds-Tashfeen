// Runs beside the page (a worker): turns a distance picture into the sheet the page bends, so walking never waits for it.
onmessage = ({ data: { id, buf, dw, dh, at, most } }) => {
  let D; if (buf.byteLength === dw * dh * 2) { const q = new Uint16Array(buf), k = Math.log(400 / .02) / 65535; D = new Float32Array(q.length); for (let i = 0; i < q.length; i++) D[i] = .02 * Math.exp(q[i] * k); } else D = new Float32Array(buf);
  while (dw > most) { const w = dw / 2, h = (dh + 1) / 2, d = new Float32Array(w * h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) d[j * w + i] = D[j * 2 * dw + i * 2]; D = d; dw = w; dh = h; }   // a phone gets half as fine a mesh
  const W = dw + 1, P = new Float32Array(W * dh * 3), C = new Float32Array(W * dh), inv = (i, j) => 1 / D[Math.min(dh - 1, Math.max(0, j)) * dw + ((i % dw) + dw) % dw];
  for (let j = 0; j < dh; j++) {
    const t = Math.PI * j / (dh - 1), s = Math.sin(t), y = Math.cos(t);
    for (let i = 0; i <= dw; i++) {
      const a = 2 * Math.PI * i / dw, d = D[j * dw + i % dw], k = j * W + i, c = inv(i, j);
      P[k * 3] = at[0] + s * Math.sin(a) * d; P[k * 3 + 1] = at[1] + y * d; P[k * 3 + 2] = at[2] - s * Math.cos(a) * d;
      // one over distance is a straight line across any flat thing, so a bend in it is the edge of something
      const e = Math.max(Math.abs(inv(i - 1, j) + inv(i + 1, j) - 2 * c), Math.abs(inv(i, j - 1) + inv(i, j + 1) - 2 * c)) / c;
      C[k] = 1 - Math.min(1, Math.max(0, (e - .03) / .12));
    }
  }
  postMessage({ id, D, P, C, dw, dh }, [D.buffer, P.buffer, C.buffer]);
};
