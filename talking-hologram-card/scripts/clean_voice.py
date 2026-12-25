#!/usr/bin/env python3
"""Clean a phone recording and list its phrases.

  python clean_voice.py recording.m4a voice.wav [--start 2.4] [--end 23]

Trims silence, softens breaths and hiss, evens loudness, fades the end, then prints the
start and end of every phrase: use those times for the subtitles in config.json."""
import argparse, os, subprocess, tempfile, wave
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import butter, istft, sosfiltfilt, stft

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('src'); p.add_argument('out')
p.add_argument('--start', type=float); p.add_argument('--end', type=float)
o = p.parse_args(); sr = 48000
tmp = os.path.join(tempfile.mkdtemp(), 'x.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o.src, '-vn', '-ac', '1', '-ar', str(sr), tmp], check=True)
w = wave.open(tmp); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.
x = x[int((o.start or 0) * sr):int(o.end * sr) if o.end else None]
if abs(x).max() < .003:
    raise SystemExit('The recording is silent.')
x = sosfiltfilt(butter(4, 75, 'hp', fs=sr, output='sos'), x)


def phrases(y, gap=.22, least=.25):
    e = np.sqrt(np.convolve(y ** 2, np.ones(1440) / 1440, 'same'))[::480]  # 10 ms steps
    db = 20 * np.log10(e / np.percentile(e, 92) + 1e-6)
    out = []
    for i in np.flatnonzero(db > -26):
        if out and i - out[-1][1] <= gap * 100: out[-1][1] = i
        else: out.append([i, i])
    return [(a / 100, b / 100) for a, b in out if b - a >= least * 100]


P = phrases(x)
if not P:
    raise SystemExit('No speech found.')
a, b = max(0, P[0][0] - .12), min(len(x) / sr, P[-1][1] + .35)
x = x[int(a * sr):int(b * sr)]; P = [(s - a, e - a) for s, e in P]

n, h = 2048, 512
f, t, S = stft(x, sr, nperseg=n, noverlap=n - h); M = abs(S)
lo = np.sqrt((M[(f > 120) & (f < 1200)] ** 2).sum(0)); hi = np.sqrt((M[(f > 4500) & (f < 12000)] ** 2).sum(0))
ref = np.percentile(lo, 85)
g = np.clip((20 * np.log10(lo / ref + 1e-6) + 38) / 16, 0, 1)                       # breaths and room noise go down
g = np.maximum(g, np.clip((20 * np.log10(hi / ref + 1e-6) + 26) / 8, 0, 1) * .75)    # but s / sh sounds stay
g = gaussian_filter(np.maximum.reduce([np.roll(g, k) for k in range(-3, 3)]), 1.3)
env = gaussian_filter(M, (12, 6))
gate = gaussian_filter(np.clip((20 * np.log10((M + 1e-9) / (env + 1e-9)) + 14) / 12, 0, 1), (.8, 1.2))
airy = 1 - np.clip((f - 900) / 2500, 0, 1)[:, None] * (1 - gate) * .45
oct_ = lambda c: np.log2(np.maximum(f, 1) / c)
ess = gaussian_filter(np.clip(20 * np.log10(hi / (lo + 1e-6) + 1e-6) + 14, 0, 9), 1)
deess = 10 ** (-np.exp(-(oct_(7500) / .75) ** 2)[:, None] * ess[None] / 20)
bell = lambda c, db, q: db * np.exp(-(oct_(c) * q) ** 2)
eq = bell(190, 2.2, 1.1) + bell(420, -1.8, 1.3) + bell(2600, 3, 1) - 2.8 / (1 + np.exp(-oct_(8500) * 5))
_, y = istft(S * 10 ** ((g - 1) * 24 / 20) * airy * deess * 10 ** (eq / 20)[:, None], sr, nperseg=n, noverlap=n - h)
y = np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]

loud = lambda s: np.sqrt(np.mean(np.sort(s ** 2)[len(s) // 2:]))
L = [loud(y[int(s * sr):int(e * sr)]) for s, e in P]; T = np.median(L); time = np.arange(len(y)) / sr
y *= np.interp(time, [(s + e) / 2 for s, e in P], [np.clip(T / q, .7, 1.45) for q in L])
k = np.hanning(1201); ev = np.sqrt(np.convolve(y ** 2, k / k.sum(), 'same')); th = T * .95
y *= np.where(ev > th, (np.maximum(ev, 1e-9) / th) ** (1 / 2.4 - 1), 1.)
y *= np.clip(time / .04, 0, 1) * np.clip((len(y) / sr - time) / .22, 0, 1) ** 1.5
y = np.tanh(y / abs(y).max() * 1.25); y = y / abs(y).max() * .84
w = wave.open(o.out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
print(f'{o.out}: {len(y) / sr:.2f} s')
for s, e in P:
    print(f'  phrase {s:6.2f} - {e:6.2f}')
