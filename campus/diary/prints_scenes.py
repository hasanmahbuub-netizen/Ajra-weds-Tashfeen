"""The small print of every scene -> ../site/diary/w-<scene>.jpg (8 to 5), cut from the first picture of its film."""
import os
from PIL import Image, ImageFilter, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__)); S = H + '/../site/'; V = H + '/../render/out/v2/graded/'
def cut(i, up=.5):
    w, h = i.size; H_ = int(w / 1.6); y = int((h - H_) * up); return i.crop((0, y, w, y + H_)).resize((1200, 750), Image.LANCZOS)
def first(n, at=0, up=.5):
    p = f'/tmp/_first_{n}.png'; f = V + n + '.mp4' if os.path.exists(V + n + '.mp4') else S + f'film/{n}.mp4'; os.system(f'ffmpeg -y -v error -ss {at} -i "{f}" -frames:v 1 {p}'); i = Image.open(p).convert('RGB'); i.load(); os.remove(p); return cut(i, up)
if __name__ == '__main__':
    for n, at, up in (('classroom', 0, .5), ('gallery', 0, .55), ('falgun', 0, .5), ('boishakh', 0, .5)): first(n, at, up).save(f'{S}diary/w-{n}.jpg', quality=90)
    first('dawn' if os.path.exists(V + 'dawn.mp4') else 'campus', 5 if os.path.exists(V + 'dawn.mp4') else 0).save(S + 'diary/w-campus.jpg', quality=90)
    cut(Image.open(S + 'film/audi.jpg').convert('RGB')).save(S + 'diary/w-hall.jpg', quality=90)
    # two mirrors, both full of steam
    m = Image.new('RGB', (1200, 750), (251, 248, 241))
    for x, n in ((0, 'photos/007.jpg'), (606, 'diary/006.jpg')):
        i = Image.open(S + n).convert('RGB'); w = i.width; h = int(w * 750 / 594); t = int((i.height - h) * .4) if i.height > h else 0; i = i.crop((0, t, w, t + min(h, i.height))).resize((594, 750)).filter(ImageFilter.GaussianBlur(34)); m.paste(Image.blend(i, Image.new('RGB', i.size, (222, 229, 230)), .74), (x, 0))
    m.save(S + 'diary/w-mirrors.jpg', quality=90)
