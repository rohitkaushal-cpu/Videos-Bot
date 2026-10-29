"""Speech enhancement (ClearerVoice MossFormer2_SE_48K) on the raw cut: removes room noise, bottles, chatter.
    work/venv312/Scripts/python work/cv_denoise.py  -> work/aud/voice_cv.wav"""
import os, sys
from clearvoice import ClearVoice
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cv = ClearVoice(task="speech_enhancement", model_names=["MossFormer2_SE_48K"])
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "work", "voice_raw.wav")
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "work", "aud", "voice_cv.wav")
out = cv(input_path=src, online_write=False)
cv.write(out, output_path=dst)
print("done")
