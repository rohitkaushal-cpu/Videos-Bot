"""Assemble reel.html from base.js (engine) and scenes.js (timeline + scenes).

python build_html.py
"""
import pathlib

HERE = pathlib.Path(__file__).parent
head = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700;800&family=JetBrains+Mono:wght@400;600&display=block">
<style>html,body{margin:0;background:#000}canvas{display:block}</style>
</head>
<body>
<canvas id="c" width="1080" height="1920"></canvas>
<script>
"""
tail = "</script>\n</body>\n</html>\n"
parts = [head] + [(HERE / f).read_text(encoding="utf-8") + "\n" for f in ("base.js", "scenes.js", "roheit.js")] + [tail]
(HERE / "reel.html").write_text("".join(parts), encoding="utf-8")
print("reel.html built")
