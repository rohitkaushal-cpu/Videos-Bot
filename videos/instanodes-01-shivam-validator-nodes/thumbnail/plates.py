"""YouTube thumbnail photo plates (room + grade + sharp Shivam, no type). 1280x720 at 2x = 2560x1440.
    python -I -X utf8 plates.py   -> plate_v1.png .. plate_v4.png
Type, logos and the UI card go on top in thumbs.html (render.py)."""
import numpy as np
from PIL import Image, ImageFilter, ImageChops

S = 2                                   # render at 2x
W, H = 1280 * S, 720 * S


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def place(img, s, face_src, face_canvas):
    """scale img by s (in 1x canvas units) and put face_src at face_canvas"""
    s2 = s * S
    L = img.resize((round(img.width * s2), round(img.height * s2)), Image.LANCZOS)
    c = Image.new(L.mode, (W, H), (0, 0, 0, 0) if L.mode == "RGBA" else (0, 0, 0))
    c.paste(L, (round(face_canvas[0] * S - face_src[0] * s2), round(face_canvas[1] * S - face_src[1] * s2)))
    return c


def plate(name, src, cut, s, face_src, face_canvas, room_dark=.78, wash="#03224A", wash_amt=.25, blur=5,
          fade=None, light=False):
    room = place(src, s, face_src, face_canvas)
    alpha = place(cut, s, face_src, face_canvas).getchannel("A")
    # soft, slightly desaturated room (shallow depth of field), washed toward the brand ground
    b = np.asarray(room.filter(ImageFilter.GaussianBlur(blur * S)), np.float32)
    g = b.mean(2, keepdims=True)
    b = (g * .3 + b * .7) * room_dark
    lum = b.mean(2, keepdims=True) / 255
    if light:
        b = b * (1 - wash_amt) + hexc(wash) * wash_amt
    else:
        b = b * (1 - wash_amt * (1 - lum)) + hexc(wash) * wash_amt * (1 - lum)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # gentle top and bottom falloff
    v = np.clip(1 - np.maximum(0, (yy / H - .78) / .22) * .35 - np.maximum(0, (.12 - yy / H) / .12) * .2, 0, 1)
    if not light:
        b *= v[..., None]
    if fade:                                         # darken toward the type side: (x0, x1, colour, max)
        x0, x1, col, mx = fade
        t = np.clip((xx / S - x0) / (x1 - x0), 0, 1)[..., None] ** 1.3 * mx
        b = b * (1 - t) + hexc(col) * t
    out = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert("RGBA")
    # key light behind the head for separation
    fx, fy = face_canvas[0] * S, (face_canvas[1] - 20) * S
    d = np.sqrt((xx - fx) ** 2 + (yy - fy) ** 2) / (360 * S)
    kl = (np.clip(1 - d, 0, 1) ** 2 * (60 if not light else 30)).astype(np.uint8)
    k = Image.new("RGBA", (W, H), (120, 150, 210, 0) if not light else (255, 255, 255, 0)); k.putalpha(Image.fromarray(kl))
    out.alpha_composite(k)
    # the sharp subject: the same pixels, ungraded room removed
    p = np.asarray(room, np.float32)
    p = (p - 118) * 1.06 + 122
    d2 = np.sqrt((xx - fx) ** 2 + (yy - fy - 40 * S) ** 2) / (300 * S)
    p *= (1 + np.clip(1 - d2, 0, 1) ** 2 * .08)[..., None]
    person = Image.fromarray(p.clip(0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2)).convert("RGBA")
    person.putalpha(alpha)
    if not light:                                   # thin cool rim
        gr = alpha.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5 * S))
        rim = ImageChops.subtract(gr, alpha).point(lambda q: int(q * .45))
        r = Image.new("RGBA", (W, H), (170, 196, 230, 0)); r.putalpha(rim); out.alpha_composite(r)
    out.alpha_composite(person)
    out.convert("RGB").save(f"plate_{name}.png")
    print(name)


side, side_cut = Image.open("side.png").convert("RGB"), Image.open("side_cut.png")
front, front_cut = Image.open("front4k_src.png").convert("RGB"), Image.open("front4k_cut.png")
SIDE_FACE, FRONT_FACE = (660, 330), (1103, 619)

plate("v1", side, side_cut, .80, SIDE_FACE, (330, 262))
plate("v2", front, front_cut, .80, FRONT_FACE, (340, 290), room_dark=1.0, wash="#F4F3EE", wash_amt=.18, light=True)
plate("v3", side, side_cut, 1.05, SIDE_FACE, (318, 290), room_dark=.72, fade=(470, 900, "#021A3A", .94))
plate("v4", front, front_cut, .80, FRONT_FACE, (300, 300), room_dark=.62, wash="#021A3A", wash_amt=.45,
      fade=(560, 900, "#021A3A", .96))
