"""Puts the standing points of a place, in the order of its glide, into the website:  python3 pack.py [place ...]   -> ../site/places/<place>/NN_<face>.jpg, NN_depth.bin (16 bit, by its logarithm), place.json"""
import json, os, sys, math
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OLD = H + '/../../earlier versions/before the diary/render/out/'; NEW = H + '/out/'; S = H + '/../site/places/'
def between(old, order, new, counts):   # an old point, then the new ones up to the next old one
    L, n = [], 1
    for i, k in enumerate(order):
        L.append((OLD + old, k))
        for _ in range(counts[i] if i < len(counts) else 0): L.append((NEW + new, n)); n += 1
    return L
PLACES = dict(audi=[(OLD + 'audi', k) for k in range(2, 16)], plaza_morning=[(OLD + 'plaza_morning', k) for k in (6, 5, 4, 3, 2, 1)], plaza_evening=[(OLD + 'plaza_evening', k) for k in range(14, 5, -1)],
    canteen=[(NEW + 'canteen_way', k) for k in range(1, 17)], plaza_falgun=between('plaza_falgun', range(1, 8), 'plaza_falgun_way', [1] * 6), plaza_boishakh=[(NEW + 'plaza_boishakh_way', k) for k in range(1, 9)],
    classroom=between('classroom', (7, 6, 5, 4, 3, 2), 'classroom_way', (3, 2, 2, 3, 3)))
def one(a):
    d, k, out, n = a; k, n = f'{k:02d}', f'{n:02d}'
    for f in ('px', 'nx', 'py', 'ny', 'pz', 'nz'):
        i = Image.open(f'{d}/{k}_{f}.jpg').convert('RGB'); i = i if i.width <= 1536 else i.resize((1536, 1536), Image.LANCZOS); i.save(f'{out}/{n}_{f}.jpg', quality=84, optimize=True)
    D = np.fromfile(f'{d}/{k}_depth.bin', np.float32); q = np.log(np.clip(D, .02, 400) / .02) / math.log(400 / .02) * 65535; q.round().astype('<u2').tofile(f'{out}/{n}_depth.bin')
for p in sys.argv[1:] or PLACES:
    L = PLACES[p]; out = S + p; os.makedirs(out, exist_ok=True); J = {d: json.load(open(d + '/place.json')) for d, _ in L}; first = J[L[0][0]]
    json.dump(dict(points=[J[d]['points'][k - 1] for d, k in L], photos=first['photos'], dw=first['dw'], dh=first['dh']), open(out + '/place.json', 'w'))
    assert len({(j['dw'], j['dh']) for j in J.values()}) == 1, p
    with ThreadPoolExecutor(3) as T: list(T.map(one, [(d, k, out, n) for n, (d, k) in enumerate(L, 1)]))
    print(p, len(L), 'points', sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out)) >> 20, 'MB', [[round(v, 2) for v in J[d]['points'][k - 1]] for d, k in L][:1])
