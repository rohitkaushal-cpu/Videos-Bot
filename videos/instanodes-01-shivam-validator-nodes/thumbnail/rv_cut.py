import numpy as np
from PIL import Image, ImageFilter
from rembg import remove, new_session
sess = new_session("isnet-general-use")

def cut(src, out):
    im = Image.open(src).convert("RGB")
    r = remove(im, session=sess, alpha_matting=True,
               alpha_matting_foreground_threshold=250,
               alpha_matting_background_threshold=20,
               alpha_matting_erode_size=8)
    a = np.asarray(r.getchannel("A"), np.float32)
    # kill the pale low-alpha halo tail, then erode 1px
    a = np.clip((a - 110) * 255.0 / 120.0, 0, 255)
    al = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    r.putalpha(al)
    r.save(out)
    # measure head box from alpha
    m = np.asarray(al) > 40
    ys, xs = np.where(m)
    top = ys.min()
    band = ys < top + (ys.max()-ys.min())*0.22   # top 22% = head
    hx = int(xs[band].mean()); 
    print(f"{out}: size={im.size} alpha_bbox x[{xs.min()},{xs.max()}] y[{ys.min()},{ys.max()}] headtop_y={top} headcenter_x={hx}")

cut("rv_src_a.png","rv_cut_a.png")
cut("rv_src_b.png","rv_cut_b.png")
