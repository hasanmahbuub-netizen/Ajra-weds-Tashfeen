# python3 tools/plan.py <place> <top> <file> [step]   a plan from above, put together from the depth and the pictures of every standing point (no Blender)
# Everything higher than <top> metres is left out. Also writes heights: <file>.npz (z of the highest thing below top)
import sys, json, numpy as np; from PIL import Image
place, top, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; R = '../../earlier versions/before the diary/render/out/' + place + '/'
J = json.load(open(R + 'place.json')); dw, dh = J['dw'], J['dh']; P = []; C = []
import os
for n, at in enumerate(J['points'], 1):
    b = f'{R}{n:02d}_'
    if not os.path.exists(b + 'depth.bin') or not os.path.exists(b + 'nz.jpg'): continue
    D = np.fromfile(b + 'depth.bin', '<f4').reshape(dh, dw); j, i = np.mgrid[0:dh, 0:dw]; t = np.pi * j / (dh - 1); a = 2 * np.pi * i / dw; s = np.sin(t)
    d = np.stack([s * np.sin(a), np.cos(t), -s * np.cos(a)], -1); p = d * D[..., None]; F = {f: np.asarray(Image.open(f'{b}{f}.jpg').convert('RGB').resize((512, 512))) for f in ('px', 'nx', 'py', 'ny', 'pz', 'nz')}
    S = d * [-1, 1, 1]; A = np.abs(S); c = np.zeros(D.shape + (3,), np.uint8); x, y, z = S[..., 0], S[..., 1], S[..., 2]
    def put(m, f, u, v, w): U = np.clip(((u[m] / w[m] * .5 + .5) * 512).astype(int), 0, 511); W = np.clip(((v[m] / w[m] * .5 + .5) * 512).astype(int), 0, 511); c[m] = F[f][W, U]
    mx = (A[..., 0] >= A[..., 1]) & (A[..., 0] >= A[..., 2]); my = ~mx & (A[..., 1] >= A[..., 2]); mz = ~mx & ~my
    put(mx & (x > 0), 'px', -z, -y, A[..., 0]); put(mx & (x <= 0), 'nx', z, -y, A[..., 0]); put(my & (y > 0), 'py', x, z, A[..., 1]); put(my & (y <= 0), 'ny', x, -z, A[..., 1]); put(mz & (z > 0), 'pz', x, -y, A[..., 2]); put(mz & (z <= 0), 'nz', -x, -y, A[..., 2])
    q = np.stack([p[..., 0] + at[0], -p[..., 2] + at[1], p[..., 1] + at[2]], -1); ok = (D < 26) & (q[..., 2] < top) & (q[..., 2] > -2.5); P.append(q[ok]); C.append(c[ok])
P = np.concatenate(P); C = np.concatenate(C); lo = np.percentile(P[:, :2], .5, 0) - .4; hi = np.percentile(P[:, :2], 99.5, 0) + .4; px = 40
W, H = ((hi - lo) * px).astype(int); im = np.full((H, W, 3), 236, np.uint8); zz = np.full((H, W), -9., np.float32)
o = np.argsort(P[:, 2]); P, C = P[o], C[o]; X = ((P[:, 0] - lo[0]) * px).astype(int); Y = ((hi[1] - P[:, 1]) * px).astype(int); m = (X >= 1) & (Y >= 1) & (X < W - 1) & (Y < H - 1); X, Y, C, Z = X[m], Y[m], C[m], P[m, 2]
for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
    f = Z > zz[Y + dy, X + dx] - .02; im[(Y + dy)[f], (X + dx)[f]] = C[f]; np.maximum.at(zz, (Y + dy, X + dx), Z)
Image.fromarray(im).save(out + '.jpg', quality=86); np.savez_compressed(out + '.npz', z=zz, lo=lo, hi=hi, px=px); json.dump({'lo': lo.tolist(), 'hi': hi.tolist()}, open(out + '.json', 'w')); print(place, im.shape, lo.round(1), hi.round(1))
