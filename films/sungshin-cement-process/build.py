#!/usr/bin/env python3
"""Embed bgm.mp3 into index.src.html -> dist/sungshin-cement-process/index.html (3D process film, three.js)."""
import base64, os
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(os.path.dirname(here))
src = open(os.path.join(here, "index.src.html"), encoding="utf-8").read()
b64 = base64.b64encode(open(os.path.join(here, "bgm.mp3"), "rb").read()).decode()
out = os.path.join(root, "dist", "sungshin-cement-process", "index.html")
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(src.replace("__BGM__", "data:audio/mpeg;base64," + b64))
print("✓", out, f"({os.path.getsize(out)/1e6:.1f} MB)")
