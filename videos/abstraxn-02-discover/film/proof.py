"""Fast, cheap proof render for iteration (NOT the final — use render_full.py for that).
Half-res (960 wide), 15fps, ultrafast, and optionally just one scene or a time range,
so a one-scene fix renders in seconds instead of re-rendering the whole film.

    python -I -X utf8 proof.py            # whole film, fast
    python -I -X utf8 proof.py S4         # only scene S4 (from timeline.json)
    python -I -X utf8 proof.py 60 90      # only t = 60s .. 90s

Writes renders/proof.mp4 (no audio). Review this or feed it to the QA scripts.
"""
import json, subprocess, sys, multiprocessing as mp
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 15
WORKERS = 4
SCALE_W = 960
TL = json.load(open(HERE/"timeline.json"))

# resolve the time window from args
args = sys.argv[1:]
t0, t1 = 0.0, TL["END"]
tag = "full"
if len(args) == 1 and args[0].upper().startswith("S"):
    sc = next((s for s in TL["scenes"] if s["id"].upper() == args[0].upper()), None)
    if not sc:
        sys.exit(f"no scene {args[0]} in timeline (have: {[s['id'] for s in TL['scenes']]})")
    t0, t1, tag = sc["in"], sc["out"], sc["id"]
elif len(args) == 2:
    t0, t1, tag = float(args[0]), float(args[1]), f"{args[0]}-{args[1]}"

f0, f1 = round(t0*FPS), round(t1*FPS)
N = f1 - f0
(HERE/"renders").mkdir(exist_ok=True)

def worker(k, a, b):
    with sync_playwright() as p:
        br = p.chromium.launch(args=["--disable-gpu-vsync","--disable-background-timer-throttling"])
        pg = br.new_page(viewport={"width":1920,"height":1080}, device_scale_factor=1)
        pg.goto((HERE/"film.html").as_uri())
        pg.wait_for_function("window.__ready===true")
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
        pg.evaluate("tl=>window.init(tl)", TL)
        out = HERE/"renders"/f"proofseg_{k:02d}.mp4"
        ff = subprocess.Popen([FF,"-y","-v","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-",
                               "-vf",f"scale={SCALE_W}:-2","-c:v","libx264","-preset","ultrafast","-crf","22",
                               "-pix_fmt","yuv420p","-r",str(FPS),str(out)], stdin=subprocess.PIPE)
        for i in range(a, b):
            pg.evaluate("t=>window.render(t)", i/FPS)
            ff.stdin.write(pg.screenshot(type="jpeg", quality=80))
        ff.stdin.close(); ff.wait(); br.close()

if __name__ == "__main__":
    print(f"proof: {tag}  t={t0:.2f}..{t1:.2f}s  {N} frames @ {FPS}fps {SCALE_W}w", flush=True)
    step = -(-N//WORKERS)
    procs=[]
    for k in range(WORKERS):
        a=f0+k*step; b=min(f1,f0+(k+1)*step)
        if a>=b: break
        pr=mp.Process(target=worker,args=(k,a,b)); pr.start(); procs.append(pr)
    for pr in procs: pr.join()
    segs=sorted((HERE/"renders").glob("proofseg_*.mp4"))
    lst=HERE/"renders"/"proofsegs.txt"; lst.write_text("".join(f"file '{s.as_posix()}'\n" for s in segs))
    subprocess.run([FF,"-y","-v","error","-f","concat","-safe","0","-i",str(lst),"-c","copy",str(HERE/"renders"/"proof.mp4")],check=True)
    for s in segs: s.unlink()
    print("wrote renders/proof.mp4", N, "frames", flush=True)
