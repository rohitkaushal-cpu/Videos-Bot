#!/bin/sh
# Render every vN.html / bgN.html in this folder to PNG at 1280x720, then tile a contact sheet.
cd "$(dirname "$0")"
CH="/c/Program Files/Google/Chrome/Application/chrome.exe"
DIR=$(cygpath -w "$PWD")
for f in v*.html bg*.html; do
  "$CH" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --window-size=1280,720 --screenshot="$DIR\\${f%.html}.png" "file:///$DIR\\$f" 2>/dev/null &
done
wait
python - <<'EOF'
from PIL import Image
import glob, re
fs = sorted(glob.glob("v*.png"), key=lambda f: int(re.findall(r"\d+", f)[0]))
cols = 2; rows = (len(fs)+1)//2
sheet = Image.new("RGB", (cols*650, rows*370), "#555")
for k, f in enumerate(fs):
    sheet.paste(Image.open(f).convert("RGB").resize((640, 360)), ((k % cols)*650, (k//cols)*370))
sheet.save("sheet.jpg", quality=85)
print(fs)
EOF
