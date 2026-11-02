"""Render film2.html frame-by-frame to renders/video.mp4 (no audio), parallel workers.
    python -I -X utf8 render_full.py
"""
import json, subprocess, multiprocessing as mp
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
WORKERS = 6
TL = json.load(open(HERE/"timeline.json"))
N = round(TL["END"]*FPS)
(HERE/"renders").mkdir(exist_ok=True)

def worker(k, a, b):
    with sync_playwright() as p:
        br = p.chromium.launch(args=["--disable-gpu-vsync","--disable-background-timer-throttling"])
        pg = br.new_page(viewport={"width":1920,"height":1080}, device_scale_factor=1)
        pg.goto((HERE/"film2.html").as_uri())
        pg.wait_for_function("window.__ready===true")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(700)
        pg.evaluate("tl=>window.init(tl)", TL)
        out = HERE/"renders"/f"seg_{k:02d}.mp4"
        ff = subprocess.Popen([FF,"-y","-v","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-",
                               "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-r",str(FPS),str(out)],
                              stdin=subprocess.PIPE)
        for i in range(a,b):
            pg.evaluate("t=>window.render(t)", i/FPS)
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            if (i-a)%120==0: print(f"[{k}] {i-a}/{b-a}", flush=True)
        ff.stdin.close(); ff.wait(); br.close()

if __name__=="__main__":
    step = -(-N//WORKERS)
    procs=[]
    for k in range(WORKERS):
        a=k*step; b=min(N,(k+1)*step)
        if a>=b: break
        pr=mp.Process(target=worker,args=(k,a,b)); pr.start(); procs.append(pr)
    for pr in procs: pr.join()
    # concat
    segs=sorted((HERE/"renders").glob("seg_*.mp4"))
    lst=HERE/"renders"/"segs.txt"; lst.write_text("".join(f"file '{s.as_posix()}'\n" for s in segs))
    subprocess.run([FF,"-y","-v","error","-f","concat","-safe","0","-i",str(lst),"-c","copy",str(HERE/"renders"/"video.mp4")],check=True)
    print("wrote renders/video.mp4  frames",N)
