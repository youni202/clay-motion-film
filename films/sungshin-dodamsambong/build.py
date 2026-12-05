#!/usr/bin/env python3
"""index.src.html (+ optional narration.mp3 from ElevenLabs) -> dist/sungshin-dodamsambong/index.html"""
import base64, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(here))
src = open(os.path.join(here, "index.src.html"), encoding="utf-8").read()
nar = os.path.join(here, "narration.mp3")
data = "data:audio/mpeg;base64," + base64.b64encode(open(nar, "rb").read()).decode() if os.path.exists(nar) else ""
out = os.path.join(root, "dist", "sungshin-dodamsambong", "index.html"); os.makedirs(os.path.dirname(out), exist_ok=True)
bgm = "data:audio/mpeg;base64," + base64.b64encode(open(os.path.join(here, "bgm.mp3"), "rb").read()).decode()
open(out, "w", encoding="utf-8").write(src.replace("__NAR__", data).replace("__BGM__", bgm))
print("✓", out, f"({os.path.getsize(out)/1e6:.2f} MB, narration: {'yes' if data else 'no'})")
