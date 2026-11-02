"""Render still frames from film.html at given times, build a contact sheet.
    python -I -X utf8 stills.py 3 9 15 24 33 44 55 68 78 86 100 112 123 134
"""
import sys, json, base64
from pathlib import Path
import cv2, numpy as np
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
TL = json.load(open(HERE/"timeline.json"))
OUT = HERE/"work"/"stills"; OUT.mkdir(parents=True, exist_ok=True)
times = [float(x) for x in sys.argv[1:]] or [3,9,15,24,33,44,55,68,78,86,100,112,123,134]

with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1920,"height":1080},device_scale_factor=1)
    pg.goto((HERE/"film.html").as_uri())
    pg.wait_for_function("window.__ready===true")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(800)
    pg.evaluate("tl=>window.init(tl)", TL)
    ims=[]
    for t in times:
        pg.evaluate("t=>window.render(t)", t)
        pg.wait_for_timeout(40)
        png=pg.locator("#stage").screenshot()
        arr=cv2.imdecode(np.frombuffer(png,np.uint8),cv2.IMREAD_COLOR)
        sm=cv2.resize(arr,(540,304))
        cv2.putText(sm,f"{t:.0f}s",(8,296),cv2.FONT_HERSHEY_SIMPLEX,.7,(0,180,255),2)
        ims.append(sm)
    b.close()
cols=3
while len(ims)%cols: ims.append(np.full((304,540,3),40,np.uint8))
rows=[np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]
cv2.imwrite(str(OUT/"_sheet.jpg"),np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
print("wrote",OUT/"_sheet.jpg")
