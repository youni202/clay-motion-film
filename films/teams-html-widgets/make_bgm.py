#!/usr/bin/env python3
"""밝은 테크 배경음 → bgm.mp3 (약 160초, 100BPM, C장조): 플럭 아르페지오 + 패드 + 부드러운 비트 + 잔향."""
import numpy as np, subprocess, os, wave
from scipy.signal import butter, lfilter, fftconvolve

SR = 44100; DUR = 167.5; N = int(SR * DUR)
BPM = 100; BEAT = 60 / BPM; BAR = BEAT * 4
rng = np.random.default_rng(3)
mel = np.zeros((N, 2)); drums = np.zeros((N, 2))
mf = lambda m: 440 * 2 ** ((m - 69) / 12)

def put(buf, sig, t0, pan, g):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    buf[i:j, 0] += sig[:j - i] * g * (1 - pan * .7); buf[i:j, 1] += sig[:j - i] * g * (1 + pan * .7)

def pluck(m, t0, v=1, L=1.2, pan=0, bright=1.0):
    n = int(SR * L); t = np.arange(n) / SR; f = mf(m); s = np.zeros(n)
    for h in range(1, 7):
        s += (1 / h ** 1.2) * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2.2 / bright))
    s *= np.minimum(1, t / .004) * np.minimum(1, (L - t) / .15) * v
    put(mel, s, t0, pan, .05)

def epiano(m, t0, v=1, L=2.5, pan=0):
    n = int(SR * L); t = np.arange(n) / SR; f = mf(m)
    mod = np.sin(2 * np.pi * f * 2 * t) * 1.2 * np.exp(-t * 3)
    s = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.4) * np.minimum(1, t / .005) * np.minimum(1, (L - t) / .3) * v
    put(mel, s, t0, pan, .06)

def pad(ms, t0, dur, g=1):
    n = int(SR * (dur + 1.5)); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for d in (-.003, 0, .003): s += np.sin(2 * np.pi * mf(m) * (1 + d) * t + rng.uniform(0, 6))
    s *= np.minimum(1, t / 1.0) * np.clip((dur + 1.2 - t) / 1.2, 0, 1) / len(ms)
    put(mel, s, t0, 0, .045 * g)

def bass(m, t0, L):
    n = int(SR * L); t = np.arange(n) / SR; f = mf(m)
    s = (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .01) * np.exp(-t * 1.2) * np.minimum(1, (L - t) / .05)
    put(mel, s, t0, 0, .09)

def kick(t0, v=1):
    n = int(SR * .35); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (45 + 90 * np.exp(-t * 30)) * t) * np.exp(-t * 9) * v
    put(drums, s, t0, 0, .5)

def hat(t0, v=1):
    n = int(SR * .06); t = np.arange(n) / SR
    s = lfilter(*butter(2, 7000 / (SR / 2), 'high'), rng.standard_normal(n)) * np.exp(-t * 70) * v
    put(drums, s, t0, .3, .08)

def clap(t0, v=1):
    n = int(SR * .2); t = np.arange(n) / SR
    s = lfilter(*butter(2, [900 / (SR / 2), 4000 / (SR / 2)], 'band'), rng.standard_normal(n)) * np.exp(-t * 22) * v
    put(drums, s, t0, -.1, .18)

PROG = [('Cmaj7', [48, 55, 59, 64, 67], 36), ('Am7', [45, 52, 55, 60, 64], 33), ('Fmaj7', [41, 48, 52, 57, 60], 29), ('G6', [43, 50, 55, 59, 64], 31)]
nbars = int(DUR / BAR) + 1
ARP = [0, 2, 3, 4, 3, 2, 4, 3]
for b in range(nbars):
    t0 = b * BAR
    if t0 > DUR - 6: break
    name, c, root = PROG[b % 4]
    sec = t0
    intro = sec < 7; outro = sec > 158
    calm = 116 < sec < 130      # 기능 그리드·코드 구간 앞뒤 살짝 정돈
    pad(c[1:], t0, BAR, 1.3 if intro or outro else 1)
    if not intro:
        bass(root, t0, BEAT * 1.9); bass(root, t0 + BEAT * 2, BEAT * 1.9)
    for k in range(8):
        m = c[ARP[k]] + 12 + (12 if (b // 8) % 2 == 1 and k in (4, 6) else 0)
        pluck(m, t0 + k * BEAT / 2, .8 if k % 2 == 0 else .55, pan=(k % 4 - 1.5) * .3, bright=.8 if intro else 1.1)
    if b % 2 == 0: epiano(c[2] + 12, t0, .6); epiano(c[4] + 12, t0 + .02, .45)
    if not intro and not outro:
        for q in range(4):
            kick(t0 + q * BEAT, .9 if not calm else .55)
            hat(t0 + q * BEAT + BEAT / 2, .9); hat(t0 + q * BEAT + BEAT * .75, .4)
        if not calm: clap(t0 + BEAT); clap(t0 + BEAT * 3)
# 엔딩 화음
for m in [48, 55, 60, 64, 67, 72]: epiano(m, (nbars - 3) * BAR if (nbars - 3) * BAR < DUR - 6 else DUR - 6, .6, 5)

ir_n = int(SR * 2.2); ti = np.arange(ir_n) / SR
ir = np.stack([rng.standard_normal(ir_n), rng.standard_normal(ir_n)], 1) * np.exp(-ti * 3)[:, None]
ir = lfilter(*butter(2, 7000 / (SR / 2), 'low'), ir, axis=0); ir[:int(.015 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(mel[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mix = mel * .8 + wet * .4 + drums * .9
tt = np.arange(N) / SR
mix *= (np.clip(tt / 1.5, 0, 1) * np.clip((DUR - tt) / 4, 0, 1))[:, None]
mix /= np.max(np.abs(mix)) / .9
here = os.path.dirname(os.path.abspath(__file__)); wav = os.path.join(here, "bgm.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-b:a", "112k", os.path.join(here, "bgm.mp3")], check=True); os.remove(wav)
print("✓ bgm.mp3", os.path.getsize(os.path.join(here, "bgm.mp3")) // 1024, "KB")
