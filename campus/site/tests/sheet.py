"""sheet.py <out.jpg> <columns> <width> <pictures ...>   many pictures on one"""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(p).convert('RGB') for p in sys.argv[4:]]; I = [i.resize((w, round(i.height * w / i.width))) for i in I]; h = max(i.height for i in I)
S = Image.new('RGB', (w * c, h * -(-len(I) // c)), 'white'); [S.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; S.save(o, quality=86)
