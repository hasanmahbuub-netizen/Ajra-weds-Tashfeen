"""Soaks the ink into ruled paper -> ../site/diary/page-NN.webp:  python3 paper.py [0L 3R ...]"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../site/diary'; os.makedirs(OUT, exist_ok=True)
for k in sys.argv[1:] or [f'{i}{s}' for i in range(13) for s in 'LR']:
    im = Image.open(f'{H}/ink/{k}.png').convert('RGBA'); w, h = im.size; g = np.random.default_rng(sum(map(ord, k)))
    base = np.ones((h, w, 3)) * np.array([250, 247, 242.0])
    base += np.asarray(Image.fromarray(g.integers(0, 255, (h // 6, w // 6), dtype=np.uint8)).resize((w, h), Image.BICUBIC))[..., None] / 255 * 5 - 2.5
    base += g.normal(0, 1.5, (h, w, 1))
    if k not in ('0L', '12R'):                      # the first and the last page are plain
        for y in range(215, h - 40, 106): base[y:y + 2] = base[y:y + 2] * .5 + np.array([176, 178, 205.0]) * .5
        x = 1400 - 150 if k[-1] == 'L' else 150
        x = 118 if k[-1] == 'L' else 128
        base[:, x:x + 3] = base[:, x:x + 3] * .45 + np.array([205, 120, 120.0]) * .55
    a = np.asarray(im).astype(float); soak = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2))).astype(float)
    grain = np.asarray(Image.fromarray(g.integers(0, 255, (h // 3, w // 3), dtype=np.uint8)).resize((w, h), Image.BICUBIC))[..., None] / 255
    al = a[..., 3:] / 255 * (.8 + .2 * grain); ink = a[..., :3]
    out = base * (1 - .10 * soak[..., 3:] / 255); out = out * (1 - al) + (ink * base / 255 * .35 + ink * .65) * al
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f'{OUT}/page-{k}.webp', quality=88, method=5)
