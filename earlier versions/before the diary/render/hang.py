"""Hangs the photographs in a finished still: python3 hang.py <shots.json> <folder with shots> <folder for the page> [name ...]
The render has white paper where photographs go. The light and shadow on that paper is laid over the photograph, so it belongs to the place.
Writes <name>.jpg (large), <name>_s.jpg (half) and stills.json with the corners of every photograph, for the page to press.
"""
import sys, os, json, subprocess, numpy as np, warnings
from PIL import Image, ImageOps, ImageFilter
warnings.filterwarnings('ignore'); HERE = os.path.dirname(os.path.abspath(__file__)); PH = HERE + '/../site/photos/'
SH = json.load(open(sys.argv[1])); IN, OUT = sys.argv[2:4]; names = sys.argv[4:] or list(SH); os.makedirs(OUT, exist_ok=True)
LIST = {int(k): v for k, v in json.load(open(PH + 'list.json')).items() if k.isdigit()}
def exr(path, w, h):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'gbrapf32le', '-'], capture_output=True).stdout; a = np.frombuffer(b, np.float32).reshape(4, h, w); return a[2], a[0], a[3]
def warp(im, Z, w, h, mode=Image.BICUBIC):
    im = ImageOps.expand(im, 24, (251, 248, 241)); W, H = im.size; A = []; b = []; g = 24
    for (x, y), (X, Y) in zip(Z, [(g, g), (W - g, g), (W - g, H - g), (g, H - g)]): A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; b += [X, Y]
    return im.transform((w, h), Image.PERSPECTIVE, np.linalg.solve(np.array(A, float), np.array(b, float)), mode)
index = json.load(open(OUT + '/stills.json')) if os.path.exists(OUT + '/stills.json') else {}
for name in names:
    if not os.path.exists(f'{IN}/{name}.json'): continue
    D = json.load(open(f'{IN}/{name}.json')); w, h = D['size']; im = np.asarray(Image.open(f'{IN}/{name}.jpg').convert('RGB')).astype(np.float32) / 255; red, cov, _ = exr(f'{IN}/{name}_ids.exr', w, h); who = np.where(cov > .3, np.round(red / np.maximum(cov, 1e-3) * 128) - 1, -1)
    pics = SH[name].get('pics', {}); got = []; out = im.copy(); full = {}
    for k, q in D['photos'].items():
        m = who == q['id']; n = pics.get(k)
        if n is None or m.sum() < 60 or any(z is None for z in q['at']): continue
        Z = [(x * w, y * h) for x, y in q['at']]; a = q['wide'] / q['high']; long_ = int(max(np.hypot(Z[1][0] - Z[0][0], Z[1][1] - Z[0][1]), np.hypot(Z[3][0] - Z[0][0], Z[3][1] - Z[0][1])) * 1.3) + 8
        W = min(2000, max(300, long_ if a > 1 else int(long_ * a))); H = round(W / a); e = max(3, round(min(W, H) * .028)); f = LIST[n]; ph = ImageOps.exif_transpose(Image.open(f'{PH}{n:03d}.jpg').convert('RGB'))
        fr = Image.new('RGB', (W, H), (251, 248, 241)); fr.paste(ImageOps.fit(ph, (W - 2 * e, H - 2 * e), Image.LANCZOS, centering=(.5, f.get('y') or .4)), (e, e)); T = np.asarray(warp(fr, Z, w, h)).astype(np.float32) / 255
        inner = m & (cov > .97); base = im[inner]; top = np.percentile(base.mean(1), 85); x0, x1 = np.where(m.any(0))[0][[0, -1]]; y0, y1 = np.where(m.any(1))[0][[0, -1]]; s = (slice(max(0, y0 - 2), y1 + 3), slice(max(0, x0 - 2), x1 + 3))
        lum = im[s].mean(2, keepdims=True); tint = base.mean(0) / base.mean(); lit = np.clip(lum / top, 0, 1.1) * (1 + (tint - 1) * .45); lit = np.where(inner[s][..., None], lit, np.clip(np.median(base.mean(1)) / top, .3, 1)); gain = np.clip(.42 + .62 * top / .8, .5, 1.0)
        c = (cov * (who == q['id']))[s][..., None]; lin = lambda v: v ** 2.2; out[s] = out[s] * (1 - c) + c * np.clip(lin(np.clip(T[s], 0, 1)) * lin(lit) * gain ** 1.6, 0, 1) ** (1 / 2.2); got.append(dict(n=n, at=q['at']))
    z, _, za = exr(f'{IN}/{name}_z.exr', w, h); z = np.where(za > .5, np.maximum(z, .05), 1e4); hung = np.isin(who, [D['photos'][k]['id'] for k in pics if k in D['photos']]); far = float(np.median(z[hung])) if hung.any() else SH[name].get('focus', float(np.percentile(z, 45)))
    d = Image.fromarray((np.clip(far / z, 0, 2) * 127.5).astype(np.uint8)); d = d.resize((800 if w > h else 480, round((800 if w > h else 480) * h / w)), Image.LANCZOS).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6)); d.save(f'{OUT}/{name}_d.jpg', quality=90)   # nearer is lighter; the photographs are the middle grey and stand still
    r = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)); r.save(f'{OUT}/{name}.jpg', quality=88, progressive=True, optimize=True); r.resize((w // 2, h // 2), Image.LANCZOS).save(f'{OUT}/{name}_s.jpg', quality=84, progressive=True, optimize=True); index[name] = dict(w=w, h=h, photos=got, marks=D.get('marks', {}), **({'screen': D['photos']['1']['at']} if '1' in D['photos'] and '1' not in pics else {})); print(name, w, h, len(got), 'photos')
json.dump(index, open(OUT + '/stills.json', 'w'))
