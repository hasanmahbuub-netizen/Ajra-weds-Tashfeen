"""The worlds behind the diary's buttons, written to scenes.json. One clear place each: no photographs in the air, no props in the way."""
import json
W, T = [2560, 1600], [1080, 2160]
S = {}
def world(name, place, cam, look, fov, tcam=None, tlook=None, tfov=38, marks={}, tmarks=None, **k):
    S[name] = dict(place=place, size=W, cam=cam, look=look, fov=fov, photos={}, marks=marks, **k)
    S[name + '_t'] = dict(place=place, size=T, cam=tcam or cam, look=tlook or look, fov=tfov, photos={}, marks=tmarks or marks, **k)
def man(k, x, y, h, z=-.6): return {k + '0': [x, y, z], k + '1': [x, y, z + h]}   # feet and top of the head
A, B = 1.68, 1.88
CH = {f'{n}{e}': f'CHAIR_{n}+{z}' for n in ['HERO', 'EMPTY'] + [f'{i:02d}' for i in range(1, 31) if i not in (16, 17)] for e, z in (('_0', 0), ('_1', .85))}
SC = {'tl': [-3, -4.93, 4.8], 'tr': [3, -4.93, 4.8], 'br': [3, -4.93, 1.42], 'bl': [-3, -4.93, 1.42]}
near = lambda *p: [[list(q), d] for q, d in p]
world('morning', 'plaza_morning', [0, -2.6, 1.15], [-.5, -20, .9], 57, marks={**man('a', .42, -7.6, A), **man('t', -.42, -7.6, B)}, hide=['NOTICE', 'BICYCLE', 'BIKE', 'BANNER', 'BAG'], tcam=[0, -2.6, 1.15], tlook=[0, -20, 1.6], tfov=34, near=near(((5, -10, 0), 3.5)))
world('falgun', 'plaza_falgun', [2.6, -7.2, .75], [-4.2, -8.3, .95], 58, marks={**man('a', -2.5, -9.6, A), **man('t', -1.6, -6.9, B)}, tmarks={**man('a', -2.9, -9.0, A), **man('t', -2.1, -7.75, B)}, hide=['BOOTH_', 'FALGUN_BOOTH', 'FALGUN_KITES', 'FALGUN_BALLOONS', 'FALGUN_MAST', 'FALGUN_CLOTH', 'FASCIA', 'FALGUN_PHOTO', 'FALGUN_FRAME', 'PHOTO_FRAME', 'XBANNER', 'BIN', 'BICYCLE', 'BANNER'], exposure=.8, tcam=[1.2, -7.4, .75], tlook=[-4.2, -8.4, 1.1], tfov=34, near=near(((-3, -5.2, 0), 2.2)))
world('boishakh', 'plaza_boishakh', [-1.2, -14.2, .75], [-7.4, -14.2, .55], 58, marks={**man('a', -4.7, -13.35, A), **man('t', -4.7, -12.6, B), 'c': [-5.8, -15, .2]}, tmarks={**man('a', -4.4, -15.75, A), **man('t', -4.4, -14.25, B), 'c': [-5.8, -15, .2]}, hide=['BOISHAKH_ELEPHANT', 'BOISHAKH_PEACOCK', 'BOISHAKH_POLES', 'BOISHAKH_MASKS', 'BOISHAKH_STALL_2', 'XBANNER', 'BANNER'], exposure=.3, tcam=[-.9, -15.0, .75], tlook=[-7.4, -15.0, .9], tfov=36)
world('gallery', 'gallery', [0, -5.6, 1.75], [0, 3, 1.9], 56, marks={**man('a', -1.75, -.75, .9, .52), **man('t', -1.0, -.75, 1.0, .52)}, tmarks={**man('a', -.75, -.75, .9, .52), **man('t', .05, -.75, 1.0, .52)}, hide=['EASEL'], tcam=[0, -5.6, 1.75], tlook=[0, 3, 2.1], tfov=32)
world('classroom', 'classroom', [-.4, -4.9, 1.75], [-.5, 1.2, .75], 66, marks=CH, hide=['BAG', 'BOTTLE', 'KITTY', 'SPIDER', 'FOOTBALL', 'DOLL', 'BOOK', 'DIARY', 'PEN'], tcam=[-.45, -5.0, 1.75], tlook=[-.45, 1.2, .95], tfov=36)
world('hall', 'audi', [0, 7.0, 2.75], [0, -4.95, 2.75], 58, marks=SC, tcam=[0, 8.6, 3.1], tlook=[0, -4.95, 2.9], tfov=36, hide=['CHAIR', 'SEAT', 'TABLET'])
json.dump(S, open('scenes.json', 'w'), indent=1)
