#!/usr/bin/env python3
"""가야금풍 배경음 합성 → bgm.mp3 (60초). 장면: 0-35 단조 오음계, 21-29 홍수(비·강물), 36- 장조 오음계, 52- 마무리."""
import numpy as np, subprocess, os
from scipy.signal import butter, lfilter

SR = 44100; DUR = 61.0; N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); Rr = np.zeros(N)

def pluck(f, t0, vel=1.0, pan=0.0, length=2.6):
    n = int(SR * length); t = np.arange(n) / SR
    bend = f * (1 + 0.012 * np.exp(-t * 18))                      # 탄현 직후 살짝 높게
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .35) * 2, 0, 1)  # 농현
    ph = 2 * np.pi * np.cumsum(bend * vib) / SR
    s = np.zeros(n)
    for h, a in [(1, 1), (2, .55), (3, .32), (4, .18), (5, .09), (6, .05)]:
        s += a * np.sin(h * ph) * np.exp(-t * (2.2 + h * 1.1))
    s *= np.minimum(1, t / .004) * vel * .18
    i = int(t0 * SR); j = min(N, i + n)
    if i >= N: return
    L[i:j] += s[:j - i] * (1 - pan) * .8; Rr[i:j] += s[:j - i] * (1 + pan) * .8

MIN = [146.8, 174.6, 196.0, 220.0, 261.6, 293.7, 349.2, 392.0, 440.0]   # D 단조 오음계
MAJ = [196.0, 220.0, 246.9, 293.7, 329.6, 392.0, 440.0, 493.9, 587.3]   # G 장조 오음계

t = 0.6
while t < 58.5:
    flood = 21 <= t < 29
    bright = t >= 36
    sc = MAJ if bright else MIN
    if flood:
        k = rng.integers(0, 4); vel = .6; step = rng.choice([.9, 1.3])
    else:
        k = rng.integers(2, len(sc)); vel = rng.uniform(.7, 1.0); step = rng.choice([.45, .6, .6, .9, 1.2]) * (.85 if bright else 1)
    pluck(sc[k], t, vel, rng.uniform(-.5, .5))
    if rng.random() < .22 and not flood:
        pluck(sc[max(0, k - 2)], t + .16, vel * .55, rng.uniform(-.5, .5))
    t += step
# 마무리 화음
for i, f in enumerate([196.0, 293.7, 392.0, 493.9, 587.3]):
    pluck(f, 55.2 + i * .14, .9, -.4 + i * .2, length=5.5)

tt = np.arange(N) / SR
def env(a, b, fade=1.5):
    return np.clip((tt - a) / fade, 0, 1) * np.clip((b - tt) / fade, 0, 1)
# 지속음 (드론)
drone = (np.sin(2 * np.pi * 73.4 * tt) + .5 * np.sin(2 * np.pi * 110 * tt)) * env(0, 36, 3) \
      + (np.sin(2 * np.pi * 98.0 * tt) + .5 * np.sin(2 * np.pi * 146.8 * tt)) * env(36, 61, 3)
drone *= .035 * (1 + .25 * np.sin(2 * np.pi * .1 * tt))
# 강물 · 비 소리
noise = rng.standard_normal(N)
b, a = butter(2, [250 / (SR / 2), 900 / (SR / 2)], 'band'); river = lfilter(b, a, noise)
b, a = butter(2, 2500 / (SR / 2), 'high'); rain = lfilter(b, a, rng.standard_normal(N))
b, a = butter(2, 120 / (SR / 2), 'low'); rumble = lfilter(b, a, rng.standard_normal(N))
river *= .05 + .12 * env(21, 29, 2)
rain *= .06 * env(21, 29.5, 1.5)
rumble *= 1.6 * env(21, 29, 2)
amb = drone + river + rain + rumble
L += amb; Rr += amb
master = np.clip(tt / 1.5, 0, 1) * np.clip((DUR - tt) / 3, 0, 1)
st = np.stack([L * master, Rr * master], 1)
st /= np.max(np.abs(st)) / .89
wav = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bgm.wav")
import wave
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
mp3 = wav[:-3] + "mp3"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-b:a", "96k", mp3], check=True); os.remove(wav)
print("✓", mp3, os.path.getsize(mp3) // 1024, "KB")
