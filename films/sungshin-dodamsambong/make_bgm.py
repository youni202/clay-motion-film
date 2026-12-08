#!/usr/bin/env python3
"""뉴에이지풍 가야금 배경음 → bgm.mp3 (약 61초, 72BPM, D장조)
피아노 아르페지오 + 패드 + 가야금 선율(농현) + 잔향. 장면: 27~37초 홍수(단조·빗소리), 46초~ 밝은 테마, 66초~ 마무리 (내레이션 길이에 맞춤).
"""
import numpy as np, subprocess, os, wave
from scipy.signal import butter, lfilter, fftconvolve

SR = 44100; DUR = 76.0; N = int(SR * DUR)
BPM = 60; BEAT = 60 / BPM; BAR = BEAT * 4
rng = np.random.default_rng(11)
dry = np.zeros((N, 2))
mf = lambda m: 440 * 2 ** ((m - 69) / 12)

def add(sig, t0, pan, gain):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i >= N: return
    dry[i:j, 0] += sig[:j - i] * gain * (1 - pan * .7)
    dry[i:j, 1] += sig[:j - i] * gain * (1 + pan * .7)

def piano(m, t0, vel=1, length=3.5, pan=0):
    n = int(SR * length); t = np.arange(n) / SR; f = mf(m); s = np.zeros(n)
    for h in range(1, 9):
        fh = f * h * (1 + 0.0004 * h * h)
        s += (1 / h ** 1.4) * (np.sin(2 * np.pi * fh * t) + .6 * np.sin(2 * np.pi * fh * 1.0012 * t)) * np.exp(-t * (1.1 + h * .55))
    s *= np.minimum(1, t / .003) * np.minimum(1, (length - t) / .3) * vel
    add(s, t0, pan, .055)

def pad(ms, t0, dur, gain=1):
    n = int(SR * (dur + 2)); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        f = mf(m)
        for d in (-.0025, 0, .0028):
            s += np.sin(2 * np.pi * f * (1 + d) * t + rng.uniform(0, 6)) + .25 * np.sin(4 * np.pi * f * (1 + d) * t)
    e = np.minimum(1, t / 1.4) * np.clip((dur + 1.6 - t) / 1.6, 0, 1)
    s *= e * (1 + .08 * np.sin(2 * np.pi * .25 * t)) / len(ms)
    add(s, t0, 0, .05 * gain)

def gayageum(m, t0, vel=1, length=3.0, pan=0, vib=True):
    n = int(SR * length); t = np.arange(n) / SR; f = mf(m)
    bend = 1 + .018 * np.exp(-t * 22)                                  # 뜯는 순간의 꺾임
    nong = 1 + (.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - .45) * 1.5, 0, 1) if vib else 0)  # 농현
    ph = 2 * np.pi * np.cumsum(f * bend * nong) / SR
    s = np.zeros(n)
    for h, a in [(1, 1), (2, .7), (3, .45), (4, .3), (5, .16), (6, .1), (7, .05)]:
        s += a * np.sin(h * ph) * np.exp(-t * (1.6 + h * .9))
    click = lfilter(*butter(2, 4000 / (SR / 2), 'low'), rng.standard_normal(n)) * np.exp(-t * 260) * .06
    s = (s + click) * np.minimum(1, t / .003) * np.minimum(1, (length - t) / .2) * vel
    add(s, t0, pan, .11)

CH = {'Dmaj9': [50, 57, 61, 64, 66], 'D': [50, 57, 62, 66, 69], 'A': [45, 52, 57, 61, 64], 'Bm': [47, 54, 59, 62, 66],
      'G': [43, 50, 55, 59, 62], 'Em': [40, 47, 52, 55, 59], 'Asus': [45, 52, 57, 62, 64], 'Em7': [40, 47, 52, 55, 62]}
BARS = ['Dmaj9', 'Dmaj9', 'D', 'A', 'Bm', 'G', 'Bm', 'G', 'Em', 'Asus', 'A', 'D', 'A', 'Bm', 'G', 'Em7', 'A', 'D', 'D']
MEL = {0: [(2, 69, 1), (3, 74, 1)], 1: [(0, 71, 1), (2, 69, 1), (3.5, 66, .8)],
       2: [(0, 74, 1), (1.5, 76, .8), (2, 78, 1), (3, 76, .8)], 3: [(0, 76, 1), (1, 74, .8), (2, 69, 1), (3.5, 71, .8)],
       4: [(0, 74, 1), (1, 71, .8), (2, 69, .9), (3, 66, .8)], 5: [(0, 69, 1), (1.5, 71, .8), (2, 74, 1)],
       6: [(0, 71, .7), (2.5, 69, .6)], 7: [(0, 66, .7), (2, 64, .6)], 8: [(0, 64, .7), (2, 62, .6)],
       9: [(0, 69, .8), (1, 71, .8), (2, 74, .9), (3, 76, .9)], 10: [(0, 78, 1), (1, 76, .8), (2, 74, .8), (2.5, 76, .8), (3, 78, 1)],
       11: [(0, 81, 1), (1.5, 78, .8), (2, 76, .9), (3, 78, .9)], 12: [(0, 76, 1), (1, 74, .8), (2, 76, .9), (3, 81, 1)],
       13: [(0, 83, 1), (1.5, 81, .8), (2, 78, .9), (3, 76, .8)], 14: [(0, 74, 1), (1, 76, .8), (2, 78, 1)],
       15: [(0, 76, 1), (2, 74, .9), (3, 71, .8)], 16: [(0, 69, .9), (1, 71, .8), (2, 74, .9), (3, 76, .9)],
       17: [(0, 74, 1)], 18: []}
ARP = [0, 2, 3, 4, 3, 2, 1, 2]

for b, name in enumerate(BARS):
    t0 = b * BAR; c = CH[name]
    flood = b in (6, 7, 8); full = 11 <= b <= 16
    pad(c, t0, BAR, gain=1.4 if flood else 1.0)
    if b in (0, 1, 17, 18):
        piano(c[0], t0, .8, 5); piano(c[2] + 12, t0 + BEAT * 2, .5, 4)
    elif flood:
        piano(c[0] - 12 if c[0] > 40 else c[0], t0, .9, 4); piano(c[1], t0 + BEAT * 2, .6, 3.5)
    else:
        for k in range(8):
            m = c[ARP[k]] + (12 if full and k in (3, 4) else 0)
            piano(m, t0 + k * BEAT / 2, (.75 if k % 2 == 0 else .55) * (1.1 if full else 1), 2.6, pan=(k % 4 - 1.5) * .25)
    for beat, m, v in MEL.get(b, []):
        gayageum(m, t0 + beat * BEAT, v, 3.2 if not flood else 3.6, pan=rng.uniform(-.25, .25))
        if full and v >= 1:
            gayageum(m - 12, t0 + beat * BEAT + .02, .35, 2.5, pan=-.2, vib=False)
# 마무리: 가야금 쓸기(글리산도) + 긴 여운
end = 17 * BAR
for i, m in enumerate([62, 64, 66, 69, 71, 74, 76, 78, 81]):
    gayageum(m, end + BAR * .5 + i * .07, .55, 5, pan=-.4 + i * .1, vib=False)
gayageum(74, end + BAR * 1.5, .8, 6); piano(50, end + BAR * 1.5, .7, 6); piano(57, end + BAR * 1.5, .5, 6)

# 잔향 (합성 IR 2.8초)
ir_n = int(SR * 2.8); ti = np.arange(ir_n) / SR
ir = np.stack([rng.standard_normal(ir_n), rng.standard_normal(ir_n)], 1) * np.exp(-ti * 2.4)[:, None]
b_lp, a_lp = butter(2, 6000 / (SR / 2), 'low'); ir = lfilter(b_lp, a_lp, ir, axis=0); ir[:int(.02 * SR)] = 0
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(dry[:, ch], ir[:, ch])[:N] for ch in (0, 1)], 1)
mix = dry * .75 + wet * .55

# 환경음: 잔잔한 강물, 홍수 구간 빗소리 · 낮은 울림
tt = np.arange(N) / SR
env = lambda a, b, f=2: np.clip((tt - a) / f, 0, 1) * np.clip((b - tt) / f, 0, 1)
nz = rng.standard_normal((N, 2))
b1, a1 = butter(2, [200 / (SR / 2), 700 / (SR / 2)], 'band'); river = lfilter(b1, a1, nz, axis=0)
b2, a2 = butter(2, [1800 / (SR / 2), 6500 / (SR / 2)], 'band'); rain = lfilter(b2, a2, rng.standard_normal((N, 2)), axis=0)
mix += river * (.012 + .04 * env(27, 37))[:, None] + rain * (.007 * env(27, 37.5, 1.5))[:, None]

mix *= (np.clip(tt / 2, 0, 1) * np.clip((DUR - tt) / 3.5, 0, 1))[:, None]
mix /= np.max(np.abs(mix)) / .9
here = os.path.dirname(os.path.abspath(__file__)); wav = os.path.join(here, "bgm.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-b:a", "128k", os.path.join(here, "bgm.mp3")], check=True); os.remove(wav)
print("✓ bgm.mp3", os.path.getsize(os.path.join(here, "bgm.mp3")) // 1024, "KB")
