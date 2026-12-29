"""Copies the chosen pictures into the site: a sharp one, a small one, and the height of the faces.
python3 photos.py            everything (pictures that are already there are kept; delete one to make it again)
python3 photos.py faces      only finds the faces again
NEW: number -> file in campus/originals/pictures (the originals; a new one is looked for in ~/Downloads and ~/Downloads/biaitta), or (video, second). CROP: number -> part to keep (left, top, right, bottom; 0 to 1).
SOFT: number -> part to blur.
FACES: number -> height by hand, where the finder is wrong."""
import os, sys, json, subprocess, tempfile
import io
from multiprocessing import Pool
from PIL import Image, ImageOps, ImageCms, ImageFilter, ImageStat
D = os.path.expanduser('~/Downloads/'); HERE = os.path.dirname(os.path.abspath(__file__))
PR = json.load(open(HERE + '/../render/film/tex/prints.json'))
NEVER = ['IMG_2686.HEIC', 'IMG_2705.HEIC', 'IMG_2733.HEIC', 'WhatsApp Image 2026-12-26 at 23.42.23.jpeg']
extra = [f'WhatsApp Image 2026-12-26 at 23.42.{n}.jpeg' for n in ('23 (1)', '25', '30 (2)', '28 (1)', '26', '25 (1)', '28 (2)')] + ['IMG_9467.jpg', 'IMG_1096__1_.jpg', 'PXL_20221220_101936975.PORTRAIT__jpg.jpg']
NEW = {
    200: 'PXL_20221029_065211330.jpg',
    201: 'PXL_20221030_110034110.jpg',
    202: 'PXL_20221115_032733972.jpg',
    204: 'PXL_20221217_060022858.jpg',
    205: 'PXL_20230204_064853398.jpg',
    207: 'PXL_20221013_064412428.jpg',
    209: ('IMG_8735.MOV', 1.7),
    210: 'PXL_20230311_052632051.jpg',
    212: 'PXL_20231007_085131510.jpg',
    213: 'PXL_20231007_085247731.jpg',
    214: 'PXL_20230321_043940304.jpg',
    215: 'PXL_20230518_053510199.jpg',
    216: 'PXL_20221029_060821845.jpg',
    219: 'PXL_20221029_065454303.jpg',
    220: 'PXL_20230608_033940065.jpg',
    221: 'PXL_20230907_040900038.jpg',
    222: 'PXL_20230907_041257547.jpg',
    223: 'PXL_20230916_081728315.jpg',
    224: 'IMG-20230608-WA0016.jpg',
    227: 'IMG-20230608-WA0052.jpg',
    229: 'PXL_20221220_025430089.jpg',
    232: 'PXL_20240521_051520273.jpg',
    233: 'PXL_20230311_044205347.jpg',
    234: 'PXL_20230311_044430406.jpg',
    235: 'IMG_2610.JPG',
    236: 'PXL_20230413_041701682.jpg',
    237: 'PXL_20230311_051409849.jpg',
    239: 'PXL_20230926_084209921.jpg',
    241: 'IMG-20230214-WA0016.jpg',
    243: 'PXL_20230214_072233058.jpg',
    244: 'IMG-20230214-WA0059.jpg',
    245: 'IMG-20230214-WA0093.jpg',
    246: 'PXL_20230214_030610284.jpg',
    247: 'PXL_20230214_053339664.jpg',
    248: 'PXL_20230214_053657974.jpg',
    250: 'PXL_20230214_061157777.jpg',
    252: 'PXL_20230214_061001621.jpg',
    253: 'PXL_20230214_095653483.jpg',
    256: 'IMG_9507.HEIC',
    258: 'PXL_20230214_071948687.jpg',
    259: 'PXL_20230214_072017759.PORTRAIT.jpg',
    260: 'PXL_20230214_072134144.jpg',
    261: 'PXL_20230214_065700797.jpg',
    262: 'PXL_20230214_070800569.jpg',
    263: 'PXL_20230214_070811403.jpg',
    266: 'PXL_20230214_071346662.jpg',
    267: 'PXL_20230214_101717252.jpg',
    268: 'PXL_20230214_030535973.PORTRAIT.jpg',
    270: 'PXL_20230214_065603270.jpg',
    272: 'IMG_4179.HEIC',
    273: 'IMG_0773.jpeg',
    275: 'PXL_20221117_123041911.jpg',
    276: 'PXL_20221117_123238301.jpg',
    277: 'PXL_20221117_123513900.jpg',
    278: 'PXL_20221117_123605535.PORTRAIT.jpg',
    280: 'PXL_20221128_092259249.jpg',
    281: 'PXL_20221128_093502322.PORTRAIT.jpg',
    282: 'PXL_20221128_094835616.PORTRAIT.jpg',
    283: 'PXL_20221128_095217993.PORTRAIT.jpg',
    284: 'PXL_20221128_094001509.PORTRAIT.jpg',
    286: 'PXL_20221128_090817118.PORTRAIT.jpg',
    287: ('PXL_20221231_084654537.mp4', 2.0),
    288: 'PXL_20221231_061147470.jpg',
    292: 'PXL_20230624_074932652.jpg',
    294: 'PXL_20221128_091037125.PORTRAIT.jpg',
    295: ('PXL_20221023_085444198.mp4', 20.2),
    296: 'PXL_20230124_050214107.jpg',
    297: 'PXL_20230624_101519880.jpg',
    298: 'PXL_20230624_112140636.jpg',
    300: ('PXL_20221016_064001963.mp4', 28.3),
    301: 'PXL_20230321_053735912.jpg',
    302: 'PXL_20230321_055334230.jpg',
    303: 'PXL_20230321_055546310.jpg',
    304: 'PXL_20230311_052325539.jpg',
    305: 'IMG-20221008-WA0018.jpg',
    306: 'IMG-20221008-WA0029.jpg',
    308: 'PXL_20230624_075824974.jpg',
    309: 'PXL_20230624_080107070.jpg',
    313: 'PXL_20221220_034741214.PORTRAIT.jpg',
    314: 'PXL_20221220_034800675.jpg',
    315: 'PXL_20221220_035300660.PORTRAIT.jpg',
    316: 'IMG_5098.HEIC',
    317: 'IMG_5072.HEIC',
    318: 'IMG_5040.HEIC',
    319: 'IMG_4980.HEIC',
    320: 'PXL_20221220_034044934.PORTRAIT.jpg',
    322: 'IMG_7500.HEIC',
    323: 'PXL_20230321_062216197.jpg',
    325: 'PXL_20230513_060800534.jpg',
    326: 'PXL_20230514_124551349.jpg',
    327: ('PXL_20230514_125626288.mp4', 2.5),
    328: ('PXL_20230514_125626288.mp4', 0.8),
    329: 'PXL_20230624_104859656.jpg',
    330: 'PXL_20230624_105240021.jpg',
    331: 'PXL_20231010_095735263.jpg',
    332: 'IMG_3632.HEIC',
    333: 'PXL_20230902_062759821.jpg',
    334: 'PXL_20230902_062610739.jpg',
    335: 'PXL_20230916_043529478.jpg',
    338: 'PXL_20230528_044437514.jpg',
    340: 'PXL_20230321_062452104.jpg',
    341: 'PXL_20230126_055930525.jpg',
    342: 'IMG_20221128_145554.jpg',
    343: 'IMG_8731.HEIC',
    344: 'PXL_20230214_070220983.jpg',
    345: 'PXL_20230214_101054556.MP.jpg',
    346: 'PXL_20240324_120744056.jpg',
    347: 'PXL_20231013_123425105.jpg',
    348: 'PXL_20230902_062344687.jpg',
    349: 'PXL_20221206_053948364.jpg',
    350: 'PXL_20221206_054023055.jpg',
    351: ('PXL_20230214_093436260.TS.mp4', 30.5),
    352: ('PXL_20230214_093436260.TS.mp4', 54.8),
    353: ('PXL_20230214_093436260.TS.mp4', 67.0),
    355: 'PXL_20221026_044650916.jpg',
    356: 'PXL_20230514_134123183.jpg',
    357: 'PXL_20230514_135141112.jpg',
    360: 'IMG_0789.jpeg',
    361: ('IMG_0325.MOV', 2.5),
    362: ('IMG_0286.MOV', 17.9),
    363: ('IMG_0286.MOV', 25.1),
    364: 'PXL_20230514_110020728.jpg',
    367: 'PXL_20230514_115045973.jpg',
    369: 'IMG_1520.HEIC',
    370: 'PXL_20230514_115228108.jpg',
    372: 'IMG_20221026_103726.jpg',
    373: 'PXL_20221128_102938016.jpg',
}
CROP = {6: (.25, .19, 1, .94), 5: (0, 0, 1, .82), 239: (0, 0, 1, .73), 202: (.34, 0, 1, 1)}
SOFT = {273: (.549, .643, .581, .684), 16: (.396, .638, .431, .704), 79: (.174, .636, .287, .708)}   # student cards on a ribbon, blurred
FACES = {12: .37, 44: .35, 83: .62, 328: .55, 361: .42, 351: .62}
todo = [(int(k), v['file'], v['group']) for k, v in PR.items()] + [(100 + i, f, 'A') for i, f in enumerate(extra)] + [(n, f, 'N') for n, f in NEW.items()]
def find(f):
    base = f.replace('__jpg.jpg', '.jpg').replace('__HEIC.jpg', '.HEIC').replace('__1_', ' (1)')
    for d in ('/../originals/pictures/', '/../originals/'):
        if os.path.exists(HERE + d + f): return HERE + d + f
    for b in {f, base, base.replace('.HEIC', '.heic'), base.replace(' (1)', '(1)'), f.replace('__1_', '(1)')}:
        for d in ('', 'biaitta/'):
            if os.path.exists(D + d + b): return D + d + b
def srgb(im):   # phone pictures are Display P3; the site paints in sRGB
    icc = im.info.get('icc_profile'); im = ImageOps.exif_transpose(im).convert('RGB')
    try: return ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB')) if icc else im
    except Exception: return im
def frame(p, t):   # the sharpest frame within half a second
    best = None
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(max(0, t - .5)), '-t', '1', '-i', p, '-vf', 'fps=10', d + '/%02d.png'], capture_output=True)
        for f in sorted(os.listdir(d)):
            im = Image.open(d + '/' + f).convert('RGB'); s = ImageStat.Stat(im.convert('L').resize((im.width // 2, im.height // 2)).filter(ImageFilter.FIND_EDGES)).var[0]
            if not best or s > best[0]: best = (s, im)
    return best[1]
def one(x):
    n, f, g = x; t = None
    if isinstance(f, tuple): f, t = f
    assert f not in NEVER; out = f'{HERE}/photos/{n:03d}.jpg'
    if os.path.exists(out): im = Image.open(out); return n, f, dict(w=im.width, h=im.height, g=g)
    p = find(f)
    if not p or not os.path.exists(p): return n, f, None
    if t is not None: im = frame(p, t)
    elif p.lower().endswith('heic'):
        j = tempfile.mktemp('.jpg'); subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '95', p, '--out', j], capture_output=True); im = srgb(Image.open(j)); os.remove(j)
    else: im = srgb(Image.open(p))
    if n in CROP: l, u, r, b = CROP[n]; im = im.crop((int(im.width * l), int(im.height * u), int(im.width * r), int(im.height * b)))
    if n in SOFT:
        l, u, r, b = SOFT[n]; box = (int(im.width * l), int(im.height * u), int(im.width * r), int(im.height * b)); k = max(box[2] - box[0], box[3] - box[1]) / 8
        mask = Image.new('L', im.size); mask.paste(255, box); im = Image.composite(im.filter(ImageFilter.GaussianBlur(k)), im, mask.filter(ImageFilter.GaussianBlur(k / 3)))
    if max(im.size) > 2000: im = ImageOps.contain(im, (2000, 2000), Image.LANCZOS)
    im.save(out, quality=88); ImageOps.contain(im, (640, 640), Image.LANCZOS).save(f'{HERE}/photos/{n:03d}_s.jpg', quality=84)
    return n, f, dict(w=im.width, h=im.height, g=g)
SWIFT = """import Foundation
import Vision
import ImageIO
for p in CommandLine.arguments.dropFirst() { autoreleasepool {
  guard let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil), let im = CGImageSourceCreateImageAtIndex(s, 0, nil) else { return }
  let r = VNDetectFaceRectanglesRequest(); try? VNImageRequestHandler(cgImage: im, options: [:]).perform([r])
  print(([p] + (r.results ?? []).map { "\\(1 - $0.boundingBox.maxY) \\($0.boundingBox.height)" }).joined(separator: "|"))
} }"""
def faces(numbers):   # middle between the highest and the lowest face, small ones far behind left out. All on this Mac.
    y = {}
    with tempfile.TemporaryDirectory() as d:
        open(d + '/f.swift', 'w').write(SWIFT); subprocess.run(['swiftc', '-O', d + '/f.swift', '-o', d + '/f'], check=True)
        for l in subprocess.run([d + '/f'] + [f'{HERE}/photos/{n:03d}.jpg' for n in numbers], capture_output=True, text=True).stdout.splitlines():
            p, *F = l.split('|'); n = int(os.path.basename(p)[:3]); F = [tuple(map(float, f.split())) for f in F]
            F = [f for f in F if f[1] > 0.2 * max(h for _, h in F)]
            if F: y[n] = round((min(t for t, _ in F) + max(t + h for t, h in F)) / 2, 3)
    return {**y, **FACES}
if __name__ == '__main__':
    LIST = HERE + '/photos/list.json'; os.makedirs(HERE + '/photos', exist_ok=True); old = json.load(open(LIST)) if os.path.exists(LIST) else {}; out = {}
    if 'faces' not in sys.argv:
        with Pool(4) as pool:
            for n, f, d in pool.imap(one, todo):
                if d: out[n] = d
                else: print('MISSING', n, f)
    else: out = {int(n): d for n, d in old.items()}
    y = faces(out)
    for n, d in out.items(): d['y'] = y.get(n, .4)
    print('no face found:', [n for n in out if n not in y])
    json.dump(out, open(LIST, 'w')); print(len(out), 'pictures')
