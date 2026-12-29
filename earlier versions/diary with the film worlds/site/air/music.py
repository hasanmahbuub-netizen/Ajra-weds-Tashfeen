"""The music: one piece of its own for every section, written here note by note and played by instruments made from sines and noise. No recording, nobody else's tune.
   python3 air/music.py [name ...]   writes air/m-<name>.m4a. Every piece repeats without a seam (the loop lies between .1 s and .1 s + its length: air/music.json).
   One melody (THEME) runs through all of it: a hint of it here and there, whole at the desk, under the lamps and at the wedding."""
import json, sys, zlib
from pathlib import Path
HERE = Path(__file__).parent; exec(compile((HERE / 'make.py').read_text().split('ALL = dict(')[0], 'make', 'exec'))
MAJ, MIX, MIN = [0, 2, 4, 5, 7, 9, 11], [0, 2, 4, 5, 7, 9, 10], [0, 2, 3, 5, 7, 8, 10]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def notes(text, scale=MAJ):   # "5/1 6/.5 1'/1.5 -/1": step of the scale, ' an octave up, , an octave down, # sharp, then beats -> [(half tones or None, beats)]
    N = []
    for w in text.replace('|', ' ').split():
        a, b = w.split('/'); N.append((None if a[0] == '-' else scale[int(a[0]) - 1] + 12 * a.count("'") - 12 * a.count(',') + a.count('#'), float(b)))
    return N
THEME = "5/1 6/.5 1'/1.5 2'/1 | 3'/2 2'/1 1'/1 | 6/1 1'/.5 2'/1.5 1'/1 | 5/3 -/1 | 5/1 6/.5 1'/1.5 3'/1 | 5'/2 3'/1 2'/1 | 1'/1 2'/.5 6/1.5 2'/1 | 1'/3 -/1"
CHORDS = {'I': [0, 4, 7], 'ii': [2, 5, 9], 'iii': [4, 7, 11], 'IV': [5, 9, 12], 'V': [7, 11, 14], 'vi': [9, 12, 16], 'V4': [7, 12, 14], 'bVII': [10, 14, 17], 'I7': [0, 4, 11], 'IV7': [5, 9, 16], 'ii7': [2, 5, 12], 'vi7': [9, 12, 19], 'i': [0, 3, 7], 'VI': [8, 12, 15], 'III': [3, 7, 10], 'VII': [10, 14, 17], 'iv': [5, 8, 12]}

# ---------- instruments: (pitch as a midi number, seconds) -> a dry sound ----------
def partials(m, d, amp, decay, tail=0, stretch=0, attack=.003, n=24, detune=0):
    f = hz(m); T = np.arange(int((d + tail) * SR)) / SR; x = np.zeros(len(T))
    for h in range(1, n + 1):
        fh = f * h * np.sqrt(1 + stretch * h * h); g = amp(h)
        if fh > 12000 or g < .002: continue
        e = np.exp(-T * decay(h)); p = U(0, 6.28); x += g * e * (np.sin(2 * np.pi * fh * T + p) if not detune else .5 * np.sin(2 * np.pi * fh * (1 + detune) * T + p) + .5 * np.sin(2 * np.pi * fh * (1 - detune) * T + p * 1.3))
    x *= np.minimum(1, T / attack); k = min(len(x), int(.05 * SR)); x[-k:] *= np.linspace(1, 0, k); return x
def thump(x, c, dec, g): n = min(len(x), int(.06 * SR)); x[:n] += shape(n, band(c * .5, c * 1.5, 1)) * np.exp(-np.arange(n) / SR / dec) * g; return x
def piano(m, d): return thump(partials(m, d, lambda h: h ** -1.75 * (1 if h > 1 else 1.05), lambda h: (.55 + .012 * (m - 48)) * (1 + .42 * h), 1.4, .00035, .006, 14, .0006), 380, .012, .05)   # felt between hammer and string
def guitar(m, d): return thump(partials(m, d, lambda h: abs(np.sin(np.pi * h * .19)) * h ** -1.25, lambda h: 1.1 + .02 * (m - 50) + .16 * h ** 1.35, 1, .00006, .002, 26, .0003), 1700, .004, .05)
def pizz(m, d): return thump(partials(m, .5, lambda h: abs(np.sin(np.pi * h * .27)) * h ** -1.3, lambda h: 7.5 + 1.6 * h, 0, 0, .003, 14), 500, .008, .12)
def dotara(m, d):   # the folk lute: skin under the bridge, short and bright
    return thump(partials(m, .9, lambda h: (abs(np.sin(np.pi * h * .12)) + .1) * h ** -.85, lambda h: 3.6 + .32 * h, 0, .0001, .0015, 24, .0006), 900, .012, .22)
def harp(m, d): return partials(m, d, lambda h: h ** -2.1, lambda h: .9 + .5 * h, 1.6, 0, .004, 9, .0003)
def bells(m, d): f = hz(m); T = np.arange(int(2.2 * SR)) / SR; return sum(g * np.sin(2 * np.pi * f * r * T) * np.exp(-T * q) for r, g, q in [(1, 1, 2.2), (2.01, .35, 3.4), (3.93, .22, 6), (6.7, .07, 12)]) * np.minimum(1, T / .002) * np.minimum(1, (2.2 - T) / .1)
def rhodes(m, d): f = hz(m); T = np.arange(int((d + .9) * SR)) / SR; e = np.exp(-T * 1.1); return np.sin(2 * np.pi * f * T + (.9 * np.exp(-T * 3.5) + .18) * np.sin(2 * np.pi * f * T) + .22 * np.exp(-T * 9) * np.sin(2 * np.pi * f * 7 * T)) * e * np.minimum(1, T / .005) * np.minimum(1, (T[-1] - T) / .5) * (1 + .12 * np.sin(2 * np.pi * 4.2 * T))
def bass(m, d): T = np.arange(int((d + .12) * SR)) / SR; f = hz(m); return (np.sin(2 * np.pi * f * T) + .32 * np.sin(4 * np.pi * f * T) * np.exp(-T * 3) + .1 * np.sin(6 * np.pi * f * T) * np.exp(-T * 7)) * np.exp(-T * .7) * np.minimum(1, T / .008) * np.clip((T[-1] - T) / .1, 0, 1)
def held(m, d, amp, a, r, voices, spread, vib=.0025, n=14):   # bowed and blown things
    T = np.arange(int((d + r) * SR)) / SR; f = hz(m); x = np.zeros(len(T))
    for v in range(voices):
        w = 1 + spread * (v - (voices - 1) / 2) / max(1, voices / 2) + 0; ph = 2 * np.pi * np.cumsum(f * w * (1 + vib * np.sin(2 * np.pi * U(4.4, 5.6) * T + U(0, 6)) * np.clip(T / .9, 0, 1))) / SR + U(0, 6)
        for h in range(1, n + 1):
            if f * h < 7000 and amp(h) > .004: x += amp(h) * np.sin(h * ph + h * h * v)
    return x / voices * np.clip(T / a, 0, 1) ** 1.5 * np.clip((d + r - T) / r, 0, 1) ** 1.5
def strings(m, d): return held(m, d, lambda h: h ** -1.55 * (1 if h < 7 else .5), .55, .9, 5, .0035)
def harmonium(m, d): return held(m, d, lambda h: [1, .62, .5, .3, .24, .14, .12, .07, .05, .03][h - 1], .09, .16, 2, .0016, .0008, 10)
def tanpura(m, d): T = np.arange(int(4 * SR)) / SR; f = hz(m); return sum(h ** -.75 * np.sin(2 * np.pi * f * h * T + U(0, 6)) * np.exp(-T * (.5 + .05 * h)) * (1 - np.exp(-T * (18 / h))) * (.5 + .5 * np.sin(2 * np.pi * (.35 + .09 * h) * T + h)) for h in range(1, 18)) * np.minimum(1, T / .01) * np.minimum(1, (4 - T) / .6)
SOUND = dict(piano=piano, guitar=guitar, pizz=pizz, dotara=dotara, harp=harp, bells=bells, rhodes=rhodes, bass=bass, strings=strings, harmonium=harmonium, tanpura=tanpura)
def blown(N, beat, base, kind='flute'):   # one breath after another; notes slide into each other
    sec = sum(b for _, b in N) * beat; n = int((sec + .35) * SR); T = np.arange(n) / SR; ts, fs, ta, am, t, last = [0], [next(s for s, _ in N if s is not None)], [0], [0], 0, None; long = np.zeros(n)
    for i, (s, b) in enumerate(N):
        d = b * beat
        if s is None: ta += [t + .05, t + d]; am += [0, 0]; last = None
        else:
            g = U(.82, 1) * (1.04 if d > .5 else .95); on = .075 if last is None else .03
            if last is None: ts += [t]; fs += [s - .5]
            ts += [t + min(.08, d * .35), t + d * .94]; fs += [s, s]
            if last == s: ta += [t + .02]; am += [.45]   # the tongue, between two equal notes
            ta += [t + on + .03, t + d * .9]; am += [g, g * .8]; long += np.clip((T - t - .32) / .5, 0, 1) * (T < t + d) * (d > .6); last = s
        t += d
    ta += [t + .16]; am += [0]; q = int(.036 * SR); w = np.hanning(q) / np.hanning(q).sum(); sm = lambda v: np.convolve(np.pad(v, q, 'edge'), w, 'same')[q:-q]
    p, a = sm(np.interp(T, ts, fs)), sm(np.interp(T, ta, am)); v = np.sin(2 * np.pi * np.cumsum(4.9 + .4 * slow(n, 1.2, -1, 1)) / SR) * sm(long)
    f = hz(base) * 2 ** ((p + .17 * v + slow(n, .5, -.04, .04)) / 12); ph = 2 * np.pi * np.cumsum(f) / SR; a = a * (1 + .1 * v)
    if kind == 'flute': return tone(sum(g * np.sin(k * ph + k) * a ** (1 + .35 * (k - 1)) for k, g in [(1, 1), (2, .3), (3, .14), (4, .04)]) + shape(n, band(900, 4200, 1)) * a * .035, lp(3600, 1))
    if kind == 'whistle': return (np.sin(ph) + .04 * np.sin(2 * ph)) * a + shape(n, band(1500, 5000, 1)) * a * .02
    return tone(sum(g * np.sin(k * ph + k * k) * a for k, g in [(1, .5), (2, .8), (3, 1), (4, .75), (5, .5), (6, .36), (7, .2), (8, .12)]), lp(3000, 1)) * .5   # shehnai, from across a courtyard
def tabla(k):
    if k == 'ge': n = int(.55 * SR); T = np.arange(n) / SR; f = 78 * (1 + .55 * (1 - np.exp(-T / .09)) * np.exp(-T / .4)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-T / .17) * np.minimum(1, T / .003)
    f, dec, g = dict(na=(392, .075, .5), tin=(392, .28, .12), te=(300, .02, .9))[k]; n = int(.5 * SR); T = np.arange(n) / SR; return (sum(a * np.sin(2 * np.pi * f * r * T + r) * np.exp(-T / (dec / r ** .5)) for r, a in [(1, .7), (2.0, .9), (3.01, .5), (4.02, .22)]) + shape(n, band(1200, 5000, 1)) * np.exp(-T / .006) * g) * np.minimum(1, T / .001)
def hit(k):
    n = int(.4 * SR); T = np.arange(n) / SR
    if k == 'kick': return np.sin(2 * np.pi * np.cumsum(48 + 75 * np.exp(-T / .03)) / SR) * np.exp(-T / .13) * np.minimum(1, T / .002)
    if k == 'shake': return shape(n, band(4500, 9500, 1)) * np.exp(-((T - .03) / .022) ** 2) * .35
    if k == 'hat': return shape(n, band(6500, 11000, 1)) * np.exp(-T / .022) * .3
    if k == 'clap': return sum(shape(n, band(900, 3200, 1)) * np.exp(-np.clip(T - q, 0, None) / (.012 if q < .02 else .06)) * (T >= q) for q in (0, .009, .019, .027)) * .35
    if k == 'tap': return shape(n, band(1100, 2600, 1)) * np.exp(-T / .009) * .6 + np.sin(2 * np.pi * 820 * T) * np.exp(-T / .014) * .5
    if k == 'cymb': return sum(np.sin(2 * np.pi * f * T + f) * np.exp(-T / .11) for f in (3120, 4270, 5310, 6890)) * .16   # kartal, the small hand cymbals
    if k in ('dha', 'dhg', 'dht'): f, d, s, l, h = dict(dha=(80, .19, .5, .35, 900), dhg=(92, .12, .35, .15, 700), dht=(315, .05, .12, .6, 2200))[k]; return tone(np.pad(drum(f, d, s, l, h), (60, 0)), lp(2600 if k == 'dht' else 1500, 1))
    return tabla(k)

class Song:
    def __init__(s, bpm, bars, key, meter=4, scale=MAJ, swing=0): s.beat = 60 / bpm; s.meter = meter; s.n = round(bars * meter * s.beat * SR); s.bars = bars; s.key = key; s.scale = scale; s.swing = swing; s.L = {}; s.cache = {}
    def lane(s, name): return s.L.setdefault(name, np.zeros((2, s.n)))
    def t(s, b): return (b + (s.swing if (b * 2) % 2 == 1 else 0)) * s.beat
    def put(s, to, x, b, g, pan=0, loose=.008): put(s.lane(to), x, max(0, s.t(b) + rng.normal(0, loose)), g, pan)
    def note(s, inst, m, b, d, g=1, pan=0, to=None, loose=.008):
        k = (inst, m, round(d, 2), rng.integers(2)); x = s.cache.get(k)
        if x is None: x = s.cache[k] = SOUND[inst](m, d * s.beat); x /= np.abs(x).max()
        s.put(to or inst, x, b, g * U(.86, 1.06), pan, loose)
    def tune(s, inst, text, bar, up=0, g=1, pan=0, to=None):
        b = bar * s.meter
        for h, d in notes(text, s.scale): h is None or s.note(inst, s.key + 12 * up + h, b, d * .96, g, pan, to); b += d
    def blow(s, text, bar, up=1, g=1, pan=0, kind='flute'):   # phrase by phrase
        x = blown(notes(text, s.scale), s.beat, s.key + 12 * up, kind); put(s.lane(kind), x, bar * s.meter * s.beat, g, pan)
    def chords(s, prog, at=0): return [(at + i, CHORDS[c]) for i, c in enumerate(prog.split())]
    def beatline(s, line, bars, g=1, to='drums', pan=0, step=.25):   # {'kick': 'x...x...'}
        for k, pat in line.items():
            x = [hit(k) for _ in range(3)]
            for bar in bars:
                for i, c in enumerate(pat):
                    if c != '.': s.put(to, x[rng.integers(3)], bar * s.meter + i * step, g * {'x': 1, 'o': .55, '-': .3}[c] * U(.85, 1.08), pan + U(-.05, .05), .005)
    def save(s, name, mix, level=-19.5):   # {lane: (level, how much room)}
        R1, out = room(mix.pop('room', 1.8), mix.pop('bright', 3600)), np.zeros((2, s.n)); assert set(mix) == set(s.L), (name, set(mix) ^ set(s.L))
        for k, (g, w) in mix.items(): x = s.L[k]; r = np.sqrt((x ** 2).mean(0)); a = np.sqrt((x[:, r > r.max() * .02] ** 2).mean()) if r.max() else 1; out += wet(x / a * db(g), R1, w, True)
        out = np.stack([tone(o, hp(32, 2)) for o in out]); out *= db(level) / rms(out); out = np.tanh(out * 1.15) / 1.15; pk = np.abs(out).max(); out *= min(1, .92 / pk)
        a, z = int(.1 * SR), int(.5 * SR); save('m-' + name, np.concatenate([out[:, -a:], out, out[:, :z]], 1), '128k'); return s.n / SR

# ---------- the pieces ----------
def desk():   # the red diary: one piano, close
    S = Song(76, 16, 50)
    for bar, c in S.chords('I iii IV V4 I iii ii V I vi IV V vi iii IV V4'):
        for i, k in enumerate([0, 2, 1, 2, 0, 2, 1, 2]): S.note('piano', 50 + c[k] + (12 if i % 4 == 2 else 0), bar * 4 + i / 2, 1.2, .34 + .1 * (i == 0), -.25, 'left', .012)
        S.note('piano', 38 + c[0] % 12, bar * 4, 3.6, .5, -.1, 'left'); [S.note('strings', 50 + k, bar * 4, 3.9, .5, p) for k, p in zip(c, (-.5, .1, .5))]
    S.tune('piano', THEME, 0, 1, .8, .15, 'right'); S.tune('piano', "3'/3 2'/1 | 1'/2 6/2 | 6/1.5 5/.5 6/1 1'/1 | 2'/4 | 1'/1.5 7/.5 6/2 | 5/1.5 3/.5 5/2 | 6/1 1'/1 2'/1 3'/1 | 2'/3 -/1", 8, 1, .7, .15, 'right'); return S.save('desk', dict(left=(-7, .3), right=(-3, .35), strings=(-15, .6), room=2.2), -21)
def campus():   # early light: guitar, then the flute takes the melody
    S = Song(88, 20, 50); P = 'I V4 vi IV I V4 IV IV I iii IV V I iii ii V vi IV I V4'
    for bar, c in S.chords(P):
        for i, k in enumerate([0, 12 + 0, 2, 12 + 1, 1, 12 + 2, 2, 12 + 0]): S.note('guitar', 50 + c[k % 12] + (12 if k >= 12 else 0), bar * 4 + i / 2, 1.5, .5 + .2 * (i % 4 == 0), -.35 + .1 * (i % 3))
        S.note('bass', 38 + c[0] % 12, bar * 4, 2.8, 1); S.note('bass', 38 + c[0] % 12 + (7 if c[0] < 5 else 0), bar * 4 + 3, .9, .6); bar >= 4 and [S.note('strings', 62 + k, bar * 4, 3.9, .5, p) for k, p in zip(c, (-.6, 0, .6))]
        for q in (0, 1, 2, 3): S.note('harp', 74 + c[(q + bar) % 3], bar * 4 + q + .5, 1, .4, .5) if bar % 2 else None
    S.beatline({'shake': '-.o.x.o.-.o.x.o.'}, range(4, 20), .7, pan=.35); S.beatline({'kick': 'x.........o.....'}, range(8, 20), .6)
    S.blow("-/2 5/1 6/1 | 1'/3 -/1", 4, 1, .7); S.blow("-/2 1'/1 2'/1 | 6/3 -/1", 6, 1, .75); S.blow(THEME, 8, 1); S.blow("6/1.5 1'/.5 3'/2 | 2'/1 1'/1 6/2 | 5/4", 16, 1, .8); return S.save('campus', dict(guitar=(-6, .22), bass=(-9, .05), strings=(-17, .6), harp=(-16, .5), drums=(-19, .15), flute=(-7, .42)))
def classroom():   # plucked strings on tiptoe, a pencil on the desk
    S = Song(104, 16, 55, swing=.08)
    for bar, c in S.chords('I vi ii V I vi ii V IV iii ii I IV iii V V'):
        for i, k in enumerate([0, None, 1, 2, None, 1, 2, 1]): k is None or S.note('pizz', 55 + c[k], bar * 4 + i / 2, .5, .7, -.4)
        for q in (0, 2, 3): S.note('pizz', 43 + c[0] % 12 - (5 if q == 2 and c[0] >= 5 else 0) + (7 if q == 2 and c[0] < 5 else 0), bar * 4 + q, .5, .9 if q == 0 else .6, .1, 'low')
        bar >= 8 and [S.note('strings', 55 + k, bar * 4, 3.8, .5, p) for k, p in zip(c, (-.5, .1, .6))]
    A = "3'/.5 -/.5 2'/.5 1'/.5 5/1 -/1 | 6/.5 1'/.5 -/.5 6/.5 5/1 -/1 | 4/.5 -/.5 6/.5 2'/.5 1'/1 7/.5 6/.5 | 5/1.5 6/.5 7/1 -/1"; S.tune('bells', A, 0, 1, .8, .3); S.tune('bells', A.replace('5/1.5 6/.5 7/1 -/1', "5/1 7/1 1'/1 -/1"), 4, 1, .8, .3)
    S.blow("6/1.5 5/.5 6/1 1'/1 | 5/2 3/1 5/1 | 4/1.5 3/.5 4/1 6/1 | 5/3 -/1 | 6/1.5 5/.5 6/1 1'/1 | 2'/2 1'/1 7/1 | 1'/1 7/.5 6/.5 7/1 2'/1 | 5/2 -/2", 8, 1, .8, .1, 'whistle')
    S.beatline({'tap': '..x...x...x..xx.'}, range(16), .7, pan=.45); S.beatline({'shake': '-.-.x.-.-.-.x.-.'}, range(4, 16), .6, pan=-.3); return S.save('classroom', dict(pizz=(-7, .22), low=(-8, .15), bells=(-9, .35), strings=(-18, .5), whistle=(-10, .4), drums=(-16, .2), room=1.1))
def tea():   # a folk lute, a harmonium at the next table, tabla with the fingertips
    S = Song(96, 16, 55, scale=MIX)
    for bar, c in S.chords('I I bVII I I IV I V I bVII IV I IV I bVII I'):
        for i, k in enumerate([0, 0, 2, 0, 1, 2, 0, 2]): S.note('dotara', 43 + c[k] % 12 + (12 if i % 2 else 0), bar * 4 + i / 2, .5, .75 if i % 4 == 0 else .45, -.35, 'strum')
        bar % 8 >= 4 and [S.note('harmonium', 55 + k, bar * 4, 3.9, .5, .4) for k in c]; S.note('bass', 31 + c[0] % 12, bar * 4, 1.8, .8); S.note('bass', 31 + c[0] % 12, bar * 4 + 2.5, 1, .5)
    A = "5/.5 5/.5 6/.5 1'/.5 1'/1 6/.5 5/.5 | 6/.5 5/.5 3/.5 2/.5 3/2 | 4/.5 5/.5 6/.5 7/.5 6/1 5/.5 4/.5 | 5/3 -/1"; B = "1'/1 2'/.5 1'/.5 6/1 5/1 | 6/.5 1'/.5 6/.5 5/.5 3/2 | 3/.5 5/.5 6/.5 5/.5 3/.5 2/.5 1/1 | 2/3 -/1"
    S.tune('dotara', A, 0, 1, .9, .15); S.tune('dotara', B, 4, 1, .9, .15); S.tune('harmonium', A, 8, 1, .7, .3, 'reed'); S.tune('dotara', A, 8, 1, .6, .15); S.tune('dotara', "6/.5 1'/.5 2'/1 1'/.5 6/.5 5/1 | 6/.5 5/.5 3/.5 5/.5 1'/2 | 7/.5 6/.5 5/.5 4/.5 3/.5 4/.5 5/.5 2/.5 | 1/3 -/1", 12, 1, .9, .15)
    S.beatline({'ge': 'x.....o...x.....', 'na': '..x.o...x...x.o.', 'te': '....-..-.....-.-'}, range(2, 16), .8, pan=.2); return S.save('tea', dict(dotara=(-5, .22), strum=(-10, .2), harmonium=(-17, .35), reed=(-14, .35), bass=(-12, .05), drums=(-10, .22), room=1))
def hall():   # the lights go down, the film runs
    S = Song(112, 24, 52)
    for bar, c in S.chords('I V vi IV ' * 6):
        for i in range(8): S.note('guitar', 64 + c[[0, 2, 1, 2, 0, 2, 1, 2][i]], bar * 4 + i / 2, .7, .6 + .2 * (i % 2 == 0), .35 if i % 2 else -.35, loose=.004)
        if bar >= 4: [S.note('bass', 28 + c[0] % 12, bar * 4 + q, .45, .9 if q % 1 == 0 else .6, loose=.004) for q in (0, .5, 1.5, 2, 2.5, 3.5)]
        bar >= 8 and [S.note('strings', 64 + k, bar * 4, 3.9, .5, p) for k, p in zip(c, (-.7, 0, .7))]; [S.note('piano', 52 + k, bar * 4 + q, 1.2, .5, .1) for k in c for q in (0, 1.5, 3)]
    S.beatline({'kick': 'x...x...x...x...'}, [*range(4, 12), *range(14, 24)], .9); S.beatline({'clap': '....x.......x...', 'hat': '..x...x...x...x.'}, [*range(8, 12), *range(16, 24)], .7); S.beatline({'shake': '-.o.x.o.-.o.x.o.'}, range(4, 24), .5, pan=.4)
    A = "3'/1 2'/.5 1'/1.5 5/1 | 2'/1 1'/.5 7/1.5 5/1 | 1'/1 7/.5 6/1.5 1'/1 | 6/2 5/1 6/1"; [S.tune('bells', A, b, 1, .8, .1) for b in (8, 16)]; S.tune('bells', "5'/1 3'/.5 2'/1.5 1'/1 | 2'/1.5 3'/.5 2'/2 | 1'/1 2'/.5 3'/1.5 5'/1 | 6'/2 5'/2", 20, 1, .8, .1); S.tune('piano', "1'/2 2'/2 | 7/4 | 1'/2 3'/2 | 1'/4", 12, 1, .9, .1, 'lead'); return S.save('hall', dict(guitar=(-9, .3), bass=(-8, .03), strings=(-15, .5), piano=(-13, .3), drums=(-8, .12), bells=(-9, .35), lead=(-10, .4)), -18.5)
def expo():   # a quiet room with pictures
    S = Song(66, 16, 57)
    for bar, c in S.chords('I7 iii vi7 IV7 I7 iii ii7 V4 vi7 iii IV7 I7 ii7 iii IV7 V4'):
        for i, k in enumerate([0, 1, 2, 1, 0, 1, 2, 1, 0, 1, 2, 1, 0, 1, 2, 1]): S.note('harp', 57 + c[k] + (12 if i % 8 == 6 else 0), bar * 4 + i / 4, .9, .5 + .15 * (i % 4 == 0), -.4 + .8 * (i % 4) / 3, loose=.006)
        S.note('piano', 45 + c[0] % 12 - (12 if c[0] % 12 > 5 else 0), bar * 4, 3.8, .7, -.1); [S.note('strings', 57 + k - (12 if k > 12 else 0), bar * 4, 3.95, .5, p) for k, p in zip(c, (-.6, 0, .6))]
    S.tune('piano', "-/2 5/1 3'/1 | 2'/3 -/1 | -/1 1'/1 2'/1 5/1 | 6/3 -/1 | -/2 5/1 3'/1 | 5'/2 3'/2 | 4'/1 3'/1 1'/2 | 2'/3 -/1 | 3'/2 1'/2 | 2'/1.5 7/.5 5/2 | 6/1 1'/1 5'/2 | 3'/3 -/1 | 4'/1 3'/.5 2'/.5 1'/2 | 7/2 5/2 | 6/1 1'/1 2'/1 3'/1 | 2'/3 -/1", 0, 1, .8, .1, 'lead'); return S.save('expo', dict(harp=(-9, .45), piano=(-9, .35), strings=(-11, .6), lead=(-4, .45), room=2.8), -21)
def rain():   # slow, under one umbrella
    S = Song(70, 16, 52)
    for bar, c in S.chords('IV7 iii vi7 I7 IV7 iii ii7 V4 IV7 iii vi7 I7 ii7 iii IV7 V4'):
        for q, g in ((0, .8), (1.5, .45), (2.5, .5)): [S.note('rhodes', 52 + k - (12 if k > 12 else 0), bar * 4 + q + i * .03, 1.6, g, (-.4, 0, .4)[i]) for i, k in enumerate(c)]
        S.note('bass', 28 + c[0] % 12 + 0, bar * 4, 2.3, .9); S.note('bass', 28 + c[0] % 12 + (7 if c[0] % 12 < 5 else 0), bar * 4 + 2.5, 1.2, .6); [S.note('strings', 64 + k - (12 if k > 12 else 0), bar * 4, 3.95, .4, p) for k, p in zip(c, (-.7, 0, .7))]
        for _ in range(3): S.note('harp', 76 + rng.choice([0, 2, 4, 7, 9, 12]), bar * 4 + rng.integers(0, 16) / 4, .6, U(.25, .6), U(-.8, .8), 'drops')
    S.tune('piano', "3'/1.5 5'/.5 3'/2 | 2'/1.5 1'/.5 7/2 | 1'/1 2'/.5 1'/1.5 6/1 | 5/3 -/1 | 6/1.5 1'/.5 3'/2 | 2'/1 3'/.5 2'/1.5 7/1 | 1'/1 6/1 1'/1 2'/1 | 2'/3 -/1", 0, 1, .8, .1); S.blow("6/2 5/1 3/1 | 5/3 -/1 | 1'/1.5 7/.5 6/2 | 5/3 -/1 | 4/1 6/1 1'/2 | 7/1.5 6/.5 5/2 | 6/1 1'/1 2'/1 3'/1 | 2'/3 -/1", 8, 1, .7, -.1)
    S.beatline({'kick': 'x.........o.....', 'shake': '..-...x...-...x.'}, range(4, 16), .6); return S.save('rain', dict(rhodes=(-7, .3), bass=(-11, .03), strings=(-17, .6), drops=(-17, .6), piano=(-7, .4), flute=(-9, .5), drums=(-18, .2), room=2.4), -20)
def gallery():   # sitting on the round steps: a waltz for guitar
    S = Song(104, 24, 48, 3)
    for bar, c in S.chords('I iii IV I vi iii IV V I iii IV I ii V I I vi iii IV I vi ii V4 V'):
        S.note('guitar', 48 + c[0], bar * 3, 2.4, .9, -.1); [S.note('guitar', 60 + c[k], bar * 3 + q, 1, .5, -.4 + .3 * k) for q in (1, 2) for k in (0, 1, 2)]; S.note('bass', 36 + c[0] % 12, bar * 3, 2.5, .7); bar >= 8 and [S.note('strings', 60 + k, bar * 3, 2.9, .4, p) for k, p in zip(c, (-.6, 0, .6))]
    S.tune('guitar', "5/1 3'/2 | 2'/2 7/1 | 1'/1 6/2 | 5/3 | 6/1 1'/1 3'/1 | 2'/2 5/1 | 6/1 1'/1 2'/1 | 2'/3", 0, 1, 1, .25, 'lead'); S.tune('guitar', "5/1 3'/2 | 5'/2 3'/1 | 4'/1 3'/1 1'/1 | 3'/3 | 2'/1 4'/1 3'/1 | 2'/1 7/1 2'/1 | 1'/3 | -/3", 8, 1, 1, .25, 'lead')
    S.blow("1'/2 7/1 | 7/2 5/1 | 6/1 1'/1 6/1 | 5/2 3/1 | 1'/2 2'/1 | 4'/2 2'/1 | 3'/1 2'/2 | 2'/2 -/1", 16, 1, .8, .1, 'whistle'); S.beatline({'shake': '-...o...o...'}, range(8, 24), .6, pan=.4); return S.save('gallery', dict(guitar=(-8, .25), lead=(-4, .3), bass=(-12, .05), strings=(-17, .6), whistle=(-10, .45), drums=(-21, .2)))
def mirrors():   # a music box that somebody keeps winding up
    S = Song(116, 16, 53, 3)
    for bar, c in S.chords('I V vi iii IV I ii V I V vi iii IV V I I'): S.note('pizz', 41 + c[0] % 12, bar * 3, .5, .8, -.2); [S.note('pizz', 53 + c[k], bar * 3 + q, .5, .5, -.3) for q in (1, 2) for k in (1, 2)]; [S.note('harp', 77 + c[k], bar * 3 + i / 2, .5, .3, .5) for i, k in enumerate([0, 1, 2, 0, 1, 2]) if bar % 4 == 3]
    S.tune('bells', "3'/1 5'/.5 3'/.5 2'/.5 1'/.5 | 2'/1.5 7/.5 5/1 | 1'/1 3'/.5 1'/.5 7/.5 6/.5 | 7/1.5 5/.5 3/1 | 6/.5 1'/.5 4'/1 3'/.5 2'/.5 | 3'/1.5 1'/.5 5/1 | 6/.5 2'/.5 4'/.5 3'/.5 2'/.5 1'/.5 | 7/2 -/1 | 3'/1 5'/.5 3'/.5 2'/.5 1'/.5 | 2'/1.5 7/.5 5/1 | 1'/1 3'/.5 1'/.5 7/.5 6/.5 | 7/1.5 5/.5 3/1 | 6/.5 1'/.5 4'/1 6'/1 | 5'/1 4'/.5 2'/.5 7/1 | 1'/3 | -/3", 0, 1, .9, .1); return S.save('mirrors', dict(pizz=(-11, .3), harp=(-15, .5), bells=(-3, .4), room=1.5), -21)
def falgun():   # spring: bamboo flute over a drone, tabla in eight
    S = Song(100, 24, 50)
    for b in range(0, 96, 4): [S.note('tanpura', m, b + i, 1, g, (-.3, .3, .1, -.1)[i]) for i, (m, g) in enumerate([(57, .8), (62, .8), (62, .8), (50, 1)])]
    for bar, c in S.chords('I I IV I I vi IV V I I IV I vi IV V I IV I ii V I vi IV I'): [S.note('dotara', 50 + c[k] + (12 if i % 2 else 0), bar * 4 + i / 2, .5, .6 if i % 4 == 0 else .4, .4) for i, k in enumerate([0, 2, 1, 2, 0, 2, 1, 0]) if bar >= 4]; bar >= 8 and [S.note('strings', 62 + k, bar * 4, 3.9, .4, p) for k, p in zip(c, (-.6, 0, .6))]; bar >= 4 and S.note('bass', 38 + c[0] % 12, bar * 4, 2, .8)
    A = "5/.5 6/.5 1'/1 2'/.5 3'/1.5 | 2'/.5 3'/.25 2'/.25 1'/.5 6/.5 5/2 | 6/.5 1'/.5 2'/1 1'/.5 6/.5 5/.5 6/.5 | 5/3 -/1"; B = "3'/1 5'/1 6'/.5 5'/.5 3'/1 | 2'/.5 3'/.5 2'/.5 1'/.5 6/2 | 1'/.5 2'/.5 3'/.5 2'/.5 1'/.5 6/.5 1'/.5 2'/.5 | 2'/3 -/1"
    S.blow("-/1 5/1 6/.5 5/.5 3/1 | 5/3 -/1", 0, 1, .7); S.blow("-/1 6/.5 1'/.5 2'/2 | 1'/3 -/1", 2, 1, .8); S.blow(A, 4); S.blow(B, 8); S.blow(A.replace("5/3 -/1", "1'/3 -/1"), 12); S.blow("4'/1 3'/.5 1'/.5 6/2 | 3'/1.5 2'/.5 1'/2 | 2'/.5 3'/.5 4'/.5 3'/.5 2'/1 1'/1 | 2'/3 -/1", 16); S.blow(A.replace("5/3 -/1", "1'/3 -/1"), 20)
    S.beatline({'ge': 'x.....x.........', 'na': '..x.x.....x.x...', 'tin': '........x.....x.', 'te': '...-...-...-...-'}, range(4, 24), .8); S.beatline({'cymb': '....x.......x...'}, range(12, 24), .5, pan=.5); return S.save('falgun', dict(tanpura=(-15, .4), dotara=(-13, .25), strings=(-18, .6), bass=(-13, .04), flute=(-4, .38), drums=(-10, .2)))
def boishakh():   # the first day of the year: dhol, flute, lute, hand cymbals
    S = Song(126, 32, 55)
    for bar, c in S.chords('I I V I I IV V I ' * 4):
        for i, k in enumerate([0, 2, 0, 1, 0, 2, 0, 1]): S.note('dotara', 43 + c[k] % 12 + (12 if i % 2 else 0), bar * 4 + i / 2, .5, .8 if i % 4 == 0 else .5, -.4, 'strum', .005)
        S.note('bass', 31 + c[0] % 12, bar * 4, 1.4, .9); S.note('bass', 31 + c[0] % 12, bar * 4 + 2, 1.4, .7); bar >= 16 and [S.note('harmonium', 55 + k, bar * 4 + q, .8, .5, .4) for k in c for q in (0, 1, 2, 3)]
    A = "1'/.5 1'/.5 2'/.5 3'/.5 3'/.5 2'/.5 1'/1 | 6/.5 1'/.5 2'/.5 1'/.5 6/.5 5/.5 5/1 | 5/.5 6/.5 7/.5 2'/.5 7/.5 6/.5 5/1 | 1'/1 1'/.5 2'/.5 1'/2"; B = "5'/1 5'/.5 6'/.5 5'/.5 3'/.5 2'/1 | 4'/.5 4'/.5 5'/.5 4'/.5 3'/.5 2'/.5 1'/1 | 2'/.5 3'/.5 4'/.5 3'/.5 2'/.5 1'/.5 7/.5 2'/.5 | 1'/3 -/1"
    S.tune('dotara', A, 4, 0, .9, .2); [S.blow(x, b, 1, 1, .1) for x, b in ((A, 8), (B, 12), (A, 16), (B, 20), (B, 28))]; S.tune('dotara', A, 16, 1, .8, .3); S.tune('dotara', A, 24, 1, .9, .3)
    S.beatline({'dha': 'x..o..x...x.o...', 'dht': '..x.xx..x.x..xx.', 'dhg': '......-.-.....-.'}, [*range(0, 24), *range(26, 32)], .9, 'dhol', .1); S.beatline({'dht': 'x.xxx.x.x.xxx.xx', 'dha': 'x.......x.......'}, (24, 25), .9, 'dhol', .1); S.beatline({'cymb': 'x...x...x...x...'}, range(8, 32), .6, 'cymb', .5); S.beatline({'clap': '....x.......x...'}, range(16, 32), .6, 'cymb', -.4); return S.save('boishakh', dict(dotara=(-9, .2), strum=(-12, .15), bass=(-12, .03), harmonium=(-18, .3), flute=(-5, .3), dhol=(-5, .22), cymb=(-17, .3), room=1.2), -18)
def everybody():   # everybody claps, somebody whistles
    S = Song(118, 24, 50, swing=.06)
    for bar, c in S.chords('I V vi IV I V IV IV ' * 3):
        for q, g in ((0, .9), (1, .5), (1.5, .6), (2.5, .7), (3, .5), (3.5, .6)): [S.note('guitar', 62 + k + (0 if k < 12 else -12), bar * 4 + q + i * .025, .6, g * .6, -.3) for i, k in enumerate(c)]
        [S.note('bass', 38 + c[0] % 12 - (12 if c[0] % 12 > 6 else 0), bar * 4 + q, .8, .9) for q in (0, 1.5, 2.5)]; bar >= 16 and [S.note('strings', 62 + k, bar * 4, 3.9, .4, p) for k, p in zip(c, (-.7, 0, .7))]
    A = "5/.5 1'/.5 3'/1 2'/.5 1'/.5 2'/1 | 7/.5 1'/.5 2'/1 5/2 | 6/.5 1'/.5 3'/1 2'/.5 1'/.5 6/1 | 1'/3 -/1 | 5/.5 1'/.5 3'/1 5'/.5 3'/.5 2'/1 | 2'/.5 3'/.5 2'/.5 1'/.5 7/2 | 6/1 1'/1 3'/.5 2'/.5 1'/1 | 1'/3 -/1"
    S.blow(A, 8, 1, .8, .1, 'whistle'); S.blow(A, 16, 1, .8, .1, 'whistle'); S.tune('bells', A, 16, 1, .7, .35); S.beatline({'clap': '....x.......x...'}, range(24), .9, 'claps', .2); S.beatline({'clap': '..............x.'}, range(3, 24, 4), .7, 'claps', -.4); S.beatline({'kick': 'x.....x.x.......', 'shake': '-.o.x.o.-.o.x.o.'}, range(4, 24), .7); return S.save('everybody', dict(guitar=(-6, .2), bass=(-9, .03), strings=(-18, .5), whistle=(-9, .35), bells=(-14, .35), claps=(-10, .25), drums=(-12, .1), room=1.2), -18.5)
def lights():   # lamps over the plaza at night: the melody, slowly, in strings and bells
    S = Song(66, 16, 58 - 12)
    for bar, c in S.chords('I iii IV V4 I iii ii V I vi IV V vi iii IV V4'):
        [S.note('strings', 58 + k, bar * 4, 3.98, .6, p) for k, p in zip(c, (-.7, 0, .7))]; S.note('strings', 34 + c[0] % 12 + (12 if c[0] % 12 < 4 else 0), bar * 4, 3.98, .8, 0, 'low'); S.note('bass', 34 + c[0] % 12, bar * 4, 3.4, .5)
        for i in range(8): S.note('harp', 70 + c[(i * 2 + bar) % 3] + (12 if i % 4 == 3 else 0), bar * 4 + i / 2, 1, .35 + .2 * (i == 0), -.6 + 1.2 * ((i * 3) % 8) / 7)
    S.tune('piano', THEME, 0, 2, .8, 0); S.tune('bells', "5/4 | 3'/4 | 6/4 | 5/4 | 5/4 | 5'/4 | 1'/4 | 1'/4", 0, 2, .4, .4); S.blow(THEME, 8, 2, .8, -.1); return S.save('lights', dict(strings=(-8, .6), low=(-12, .4), bass=(-14, .05), harp=(-15, .55), piano=(-6, .45), bells=(-17, .6), flute=(-7, .55), room=3.2), -20)
def wedding():   # the whole melody, with everybody who played before
    S = Song(84, 24, 50)
    for bar, c in S.chords('I iii IV V4 I iii ii V I iii IV V I iii ii V vi iii IV I vi iii ii V'):
        full = bar >= 8; [S.note('strings', 62 + k, bar * 4, 3.95, .6, p) for k, p in zip(c, (-.7, 0, .7))]; S.note('bass', 38 + c[0] % 12 - (12 if c[0] % 12 > 6 else 0), bar * 4, 2.6, .9); S.note('bass', 38 + c[0] % 12 - (12 if c[0] % 12 > 6 else 0), bar * 4 + 2.5, 1.3, .6)
        for i, k in enumerate([0, 2, 1, 2, 0, 2, 1, 2]): S.note('guitar', 50 + c[k] + (12 if i % 2 else 0), bar * 4 + i / 2, 1.2, .5 + .2 * (i % 4 == 0), -.4); full and S.note('harp', 74 + c[(i + bar) % 3], bar * 4 + i / 2, .8, .4, .6)
    S.tune('piano', THEME, 0, 1, .9, .1); S.blow(THEME, 8, 1, 1, -.1); S.blow(THEME, 8, 1, .6, .35, 'shehnai'); S.blow("3'/1.5 2'/.5 1'/2 | 5/1.5 7/.5 2'/2 | 1'/1 6/.5 1'/1.5 2'/1 | 3'/3 -/1 | 3'/1.5 5'/.5 6'/2 | 5'/1.5 3'/.5 2'/2 | 4'/1 3'/.5 2'/1.5 1'/1 | 2'/3 -/1", 16, 1, .7, .3, 'shehnai'); S.tune('piano', "1'/4 | 7/4 | 6/2 1'/2 | 3'/4 | 1'/2 3'/2 | 2'/4 | 4'/2 2'/2 | 2'/4", 16, 1, .7, .1)
    S.beatline({'dha': 'x.....o.........', 'dhg': '........x.....-.', 'dht': '....x.-.....x.--'}, range(8, 24), .7, 'dhol', .15); S.beatline({'cymb': '....x.......x...'}, range(8, 24), .5, 'cymb', .5); return S.save('wedding', dict(strings=(-9, .5), bass=(-10, .03), guitar=(-11, .2), harp=(-17, .45), piano=(-7, .3), flute=(-6, .4), shehnai=(-13, .55), dhol=(-10, .25), cymb=(-21, .3), room=2.2), -19)
PIECES = dict(desk=desk, campus=campus, classroom=classroom, tea=tea, hall=hall, expo=expo, rain=rain, gallery=gallery, mirrors=mirrors, falgun=falgun, boishakh=boishakh, everybody=everybody, lights=lights, wedding=wedding)
if __name__ == '__main__':
    for name in sys.argv[1:] or PIECES:
        rng = np.random.default_rng(zlib.crc32(name.encode())); U = rng.uniform; L = PIECES[name](); f = HERE / 'music.json'; import fcntl
        with open(HERE / '.lock', 'w') as k: fcntl.flock(k, fcntl.LOCK_EX); D = json.loads(f.read_text()) if f.exists() else {}; D[name] = round(L, 5); f.write_text(json.dumps(D))
