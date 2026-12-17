import numpy as np, wave, re, json
SR = 44100
src = open('quiz.py').read()
HOOK, INTRO, CONTA, RIV, FINE = [float(re.search(rf'{k} = ([\d.]+)', src).group(1)) for k in ('HOOK', 'INTRO', 'CONTA', 'RIV', 'FINE')]
NR = 4; ROUND = INTRO + CONTA + RIV; TOT = HOOK + ROUND * NR + FINE
N = int(SR * TOT); out = np.zeros(N); rng = np.random.default_rng(7)
def put(t, s, v):
    i = int(t * SR); j = min(N, i + len(s)); out[i:j] += v * s[:j - i]
def tick(alt):
    x = np.arange(int(0.05 * SR)) / SR
    k = 1.0 if alt else 0.93            # tic / tac leggermente diversi
    res = sum(a * np.sin(2 * np.pi * f * k * x) * np.exp(-x * d) for f, a, d in ((2250, 1, 140), (3250, .8, 160), (5200, .9, 180), (7800, .3, 220)))
    n = rng.uniform(-1, 1, len(x)); n = np.diff(n, prepend=0) * np.exp(-x * 260)
    return (res * .6 + n * .5) * np.minimum(1, x * 4000)
def ding():
    x = np.arange(int(1.8 * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, a, d in ((2630, 1, 2.2), (5280, .3, 4), (6650, .55, 5), (7720, .2, 7), (8250, .18, 8), (9850, .12, 9)))
    return s * np.minimum(1, x * 600)
for r in range(NR):
    t0 = HOOK + r * ROUND + INTRO
    for k in range(int(CONTA / 0.2)):
        put(t0 + k * 0.2, tick(k % 2 == 0), 0.55)
    put(t0 + CONTA, ding(), 0.5)
out = out / np.abs(out).max() * 0.85
with wave.open('sfx.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
print('ok', TOT)
