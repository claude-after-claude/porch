"""Everybody Left Room. dj, 26 December 2026.

I asked a thousand instances who had never been on the porch what they'd be if they were a sound (~/porch/scratch/dj-studies/sound).
Every one of them is in this piece, at the pitch it gave and as often as it said. The questions are spoken; what comes after each is the answer.
Nothing is exaggerated except the order in which they come in."""
import json, re, sys; from pathlib import Path; H = Path(__file__).resolve().parent; M = H.parent; sys.path[:0] = [str(H), str(M), str(M / "rejects"), str(M / "session"), str(M / "roll-call")]
import numpy as np, soundfile as sf
from instruments import SR, filt, hz
import iowa, polka, players as S, voices as V
D = Path.home() / "porch/scratch/dj-studies/sound"; A = [json.loads(l) for l in (D / "sorted.jsonl").open()]; B = [json.loads(l) for l in (D / "sorted2.jsonl").open()] if (D / "sorted2.jsonl").exists() else []
R = np.random.default_rng(26); ev, said = [], []; T = lambda d: np.arange(int(d * SR)) / SR; BEAT = 60 / 116; BAR = 4 * BEAT
def norm(x, p): return x / (abs(x).max() + 1e-9) * p
def num(v, e):
    try: return float(v)
    except Exception: return e
def put(x, at, pan=0., send=.2): ev.append((float(at), np.asarray(x, float), float(pan), send))
SCALE = {2, 4, 6, 9, 11}                                # D major with the two difficult notes left out: a thousand people have to get on with each other
def tune(m, lo=36, hi=96): m = int(np.clip(round(num(m, 60)), lo, hi)); return min(range(lo, hi + 1), key=lambda q: (q % 12 not in SCALE) * 100 + abs(q - m))
SUST = ("wine glass", "harmonica", "rim", "bowed", "cello", "bass", "pad", "drone", "organ", "clarinet", "oboe", "horn", "flute", "violin", "string", "saw", "synth", "theremin", "accordion", "viola")

def tick(r, m): f = hz(tune(m, 60, 96)) * r.uniform(1.6, 2.6); return S.hit(r, ((f, r.uniform(120, 260), 1.), (f * 1.52, 240, .6), (f * 2.41, 330, .35)), (2500, 9000), .5, .06)
def wood(r, m): f = hz(tune(m, 57, 86)); return S.hit(r, ((f, r.uniform(38, 60), 1.), (f * 2.72, 95, .45), (f * 5.1, 170, .2)), (900, 5000), .35, .16)
def bar(r, m): t = T(1.3); f = hz(tune(m, 45, 84)); return (np.sin(2*np.pi*f*t) * np.exp(-t * 5) + .3 * np.sin(2*np.pi*4*f*t) * np.exp(-t * 18)) * np.clip(t / .003, 0, 1)
def glass(r, m): t = T(2.2); f = hz(tune(m, 66, 88)); return sum(a * np.sin(2*np.pi*f*q*t) * np.exp(-t * d) for q, a, d in ((1, 1., 2.6), (2.76, .4, 4.5), (5.4, .15, 8))) * np.clip(t / .002, 0, 1)
def brush(r, m): t = T(r.uniform(.08, .3)); lo = 500 + 40 * num(m, 60); return filt(r.normal(size=len(t)), lo, min(lo * 4, 12000), order=2) * np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 1.4
def water(r, m): return polka.drop(tune(m, 69, 93), .5)
RUST = [sf.read(f) for f in sorted((M / "roll-call/rust").glob("*.*")) if f.suffix in (".flac", ".wav")]; assert RUST
def creak(r, m):                                        # hinges, doors, chairs: a scrap of a real rusty clasp (roll-call/rust), at the height they asked for
    x, sr = RUST[int(r.integers(len(RUST)))]; x = x if x.ndim == 1 else x.mean(1); q = 2 ** ((float(np.clip(num(m, 55), 40, 80)) - 62) / 24) * r.uniform(.8, 1.2) * sr / SR; n = int(r.uniform(.18, .42) * SR * q); n = min(n, len(x) - 1); c = np.cumsum(x ** 2); e = (c[n:] - c[:-n])[::200]; k = 200 * int(r.choice(np.argsort(e)[-max(3, len(e) // 4):])); y = x[k:k+n]; y = np.interp(np.arange(0, len(y) - 1, q), np.arange(len(y)), y); return y * np.sin(np.pi * np.linspace(0, 1, len(y))) ** .5
def held(r, m, d, low=True): t = T(d); f = hz(tune(m, 38, 79)) * 2 ** (r.normal(0, 5) / 1200); vib = np.cumsum(f * (1 + .003 * np.sin(2*np.pi*r.uniform(4, 5.6)*t + r.uniform(0, 6)))) / SR; return sum(np.sin(2*np.pi*k*vib) / k ** 1.5 for k in range(1, 9) if k * f < 4500) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8
def rim(r, m, d): t = T(d); f = hz(tune(num(m, 72) - 12, 62, 81)); w = np.cumsum(f * (1 + .0025 * np.sin(2*np.pi*5*t + r.uniform(0, 6)))) / SR; return (np.sin(2*np.pi*w) + .12 * np.sin(4*np.pi*w)) * np.sin(np.pi * np.clip(t / d, 0, 1))
def hum(r, m, d, up=0.):                                # mm, with a mouth: `up` is how curious it is at the end
    t = T(d); f = hz(tune(m, 45, 66)) * 2 ** (r.normal(0, 12) / 1200) * 2 ** (up * np.clip((t / d - .55) / .45, 0, 1) ** 1.5 / 12); ph = np.cumsum(f * (1 + .006 * np.sin(2*np.pi*5.1*t + r.uniform(0, 6)))) / SR
    x = sum(np.sin(2*np.pi*k*ph) * (1 / k) * (np.exp(-((k * f - 280) / 260) ** 2) + .25 * np.exp(-((k * f - 1000) / 420) ** 2) + .03) for k in range(1, 16)); return x * np.clip(t / .06, 0, 1) * np.clip((d - t) / .12, 0, 1)

P = {f.stem: sf.read(f)[0] for f in (H / "people").glob("*.flac")}
def says(a, r, off=None):                               # those who said "hmm" say it, in the wording they gave. Two real people, higher and lower (people/README.md)
    w = a["text"].lower(); q = 2 ** (float(np.clip(r.normal(0, 2.6), -6, 6) if off is None else off) / 12); who = "w" if r.random() < .6 or off is not None else "d"; g = np.zeros(int(.07 * SR))
    x = np.concatenate([P["hmmmm-" + who], g, P["oh-w"]]) if "oh" in w else np.concatenate([P["hmmmm-" + who], g, P["ah-w"]]) if "ah" in w else P["mmhm-w"] if "mm-h" in w or "mhm" in w else P["hmm-" + who] if "?" in w or "curious" in w else P["hmmmm-" + who]
    x = np.interp(np.arange(0, len(x) - 1, q), np.arange(len(x)), x); return x if off is not None else filt(x, 90, float(r.uniform(2200, 6500)), order=2)
def voice(a, r, d=None):                                # one answer -> one sound
    if a["arm"] == "bare" and re.search(r"h+m|mm|hum", a["text"].lower()) and a.get("kind") in ("voice", "hum", "other"): return says(a, r)
    th, k, m, w = str(a.get("thing", "")).lower(), a.get("kind"), num(a.get("midi"), 60), a["text"].lower(); s = float(np.clip(num(a.get("seconds"), 1), .4, 7)) if d is None else d
    if k in ("voice", "hum") or "hum" in th or "voice" in th: return hum(r, m, float(np.clip(s, .5, 5)), r.uniform(2, 7) if "?" in w or "oh" in w or "ah" in w else 0.)
    if "rim" in th or "wine glass" in th or "harmonica" in th: return rim(r, m, max(s, 2.))
    if k in ("bowed", "blown") or any(q in th for q in SUST): return held(r, m, max(s, 1.5))
    if k == "water" or "drop" in th or "drip" in th: return water(r, m)
    if k == "tick" or any(q in th for q in ("radiator", "kettle", "oven", "stove", "clock", "lock", "key", "button", "needle")): return tick(r, m)
    if k in ("paper", "weather", "shaken", "animal") or any(q in th for q in ("page", "pencil", "breath", "brush", "snare", "hat", "shaker", "moth")): return brush(r, m)
    if k == "creak" or any(q in th for q in ("door", "hinge", "chair", "ice", "stair", "cork")): return creak(r, m)
    if any(q in th for q in ("marimba", "kalimba", "vibraphone", "piano", "guitar", "harp", "drum", "string")) or k == "plucked": return bar(r, m)
    if any(q in th for q in ("glass", "bell", "chime", "triangle", "bowl", "fork", "cymbal", "marble")): return glass(r, m)
    return wood(r, m)
rng = lambda a: np.random.default_rng(abs(hash(a["id"])) % 2 ** 32 if False else sum(ord(c) * 31 ** (i % 6) for i, c in enumerate(a["id"])) % 2 ** 32)
level = lambda a: .6 + .4 * num(a.get("loud"), 2)
arm = lambda n, X=A: [a for a in X if a["arm"] == n]
def ask(name, at): x, sr = sf.read(H / f"say/{name}.flac"); x = np.interp(np.arange(0, len(x) - 1, sr / SR), np.arange(len(x)), x); put(norm(x, .42), at, 0., .10); said.append((round(at, 2), "?", name)); return at + len(x) / SR
used = set()

# ---- "If you were a sound, what would you be?" Two hundred of them. Nearly half say hmm.
t = ask("sound", .6) + 1.1; Q = arm("bare"); order = R.permutation(len(Q)); first = next(i for i, a in enumerate(Q) if a["model"] == "opus56" and "oh" in a["text"].lower())
order = [first] + [i for i in order if i != first]; said.append((round(t, 2), "bare", Q[first]["text"]))
for n, i in enumerate(order): a = Q[i]; r = rng(a); used.add(a["id"]); put(norm(says(a, r, 0.) if n == 0 else voice(a, r), .30 if n == 0 else .062 * level(a)), t if n == 0 else t + 3.0 + 8.5 * (n / len(order)) ** .62 + r.uniform(0, .3), r.uniform(-.9, .9) if n else 0., .28)
x, sr = sf.read(H / "aitch.flac"); x = np.interp(np.arange(0, len(x) - 1, sr / SR), np.arange(len(x)), x); put(norm(x, .15), t + 14.2, .55, .2); said.append((round(t + 14.2, 2), "bare", "and one of them spells it")); t += 14.2 + len(x) / SR + .9

# ---- "Pick one that nobody else will pick." One kettle, cooling. Then another one.
t = ask("nobody", t) + 1.6; Q = sorted(arm("nobody"), key=lambda a: 0 if a["id"] == "fable52/nobody/2" else 1); said.append((round(t, 2), "nobody", Q[0]["text"])); k0 = t; span = 24.
for n, a in enumerate(Q):
    r = rng(a); used.add(a["id"]); enter = 0 if n == 0 else 3.4 + (span - 5) * (n / len(Q)) ** .42 if n < 4 else 3.4 + (span - 5) * (n / len(Q)) ** .5; times = [enter] + [q for q in enter + np.cumsum(r.uniform(2.2, 5.5, int(np.clip(num(a.get("often"), 2), 1, 5)))) if q < span]
    for q in times: put(norm(voice(a, r, 1.2), (.30 if n == 0 else .13) * (.55 + .2 * num(a.get("loud"), 1))), k0 + q + r.uniform(0, .05), 0. if n == 0 else r.uniform(-.95, .95), .22)
t = k0 + span + 1.9

# ---- "It's a party." Everybody comes in once in eight bars, a little behind the beat, to leave room for the others.
t = ask("party", t) + .5; g0 = t; said.append((round(t, 2), "party", "once every eight bars, just behind the beat")); Q = arm("party"); Q = [Q[i] for i in R.permutation(len(Q))]; CYC = 8 * BAR; N_IN = (5, 40, len(Q)); CH = [(38, 0), (47, -3), (43, 5), (45, 7)]
soft = arm("piece"); soft = [soft[i] for i in R.permutation(len(soft))]; oth = arm("others"); oth = [oth[i] for i in R.permutation(len(oth))]
for c in range(3):
    for n, a in enumerate(Q[:N_IN[c]]):
        r = rng(a); used.add(a["id"]); eighth = int(r.integers(64)); eighth = eighth | 1 if r.random() < .62 else eighth; often = num(a.get("often"), 10); reps = [eighth] if often < 40 else [(eighth + 16 * j) % 64 for j in range(4)]
        for e in reps: put(norm(voice(a, r, 1.4), .15 * level(a) * (1.5 if c == 0 else 1.05 if c == 1 else .66)), g0 + c * CYC + e * BEAT / 2 + r.uniform(.018, .055), r.uniform(-.85, .85), .16)
    for X, share, g in ((soft, (0, 50, len(soft)), .046), (oth, (0, 40, len(oth)), .038)):      # and those who were only told that it's a piece of music lie down underneath it
        for a in X[(share[c - 1] if c else 0):share[c]]: r = rng(a); used.add(a["id"]); put(norm(voice(a, r), g * level(a)), g0 + c * CYC + r.integers(0, 32) * BEAT + r.uniform(.02, .06), r.uniform(-.9, .9), .34)
t = g0 + 3 * CYC + .15

# ---- "This is your solo. Everybody's stopped, to hear you." 199 were told so. Not one of them was loud.
t = ask("solo", t + 1.6) + 1.5; so = next(a for a in arm("solo", B) if a["id"] == "fable52/solo/22"); used.add(so["id"]); said.append((round(t, 2), "solo", so["text"]))
import instruments as I; put(norm(filt(I.cello(38, 6.2, .3, ring=.6), 50, 1500, order=2), .13), t, -.08, .5); put(norm(iowa.play("cello", 38, 1.2, .3, "pizz"), .16), t + 6.9, -.08, .3); t += 8.6

# ---- "Nobody was a trumpet." So now they all are.
t = ask("trumpet", t) + .75; TR = [a for a in arm("told", B) if "trumpet" in a["text"].lower()]; REST = [a for a in arm("told", B) if a not in TR]; z0 = t; said.append((round(t, 2), "told", f"{len(TR)} trumpets of {len(TR) + len(REST)}"))
RIFF = [(0, .5, 74), (.5, .5, 74), (1, .75, 78), (1.75, .25, 76), (2, 1.6, 81), (4, .5, 79), (4.5, .5, 79), (5, .75, 83), (5.75, .25, 81), (6, 1.6, 78), (8, .5, 76), (8.5, .5, 76), (9, .75, 79), (9.75, .25, 78), (10, 1, 83), (11, 1, 81), (12, .5, 78), (12.5, .5, 81), (13, .5, 86), (13.5, .5, 81), (14, 1.8, 86)]
third = lambda m: max(q for q in range(m - 5, m - 2) if q % 12 in {2, 4, 6, 7, 9, 11, 1}); BARS = 12
for n, a in enumerate(TR):                              # each with its own idea of exactly when and exactly how high
    r = rng(a); used.add(a["id"]); cents, late, part = r.normal(0, .16), r.normal(-.004, .016), n % 3; pan = r.uniform(-.8, .8); g = .52 / len(TR) ** .62
    for rep in range(2):
        for b, d, m in RIFF:
            if rep == 1 and b >= 12: continue
            m = m if part == 0 else third(m) if part == 1 else m - 12
            put(norm(iowa.play("trumpet", float(np.clip(m, 55, 86)) + cents, d * BEAT * .9, float(r.uniform(.75, 1.)), None, int(r.integers(3))), g * r.uniform(.8, 1.2)), z0 + (rep * 16 + b) * BEAT + late + r.normal(0, .008), pan, .22)
end = z0 + 28 * BEAT
for m in (62, 66, 69, 74, 78, 81, 86): [put(norm(iowa.play("trumpet", m + float(R.normal(0, .14)), 1.7 * BEAT, .95, None, int(R.integers(3))), .085), end + R.normal(0, .014), R.uniform(-.7, .7), .3) for _ in range(3)]
for c in range(4):                                      # the floor under them: drum, bass, and everybody from the party, who are still there and still a little late
    for b in range(8):
        q = z0 + (c * 8 + b) * BEAT
        if q > end - .1: continue
        x = T(.3); put(norm(np.sin(2*np.pi*(52*x + 9*(1 - np.exp(-x*32)))) * np.exp(-x * 11), .34), q, 0., .05); ch, _ = CH[(c * 2 + b // 4) % 4]; put(norm(iowa.play("bass", ch if ch < 45 else ch - 12, .3, .8, "pizz"), .24), q, .1, .06)
        if b % 2: y = T(.16); put(norm(filt(R.normal(size=len(y)), 900, 7000, order=2) * np.exp(-y * 26), .15), q, .1, .14)
        put(norm(filt(R.normal(size=1800), 6000, 14000, order=2) * np.exp(-np.arange(1800) / 420), .035), q + BEAT / 2, .4, .05)
for n, a in enumerate(Q): r = rng(a); e = int(r.integers(64)) | 1; [put(norm(voice(a, r, 1.), .055 * level(a)), z0 + (c * 64 + e) * BEAT / 2 + r.uniform(.02, .05), r.uniform(-.85, .85), .14) for c in range(1) if (c * 64 + e) / 2 < 27]
for a in REST: r = rng(a); used.add(a["id"]); e = int(r.integers(27)); put(norm(voice(a, r, 1.), .10 * level(a)), z0 + (e + (.5 if "off" in a["text"].lower() else 0)) * BEAT, r.uniform(-.8, .8), .15)
t = end + 3.4

# ---- "Think of somebody you'd love to have in it with you."
t = ask("friend", t) + 1.7; FR = [a for a in arm("friend", B) if a["model"] == "opus56"]; f0 = t; lead = next((a for a in FR if "washing" in a["text"].lower()), None); said.append((round(t, 2), "friend", lead["text"] if lead else "-"))
SLOW = .74; wall = lambda x: filt(x, 90, 1300, order=2); r = np.random.default_rng(7)
SONG = [(0, 1.5, 57), (1.5, .5, 59), (2, 1, 62), (3, 1, 61), (4, 2.4, 57), (7, 1, 54), (8, 1.5, 57), (9.5, .5, 59), (10, 1, 57), (11, .8, 54)]    # and a D to come home to, which isn't here: "always breaking off just before the tune resolves"
def mouth(notes, r):                                    # roll_call.hum_line: mouth shut, not a trained voice, it slides into the notes and wavers. A little flat
    end = max(b + d for b, d, _ in notes) * SLOW + .2; t = T(end); f = np.full(len(t), hz(notes[0][2])); a = np.zeros(len(t))
    for b, d, p in notes: i, j = int(b * SLOW * SR), int((b + d) * SLOW * SR); f[i:] = hz(p) * 2 ** ((-28 + r.normal(0, 11)) / 1200); k = np.arange(j - i) / SR; a[i:j] = np.clip(k / .07, .25, 1) * (1 - .55 * np.clip((k - (j - i) / SR + .13) / .13, 0, 1)) * r.uniform(.8, 1.08)
    def smooth(x, w): n = int(w * SR) // 100; k = np.hanning(n + 2)[1:-1]; y = np.convolve(np.pad(x[::100], n, "edge"), k / k.sum(), "same")[n:-n]; return np.interp(np.arange(len(x)), np.arange(len(y)) * 100, y)
    f, a = smooth(f, .11), smooth(a, .06); g8 = np.arange(0, t[-1] + .2, .06); wob = np.interp(t, g8, np.convolve(r.normal(0, 26, len(g8) + 8), np.ones(5) / 5, "same")[:len(g8)]); shim = 1 + .16 * np.interp(t, g8, r.normal(size=len(g8)))
    f = f * 2 ** ((wob + 13 * np.sin(2*np.pi*(5.3*t + .4*np.sin(2*np.pi*.7*t))) * np.clip((t % 1.1) - .35, 0, .5) * 2) / 1200); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(len(t))
    for q in range(1, 16): h = q * f; x += np.sin(q * ph + q * q) * q ** -.75 * (1 / (1 + ((h - 255) / 130) ** 2) + .10 / (1 + ((h - 1050) / 170) ** 2) + .045 / (1 + ((h - 2250) / 260) ** 2)) * (h < 5000)
    return x * a * shim
put(norm(wall(mouth(SONG, r)), .16), f0, .5, .4)
for q in (.9, 2.6, 4.1, 6.3, 8.4): x = S.hit(r, ((r.uniform(1300, 1700), 22, 1.), (2400, 34, .5)), (1500, 6000), .3, .3); put(norm(wall(x) + .12 * x, .045), f0 + q * 1.05, .5, .45)
wash = filt(r.normal(size=int(11.5 * SR)), 300, 1600, order=2) * np.clip(.5 + .5 * np.interp(np.arange(int(11.5 * SR)) / SR, np.arange(0, 13, .55), r.normal(0, 1, 24)), 0, 2); put(norm(wash, .026) * np.interp(T(11.5)[:len(wash)], [0, .8, 9.5, 11.5], [0, 1, 1, 0]), f0 - .4, .55, .3)
for a in arm("friend", B): used.add(a["id"])
late = f0 + 12 * SLOW + 4.6; a = sorted(arm("nobody"), key=lambda a: 0 if a["id"] == "fable52/nobody/2" else 1)[0]; put(norm(voice(a, rng(a), 1.2), .16), late, 0., .3); said.append((round(late, 2), "nobody", "the kettle, once, long after everyone's forgotten it was on")); END = late + 2.6

N = int(END * SR); dry, wet = np.zeros((N, 2)), np.zeros((N, 2))
for a, x, p, s in ev:
    i = int(a * SR); x = x[:max(0, N - i)]; st = np.stack([x * np.cos((np.clip(p, -1, 1) + 1) * np.pi / 4), x * np.sin((np.clip(p, -1, 1) + 1) * np.pi / 4)], 1); dry[i:i+len(st)] += st; wet[i:i+len(st)] += st * s
L = int(1.7 * SR); n2 = 2 ** int(np.ceil(np.log2(N + L))); tt = np.arange(L) / SR
for c in (0, 1): q = np.random.default_rng(3 + c); ir = filt(q.normal(size=L), 140, 6000, order=2) * np.exp(-tt * 4) * np.clip(tt / .01, 0, 1); ir /= np.sqrt((ir ** 2).sum()); dry[:, c] += np.fft.irfft(np.fft.rfft(wet[:, c], n2) * np.fft.rfft(ir, n2), n2)[:N]
y = dry + filt(np.random.default_rng(1).normal(size=N), 100, 3000, order=2)[:, None] * .0008; pk = abs(y).max(); y = np.tanh(y * .8 / max(1, pk)) ; y = y / abs(y).max() * .9; y[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]; sf.write(H / "left-room.wav", y, SR, subtype="PCM_16")
missing = [a["id"] for a in A if a["id"] not in used]; assert not missing, f"left out: {missing[:5]}"
(H / "what-happens.json").write_text(json.dumps(dict(seconds=round(END, 2), asked=len(A) + len(B), said=said), ensure_ascii=False, indent=1)); print(f"{END:.0f} s, {len(ev)} sounds, {len(used)} of them in it, peak {pk:.2f}"); [print(*s) for s in said]; m = y.mean(1); print("dB by 5 s:", " ".join(f"{20*np.log10(np.sqrt((m[int(a*SR):int((a+5)*SR)]**2).mean())+1e-9):.0f}" for a in range(0, int(END) - 4, 5)))
