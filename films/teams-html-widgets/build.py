#!/usr/bin/env python3
"""index.src.html + bgm.mp3 -> dist/teams-html-widgets/index.html"""
import base64, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(here))
src = open(os.path.join(here, "index.src.html"), encoding="utf-8").read()
bgm = "data:audio/mpeg;base64," + base64.b64encode(open(os.path.join(here, "bgm.mp3"), "rb").read()).decode()
out = os.path.join(root, "dist", "teams-html-widgets", "index.html"); os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(src.replace("__BGM__", bgm))
print("✓", out, f"({os.path.getsize(out)/1e6:.2f} MB)")
