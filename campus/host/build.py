"""python3 build.py   campus/site -> campus/host/site, only what a visit asks for (used-4321-*.json, written by walk.mjs). Changes nothing in campus/site."""
import glob, json, os, re, shutil
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, '../site'); O = os.path.join(H, 'site'); T = O + '.new'
used = {p.lstrip('/') for f in glob.glob(H + '/used-4321-*.json') for p in json.load(open(f))}; used = {p for p in used if os.path.isfile(f'{S}/{p}')} | {'index.html'}
for p in list(used):                                                    # a photograph that is used may be asked for small or large
    m = re.match(r'photos/(\d{3})(_s)?\.jpg$', p)
    if m: used |= {q for q in (f'photos/{m[1]}.jpg', f'photos/{m[1]}_s.jpg') if os.path.isfile(f'{S}/{q}')}
for d, ext in (('air', ('.m4a', '.json')), ('diary', ('.jpg', '.webp', '.png', '.json', '.js')), ('places', ('.jpg', '.bin', '.json')), ('worlds', ('.js', '.json', '.glb', '.jpg', '.html'))):
    for r, _, F in os.walk(f'{S}/{d}'): used |= {os.path.relpath(f'{r}/{f}', S) for f in F if f.endswith(ext)}
used |= {f for f in os.listdir(S) if f.endswith(('.js', '.css', '.svg'))}                # sound.js, for one, is only asked for at the first touch
used |= {'film/everybody.mp4', 'film/everybody-tall.mp4', 'film/rain.mp4', 'film/opening.mp4', 'film/closing.mp4'}
if os.path.isdir(T): shutil.rmtree(T)
for p in sorted(used):
    q = p.replace('node_modules/', 'lib/'); os.makedirs(os.path.dirname(f'{T}/{q}'), exist_ok=True)    # Cloudflare leaves out every folder called node_modules
    if p.endswith(('.html', '.css', '.js')) and 'node_modules/' not in p:
        t = open(f'{S}/{p}').read().replace('node_modules/', 'lib/')
        if p == 'scenes.js': t = t.replace('campus.html', 'campus').replace('expo.html', 'expo').replace('place.html', 'place')
        open(f'{T}/{q}', 'w').write(t)
    else: shutil.copyfile(f'{S}/{p}', f'{T}/{q}')
shutil.copyfile(H + '/_headers', T + '/_headers')
shutil.rmtree(O, ignore_errors=True); os.rename(T, O); size = [os.path.getsize(os.path.join(r, f)) for r, _, F in os.walk(O) for f in F]
print(len(size), 'files', round(sum(size) / 1e6), 'MB, largest', round(max(size) / 1048576, 1), 'MiB (at most 25), photographs', len(glob.glob(O + '/photos/*[0-9].jpg')))
