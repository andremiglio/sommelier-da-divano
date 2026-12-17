import numpy as np, wave, re, subprocess
from kokoro_onnx import Kokoro
SR = 44100
src = open('quiz.py').read()
HOOK, INTRO, CONTA, RIV, FINE = [float(re.search(rf'{k} = ([\d.]+)', src).group(1)) for k in ('HOOK', 'INTRO', 'CONTA', 'RIV', 'FINE')]
NR = 4; ROUND = INTRO + CONTA + RIV; TOT = HOOK + ROUND * NR + FINE
N = int(SR * TOT); rng = np.random.default_rng(11)
# --- tic: rumore modellato sullo spettro e sull'inviluppo misurati nel video di riferimento
SPEC = np.load('strumenti/tic_spec.npy'); ENV = np.load('strumenti/tic_env.npy')
def tick():
    ph = np.exp(1j * rng.uniform(0, 2 * np.pi, len(SPEC)))
    s = np.fft.irfft(SPEC * ph); s = s * ENV[:len(s)]; s[:40] *= np.linspace(0, 1, 40)
    return s / np.abs(s).max()
def ding():
    x = np.arange(int(1.8 * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, a, d in ((2630, 1, 2.2), (5280, .3, 4), (6650, .55, 5), (7720, .2, 7), (8250, .18, 8), (9850, .12, 9)))
    return s * np.minimum(1, x * 600)
sfx = np.zeros(N); voce = np.zeros(N)
def put(buf, t, s, v):
    i = int(t * SR); j = min(N, i + len(s)); buf[i:j] += v * s[:j - i]
# --- voce (Kokoro, femminile italiana)
K = Kokoro('/tmp/kok/kokoro-v1.0.onnx', '/tmp/kok/voices-v1.0.bin')
VOCE = K.get_voice_style('im_nicola') * .6 + K.get_voice_style('am_fenrir') * .4  # voce C
def parla(t, testo, speed=1.12):
    au, sr0 = K.create(testo, voice=VOCE, speed=speed, lang='it')
    au = np.interp(np.arange(0, len(au) * SR / sr0) * sr0 / SR, np.arange(len(au)), au)
    nz = np.where(np.abs(au) > 0.01)[0]; au = au[nz[0]:] if len(nz) else au
    f = min(len(au), int(0.04 * SR)); au[-f:] *= np.linspace(1, 0, f)
    put(voce, t, au / np.abs(au).max(), 1.0); return len(au) / SR
ROUNDS = [('Dom Perignòn', 'Cristal', 1, 'trecentocinquanta euro'),
          ('Òpus uàn', 'Sassicaia', 0, 'quattrocentoquarantacinque euro'),
          ('Sciatò Margò', 'Masseto', 1, 'ottocentosessantacinque euro'),
          ('Romanè Contì', 'Petrùs', 0, 'ventunomilasettecento euro!')]
print('hook', parla(0.15, 'Quale costa di più? L’ultimo è quasi impossibile!', 1.15))
for r, (a, b, w, prezzo) in enumerate(ROUNDS):
    t0 = HOOK + r * ROUND
    print('r', r, parla(t0 + 0.15, ('Round finale! ' if r == NR - 1 else '') + f'{a}… oppure {b}?'))
    for k in range(int(CONTA / 0.2)):
        put(sfx, t0 + INTRO + k * 0.2, tick(), 0.5)
    tr = t0 + INTRO + CONTA
    put(sfx, tr, ding(), 0.45)
    parla(tr + 0.35, f'{(a, b)[w]}.', 1.0)
parla(TOT - FINE + 0.2, 'Quante ne hai indovinate? Scrivilo nei commenti!')
def salva(nome, x):
    with wave.open(nome, 'w') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
salva('sfx.wav', sfx / np.abs(sfx).max() * 0.8); salva('voce.wav', voce * 0.9)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'voce.wav', '-i', 'sfx.wav', '-filter_complex',
  '[1]volume=0.45[s];[0]rubberband=pitch=0.94:formant=preserved,highpass=f=60,asplit[v][sc];[s][sc]sidechaincompress=threshold=0.05:ratio=4:attack=10:release=200[sd];[v][sd]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]',
  '-map', '[a]', '-ar', '48000', 'mix.wav'], check=True)
print('ok', TOT)
