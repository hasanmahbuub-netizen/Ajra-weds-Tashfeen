from PIL import Image;import glob
fs=sorted(glob.glob('/tmp/w/tex/*_c.jpg'));s=Image.new('RGB',(2000,1000))
for i,f in enumerate(fs):s.paste(Image.open(f).crop((0,0,1400,1400) if 'paver' in f else (0,0,900,900)).resize((330,330)),((i%6)*333,(i//6)*333))
s.save('/tmp/w/t.jpg');print(fs)
