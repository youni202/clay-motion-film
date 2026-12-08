#!/usr/bin/env python3
"""한 파일로 된 내레이션을 무음 구간에서 문장별로 자르고, 장면 시작 시각에 맞춰 narration.mp3로 다시 배치.
usage: assemble_narration.py <src.mp3> <out_dir> <cuts(comma, 초)> <durations(comma)> [lead] [tail]
장면 길이가 문장보다 짧으면 늘리고, 새 장면 길이를 출력합니다."""
import subprocess, sys, os, json
src, out_dir = sys.argv[1], sys.argv[2]
cuts = [float(x) for x in sys.argv[3].split(',')]
D = [float(x) for x in sys.argv[4].split(',')]
lead = float(sys.argv[5]) if len(sys.argv) > 5 else .6
tail = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
bounds = [0] + cuts + [total]
segs = []
os.makedirs(out_dir, exist_ok=True)
for i in range(len(bounds) - 1):
    p = os.path.join(out_dir, f"seg{i:02d}.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(bounds[i]), "-to", str(bounds[i + 1]), "-i", src,
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", "44100", "-ac", "1", p], check=True)
    L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    segs.append((p, L))
assert len(segs) == len(D), (len(segs), len(D))
newD = [max(d, round(lead + L + tail + .49)) for d, (p, L) in zip(D, segs)]
starts, t = [], 0
for d in newD: starts.append(t); t += d
inputs, filt = [], []
for i, ((p, L), s) in enumerate(zip(segs, starts)):
    inputs += ["-i", p]; ms = int((s + lead) * 1000); filt.append(f"[{i}]adelay={ms}|{ms}[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(len(segs))) + f"amix=inputs={len(segs)}:normalize=0,apad=whole_dur={t}[o]")
out = os.path.join(out_dir, "narration.mp3")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[o]", "-ac", "1", "-b:a", "96k", out], check=True)
print(json.dumps({"durations": newD, "starts": starts, "total": t, "seg_len": [round(L, 2) for _, L in segs]}))
