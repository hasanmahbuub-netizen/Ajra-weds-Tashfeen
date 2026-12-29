"""Develops the render for the site: python3 post.py look|still
-> ../site/diary/desk.webp, sun.png (where the sun falls on the pages) and light.json (sky and sun on blank paper)."""
import json, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../site/diary/'; PAPER = 1.02   # how bright blank paper in the sun becomes
x = np.load(f'{H}/out/{sys.argv[1]}.npy').astype(np.float32); n = x.shape[0]; x *= PAPER / np.percentile(x[n // 2 - n // 12:n // 2 + n // 8, n // 5:n * 4 // 5].max(-1), 90)
def develop(c):   # Khronos PBR Neutral: colours stay as they are, only the brightest light is rolled off
    m = c.min(-1, keepdims=True); c = c - np.where(m < .08, m - 6.25 * m * m, .04); p = np.maximum(c.max(-1, keepdims=True), 1e-6); s, d = .76, .24
    q = 1 - d * d / (p + d - s); g = 1 - 1 / (.15 * (p - q) + 1); return np.where(p < s, c, c * q / p * (1 - g) + q * g)
enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-9, None) ** (1 / 2.4) - .055)
dec = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
y = np.clip(develop(x), 0, 1); e = enc(y); g = np.random.default_rng(1); im = Image.fromarray((e * 255 + g.uniform(0, 1, e.shape[:2] + (1,))).clip(0, 255).astype(np.uint8))
im.save(OUT + 'desk.webp', quality=92, method=5); im.resize((900, 900), Image.LANCZOS).save(f'{H}/out/{sys.argv[1]}.jpg', quality=88)
print('paper brightest', [round(float(v), 3) for v in np.percentile(y[n // 2 - n // 12:n // 2, n // 5:n * 4 // 5].reshape(-1, 3), 95, 0)])
if os.path.exists(f'{H}/out/sun.npy'):
    m = np.load(f'{H}/out/sun.npy').astype(np.float32)[..., 0]; k = np.percentile(m, 99); m = np.clip(m / k, 0, 1); N = m.shape[0]
    Image.fromarray((m * 255).round().astype(np.uint8)).save(OUT + 'sun.png')
    # the same spots of paper in the camera picture and from above
    eye = np.array([0, -9.6, 17.6]); z = eye - np.array([0, -.12, .1]); z /= np.linalg.norm(z); X = np.array([1, 0, 0.]); Y = np.cross(z, X); T = 18 / 48.5; paper = dec(np.array([250, 247, 242]) / 255); A, B = [], []
    for px in np.concatenate([np.linspace(-4.6, -1.8, 30), np.linspace(1.8, 4.6, 30)]):
        for py in np.linspace(-3.2, 3.2, 60):
            a = np.arange(0, abs(px), .01); h = .204 + np.sum(np.sin(1.02 * np.exp(-a / .42) - .028)) * .01; v = np.array([px, py, h]) - eye; d = -v @ z; u, w = v @ X / d / T, v @ Y / d / T
            A.append([1, m[int((.5 - py / 24) * N), int((.5 + px / 24) * N)]]); B.append(y[int((.5 - w / 2) * n), int((.5 + u / 2) * n)] / paper)
    A, B = np.array(A), np.array(B); r = np.linalg.lstsq(A, B, rcond=None)[0]; print('sky', r[0], 'sun', r[1], 'left over', np.abs(A @ r - B).mean()); json.dump(dict(sky=[round(float(v), 4) for v in r[0]], sun=[round(float(v), 4) for v in r[1]]), open(OUT + 'light.json', 'w'))
