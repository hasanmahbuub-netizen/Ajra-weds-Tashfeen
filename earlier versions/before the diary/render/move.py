"""Makes the page's frames of a camera move: python3 move.py <folder with shots> <folder for the page> <name>   (takes <name> and <name>_t; the opening picture is hung into it)"""
import sys, os, json, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
sys.argv = [sys.argv[0], 'shots.json', *sys.argv[1:3], '-', *sys.argv[3:]]; HERE = os.path.dirname(os.path.abspath(__file__)); IN, OUT, NAME = sys.argv[2], sys.argv[3], sys.argv[5]
env = {'__file__': HERE + '/hang.py'}; exec(open(HERE + '/hang.py').read().split('index = json')[0].replace('os.makedirs(OUT, exist_ok=True)', 'pass'), env); exr, warp = env['exr'], env['warp']
hero = Image.open(HERE + '/../site/photos/banner.jpg').convert('RGB'); M = {}
for o, k in (('wide', NAME), ('tall', NAME + '_t')):
    D = json.load(open(f'{IN}/{k}/move.json')); w, h = D['size']; T = f'{OUT}/{NAME}/{o}'; os.makedirs(T, exist_ok=True); hung = bool(D['photos'])
    def one(i):
        im = np.asarray(Image.open(f'{IN}/{k}/{i:03d}.jpg').convert('RGB')).astype(np.float32) / 255
        if hung: _, cov, _ = exr(f'{IN}/{k}/{i:03d}.exr', w, h); c = np.clip(cov, 0, 1)[..., None]; t = np.asarray(warp(hero, [(x * w, y * h) for x, y in D['quads'][i]], w, h)).astype(np.float32) / 255; im = im * (1 - c) + t * c * .97
        Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{T}/{i:03d}.jpg', quality=84, optimize=True, progressive=False)
    with ThreadPoolExecutor(4) as p: list(p.map(one, range(D['n'])))
    M[o] = dict(n=D['n'], w=w, h=h, quad=D['quads'] if hung else [[q] for q in D['marks'].get('bag', [[.6, .6]] * D['n'])], foot=[[], []])
json.dump(M, open(f'{OUT}/{NAME}/move.json', 'w')); print(NAME, {o: (m['n'], m['w'], m['h']) for o, m in M.items()})
