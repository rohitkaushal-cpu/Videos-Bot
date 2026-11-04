"""Render the 2s intro sting, give it audio (soft chime + EP1 bed), and concat it BEFORE renders/final.mp4.
    python -I intro_build.py   ->  renders/final_intro.mp4
"""
import subprocess
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
HERE=Path(__file__).parent
FF=imageio_ffmpeg.get_ffmpeg_exe()
W=HERE/"work"; FPS=30; DUR=2.0; N=int(DUR*FPS)
BED=HERE/"audio"/"ep1"/"music.mp3"   # EP1's real music bed

# 1. render intro frames -> work/intro_v.mp4
def render():
    with sync_playwright() as p:
        br=p.chromium.launch(args=["--disable-gpu-vsync"])
        pg=br.new_page(viewport={"width":1920,"height":1080},device_scale_factor=1)
        pg.goto((HERE/"intro.html").as_uri()); pg.wait_for_function("window.__ready===true")
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(700); pg.evaluate("window.init()")
        ff=subprocess.Popen([FF,"-y","-v","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-",
                             "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-r",str(FPS),str(W/"intro_v.mp4")],stdin=subprocess.PIPE)
        for i in range(N):
            pg.evaluate("t=>window.render(t)", i/FPS); ff.stdin.write(pg.screenshot(type="jpeg",quality=95))
        ff.stdin.close(); ff.wait(); br.close()
render(); print("intro video rendered")

# 2. intro audio: EP1 bed (first 2s, soft) + chime, mastered to -19
subprocess.run([FF,"-y","-v","error","-i",str(BED),"-i",str(HERE/"audio"/"sfx"/"chime.mp3"),
  "-filter_complex",
  f"[0:a]atrim=0:{DUR},aformat=channel_layouts=stereo,volume=0.5,afade=t=in:st=0:d=0.3,afade=t=out:st={DUR-0.4}:d=0.4[b];"
  f"[1:a]aformat=channel_layouts=stereo,volume=0.5,adelay=180|180[c];"
  f"[b][c]amix=inputs=2:normalize=0:dropout_transition=0,atrim=0:{DUR},apad=whole_dur={DUR},loudnorm=I=-20:TP=-1.5:LRA=11[a]",
  "-map","[a]","-t",str(DUR),"-ar","48000","-ac","2",str(W/"intro_a.wav")],check=True)
# mux intro
subprocess.run([FF,"-y","-v","error","-i",str(W/"intro_v.mp4"),"-i",str(W/"intro_a.wav"),
  "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","256k","-shortest",str(W/"intro.mp4")],check=True)
print("intro muxed")

# 3. concat intro + final (re-encode for clean join)
subprocess.run([FF,"-y","-v","error","-i",str(W/"intro.mp4"),"-i",str(HERE/"renders"/"final.mp4"),
  "-filter_complex","[0:v]fps=30,format=yuv420p,scale=1920:1080[v0];[1:v]fps=30,format=yuv420p,scale=1920:1080[v1];"
  "[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]",
  "-map","[v]","-map","[a]","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",
  "-c:a","aac","-b:a","256k",str(HERE/"renders"/"final_intro.mp4")],check=True)
# duration
meta=subprocess.run([FF,"-hide_banner","-i",str(HERE/"renders"/"final_intro.mp4")],capture_output=True,text=True).stderr
dur=[l for l in meta.splitlines() if "Duration" in l][0].split("Duration:")[1].split(",")[0].strip()
print("wrote renders/final_intro.mp4  total",dur)
