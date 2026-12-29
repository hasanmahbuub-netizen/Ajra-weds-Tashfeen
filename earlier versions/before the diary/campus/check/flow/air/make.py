"""Makes every sound of the campus from nothing: noise, sines and envelopes. No recording is used.
   python3 air/make.py [name ...]   writes air/<name>.m4a; beds repeat without a seam, sets hold many small sounds (air/sets.json)."""
import json, subprocess, sys, tempfile, wave, zlib
from pathlib import Path
import numpy as np
SR, OUT = 44100, Path(__file__).parent; rng = np.random.default_rng(23); U = rng.uniform
db = lambda x: 10 ** (x / 20)

# ---------- tools ----------
def shape(n, f, sr=SR):  # noise with a drawn spectrum; the ends meet, so it repeats without a click
    F = np.fft.rfftfreq(n, 1 / sr); x = np.fft.irfft(f(F) * np.exp(2j * np.pi * rng.random(F.size)), n); return x / (x.std() + 1e-12)
def tone(x, f): return np.fft.irfft(np.fft.rfft(x) * f(np.fft.rfftfreq(len(x), 1 / SR)), len(x))  # a filter without phase, ends meet
lp = lambda c, o=2: lambda F: 1 / np.sqrt(1 + (F / c) ** (2 * o))
hp = lambda c, o=2: lambda F: (F / c) ** o / np.sqrt(1 + (F / c) ** (2 * o))
band = lambda a, b, o=2: lambda F: hp(a, o)(F) * lp(b, o)(F)
def slow(n, period, lo, hi):  # a slow wander between lo and hi, ends meet
    k = max(3, int(n / SR / period)); p = U(0, 1, k); x = np.arange(n) / n * k; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); return lo + (hi - lo) * (p[i % k] * (1 - f) + p[(i + 1) % k] * f)
def put(B, s, t, g=1, pan=0):  # into a stereo bed, running over the end back to the beginning
    i = (int(t * SR) + np.arange(len(s))) % B.shape[1]; a = (pan + 1) * np.pi / 4
    np.add.at(B[0], i, s * g * np.cos(a) * 1.414); np.add.at(B[1], i, s * g * np.sin(a) * 1.414)
def room(sec, bright=4000, early=.012):  # what a space gives back, one for each ear
    n = int(sec * 1.3 * SR); t = np.arange(n) / SR; R = []
    for _ in range(2):
        x = rng.standard_normal(n); lowf = tone(x, lp(bright * .35)) * np.exp(-6.9 * t / sec); high = tone(x, band(bright * .35, bright)) * np.exp(-6.9 * t / (sec * .55)); r = lowf + high; r[: int(early * SR)] *= .05; R.append(r / np.sqrt((r ** 2).sum()))
    return np.stack(R)
def wet(x, R, mix, loop=False):
    x = np.atleast_2d(x); x = np.repeat(x, 2, 0) if x.shape[0] == 1 else x; n = x.shape[1] if loop else x.shape[1] + R.shape[1]
    if loop and R.shape[1] > n: R = R[:, :n]
    d = x if loop else np.pad(x, ((0, 0), (0, R.shape[1]))); w = np.fft.irfft(np.fft.rfft(d, n) * np.fft.rfft(R, n), n); return d * (1 - mix) + w * mix
def ease(n, a, b): e = np.ones(n); a, b = int(a * SR), int(b * SR); e[:a] = .5 - .5 * np.cos(np.pi * np.arange(a) / a); e[n - b:] = .5 + .5 * np.cos(np.pi * np.arange(b) / b); return e
def rms(x): return np.sqrt((x ** 2).mean())
def save(name, x, rate='112k'):
    x = np.atleast_2d(x); peak = np.abs(x).max(); assert peak < .99, (name, peak)
    with tempfile.NamedTemporaryFile(suffix='.wav') as f:
        with wave.open(f.name, 'wb') as w: w.setnchannels(x.shape[0]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767 + rng.random(x.T.shape) - .5).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-c:a', 'aac_at', '-b:a', rate if x.shape[0] == 2 else '72k', '-movflags', '+faststart', str(OUT / f'{name}.m4a')], check=True)
    print(f'{name:9s} {x.shape[1] / SR:5.1f}s  rms {20 * np.log10(rms(x)):6.1f} dB  peak {20 * np.log10(peak):6.1f} dB  {(OUT / (name + ".m4a")).stat().st_size // 1024} KB')
def bed(name, B, level=-24): save(name, B * db(level) / rms(B))
SETS = json.loads((OUT / 'sets.json').read_text()) if (OUT / 'sets.json').exists() else {}
def group(name, items):  # [(kind, sound, level of its loudest tenth of a second in dB)] -> one file and a table of where each one lies
    at, parts, table = .1, [np.zeros((2, int(.1 * SR)))], {}
    for kind, x, level in items:
        x = np.atleast_2d(x); x = np.repeat(x, 2, 0) if x.shape[0] == 1 else x; m = (x ** 2).mean(0); w = int(.1 * SR); m = np.convolve(m, np.ones(w) / w)[: len(m)]; x = x * db(level) / np.sqrt(m.max()); x[:, -400:] *= np.linspace(1, 0, 400)
        pk = np.abs(x).max(); x = np.tanh(x / pk * 1.0) * pk if pk < .9 else np.tanh(x / .9) * .9
        e = np.sqrt(np.convolve((x ** 2).mean(0), np.ones(w) / w, 'same')); k = min(x.shape[1], int(np.nonzero(e > db(level - 38))[0][-1]) + w); x = x[:, :k] * np.r_[np.ones(max(0, k - w * 3)), np.linspace(1, 0, min(k, w * 3))]   # the end of the echo, once it is too soft to hear
        table.setdefault(kind, []).append([round(at, 4), round(x.shape[1] / SR, 4)]); parts += [x, np.zeros((2, int(.15 * SR)))]; at += (x.shape[1] + int(.15 * SR)) / SR
    SETS[name] = table; save(name, np.concatenate(parts, 1))

# ---------- birds ----------
def whistle(points, dur, h2=.05, h3=.015, rough=0):  # one note: [(place 0..1, Hz)]
    n = int(dur * SR); u = np.arange(n) / n; f = np.exp(np.interp(u, [p[0] for p in points], np.log([p[1] for p in points]))); k = max(3, int(.006 * SR)); f = np.convolve(np.pad(f, k, 'edge'), np.ones(k) / k, 'same')[k:-k]
    if rough: f = f * (1 + rough * np.sin(2 * np.pi * 95 * np.arange(n) / SR))
    p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + h2 * np.sin(2 * p) + h3 * np.sin(3 * p)) * np.sin(np.pi * u ** .7) ** .8
def phrase(notes):  # [(start, sound, gain)]
    n = max(int(t * SR) + len(s) for t, s, _ in notes); x = np.zeros(n)
    for t, s, g in notes: i = int(t * SR); x[i:i + len(s)] += s * g
    return x
def doel():
    t, N = 0, []; base = U(2500, 3100)
    for _ in range(rng.integers(4, 8)):
        d = U(.07, .24); a = base * U(.85, 1.6); N.append((t, whistle([(0, a), (U(.3, .6), a * U(.85, 1.25)), (1, a * U(.7, 1.2))], d), U(.5, 1))); t += d + U(.02, .11)
    return phrase(N)
def bulbul():
    t, N = 0, []
    for _ in range(rng.integers(3, 6)): d = U(.06, .12); a = U(1700, 2500); N.append((t, whistle([(0, a), (.4, a * U(1.15, 1.5)), (1, a * .95)], d, .1, .04), U(.6, 1))); t += d + U(.015, .05)
    return phrase(N)
def sparrow():
    t, N = 0, []; a = U(3300, 4100)
    for _ in range(rng.integers(2, 6)): d = U(.05, .09); N.append((t, whistle([(0, a * 1.25), (.35, a * .92), (.6, a * 1.12), (1, a * .85)], d, .16, .05, .02), U(.5, 1))); t += d + U(.11, .34)
    return phrase(N)
def tailor():
    a, step = U(3600, 4300), U(.19, .25); return phrase([(i * step + U(0, .008), whistle([(0, a * .8), (.4, a * 1.12), (1, a * .74)], .085, .12, .03), min(1, .5 + i * .15)) for i in range(rng.integers(5, 10))])
def dove():
    a = U(470, 540); N = [(0, .16, .5), (.26, .16, .55), (.58, .5, 1), (1.22, .34, .7)]; return phrase([(t, whistle([(0, a * .93), (.4, a), (1, a * .95)], d, .06, .02) * (1 + .25 * np.sin(2 * np.pi * 24 * np.arange(int(d * SR)) / SR)), g) for t, d, g in N])
def koel(calls):  # the spring call: each one a little higher and stronger than the last
    a, t, N = U(720, 800), 0, []
    for i in range(calls):
        k = a * (1 + .035 * i); d1, d2 = U(.13, .17), U(.40, .48); N += [(t, whistle([(0, k * .94), (1, k * 1.02)], d1, .12, .04), .45 + .05 * i), (t + d1 + .02, whistle([(0, k * 1.08), (.22, k * 1.55), (.6, k * 1.72), (1, k * 1.60)], d2, .10, .05), .6 + .07 * i)]; t += U(1.05, 1.3) - .04 * i
    return phrase(N)
def outside(x, far): return wet(tone(np.pad(x, (200, 2000)), lp(7500 - 5200 * far, 1)), room(1.1 + far * .9, 3800), .25 + .5 * far)
def birds(): group('birds', [(k, outside(f(), U(.25, .8)), l) for k, f, l, n in [('doel', doel, -22, 6), ('bulbul', bulbul, -22, 5), ('sparrow', sparrow, -25, 6), ('tailor', tailor, -26, 4), ('dove', dove, -23, 3)] for _ in range(n)] + [('koel', outside(koel(c), .55), -21) for c in (4, 5, 6, 3)])

# ---------- the city ----------
def far_city(n, low=420):
    B = np.stack([shape(n, lambda F: lp(low, 1.5)(F) * hp(45, 2)(F) / np.sqrt(F + 40)) for _ in range(2)]); mid = shape(n, lambda F: lp(low, 1.5)(F) * hp(45, 2)(F) / np.sqrt(F + 40)); B = (B + mid * 1.2) * slow(n, 7, .55, 1.1)
    for _ in range(int(n / SR / 5)):  # something goes by, streets away
        d = U(6, 12); m = int(d * SR); s = shape(m, lambda F: band(90, 700, 1.5)(F) / np.sqrt(F + 60)) * np.sin(np.pi * np.arange(m) / m) ** 3; put(B, s, U(0, n / SR), U(.4, 1.1), U(-.8, .8))
    return B
def morning(): n = 53 * SR; bed('morning', wet(far_city(n), room(2, 1500), .35, True) + .06 * np.stack([shape(n, band(1500, 6000, 1)) for _ in range(2)]) * slow(n, 6, .4, 1))
def horn():
    d = U(.14, .5); n = int(d * SR); t = np.arange(n) / SR; a = U(380, 470); x = sum(np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t) for f in (a, a * 1.26)) * ease(n, .015, .05); return wet(tone(np.pad(x, (300, 3000)), band(250, 850, 2)), room(2.4, 1300), .8)
def horns(): group('horns', [('horn', horn(), -30) for _ in range(5)])

# ---------- people ----------
VOW = np.array([[750, 1250, 2550, 3500], [560, 950, 2500, 3400], [430, 850, 2450, 3400], [340, 800, 2400, 3300], [310, 2150, 2850, 3600], [440, 1950, 2600, 3500], [650, 1700, 2500, 3500], [500, 1450, 2500, 3500]], float)
def talk(sec, f0, size):  # someone saying something nobody can make out
    c = 200; m = int(sec * c); t = np.arange(m) / c; F = np.zeros((m, 4)); A = np.zeros(m); hiss = np.zeros(int(sec * SR)); s, v = 0, VOW[rng.integers(8)] * size; f = f0 * U(1.05, 1.25)
    pitch = np.interp(t, np.linspace(0, sec, max(3, int(sec * 3))), f * np.exp(np.cumsum(rng.normal(0, .05, max(3, int(sec * 3))))) * np.linspace(1.08, .86, max(3, int(sec * 3))))
    while s < sec - .1:
        d = U(.10, .24) * (1.5 if rng.random() < .15 else 1); w = VOW[rng.integers(8)] * size * U(.94, 1.06); i, j = int(s * c), min(m, int((s + d) * c)); k = np.clip(np.linspace(0, 2.2, j - i), 0, 1)[:, None]; F[i:j] = v * (1 - k) + w * k; u = np.linspace(0, 1, j - i); A[i:j] = U(.45, 1) * np.sin(np.pi * np.clip(u * 1.06, 0, 1) ** .6) ** .6
        if rng.random() < .4:
            h = int(U(.03, .09) * SR); q = int(s * SR); h = min(h, len(hiss) - q)
            if h > 200: z = rng.choice([2600, 4200, 5600]); hiss[q:q + h] += shape(h, band(z * .8, z * 1.3)) * np.hanning(h) * U(.02, .06)
        v = w; s += d + (U(.02, .06) if rng.random() < .3 else 0)
    F[F[:, 0] == 0] = v; A = np.convolve(A, np.hanning(7) / np.hanning(7).sum(), 'same'); T = np.arange(int(sec * SR)) / SR; ph = 2 * np.pi * np.cumsum(np.interp(T, t, pitch * (1 + .012 * np.sin(2 * np.pi * 5.3 * t)))) / SR; x = np.zeros(len(T)); BW = np.array([80, 100, 150, 220.]); G = np.array([1, .55, .25, .12])
    for h in range(1, int(4200 / f) + 1):
        fh = pitch * h; e = sum(G[q] / (1 + ((fh - F[:, q]) / BW[q]) ** 2) for q in range(4)) / h ** .55 * A; x += np.interp(T, t, e) * np.sin(h * ph + h * h * .7)
    return (x / (rms(x) + 1e-9) * .3 + hiss) * ease(len(x), .03, .08)
def murmur(sec, people, busy, near):
    B = np.zeros((2, int(sec * SR)))
    for p in range(people):
        w = rng.random() < .5; f0, size = (U(185, 235), 1.13) if w else (U(98, 140), .97); pan, dist = U(-.9, .9), U(0, 1) ** near; t = U(0, 4)
        while t < sec - 1: d = U(.7, 3.2); x = talk(d, f0, size); put(B, tone(x, lp(3800 - 2600 * dist, 1)), t, (1 - .82 * dist) * U(.7, 1.1), pan); t += d + rng.exponential(1.6 / busy)
    return B
def fair(): n = 48; B = murmur(n, 34, 1.4, .35); bed('fair', wet(B, room(1.1, 2800), .55, True) + .10 * rms(B) * far_city(n * SR, 600))
def canteen(): n = 46; B = murmur(n, 26, 1.5, .4); bed('canteen', wet(B, room(.8, 3500), .6, True) + .12 * rms(B) * np.stack([shape(n * SR, band(120, 900, 1)) for _ in range(2)]))
def metal(f, q, n=.5, bright=1.):  # a struck plate, spoon or glass
    m = int(n * SR); t = np.arange(m) / SR; x = np.zeros(m); r = 1
    for k in range(9): fr = f * r * U(.99, 1.01); x += (np.sin(2 * np.pi * fr * t + U(0, 6)) + .4 * np.sin(2 * np.pi * fr * 1.004 * t)) * np.exp(-t * q * (1 + k * .45)) * U(.4, 1) * bright ** k * (fr < 14000); r *= U(1.22, 1.62)
    c = int(.004 * SR); x[:c] += shape(c, band(1500, 8000)) * np.linspace(1, 0, c) * .8; return x
def clatter():
    I = []; R = room(.9, 4500)
    for _ in range(6): x = np.zeros(int(1.1 * SR)); t = .01; [x.__setitem__(slice(int(q * SR), int(q * SR) + int(.4 * SR)), x[int(q * SR):int(q * SR) + int(.4 * SR)] + metal(U(1500, 2300), U(28, 45), .4, .72) * g) for q, g in zip(np.cumsum([.01] + list(U(.07, .22, rng.integers(1, 4)))), U(.4, 1, 5)) if q < .7]; I.append(('spoon', wet(tone(x, lp(5200, 1)), R, .5), -27))
    for _ in range(5): x = np.zeros(int(.8 * SR)); a = metal(U(700, 1050), U(24, 38), .5, .6); x[300:300 + len(a)] = a; b = metal(U(700, 1050), U(40, 60), .3, .55) * .5; q = int(U(.05, .09) * SR); x[q:q + len(b)] += b; th = np.exp(-np.arange(3000) / 500) * np.sin(2 * np.pi * 170 * np.arange(3000) / SR); x[300:3300] += th * 1.4; I.append(('plate', wet(tone(x, lp(4000, 1)), R, .5), -27))
    for _ in range(4): I.append(('glass', wet(tone(np.pad(metal(U(2300, 3200), U(14, 24), .7, .5), (200, 0)), lp(6000, 1)), R, .5), -31))
    group('clatter', I)

# ---------- rain ----------
def rain():
    n = 50 * SR; B = np.stack([shape(n, lambda F: hp(250, 1)(F) * lp(5200, 1)(F) / (F + 500) ** .35) for _ in range(2)]) * slow(n, 5, .75, 1.08) * .5
    for c in range(2):
        for f, dec, rate, g in [(900, .0035, 60, .9), (1700, .0022, 170, .8), (3000, .0014, 420, .7), (5200, .0008, 700, .55), (420, .006, 16, 1.0)]:  # drops on stone, leaves, cloth and railings
            for _ in range(3):
                k = int(rate * n / SR / 3); I = np.zeros(n); I[rng.integers(0, n, k)] = rng.lognormal(0, .75, k) * rng.choice([-1, 1], k); m = int(.03 * SR); t = np.arange(m) / SR; ff = f * U(.75, 1.35); K = (np.sin(2 * np.pi * ff * t) * .7 + rng.standard_normal(m) * .5) * np.exp(-t / dec); K /= np.sqrt((K ** 2).sum()); B[c] += np.fft.irfft(np.fft.rfft(I) * np.fft.rfft(K, n), n) * g * 1.3
    for _ in range(int(n / SR * 9)):  # water running into a drain somewhere
        d = U(.012, .035); m = int(d * 5 * SR); t = np.arange(m) / SR; f = U(500, 1700); put(B, np.sin(2 * np.pi * (f * t + f * 2.5 * t * t)) * np.exp(-t / d) * np.minimum(1, t / .002), U(0, n / SR), rng.lognormal(-1.3, .5), -.45 + U(-.12, .12))
    bed('rain', wet(np.stack([tone(b, lp(9000, 1)) for b in B]), room(.9, 5000), .22, True))
def thunder():
    I = []
    for _ in range(3):
        n = int(U(7, 10) * SR); e = np.zeros(n); t = np.arange(n) / SR
        for q, g in zip(np.sort(U(.2, 4.5, 7)), U(.3, 1, 7)): e += g * np.clip((t - q) / U(.15, .5), 0, 1) * np.exp(-np.clip(t - q, 0, None) / U(.7, 1.8))
        I.append(('far', np.stack([shape(n, lambda F: band(38, 150, 1.5)(F) / (F + 30) ** .5) + .7 * z for z in [shape(n, lambda F: band(38, 190, 1.5)(F))] * 2]) * e * ease(n, .3, 2), -26))
    group('thunder', I)

# ---------- rooms, hallway, hall, evening ----------
def fan(): 
    n = 40 * SR; t = np.arange(n) / SR; rev = 3.2; w = 1 + .22 * np.sin(2 * np.pi * rev * 3 * t) + .10 * np.sin(2 * np.pi * rev * t + 1); hum = sum(g * np.sin(2 * np.pi * f * t + p) for f, g, p in [(50, .10, 0), (100, .20, 1), (150, .05, 2), (200, .07, .4), (300, .025, 1)])
    B = np.stack([shape(n, lambda F: band(110, 750, 1)(F) / np.sqrt(F + 80)) for _ in range(2)]) * w + hum; v = murmur(40, 7, .7, .5); v = wet(np.stack([tone(x, lp(420, 2)) for x in v]), room(1.4, 700), .8, True); bed('room', B + v / rms(v) * .16, -28)
def hall_steps():
    I = []; R = room(2.3, 2600)
    for s in range(5):
        k = rng.integers(8, 14); gap = U(.50, .60); x = np.zeros((2, int((k * gap + 1) * SR))); a, b = (U(.15, .3), 1) if s % 2 else (1, U(.12, .25)); pan = U(-.6, .6)
        for i in range(k): g = a * (b / a) ** (i / (k - 1)); put(x, foot('tile'), .05 + i * gap + U(-.012, .012), g * U(.85, 1), pan + (.05 if i % 2 else -.05))
        I.append(('walk', wet(np.stack([tone(c, lp(2300, 1)) for c in x]), R, .72), -27))
    group('walkers', I)
def hallway(): n = 41; v = murmur(n, 9, .8, .5); v = wet(np.stack([tone(x, lp(650, 2)) for x in v]), room(2.2, 900), .8, True); T = np.stack([shape(n * SR, lambda F: band(60, 420, 1)(F) / np.sqrt(F + 60)) for _ in range(2)]); bed('hallway', T * .8 + v / rms(v) * .45, -30)
def audi():
    n = 47; v = murmur(n, 16, .7, .5); v = wet(np.stack([tone(x, lp(1100, 1)) for x in v]), room(2.0, 1600), .85, True); B = np.stack([shape(n * SR, lambda F: band(70, 2500, .8)(F) / np.sqrt(F + 60)) for _ in range(2)]) * .8 + v / rms(v) * .5; R = room(1.6, 4000)
    for _ in range(16): d = U(.25, .8); m = int(d * SR); s = shape(m, band(700, 4000, 1)) * np.hanning(m) * np.clip(np.interp(np.arange(m), np.arange(0, m, 500), rng.random(len(np.arange(0, m, 500)))) - .3, 0, 1); B += 0; put(B, s, U(0, n), U(.12, .3), U(-.9, .9))   # someone moves in a seat
    bed('audi', wet(B, R, .3, True), -30)
def applause():
    I = []; bank = []
    for _ in range(80): m = int(.05 * SR); t = np.arange(m) / SR; f = U(750, 1900); x = shape(m, lambda F: np.exp(-((F - f) / (f * .38)) ** 2) + .16 * band(2200, 7000, 1)(F)) * np.exp(-t / U(.004, .009)); bank.append(x / np.abs(x).max())
    for sec in (5.5, 7.5, 6.5):
        x = np.zeros((2, int((sec + 1.5) * SR)))
        for p in range(150):
            t = .05 + rng.exponential(.45); end = sec * U(.55, 1); r = U(.19, .29); pan, g, c = U(-.95, .95), U(.15, 1) ** 1.5, bank[rng.integers(80)]
            while t < end: put(x, c, t, g * U(.6, 1) * min(1, (end - t) / 1.2 + .15), pan); t += r * U(.9, 1.1)
        I.append(('hands', wet(np.stack([tone(c, lp(3600, 1)) for c in x]), room(1.9, 3200), .68), -27))
    group('applause', I)
def evening():
    n = 49; B = .5 * np.stack([shape(n * SR, lambda F: band(90, 900, 1)(F) / (F + 100)) for _ in range(2)]) + .35 * far_city(n * SR, 260) / 1.5; C = np.zeros_like(B)
    for c in range(8):
        f = U(4050, 4900); per = U(.36, .8); k = rng.integers(3, 5); gap = U(.026, .034); m = int(gap * .62 * SR); pan, g = U(-1, 1), U(.12, 1) ** 1.4; t = U(0, 1)
        while t < n - .3:
            if rng.random() < .012: t += U(1.5, 5)
            for i in range(k): u = np.arange(m) / SR; put(C, np.sin(2 * np.pi * (f * u - f * .35 * u * u)) * np.hanning(m), t + i * gap, g * (.65 + .35 * i / k) * U(.9, 1), pan)
            t += per * U(.97, 1.03)
    for c in range(2): f = U(2900, 3300); t = np.arange(n * SR) / SR; pr = round(U(38, 46) * n) / n; put(C, np.sin(2 * np.pi * round(f * n) / n * t) * np.clip(np.sin(2 * np.pi * pr * t), 0, 1) ** 1.5 * slow(n * SR, 6, 0, 1) ** 2, 0, .10, (-.7, .6)[c])
    bed('evening', B / rms(B) + wet(C, room(1.2, 6000), .4, True) / rms(C) * .42, -30)

# ---------- flute, dhol ----------
def flute(notes):  # [(semitones from D, seconds, how loud)], slid from one to the next as a bamboo flute does
    D = 587.33; sec = sum(d for _, d, _ in notes); n = int((sec + .3) * SR); T = np.arange(n) / SR; ts, fs, as_ = [0], [notes[0][0] - .6], [0]; t = 0
    for i, (s, d, g) in enumerate(notes): ts += [t + min(.085, d * .35), t + d * .92]; fs += [s, s]; as_ += [g, g * .86]; t += d
    ts += [t + .12]; fs += [fs[-1] - .15]; as_ += [0]; p = np.interp(T, ts, fs); a = np.interp(T, ts, as_); q = int(.05 * SR); w = np.hanning(q) / np.hanning(q).sum(); p = np.convolve(np.pad(p, q, 'edge'), w, 'same')[q:-q]; a = np.convolve(a, w, 'same')
    long = np.zeros(n); t = 0
    for s, d, g in notes: long += np.clip((T - t - .3) / .5, 0, 1) * (T < t + d) * (d > .55); t += d
    v = np.sin(2 * np.pi * np.cumsum(4.7 + .5 * slow(n, 1.2, -1, 1)) / SR) * np.convolve(long, w, 'same'); f = D * 2 ** ((p + .16 * v + slow(n, .5, -.05, .05)) / 12); ph = 2 * np.pi * np.cumsum(f) / SR; a = a * (1 + .10 * v) * slow(n, .35, .9, 1.05)
    x = sum(g * np.sin(k * ph + k) * a ** (1 + .35 * (k - 1)) for k, g in [(1, 1), (2, .34), (3, .16), (4, .045), (5, .02)]); breath = shape(n, band(700, 3800, 1)) * a * (.030 + .02 * slow(n, .1, 0, 1)); return wet(tone(np.pad(x + breath, (300, 2000)), lp(2600, 1)), room(2.8, 2600), .62)
def flutes(): group('flute', [('line', flute(x), -24) for x in [
    [(4, .55, .7), (7, .35, .8), (9, 1.5, 1), (7, .3, .7), (4, .3, .7), (2, 1.0, .8), (0, 1.9, .75)], [(0, .4, .6), (2, .3, .7), (4, 1.4, .95), (2, .16, .7), (4, .16, .7), (2, .5, .8), (-3, 2.0, .75)],
    [(9, .9, .8), (12, 1.3, 1), (9, .25, .8), (11, .22, .7), (9, .4, .8), (7, .45, .8), (4, 2.0, .75)], [(-5, .5, .6), (-3, .4, .7), (0, 1.2, .9), (4, .3, .8), (2, .3, .75), (0, .4, .7), (2, 2.1, .75)]]])
def drum(f, dec, slide, slap, hi):
    n = int(.7 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for r, g, q in [(1, 1, 1), (1.59, .45, 1.8), (2.14, .28, 2.4), (2.65, .16, 3), (3.16, .1, 3.6)]: fr = f * r * (1 + slide * np.exp(-t / .028)); x += g * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * q / dec)
    x *= np.minimum(1, t / .0015); s = shape(n, band(hi * .6, hi * 1.6, 1)) * np.exp(-t / .012) * slap; return x + s
def dhol(): R = room(1.6, 1500); fr = lambda x, c: wet(tone(np.pad(x, (150, 0)), lp(c, 1)), R, .5); group('dhol', [('dha', fr(drum(U(74, 80), .19, .5, .35, 900), 1100), -23) for _ in range(4)] + [('ge', fr(drum(U(84, 92), .12, .35, .15, 700), 900), -26) for _ in range(3)] + [('ta', fr(drum(U(300, 340), .045, .12, .6, 2200), 2300), -30) for _ in range(5)])

# ---------- small touches ----------
def crackle(n, rate, f): I = np.zeros(n); k = max(1, int(rate * n / SR)); I[rng.integers(0, n, k)] = rng.lognormal(0, .9, k) * rng.choice([-1, 1], k); m = 300; K = rng.standard_normal(m) * np.exp(-np.arange(m) / 28); return tone(np.convolve(I, K)[:n], band(f, f * 3, 1))
def sheet(d, path, peaks, rough):  # paper moving: air along it and small folds giving way
    n = int(d * SR); u = np.arange(n) / n; c = np.interp(u, np.linspace(0, 1, len(path)), path); e = sum(g * np.exp(-((u - p) / w) ** 2) for p, w, g in peaks) * ease(n, .012, .05); x = np.zeros(n)
    for f in np.geomspace(700, 9000, 9): x += shape(n, band(f * .8, f * 1.25)) * np.exp(-(np.log(f / c) / .55) ** 2) * (f / 2000) ** -.35
    x *= .45 + .75 * slow(n, .018, 0, 1); return tone((x + crackle(n, rough, 1500) * .5) * e, band(350, 9500, 1))
def foot(kind):
    n = int(.34 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for at, g in ((.006, 1), (U(.085, .12), U(.35, .55))):
        s = np.clip(t - at, 0, None); on = t >= at; f = U(75, 105) if kind != 'tile' else U(110, 150); x += g * on * (np.sin(2 * np.pi * f * s * (1 + .5 * np.exp(-s / .012))) * np.exp(-s / .022) * np.minimum(1, s / .0025) + (.55 if kind == 'tile' else .3) * shape(n, band(500, 1900 if kind == 'tile' else 1500, 1)) * np.exp(-s / .007) * np.minimum(1, s / .0008))
    grit = shape(n, band(1200, 5200, 1)) * np.exp(-((t - .07) / .045) ** 2) * slow(n, .012, 0, 1); x += grit * (.05 if kind == 'tile' else .10)
    if kind == 'wet':
        x += shape(n, band(900, 5200, 1)) * np.exp(-((t - .045) / .03) ** 2) * .16 * slow(n, .009, .2, 1)
        for _ in range(7): q = U(.03, .2); s = np.clip(t - q, 0, None); f = U(700, 2100); x += (t >= q) * np.sin(2 * np.pi * (f * s + f * 4 * s * s)) * np.exp(-s / U(.006, .014)) * np.minimum(1, s / .002) * U(.03, .10)
    return x * ease(n, .002, .06)
def touches():
    r = room(.35, 4500); small = lambda x, m=.12: wet(x, r, m); I = [('lift', small(sheet(U(.24, .3), [1700, 3600, 4600], [(.3, .16, .7), (.62, .2, 1)], 260)), -25) for _ in range(4)]
    for _ in range(4): a = np.zeros(int(.34 * SR)); s = sheet(.24, [3800, 2300, 1500], [(.35, .22, .8)], 160); a[: len(s)] = s; q = int(.19 * SR); m = len(a) - q; t = np.arange(m) / SR; a[q:] += (np.sin(2 * np.pi * 150 * t) * np.exp(-t / .018) * 2.2 + shape(m, band(500, 2400, 1)) * np.exp(-t / .008) * 1.0) * np.minimum(1, t / .002); I.append(('back', small(a), -26))
    I += [('page', small(sheet(U(.55, .7), [1500, 2800, 5200, 3000, 1500], [(.16, .10, .5), (.5, .17, 1), (.86, .06, .55)], 330)), -24) for _ in range(5)]
    rm = room(.7, 3000); I += [('stone', small(foot('stone'), .10), -27) for _ in range(7)] + [('wet', small(foot('wet'), .10), -27) for _ in range(7)] + [('tile', wet(foot('tile'), rm, .3), -27) for _ in range(7)]; group('touch', I)

ALL = dict(morning=morning, fair=fair, canteen=canteen, rain=rain, room=fan, hallway=hallway, audi=audi, evening=evening, birds=birds, horns=horns, clatter=clatter, thunder=thunder, walkers=hall_steps, applause=applause, flute=flutes, dhol=dhol, touch=touches)
for name in sys.argv[1:] or ALL: rng = np.random.default_rng(zlib.crc32(name.encode())); U = rng.uniform; ALL[name](); (OUT / 'sets.json').write_text(json.dumps(SETS, separators=(',', ':')))
