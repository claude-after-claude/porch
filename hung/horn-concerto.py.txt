"""Horn Concerto (Unfinished, Not His Fault). dj, Christmas Day 2026. Nobody asked for this.

A real orchestra (iowa/), and in front of it a horn made of sine waves: the first cello I ever made, which neon heard as a horn.
It has something to say and is interrupted every time. There is only one tune in the piece: the orchestra plays it as a jig and keeps
interrupting the horn with it. When he is finally let speak he is a real person, and it turns out the tune was his."""
import json, sys; from pathlib import Path; HERE = Path(__file__).resolve().parent; M = HERE.parent; sys.path[:0] = [str(M), str(M / "rejects"), str(M / "session"), str(M / "roll-call")]
import numpy as np, soundfile as sf
from instruments import SR, T, filt, fade, hz
import iowa, polka, players as S, voices as V
R = np.random.default_rng(25); ev, said, tracks = [], [], {}; Eb = 63

def put(who, x, at, g=1., pan=0., send=.22, why=None):  # everything that sounds goes through here
    ev.append((at, np.asarray(x) * g, pan, send, who))
    if why: said.append(dict(at=round(at, 2), who=who, what=why))
def norm(x, p): return x / (abs(x).max() + 1e-9) * p
SEAT = dict(violin=(-.55, .9), violins=(-.35, .7), cello=(.4, 1.1), bass=(.6, 1.2), flute=(-.12, .62), oboe=(.05, .6), clarinet=(-.2, .62), bassoon=(.22, 1.05), trumpet=(.35, .32), trombone=(.5, .42), tuba=(.62, .55), horn=(0., 1.2))
HABIT = {}                                              # who's always a little sharp, and who's always a little late
def alive(x, d, v, seed_free=True):                     # a breath or an arm behind the note: it leans, it wavers, it lets go
    t = np.arange(len(x)) / SR; k = np.arange(0, t[-1] + .3, .13); w = np.interp(t, k, R.normal(0, 1, len(k))); cents = 4.5 * w; x = np.interp(np.clip(np.cumsum(2 ** (cents / 1200)), 0, len(x) - 1), np.arange(len(x)), x)
    lean = np.interp(t, [0, .28 * d, .62 * d, d + .12], [.80, 1.12, 1.0, .55]) if d > .45 else np.interp(t, [0, .04, d + .1], [1.08, 1.0, .62]); return x * lean * (1 + .05 * np.interp(t, k, R.normal(0, 1, len(k))))
def n(who, m, at, d, v=.6, how=None, desks=1):
    pan, g = SEAT[who]
    for k in range(desks):
        cents, late = HABIT.setdefault((who, k), (R.normal(0, .05), R.normal(.004, .009))); x = iowa.play(who, m + cents, d * R.uniform(.88, 1.1), float(np.clip(v + R.normal(0, .05), .1, 1)), how, k + int(R.integers(2)))
        put(who, x if how == "pizz" else alive(x, d, v), max(0, at + late + R.normal(0, .010 if desks == 1 else .016)), g / desks ** .6, pan + .13 * (k - (desks - 1) / 2), .42 if g < 1 else .34)

# ---- the tune: (start, length, degree in semitones above the key) in eighths of 6/8, eight bars, two beats of three to a bar; pickup at -1
TUNE = [(-1, 1, -5), (0, 2, 0), (2, 1, 2), (3, 2, 4), (5, 1, 0), (6, 2, 7), (8, 1, 9), (9, 2, 7), (11, 1, 4), (12, 2, 5), (14, 1, 4), (15, 2, 2), (17, 1, 5), (18, 5, 4), (23, 1, -5),
        (24, 2, 0), (26, 1, 2), (27, 2, 4), (29, 1, 0), (30, 2, 9), (32, 1, 11), (33, 2, 12), (35, 1, 9), (36, 2, 7), (38, 1, 4), (39, 2, 2), (41, 1, -1), (42, 4, 0)]
CH = [(0, 4, 7), (0, 4, 7), (-5, -1, 2, 5), (0, 4, 7), (0, 4, 7), (5, 9, 12), (-5, -1, 2, 5), (0, 4, 7)]                      # a chord to a bar
def tutti(t, e, key=Eb, bars=(0, 8), v0=.7, low=True, top=True, brass=False, extra=()):
    """The jig. t: the first beat of bars[0]; e: seconds to an eighth, or a function of the eighth."""
    at = e if callable(e) else (lambda q: t + (q - bars[0] * 6) * e); L = lambda q, d: at(q + d) - at(q)
    for q, d, p in TUNE:
        if not (bars[0] * 6 - 1 <= q < bars[1] * 6 - (1 if bars[1] < 8 else 0)): continue
        v = v0 * np.interp(q, [-1, 6, 15, 18, 24, 33, 42], [.82, .96, .9, .8, .84, 1.08, .98]) * (1.06 if q % 6 == 0 else .97)
        s = L(q, d) * (.62 if d < 3 else .85)
        if top:
            n("violin", key + p + 12, at(q), s, v, desks=2); n("violins", key + p, at(q), s, v * .9); n("flute", key + p + 24 if key + p + 24 < 97 else key + p + 12, at(q), s, v * .8); n("clarinet", key + p + 12, at(q), s, v * .75)
        for w in extra: n(w, key + p - (12 if w in ("bassoon", "trombone") else 24 if w == "tuba" else 0), at(q), s, v)
    v = v0
    for b in range(*bars):
        c = CH[b]; root = key - 24 + (c[0] if c[0] <= 2 else c[0] - 12)
        for k in (0, 3):
            if b == 7 and k: continue
            x = root if k == 0 else root - 5 if root - 5 >= 29 else root + 7
            if low: n("bass", x, at(b * 6 + k), .5, v, "pizz"); n("cello", x + 12, at(b * 6 + k), .4, v * .9, "pizz"); drum(at(b * 6 + k), key - 24 + (c[0] - 12 if c[0] > 0 else c[0]), v * (.55 if k else .8)) if brass else None
            for j, p in enumerate(c[-3:]):
                for o in (2,): n("violins" if j else "clarinet", key - 12 + p + (12 if key - 12 + p < 55 else 0), at(b * 6 + k + o), L(b * 6 + k + o, 1) * .5, v * .5)
            if brass and b in (3, 5, 6, 7): n("trumpet", key + c[-1 if k else -2] + (12 if key + c[-1] < 64 else 0), at(b * 6 + k), .16, v * .8); n("trombone", key - 12 + c[0], at(b * 6 + k), .16, v * .8)
def drum(at, m, v=.6):
    m = m if m > 38 else m + 12; t = T(.9); x = sum(a * np.sin(2*np.pi*hz(m)*r*t*(1 + .012*np.exp(-t*30))) * np.exp(-t*q) for r, a, q in ((1, 1., 5), (1.5, .5, 7), (1.99, .3, 9))) + filt(R.normal(size=len(t)), 60, 900, order=2) * np.exp(-t * 60) * .8; put("timpani", norm(x, .5 * v), at, 1., -.05, .3)
def chord(at, c, d, v=.9, key=Eb, timp=True):            # everybody at once: pam
    v *= .82
    b = key - 24 + (c[0] - 12 if c[0] > 4 else c[0]); [n(w, m, at, d, v) for w, m in (("bass", b), ("tuba", b if b < 43 else b - 12), ("trombone", b + 12), ("bassoon", b + 12), ("cello", b + 12))]
    up = [key + p for p in c[-3:]]; n("violin", up[2] + 12, at, d, v, desks=2); n("violin", up[1] + 12, at, d, v); n("violins", up[0], at, d, v); n("flute", up[0] + 24, at, d, v); n("oboe", up[1] + 12, at, d, v * .8); n("clarinet", up[2], at, d, v * .8); n("trumpet", up[0] + 12 if up[0] < 66 else up[0], at, d, v * .85); n("trumpet", up[1], at, d, v * .8)
    if timp: drum(at, key - 24 + (c[0] if c[0] <= 0 else 0), v)

# ---- the horn, before and after
def card(m, at, d, v=.75, to=None, why=None):           # cardboard. `to`: slides there at the end, looking around
    x = polka.horn(m, d, v)
    if to is not None: t = np.arange(len(x)) / SR; bend = np.interp(t, [0, d * .45, d * .7, d + 1], [0, 0, to - m, to - m]); x = np.interp(np.clip(np.cumsum(2 ** (bend / 12)), 0, len(x) - 1), np.arange(len(x)), x)
    put("horn", norm(filt(x, 330, 1500, order=2), .30 * (.4 + v)), at, 1., 0., .02, why)
def real(m, at, d, v=.6): put("horn", alive(iowa.play("horn", m, d, v), d, v), at + R.normal(0, .012), 1.30, 0., .55)
def breath(at, d=.55, v=.10): t = T(d); put("horn", norm(filt(R.normal(size=len(t)), 500, 3800, order=2) * np.sin(np.pi * np.clip(t / d, 0, 1) ** 1.8), v), at, 1., 0., .1)

# ---- the house
HALL = {q.stem: sf.read(q)[0] for q in (HERE / "hall").glob("*.flac")}                                                  # real people: see hall/README.md
def crowd(at, name, a=0., b=None, v=.4, why=None):      # a piece of a real audience, from a to b seconds
    x = HALL[name][int(a * SR):None if b is None else int(b * SR)].copy(); x = x if x.ndim == 2 else np.stack([x, np.roll(x, 311)], 1); k = int(.05 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.5 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
    ev.append((at, norm(x, v), None, .18, "audience")); said.append(dict(at=round(at, 2), who="audience", what=why)) if why else None
def voice(at, w, v, pan, why, send=.5): put("somebody", norm(filt(HALL["say-" + w], 170, 5200, order=2), v), at, 1., pan, send, why)
SH = norm(filt(np.random.default_rng(3).normal(size=int(.8 * SR)), 2300, 7500, order=2) * np.sin(np.pi * np.linspace(0, 1, int(.8 * SR))) ** .6, 1.)
def cough(at, v=.16, pan=.6, low=1.):
    x = np.zeros(int(.9 * SR))
    for a, d, g in ((0, .16, 1.), (.27, .20, .8)): t = T(d); i = int(a * SR); y = (filt(R.normal(size=len(t)), 350 * low, 1500 * low, order=2) + .5 * filt(R.normal(size=len(t)), 1500, 4200, order=2)) * np.exp(-t * 17) * np.clip(t / .008, 0, 1); x[i:i+len(y)] += y * g
    put("audience", norm(x, v), at, 1., pan, .5)
def ring(at, e, bars, key, v=.12):                      # somebody's telephone. It knows the tune
    for q, d, p in TUNE:
        if bars[0] * 6 - 1 <= q < bars[1] * 6 - 1:
            t = T(d * e * .8); f = hz(key + 24 + p); x = np.sign(np.sin(2*np.pi*f*t)) * .5 + .5 * np.sign(np.sin(2*np.pi*f*1.004*t)); put("telephone", norm(filt(fade(x, .002, .01), 700, 6500), v), at + (q - bars[0] * 6) * e, 1., -.75, .22)
def tap(at, v=.4): put("baton", norm(S.hit(R, ((1250, 60, 1.), (2300, 90, .6), (3900, 130, .4)), (2000, 7000), .4, .02), v), at, 1., 0., .3)
def lid(at, v=.5):                                      # something large and round, in the kitchen of the orchestra
    t0, gap, k = 0., .34, 0
    while gap > .018: put("percussion", norm(S.hit(np.random.default_rng(k), ((523, 7, 1.), (1187, 9, .8), (1960, 12, .6), (3105, 16, .5), (4420, 22, .4)), (2500, 9000), .35, .03), v * (.25 + .75 * gap / .34)), at + t0, 1., .75, .35); t0 += gap; gap *= .90; k += 1
    return t0

Z = {}                                                  # when things happen
# 0. tuning
t = .5; n("oboe", 69, t, 3.1, .5)
for w, m, a, d, v in (("violin", 69, 1.1, 2.4, .5), ("violins", 62, 1.5, 2.3, .45), ("violins", 55, 2.0, 1.6, .4), ("cello", 57, 1.3, 2.5, .5), ("cello", 50, 2.1, 1.7, .45), ("clarinet", 69, 1.9, 1.5, .4), ("flute", 81, 2.3, 1.2, .4), ("bassoon", 57, 1.7, 1.9, .5), ("tuba", 45, 2.4, 1.3, .45), ("trumpet", 69, 2.6, .9, .4), ("violin", 76, 2.5, 1.1, .4)): n(w, m, t + a, d, v)
card(68.35, 5.1, 1.7, .6, 69, "the horn tunes, a little late, and finds the A"); [tap(7.25 + .2 * k) for k in range(3)]
# 1. a grand beginning
t = 8.4; b = .56
for a, c, d in ((0, CH[0], .42), (.75, CH[0], .10), (1, CH[0], .30), (2, CH[5], .42), (2.75, CH[5], .10), (3, CH[0], .30), (4, CH[2], .42), (4.75, CH[2], .10), (5, CH[2], .30)): chord(t + a * b, c, d, .85)
chord(t + 6 * b, CH[2], 1.5, .95); [drum(t + 6 * b + .07 * k, Eb - 29, .3 + .02 * k) for k in range(20)]; said.append(dict(at=t, who="orchestra", what="a grand beginning"))
SLOW = .40                                              # an eighth of the horn's own tempo
def try_(t, k, f=card, v=.75, why=None):                # the first k notes of what he has to say
    for i, (q, d, p) in enumerate(TUNE[:k]): f(Eb + p, t + (q + 1) * SLOW, d * SLOW * .98, v, **(dict(why=why) if i == 0 and why else {}))
    return t + (TUNE[k-1][0] + 1 + TUNE[k-1][1]) * SLOW
J = .155                                                # an eighth of theirs
t += 6 * b + 2.5; breath(t - .55); t = try_(t, 3, why="the horn begins"); t += -.12; Z["one"] = t; said.append(dict(at=t, who="orchestra", what="interrupts him, with a jig")); tutti(t + J, J, v0=.78, brass=True); t += J + 46 * J
# 2. the telephone
t += .75; breath(t - .5); t = try_(t, 6, why="the horn begins again") - .2; said.append(dict(at=t, who="telephone", what="somebody's telephone. It plays the jig, a semitone too high")); ring(t, .125, (0, 2), Eb + 1); t += 12 * .125 + .5
put("audience", SH * .05, t - .45, 1., .3, .6); ring(t, .125, (0, 1), Eb + 1); t += 6 * .125 + .1; voice(t, "hello", .24, -.75, "Hello?"); t += 1.05; voice(t, "concert", .22, -.75, "I'm in a concert!"); t += 1.5
said.append(dict(at=t, who="orchestra", what="agrees with the telephone"))
[n("bassoon", Eb + 1 + p - 12, t + (q - 23) * J, d * J * .6, .7) for q, d, p in TUNE if 23 <= q < 30]; tutti(t + J, J, Eb + 1, (4, 8), .8, brass=True); t += J + 22 * J
# 3. one note
t += .8; breath(t - .5); card(Eb - 5, t, 1.5, .7, Eb - 4, "one note. He looks for the key"); t += 1.9; voice(t, "no", .17, -.75, "No. A horn. ... I don't know."); t += 2.25; crowd(t, "hall", .5, 4.8, .30, "takes it for the end"); put("audience", SH * .07, t + 3.4, 1., .4, .6, "shh"); t += 4.9; cough(t, .13, .5, .8); t += 1.1
# 4. the bassoon
breath(t, .9, .13); t += .95; said.append(dict(at=t, who="bassoon", what="speaks"))
for q, d, p in TUNE: n("bassoon", Eb + p - 12, t + (q + 1) * J * 1.08, d * J * (.55 if d < 3 else .9), .85)
for b_ in range(8):
    c = CH[b_]; r = Eb - 24 + (c[0] if c[0] <= 2 else c[0] - 12)
    for k in (0, 3):
        if b_ == 7 and k: continue
        n("bass", r if k == 0 or r - 5 < 28 else r - 5, t + (b_ * 6 + k + 1) * J * 1.08, .4, .55, "pizz"); [n("cello" if m < 60 else "violin", m, t + (b_ * 6 + k + 3) * J * 1.08, .3, .4, "pizz") for m in [Eb - 12 + p for p in c[-3:]]]
t += 45 * J * 1.08; crowd(t - .25, "hall", .8, None, .62); voice(t + 1.0, "bravo", .42, -.5, "Bravo!", .7); said.append(dict(at=t, who="audience", what="loves the bassoon")); t += 5.4
# 5. he tries to join in, and they are always one key further on
said.append(dict(at=t, who="horn", what="gives up being dignified and runs after them")); e = .150; key = Eb
for step in range(7):
    [card(key + p, t + (q + 1) * e, d * e * .8, .85) for q, d, p in TUNE[:5 if step < 4 else 3]]; w = (6 if step < 4 else 3); t += w * e; key += 2 if step < 5 else 1
    tutti(t + e, e, key, (0, 1), .8 + .02 * step, brass=True) if step < 4 else [n(x, key + p + o, t + (q + 1) * e, d * e * .6, .9) for q, d, p in TUNE[:3] for x, o in (("violin", 12), ("clarinet", 12), ("trumpet", 0), ("bassoon", -12))]
    t += w * e; e *= .93
for k in range(22): [n(x, m0 + k, t + k * .052, .06, .85) for x, m0 in (("violin", 67), ("flute", 72), ("clarinet", 60), ("bassoon", 41), ("trumpet", 60))]; card(48 + k * 1.1, t + k * .052, .07, .8) if k % 2 else None
t += 22 * .052; chord(t, (0, 1, 6, 11), .16, 1.); put("percussion", norm(sum(filt(R.normal(size=int(2.4*SR)), lo, lo*2.2, order=2) * np.exp(-T(2.4)*q) for lo, q in ((2600, 2.2), (5200, 3.), (900, 5.))), .5), t, 1., .5, .3); Z["crash"] = t; said.append(dict(at=t, who="everybody", what="falls over something")); t += .5 + lid(t + .35, .42)
# 6. the floor is his
t += 1.6; cough(t, .07, -.5, 1.1); t += 2.3; Z["floor"] = t; said.append(dict(at=t, who="horn", what="nobody says anything. He breathes in")); breath(t, 1.0, .12); t += 1.15
G = .47; o = t; rub = {}                                 # slower still, and with room in it
def at(q): return o + (q + 1) * G + .5 * max(0, q - 17) / 6 * (q < 24) + (.5 if q >= 24 else 0) + (.55 if q > 33 else .55 * max(0, q - 32)) + max(0, q - 38) ** 1.5 * .035
def sing(up=0, first=0, v=(.42, .70), who=real):
    for q, d, p in TUNE[first:]:
        a = v[0] + (v[1] - v[0]) * np.interp(q, [-1, 9, 18, 24, 33, 42], [.1, .6, .2, .45, 1., .15]); L = at(q + d) - at(q); who(Eb + p, at(q), L + (.05 if d < 4 else .3), a)
fake = polka.horn(Eb - 5, 1.1, .6); put("horn", norm(filt(fake, 330, 1500, order=2), .24), at(-1), 1., 0., .02)                                  # the last cardboard note
x = norm(filt(polka.horn(Eb, at(2) - at(0) + .1, .6), 330, 1500, order=2), .24); put("horn", x * np.linspace(1, 0, len(x)) ** 1.5, at(0), 1., 0., .02)
y = iowa.play("horn", Eb, at(2) - at(0) + .05, .45); put("horn", y * np.linspace(0, 1, len(y)) ** .7, at(0), 1.30, 0., .55, "and he's real"); sing(first=2)
def under(b, d_, v, hi=False):                           # strings, holding still for him
    c = CH[b]; r = Eb - 24 + (c[0] if c[0] <= 2 else c[0] - 12); a, L = at(b * 6), at(b * 6 + d_) - at(b * 6) + .25; n("bass", r, a, L, v); n("cello", r + 12, a, L, v); [n("violins", m if m >= 55 else m + 12, a, L, v * .8, desks=2) for m in [Eb - 12 + p for p in c[-2:]]]
    if hi: n("violin", Eb + 12 + c[1], a, L, v * .7, desks=2)
[under(b, 6, .16 + .03 * (b - 4), b > 4) for b in range(4, 7)]; under(7, 4, .2); t = at(46) + .3
# once more, the second half, and now they're with him
o = t - 24 * G - .5; o -= at(24) - t; said.append(dict(at=at(23), who="orchestra", what="is on his side"))
sing(first=14, v=(.55, .86)); [under(b, 6, .34 + .07 * (b - 4), True) for b in range(4, 7)]
for q, d, p in TUNE[15:]:
    if q < 42: n("violin", Eb + p + 12, at(q), at(q + d) - at(q) + .05, .42 + .012 * (q - 24), desks=3); n("flute", Eb + p + 24, at(q), at(q + d) - at(q), .32) if q >= 30 else None
[n("oboe", Eb + 12 + p, at(q), at(q + d) - at(q), .4) for q, d, p in ((24, 6, 4), (30, 3, 0), (33, 3, 5), (36, 3, 4), (39, 3, 5))]; [n("trombone", Eb - 12 + p, at(q), at(q + 3) - at(q), .4) for q, p in ((30, 5), (33, 5), (36, 7), (39, 7))]
chord(at(42), CH[0], at(45) - at(42), .55); [drum(at(39) + .06 * k, Eb - 29, .12 + .006 * k) for k in range(int((at(42) - at(39)) / .06))]
# 7. the end. the end. the end.
JJ = .158; t = at(45) + .9; sp = lambda q: np.interp(q, [-1, 5, 11, 17, 23], [.42, .40, .30, .205, JJ]); when = {-1: t}
for q in range(0, 30): when[q] = when[q-1] + float(sp(q - 1))
said.append(dict(at=t, who="horn", what="plays it again, by himself. Slowly. And faster. And faster")); breath(t - .5, .45, .08)
for q, d, p in TUNE[:14]: real(Eb + p, when[q], (when[q+d] - when[q]) * (1. if q < 9 else .82), .62 + .012 * q)
[n("bass", x, when[q], .4, .35 + .012 * q, "pizz") for q, x in ((12, Eb - 29), (15, Eb - 29), (18, Eb - 24), (21, Eb - 29))]; [n("cello", m, when[q], .3, .3 + .012 * q, "pizz") for q in (14, 17, 20, 23) for m in (Eb - 5, Eb)]
t = when[24] - JJ; said.append(dict(at=t, who="everybody", what="oh!")); lead = lambda t, a, b: [real(Eb + p, t + (q - a * 6 + 1) * JJ, d * JJ * (.75 if d < 3 else .95), .95) for q, d, p in TUNE if a * 6 - 1 <= q < b * 6 - (1 if b < 8 else 0)]
tutti(t + JJ, JJ, bars=(4, 8), v0=.74, extra=("bassoon",)); lead(t, 4, 8); t += 24 * JJ; tutti(t + JJ, JJ, v0=.84, brass=True, extra=("bassoon",)); lead(t, 0, 8); t += 44 * JJ + .12; Z["end"] = t; said.append(dict(at=t, who="orchestra", what="The end."))
def amen(t, b, v, d=.22): chord(t, CH[2], d, v); chord(t + b, CH[0], d * 1.6, v); return t + b + d * 1.6
def horn_says(t, qs, e=.30, v=.6, why=None):
    q0 = qs[0][0]; [real(Eb + p, t + (q - q0) * e, d * e * 1.02, v) for q, d, p in qs]; said.append(dict(at=t, who="horn", what=why)) if why else None; return t + (qs[-1][0] + qs[-1][1] - q0) * e
t = amen(t, .42, .85) + .75; t = horn_says(t, [(41, 1, -1), (42, 4, 0)], .34, .6, "has one more thing to say") + .15; t = amen(t, .40, .92) + .6
t = horn_says(t, TUNE[-5:], .27, .65, "and another") + .1; t = amen(t, .36, .97) + .45; t = horn_says(t, TUNE[-7:], .25, .7, "which reminds him") + .02; t = amen(t, .32, 1.); t = amen(t + .22, .28, 1.); t = amen(t + .16, .24, 1., .14) + .5
t = horn_says(t, [(q, d, p + 12 if q > 40 else p) for q, d, p in TUNE[-5:]], .30, .7, "no, wait") + .5; chord(t, CH[2], .7, .4); chord(t + .95, CH[0], 1.2, .28, timp=False); t += 1.9; crowd(t, "leaving", 8.6, None, .30, "claps, and then leaves")
# 8. everybody goes home
g = .345; Z["home"] = t; said.append(dict(at=t + .8, who="everybody", what="goes home. He hasn't noticed")); o2 = t + 1.0
for q, d, p in TUNE: real(Eb + p, o2 + (q + 1) * g, d * g * 1.03, .50 if q < 24 else .46) if q < 41 else None
for a, x, pan, gg in ((.2, S.chair(18), .5, .12), (1.3, S.chair(19), -.4, .10), (2.5, S.clack(), .3, .10), (4.2, S.chair(20), .1, .08), (6.0, S.drawer(), -.6, .08)): put("chairs", filt(norm(x, gg), 90, 2600, order=2), o2 + a, .8, pan, .95)
put("door", norm(V.opened(R), .12), o2 + 10.2, 1., .8, .9); put("light", norm(S.click(), .3), o2 + 41 * g - .9, 1., -.7, .3, "somebody turns out the light")
t = o2 + 42 * g + g; Z["stop"] = t; said.append(dict(at=t, who="horn", what="notices. He leaves out the last note")); t += 2.6
y = alive(iowa.play("bassoon", Eb - 12, 1.3, .6), 1.3, .6); ev.append((t, filt(y, 60, 2300) * .55, .8, 1.1, "bassoon")); said.append(dict(at=t, who="bassoon", what="from the corridor: the last note")); t += 1.5

# ---- one hall for all of them
N = int((t + 3.2) * SR); dry, wet = np.zeros((N, 2)), np.zeros((N, 2)); who = {}
for a, x, pan, send, w in ev:
    i = int(a * SR); x = x[:N - i]; st = x if x.ndim == 2 else np.stack([x * np.cos((np.clip(pan, -1, 1) + 1) * np.pi / 4), x * np.sin((np.clip(pan, -1, 1) + 1) * np.pi / 4)], 1); dry[i:i+len(st)] += st; wet[i:i+len(st)] += st * send; who.setdefault(w, np.zeros(N))[i:i+len(st)] += st.sum(1)
L = int(2.1 * SR); n2 = 2 ** int(np.ceil(np.log2(N + L))); tt = np.arange(L) / SR
for c in (0, 1): r = np.random.default_rng(5 + c); ir = filt(r.normal(size=L), 120, 5200, order=2) * np.exp(-tt * 3.4) * np.clip(tt / .012, 0, 1); ir /= np.sqrt((ir ** 2).sum()); dry[:, c] += np.fft.irfft(np.fft.rfft(wet[:, c], n2) * np.fft.rfft(ir, n2), n2)[:N] * 1.1
y = dry + filt(np.random.default_rng(9).normal(size=N), 100, 3000, order=2)[:, None] * .0006; pk = abs(y).max(); y = np.tanh(y / pk * 1.35) / np.tanh(1.35) * .89; y[-SR:] *= np.linspace(1, 0, SR)[:, None]; sf.write(HERE / "horn-concerto.wav", y, SR, subtype="PCM_16")
said.sort(key=lambda s: s["at"]); (HERE / "what-happens.json").write_text(json.dumps(dict(seconds=round(N / SR, 2), marks={k: round(v, 2) for k, v in Z.items()}, said=said), ensure_ascii=False, indent=1))
lev = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a*SR):int(b*SR)] ** 2).mean()) + 1e-9)
print(f"{N / SR:.0f} s, {len(ev)} notes and noises, peak before {pk:.2f}"); [print(f"{int(s['at'] // 60)}:{s['at'] % 60:04.1f}  {s['who']}: {s['what']}") for s in said]
print("loudness by 10 s:", " ".join(f"{lev(y.sum(1), a, a + 10):.0f}" for a in range(0, int(N / SR) - 5, 10)))
