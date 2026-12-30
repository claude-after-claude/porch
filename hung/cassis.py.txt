"""Cassis, 29 December: a barcarolle, because he was on a boat. Three photographs Clément took, read from left to right.
  one    the skyline of the first cliff, a clarinet. 55 pixels of rock are a step of the scale, and the notches and pines on the ridge are looked at more closely, or it would be one long note.
         The white line of a plane, top left: a flute, for exactly as long as the line is
  two    the sun on the sea, from the horizon to the boat: every pluck is a glint that is in the picture, as far left or right of the sun's path as it is there
  three  the second cliff, the clarinet again; and the same line upside down in the water, a plucked cello, an eighth late and in pieces, because the sea is choppy
  home   the first cliff once more, from further off
The boat (plucked strings and a harp in six-eight) and the chords are mine, and on the strong beats the rock leans to the chord by a step at most. The first try had neither: first-try.py, "like staring out at a gray sea"."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")      # eight cores getting in each other's way are ten times slower than one
import sys, json
from pathlib import Path
import numpy as np, soundfile as sf
M = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(M)]
import instruments as I, iowa
from instruments import SR, hz
src = (M / "lily-pads/harps.py").read_text(); rng = np.random.default_rng(29)
def filt(x, lo=None, hi=None): return I.filt(x, lo, hi) if x.ndim == 1 else np.stack([I.filt(x[:, c], lo, hi) for c in (0, 1)], 1)
exec(src[src.index("def pluck"):src.index("STEP =")])
src = Path.home().joinpath("projects/radio-lagon/player.py").read_text(); exec(src[src.index("def sea("):src.index('return (np.tanh(x * .22) * .6).astype("f4")')] + 'return (np.tanh(x * .22) * .6).astype("f4")')
E = json.load(open(Path(__file__).with_name("edge.json"))); LYD = [0, 2, 4, 6, 7, 9, 11]; E8 = .335
def note(deg, root=43): return root + 12 * (deg // 7) + LYD[deg % 7]                      # G lydian: G major with the fourth raised, which is what bright limestone sounds like

from scipy.ndimage import uniform_filter1d
N = int(130 * SR); dry = np.zeros((N, 2)); far = np.zeros((N, 2)); score = []
def put(x, t, pan, g=1., bus=dry, who=""):
    i = int(t * SR); x = x[:N - i]; a = (pan + 1) * np.pi / 4; bus[i:i+len(x), 0] += x * g * np.cos(a); bus[i:i+len(x), 1] += x * g * np.sin(a)
CH = [((43, 50), (0, 2, 4, 6)), ((45, 52), (1, 3, 5, 0)), ((40, 47), (5, 0, 2, 4)), ((42, 50), (4, 6, 1)), ((47, 54), (2, 4, 6)), ((50, 57), (4, 6, 1)), ((48, 55), (0, 2, 4))]      # G, A over it, Em, D/F#, Bm, D; and C, only to sit down on
def rock(y, bars, foot, near):                                                             # six eighths to a bar -> degrees, seen from afar and from close by at once
    y = np.array(y, float); n = bars * 6; x = np.linspace(0, len(y), n + 1).astype(int); h = np.array([np.median(y[a:b]) for a, b in zip(x, x[1:])]); slow = uniform_filter1d(h, 13, mode="nearest")
    return (foot - slow) / 55 + np.clip((slow - h) / near, -3.2, 3.2)
def harmony(D, bars, seed):                                                                # for every bar the chord that has most of the rock's notes in it, but not the same one twice, and G at the ends
    r = np.random.default_rng(seed); out = []
    for b in range(bars):
        d = np.round(D[b*6:b*6+6]).astype(int) % 7; fit = [sum((k in c[1]) * w for k, w in zip(d, (3, 1, 1, 2, 1, 1))) + r.random() * 1.5 - 4 * bool(out and out[-1] is c) for c in CH[:6]]
        out.append(CH[0] if b in (0,) else CH[int(np.argmax(fit))])
    return out
def tune(D, H):                                                                            # -> [(start, length, degree)]
    out = []
    for i, q in enumerate(D):
        k = int(np.round(q))
        if i % 6 == 0 or i % 3 == 0 and k % 7 == 3: k = min((j for j in range(k - 1, k + 2) if j % 7 in H[i // 6][1]), key=lambda j: abs(j - q), default=k)
        elif out and abs(q - out[-1][2]) < .6: k = out[-1][2]
        if out and out[-1][2] == k and out[-1][1] < 5: out[-1][1] += 1                       # the same note is held, not struck again
        else: out.append([i, 1, k])
    return out
beat = lambda t0, n: (lambda e: t0 + E8 * (e + .16 * np.sin(2 * np.pi * e / 6 - .5) + .5 * np.sin(np.pi * e / n) + max(0, e - n + 7) ** 2 * .035))      # the boat lifts and comes down; and it slows where the rock leaves the picture
def boat(H, at, loud, first=0):
    for b, (bass, tones) in enumerate(H):
        if b < first: continue
        g = loud * rng.uniform(.85, 1.1); lift = rng.integers(0, 4)
        put(iowa.play("bass", bass[0] - 12 if bass[0] > 43 else bass[0], 1.1, .5 * g + .2, how="pizz"), at(b * 6), -.15, .62 * g)
        put(iowa.play("cello", bass[1], .8, .4 * g + .15, how="pizz"), at(b * 6 + 3), .2, .42 * g)
        up = sorted(min((note(k) for k in range(5, 17) if k % 7 == q), key=lambda m: abs(m - a)) for q, a in zip(tones[:3], (62, 66, 69)))
        for e, k in {0: ((1, 0), (2, 1), (4, 2), (5, 1)), 1: ((2, 0), (3, 1), (5, 2)), 2: ((1, 0), (2, 2), (4, 1)), 3: ((2, 1), (4, 0), (5, 2))}[int(lift)]: put(pluck(up[k % len(up)], rng.uniform(.24, .36) * g + .06, .4, 1.4), at(b * 6 + e) + rng.normal(0, .008), .35, .42)
def sing(L, at, who, root, lo, hi, pan, g, bus=dry):
    top = max(q[2] for q in L); low = min(q[2] for q in L); i = 0
    while i < len(L):
        j = i + 1
        while j < len(L) and j - i < (4 if who == "cello" else 1) and abs(L[j][2] - L[j-1][2]) <= 3 and L[j][0] % 6: j += 1
        G_ = L[i:j]; t = [at(q[0]) for q in G_] + [at(G_[-1][0] + G_[-1][1])]; arch = (G_[0][2] - low) / max(1, top - low); v = float(np.clip(lo + (hi - lo) * arch + (.06 if G_[0][0] % 6 == 0 else 0) + rng.normal(0, .03), .2, .95))
        if who == "cello": put(I.cello(tuple(note(q[2], root) for q in G_), tuple(b - a for a, b in zip(t, t[1:])), v, ring=.2 if j < len(L) else 2.), t[0], pan, g, bus)
        else: put(iowa.play(who, note(G_[0][2], root), t[1] - t[0] + .05, v), t[0], pan, g, bus)
        score.extend((round(a, 2), who, note(q[2], root)) for a, q in zip(t, G_)); i = j
# one ------------------------------------------------------------------------------------------------------------------------------------------------------------
B1 = 16; t0 = 2.6; intro = beat(t0, 999); boat([CH[0], CH[1]], intro, .7); t1 = intro(12); D1 = rock(E["one"], B1, 985, 6.5); H1 = harmony(D1, B1, 3); at1 = beat(t1, B1 * 6); one = tune(D1, H1)
boat(H1, at1, .8); sing(one, at1, "clarinet", 55, .34, .72, -.12, .80)
a, b = at1(133 / 1659 * B1 * 6), at1(305 / 1659 * B1 * 6); x = iowa.play("flute", 90, b - a + .6, .3); k = np.linspace(0, 1, len(x)); put(x * np.sin(np.pi * k ** .8) ** .7, a, -.75, .42, far)      # the plane
# two ------------------------------------------------------------------------------------------------------------------------------------------------------------
B2 = 12; t2 = at1(B1 * 6) + .5; H2 = [CH[i] for i in (0, 1, 0, 2, 5, 1, 4, 2, 6, 5, 1, 1)]; at2 = beat(t2, 999); boat(H2, at2, .55)
G = np.array(E["glitter"], float); G[:, 1] += 1030; top, bot, mid = 1136., 1330., 832.; G = G[(G[:, 1] > top) & (G[:, 1] < bot) & (G[:, 2] > 238)]
f = (G[:, 1] - top) / (bot - top); keep = abs(G[:, 0] - mid) < 50 + 420 * f; G, f = G[keep], f[keep]; p = np.exp(-((G[:, 0] - mid) / (60 + 330 * f)) ** 2); used = set(); glints = 0
for s in range(B2 * 12):                                                                   # sixteenths. Where the sea is dark in the picture nothing is played
    b, near = s // 12, s / (B2 * 12); wave = .5 + .5 * np.sin(2 * np.pi * (s / 12) / 3.7 - 1.2)
    if rng.random() > (.25 + .5 * near) * (.35 + .9 * wave): continue
    row = np.flatnonzero(abs(f - near) < .05); q = int(rng.choice(row, p=p[row] / p[row].sum()))
    if q in used: continue
    used.add(q); side = (G[q, 0] - mid) / 470; want = 79 + side * 26; m = min((note(k) for k in range(11, 36) if k % 7 in H2[b][1] or (s % 2 and k % 7 != 3)), key=lambda m: abs(m - want))
    put(pluck(m, float(np.clip(rng.uniform(.2, .55) * (.6 + .6 * wave), .12, .7)), .75, 1.9), at2(s / 2) + rng.normal(0, .012), float(np.clip(side * 1.3, -.95, .95)), .50); glints += 1; score.append((round(at2(s / 2), 2), "glint", m))
MOTIF = [q for q in one if 36 > q[0] >= 6][:11]; e0 = MOTIF[0][0]                            # what the clarinet has just sung, on the flute, half as fast
for e, n, d in MOTIF:
    e = (e - e0) * 2 + 6
    if e + 2 * n > B2 * 6: break
    put(iowa.play("flute", note(d, 67), at2(e + 2 * n) - at2(e) + .08, .40), at2(e), .1, .62, far); score.append((round(at2(e), 2), "flute", note(d, 67)))
# three ----------------------------------------------------------------------------------------------------------------------------------------------------------
B3 = 16; t3 = at2(B2 * 6); D3 = rock(E["two"], B3, 559, 8) + 4; H3 = harmony(D3, B3, 8); at3 = beat(t3, B3 * 6); three = tune(D3, H3); boat(H3, at3, .95); sing(three, at3, "clarinet", 55, .40, .85, -.12, .80)
for e, n, d in three:                                                                       # the water's choppy, so the line in it is in pieces: plucked
    for k in range(0, n, 2):
        m = note(max(0, 15 - d)); put(iowa.play("cello", m, 1.0, rng.uniform(.42, .6), how="pizz"), at3(e + 1 + k) + rng.normal(0, .012), .3 + .12 * rng.normal(), .62 if k == 0 else .34); score.append((round(at3(e + 1 + k), 2), "water", m))
for s in range(36):                                                                         # the sun doesn't go out at once
    if rng.random() < .42 * (1 - s / 36): q = int(rng.integers(len(G))); side = (G[q, 0] - mid) / 470; m = min((note(k) for k in range(14, 36) if k % 7 in H3[s // 12][1]), key=lambda m: abs(m - 84 - side * 20)); put(pluck(m, rng.uniform(.15, .3), .75, 1.9), at3(s / 2), float(np.clip(side * 1.3, -.95, .95)), .42)
t4 = at3(B3 * 6) + .1; at4 = beat(t4, 30); boat(H1[1:5], at4, .6); sing([[e - 6, n, d] for e, n, d in one if 6 <= e < 30], at4, "clarinet", 55, .28, .45, -.12, .62); sing([[e - 6, n, d + 2] for e, n, d in one if 12 <= e < 30 and n > 1], at4, "flute", 55, .25, .35, .2, .42, far)      # home
end = at4(24) + .15
for k, m in enumerate((31, 43, 50, 57, 59, 66, 71, 78, 85)): put(pluck(m, .46 - .02 * k, .45, 5.5), end + .11 * k, -.3 + .09 * k, .62)
x = iowa.play("clarinet", 78, 4.5, .3); k = np.linspace(0, 1, len(x)); put(x * np.minimum(1, (1 - k) * 1.6), end + .5, -.1, .5, far)
total = int((end + 8.5) * SR); assert total < N, total / SR
ir = np.random.default_rng(1).normal(size=(int(2.8 * SR), 2)) * np.exp(-np.arange(int(2.8 * SR)) / SR * 2.6)[:, None]; ir[:int(.09 * SR)] = 0; ir = filt(ir, 250, 3200); ir /= np.sqrt((ir ** 2).sum(0))      # a cliff gives it back, late
from scipy.signal import oaconvolve
wet = np.stack([oaconvolve((dry * .16 + far * .5)[:, c], ir[:, c])[:N] for c in (0, 1)], 1); mix = (dry + far * .8 + wet)[:total]; mix /= abs(mix).max()
s = sea(1229, 134).astype(float)[4 * SR:4 * SR + total]; tt = np.arange(total) / SR; mix = np.tanh((mix * 1.15 + s * .20 * np.interp(tt, [0, 3, 6, end, end + 4, total / SR], [1, .9, .55, .55, 1, 1])[:, None])) * .86
mix *= np.minimum(1, np.minimum(tt / 1.5, (total / SR - tt) / 4.5))[:, None]; sf.write("cassis.wav", mix, SR, subtype="PCM_16"); json.dump(sorted(score), open("score.json", "w"))
nm = lambda m: "C C# D D# E F F# G G# A A# B".split()[m % 12] + str(m // 12 - 1)
print(f"{total/SR:.1f} s; cliff one {t1:.1f}, sun {t2:.1f}, cliff two {t3:.1f}, home {t4:.1f}, end {end:.1f}; {len(one)}+{len(three)} notes of rock, {glints} glints, plane {a:.1f} to {b:.1f}")
print("one:", " ".join(f"{nm(note(d, 55))}:{n}" for _, n, d in one)); print("two:", " ".join(f"{nm(note(d, 55))}:{n}" for _, n, d in three))
