#!/usr/bin/env python3
"""Turn the generated clip (person on pure black) into the hologram clip.

  python make_video.py generated.mp4 voice.wav card.mp4 --model rvm.onnx [--align] [--portrait portrait.png]

Output: 960x1200, left half colour, right half the cut-out mask, with the voice after --lead seconds.
--align  the generator re-timed the speech: stretch the picture so the lips follow voice.wav.
Model (GPL-3.0, download it, do not bundle it):
https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"""
import argparse, os, subprocess, tempfile, wave
import cv2
import numpy as np
import onnxruntime as ort

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('src'); p.add_argument('voice'); p.add_argument('out')
p.add_argument('--model', required=True); p.add_argument('--align', action='store_true')
p.add_argument('--lead', type=float, default=1.5, help='silent seconds while the hologram rises; same as "lead" in config')
p.add_argument('--portrait', help='also save a cut-out PNG for the printed card')
p.add_argument('--portrait-at', type=float, default=.2, help='seconds into the generated clip')
o = p.parse_args(); W, H, FPS = 480, 1200, 30; tmp = tempfile.mkdtemp()

cap = cv2.VideoCapture(o.src); fps = cap.get(cv2.CAP_PROP_FPS) or 24; F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
if len(F) < 2: raise SystemExit('Could not read the video.')
v = wave.open(o.voice); dur = v.getnframes() / v.getframerate()

net = ort.InferenceSession(o.model, providers=['CPUExecutionProvider'])
LIFT = (255 * (np.arange(256) / 255) ** .55).astype(np.uint8)  # brighten shadows so dark clothes separate from black


class Matte:
    def __init__(s): s.r = [np.zeros([1, 1, 1, 1], np.float32)] * 4; s.first = True
    def __call__(s, rgb):
        x = cv2.LUT(rgb, LIFT).astype(np.float32).transpose(2, 0, 1)[None] / 255
        for _ in range(6 if s.first else 1):
            _, a, *s.r = net.run(None, {'src': x, 'r1i': s.r[0], 'r2i': s.r[1], 'r3i': s.r[2], 'r4i': s.r[3],
                                        'downsample_ratio': np.array([min(1, 512 / max(rgb.shape[:2]))], np.float32)})
        s.first = False
        return (np.clip((a[0, 0] - .04) / .92, 0, 1) * 255).astype(np.uint8)


# frame the whole body and every gesture; the page expects the shoes at 97.5 % of the height
box = None; m = Matte()
for i in np.linspace(0, len(F) - 1, min(24, len(F))).astype(int):
    m.first = True; m.r = [np.zeros([1, 1, 1, 1], np.float32)] * 4
    ys, xs = np.where(m(cv2.cvtColor(F[i], cv2.COLOR_BGR2RGB)) > 128)
    if len(xs) < 500: continue
    b = np.array([xs.min(), ys.min(), xs.max(), ys.max()])
    box = b if box is None else np.r_[np.minimum(box[:2], b[:2]), np.maximum(box[2:], b[2:])]
if box is None: raise SystemExit('No person found in the video.')
fh, fw = F[0].shape[:2]
if box[1] <= 2: print('WARNING: the head touches the top edge of the frame.')
if box[3] >= fh - 3: print('WARNING: the feet touch the bottom edge; the hologram will look cut off.')
ch = max((box[3] - box[1]) / .945, (box[2] - box[0]) / .92 * H / W); s = H / ch
M = np.float32([[s, 0, W / 2 - s * (box[0] + box[2]) / 2], [0, s, .975 * H - s * box[3]]])
F = [cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC) for f in F]

n = int((dur + .3) * FPS); t = np.arange(n) / FPS
if o.align:
    import librosa
    gw = os.path.join(tmp, 'g.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o.src, '-ac', '1', '-ar', '16000', gw], check=True)

    def feat(path):
        y, _ = librosa.load(path, sr=16000); y = librosa.util.normalize(y)
        k = librosa.feature.mfcc(y=y, sr=16000, n_mfcc=20, hop_length=160, n_fft=512)
        k = (k - k.mean(1, keepdims=True)) / (k.std(1, keepdims=True) + 1e-6)
        e = librosa.amplitude_to_db(librosa.feature.rms(y=y, hop_length=160, frame_length=512), ref=np.max)[:, :k.shape[1]]
        return np.vstack([k, librosa.feature.delta(k) * .7, np.clip(e / 20 + 1, -1, 1) * 2])  # loudness keeps pauses on pauses
    A, B = feat(gw), feat(o.voice)
    _, wp = librosa.sequence.dtw(A, B, metric='cosine', step_sizes_sigma=np.array([[1, 1], [1, 2], [2, 1], [1, 3], [3, 1]]),
                                 weights_mul=np.array([1., 1.4, 1.4, 1.9, 1.9]), subseq=False)
    wp = wp[::-1]; g = np.interp(t, wp[:, 1] / 100, wp[:, 0] / 100)
else:
    g = t.copy()
# a slow living pose while the hologram rises, then smooth the timing: jumps in speed look like stutter
x = np.r_[np.abs(np.arange(-int(o.lead * FPS), 0) / FPS) * .2 + g[0], g]
k = np.exp(-.5 * (np.arange(-60, 61) / (.16 * FPS)) ** 2); k /= k.sum()
x = np.convolve(np.r_[np.full(60, x[0]), x, np.full(60, x[-1])], k, 'valid')
sp = np.diff(x[int(o.lead * FPS):]) * FPS
print(f'picture speed {sp.min():.2f} - {sp.max():.2f} (0.5 to 2 looks natural)')
if x[-1] > len(F) / fps + .5: print('WARNING: the generated clip is shorter than the voice; the end will freeze.')
x = np.clip(x * fps, 0, len(F) - 1.001)

dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); cache = {}
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


def flow(i):
    if i not in cache:
        cache.clear(); a, b = [cv2.cvtColor(F[j], cv2.COLOR_BGR2GRAY) for j in (i, i + 1)]
        cache[i] = dis.calc(a, b, None), dis.calc(b, a, None)
    return cache[i]


def at(q):
    i = min(int(q), len(F) - 2); u = q - i
    if u < .08: return F[i]
    if u > .92: return F[i + 1]
    a, b = flow(i); r = lambda im, fl, d: cv2.remap(im, (gx - d * fl[..., 0]).astype('f4'), (gy - d * fl[..., 1]).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(r(F[i], a, u), 1 - u, r(F[i + 1], b, 1 - u), u, 0)


ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{2 * W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', o.voice, '-filter_complex', f'[1:a]adelay={int(o.lead * 1000)}:all=1,apad[a]', '-map', '0:v', '-map', '[a]', '-shortest',
                       '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', o.out], stdin=subprocess.PIPE)
m = Matte()
for j, q in enumerate(x):
    rgb = cv2.cvtColor(at(q), cv2.COLOR_BGR2RGB); a = m(rgb)
    ff.stdin.write(np.hstack([rgb, cv2.merge([a, a, a])]).tobytes())
    if j % 150 == 0: print(f'{j}/{len(x)}', flush=True)
ff.stdin.close()
if ff.wait(): raise SystemExit('ffmpeg failed')
if o.portrait:
    rgb = cv2.cvtColor(F[min(int(o.portrait_at * fps), len(F) - 1)], cv2.COLOR_BGR2RGB); a = Matte()(rgb)
    ys, xs = np.where(a > 20); im = np.dstack([rgb[..., ::-1], a])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(o.portrait, im)
print(f'{o.out}: {len(x) / FPS:.1f} s, {os.path.getsize(o.out) / 1e6:.1f} MB')
