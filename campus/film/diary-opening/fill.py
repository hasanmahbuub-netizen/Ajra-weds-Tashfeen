"""Fills the painted open diary with snapshots of our own painted film, ink drawings and the red thread.  python3 fill.py -> last_full.jpg
Nothing here is a photo of a real person. Every size is in the pixels of last.jpg (2720 x 1530)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); base = Image.open('last.jpg').convert('RGB'); W, T = base.size; B = np.asarray(base, float) / 255
layer = Image.new('RGBA', base.size, (0, 0, 0, 0)); dark = Image.new('L', base.size, 0)   # what is stuck in; its shadow
def snap(f, x, y, w, h, turn, cx=.5, cy=.5, z=1.0, tape=1):
    im = Image.open(f'../opening/{f}').convert('RGB'); a = w / h; cw = min(im.width, im.height * a) / z; ch = cw / a; l = min(max(im.width * cx - cw / 2, 0), im.width - cw); t = min(max(im.height * cy - ch / 2, 0), im.height - ch)
    im = im.crop((int(l), int(t), int(l + cw), int(t + ch))).resize((w * 2, h * 2), Image.LANCZOS); m = 13 * 2; c = Image.new('RGBA', (w * 2 + 2 * m, h * 2 + 2 * m), (252, 248, 238, 255)); c.paste(im, (m, m))
    ImageDraw.Draw(c).rectangle((0, 0, c.width - 1, c.height - 1), outline=(92, 66, 52, 255), width=4)
    c = c.rotate(turn, Image.BICUBIC, expand=True).resize((0, 0) if False else (c.rotate(turn, expand=True).width // 2, c.rotate(turn, expand=True).height // 2), Image.LANCZOS)
    p = (int(x - c.width / 2), int(y - c.height / 2)); s = Image.new('L', base.size, 0); s.paste(c.split()[3].point(lambda v: v * 0.55), (p[0] - 7, p[1] + 12)); dark.paste(Image.fromarray(np.maximum(np.asarray(dark), np.asarray(s.filter(ImageFilter.GaussianBlur(9))))))
    layer.alpha_composite(c, p)
    if tape:
        q = Image.new('RGBA', (150, 46), (238, 214, 160, 205)); d = ImageDraw.Draw(q); d.line((0, 0, 150, 0), fill=(190, 160, 110, 255), width=3); d.line((0, 45, 150, 45), fill=(190, 160, 110, 255), width=3); q = q.rotate(turn + tape, Image.BICUBIC, expand=True)
        r = np.radians(turn); layer.alpha_composite(q, (int(x - np.sin(r) * (h / 2 + 10) - q.width / 2), int(y - np.cos(r) * (h / 2 + 10) - q.height / 2)))
def ink(page, box, x, y, w, turn=0):
    k = 1400 / 210; im = Image.open(f'../../diary/ink/{page}.png').convert('RGBA').crop([int(v * k) for v in box]); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS).rotate(turn, Image.BICUBIC, expand=True); layer.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
# left page 468-1352, right page 1372-2255, both 155-1355
ink('7R', (0, 9, 210, 56), 910, 232, 800)
snap('1_thread.jpg', 800, 520, 560, 380, 3, .42, .55, 1.12, 4)
snap('3_rain.jpg', 1060, 985, 460, 470, -4, .54, .5, 1, -5)
ink('1L', (4, 188, 30, 294), 565, 1010, 105, 4); ink('5L', (138, 228, 192, 288), 700, 1130, 190, -8); ink('8R', (126, 207, 165, 248), 735, 890, 118)
snap('2_running.jpg', 1840, 415, 600, 370, -3, .45, .5, 1.08, -4)
snap('4_umbrella.jpg', 1690, 935, 400, 460, 4, .47, .5, 1.02, 5)
snap('6_hall.jpg', 2035, 1125, 350, 270, -5, .5, .62, 1.7, -3)
ink('6R', (138, 182, 192, 238), 2080, 815, 165, 5); ink('1R', (26, 229, 78, 276), 1446, 1262, 104, 0)
# the red thread, from snapshot to snapshot
def curve(P, n=60):
    out = []; P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n): out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out
big = Image.new('RGBA', (W * 2, T * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(big); path = curve([(480, 640), (560, 330), (820, 312), (1090, 440), (1180, 640), (1050, 738), (1290, 820), (1440, 640), (1530, 300), (1830, 215), (2150, 290), (2190, 560), (1990, 668), (1800, 668), (1935, 745), (1945, 900), (2045, 972), (2215, 1010), (2250, 1200)])
d.line([(x * 2, y * 2) for x, y in path], fill=(178, 30, 38, 255), width=13, joint='curve'); thread = big.resize(base.size, Image.LANCZOS); s = Image.new('L', base.size, 0); s.paste(thread.split()[3].point(lambda v: v * .4), (-4, 7)); dark = Image.fromarray(np.maximum(np.asarray(dark), np.asarray(s.filter(ImageFilter.GaussianBlur(4))))); 
only = layer.copy(); layer.alpha_composite(thread)
# keep the light and leaf shadows of the paper, and the ribbon on top
lum = B.mean(2); light = np.asarray(Image.fromarray((lum * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255 / .93
L = np.asarray(layer, float) / 255; A = L[..., 3:]; D = np.asarray(dark, float)[..., None] / 255 * (1 - A)
page = np.zeros((T, W, 1)); page[150:1368, 462:2262] = 1; ribbon = ((B[..., 0] - B[..., 1] > .25) & (np.arange(W)[None] > 1330) & (np.arange(W)[None] < 1680) & (np.arange(T)[:, None] > 690)).astype('uint8') * 255
rib = np.asarray(Image.fromarray(ribbon).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.2)), float)[..., None] / 255
warm = np.array([1.0, .975, .93]); out = B * (1 - D * .75); out = out * (1 - A) + np.clip(L[..., :3] * np.clip(light, .45, 1.04) * warm, 0, 1) * A; out = B * (1 - page) + out * page; out = out * (1 - rib) + B * rib
Image.fromarray((np.clip(out, 0, 1) * 255).astype('uint8')).save('last_full.jpg', quality=95)
