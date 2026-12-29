"""Cuts the photographs the notebook holds -> ../site/diary/NNN.jpg. Whatever must not be seen is cut here, so it is not in the lifted picture either."""
import os
from PIL import Image, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); S = H + '/../site/'
#  number: left, top, right, bottom as parts of the picture. 6: crutches cut away. 105: a passer-by cut away.
CUT = {107: 0, 0: 0, 104: 0, 101: 0, 109: 0, 13: 0, 14: 0, 7: 0, 6: (.25, .19, 1, .94), 5: 0, 8: 0, 105: (.17, .15, 1, .98), 1: 0, 12: 0, 103: 0, 102: 0, 106: 0, 11: 0, 9: 0, 3: 0, 2: 0, 229: 0, 50: 0, 4: 0, 343: 0}
os.makedirs(S + 'diary', exist_ok=True)
for n, c in CUT.items():
    i = Image.open(f'{S}photos/{n:03d}.jpg').convert('RGB')
    if c: i = i.crop((int(c[0] * i.width), int(c[1] * i.height), int(c[2] * i.width), int(c[3] * i.height)))
    i = ImageOps.contain(i, (1200, 1600), Image.LANCZOS) if i.width < i.height else ImageOps.contain(i, (1600, 1200), Image.LANCZOS)
    i.save(f'{S}diary/{n:03d}.jpg', quality=88); print(n, i.size, round(i.width / i.height, 4))
