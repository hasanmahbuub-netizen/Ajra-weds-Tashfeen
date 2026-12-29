"""Takes the finished worlds from out/worlds to the site: pictures and one places.json with the marks."""
import json, glob, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/../site/worlds/'; P = {}
for f in sorted(glob.glob(H + '/out/worlds/*.json')):
    n = os.path.basename(f)[:-5]; i = Image.open(f[:-5] + '.jpg').convert('RGB'); i.save(f'{O}{n}.jpg', quality=88, progressive=True, optimize=True); P[n] = dict(size=list(i.size), marks={k: v for k, v in json.load(open(f))['marks'].items() if v})
json.dump(P, open(O + 'places.json', 'w')); print(len(P), 'pictures')
