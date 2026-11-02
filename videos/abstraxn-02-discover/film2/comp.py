"""Mux renders/video.mp4 + work/voice.wav -> renders/final.mp4, master to -14 LUFS."""
import subprocess
from pathlib import Path
import imageio_ffmpeg
HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([FF,"-y","-v","error","-i",str(HERE/"renders"/"video.mp4"),"-i",str(HERE/"work"/"voice.wav"),
                "-map","0:v:0","-map","1:a:0","-c:v","copy",
                "-af","loudnorm=I=-14:TP=-1.0:LRA=11","-ar","48000","-c:a","aac","-b:a","192k","-shortest",
                str(HERE/"renders"/"final.mp4")],check=True)
print("wrote renders/final.mp4")
