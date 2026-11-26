import asyncio, pathlib, subprocess
from playwright.async_api import async_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent
URL = (HERE / "overlay.html").resolve().as_uri()
SP = pathlib.Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\3d1e9a8d-a557-428e-ac15-839ce14b64c9\scratchpad")
times = [1.5, 4.2, 3.45, 8.0, 15.8]   # s1, s2, mid-wipe, s3, s4(chips)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width":1920,"height":1080}, device_scale_factor=1)
        await pg.goto(URL)
        try: await pg.evaluate("document.fonts.ready")
        except Exception: pass
        await pg.wait_for_timeout(600)
        comps = []
        for k,t in enumerate(times):
            await pg.evaluate("window.render(%f)" % t)
            ov = SP / f"ov_{k}.png"
            await pg.screenshot(path=str(ov), omit_background=True)
            # base frame at t
            bf = SP / f"bf_{k}.jpg"
            subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",str(t),"-i",str(HERE/"work"/"base.mp4"),
                            "-update","1","-frames:v","1",str(bf)], check=True)
            base = Image.open(bf).convert("RGBA")
            over = Image.open(ov).convert("RGBA")
            base.alpha_composite(over)
            comps.append(base.convert("RGB"))
        await b.close()
    # vertical stack scaled
    w=640; ims=[c.resize((w,int(w*c.height/c.width))) for c in comps]
    H=sum(i.height for i in ims)
    sheet=Image.new("RGB",(w,H))
    y=0
    for i in ims: sheet.paste(i,(0,y)); y+=i.height
    sheet.save(SP/"ovl_check.png")
    print("ok")

asyncio.run(main())
