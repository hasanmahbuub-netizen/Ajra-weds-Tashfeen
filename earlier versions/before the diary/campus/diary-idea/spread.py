"""One campus picture laid over the open diary, as a sample. python3 spread.py <still> <out>"""
import sys, os, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); site = H + '/../../site/'
desk = Image.open(site + 'diary/desk.webp').convert('RGB').resize((1800, 1800)); D = np.asarray(desk, float) / 255
k = 1800 / 420; Q = [(81, 122.5), (342.5, 122.5), (363, 296), (59, 296)]; Q = [(x * k, y * k) for x, y in Q]
im = Image.open(site + f'stills/{sys.argv[1]}.jpg').convert('RGB'); w, h = im.size
def solve(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float))
m = .035; c = solve(Q, [(-m * w, -m * h), (w * (1 + m), -m * h), (w * (1 + m), h * (1 + m)), (-m * w, h * (1 + m))])   # a rim of paper stays free
P = np.asarray(im.transform(desk.size, Image.PERSPECTIVE, c, Image.BICUBIC), float) / 255; M = np.asarray(Image.new('L', im.size, 255).transform(desk.size, Image.PERSPECTIVE, c, Image.BICUBIC), float)[..., None] / 255
paper = np.array([.93, .88, .78]); out = D * (1 - M) + np.clip(P * D / paper * 1.06, 0, 1) * M
Image.fromarray((out * 255).astype('uint8')).crop((150, 300, 1800, 1560)).save(sys.argv[2], quality=90)
