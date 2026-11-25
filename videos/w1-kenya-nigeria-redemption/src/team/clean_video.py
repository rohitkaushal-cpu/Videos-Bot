"""W1 web-view clean-up, frame by frame (the team's render is the only source we have).

1. Remove the cyan bullet dot in front of every pill label   (dedot_video.find_dots)
2. Erase the old wordmark top-right (navy on light scenes, white on dark scenes)
3. Place the real Antier logo + "Trust Empowering Intelligence" tagline top-left,
   navy on light scenes / white on dark scenes, following the team spec frames.

Usage:
  python clean_video.py test  <in_dir> <out_dir>
  python clean_video.py video <in.mp4> <out.mp4> <ffmpeg>
"""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dedot_video import find_dots, paint, W, H
from capsules import redraw_pills, caption_box
import capsules as _caps
CAP_T0, CAP_T1 = 157.0, 168.0

FPS = 30
ENV_T0, ENV_T1 = 184.0, 195.4          # envelope cards scene (lines stop short of the corners)
END_T0, END_T1 = 195.3, 196.0          # crossfade into the rebuilt end card
NAVY = (2, 36, 70)                     # #022446, the logo's own navy

# old wordmark (measured on the stills): x 1526-1765, y 98-156
OX0, OX1, OY0, OY1 = 1514, 1778, 88, 168

# new logo: spec frames put it at x46 y38, 154 px wide on a 1280 frame -> 1920 scale
NEW_W = 231
NEW_X, NEW_Y = 69, 57


def load_logo(name):
    im = Image.open(os.path.join(HERE, name)).convert("RGBA")
    h = round(im.height * NEW_W / im.width)
    im = im.resize((NEW_W, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    return a[..., :3], a[..., 3:] / 255.0


LOGO_NAVY = load_logo("logo_navy.png")
LOGO_WHITE = load_logo("logo_white.png")
LH = LOGO_NAVY[0].shape[0]


def lum(a):
    return 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]


def smooth_fill(p):
    """Fill a patch from its border: blend of vertical and horizontal linear interpolation."""
    h, w, _ = p.shape
    top, bot = p[0:2].mean(0), p[-2:].mean(0)              # (w,3)
    lef, rig = p[:, 0:2].mean(1), p[:, -2:].mean(1)        # (h,3)
    ty = np.linspace(0, 1, h)[:, None, None]
    tx = np.linspace(0, 1, w)[None, :, None]
    v = top[None] * (1 - ty) + bot[None] * ty
    hz = lef[:, None] * (1 - tx) + rig[:, None] * tx
    # weight by distance: near top/bottom trust vertical, near sides trust horizontal
    dy = np.minimum(ty, 1 - ty); dx = np.minimum(tx, 1 - tx)
    wv = 1 / (dy * h + 1); wh = 1 / (dx * w + 1)
    return (v * wv + hz * wh) / (wv + wh)


# reference ink mask of the old wordmark (built on first light frame we meet)
_REF = {}


def old_logo_alpha(a):
    """Return (alpha 0..1 of old logo, is_dark_scene, fill patch)."""
    p = a[OY0:OY1, OX0:OX1].astype(np.float32)
    fill = smooth_fill(p)
    diff = np.abs(p - fill).max(-1)
    border = np.concatenate([p[:3].reshape(-1, 3), p[-3:].reshape(-1, 3),
                             p[:, :3].reshape(-1, 3), p[:, -3:].reshape(-1, 3)])
    textured = border.std(0).max() > 18
    dark = lum(border).mean() < 110
    if "mask" not in _REF:
        return 0.0, dark, fill, textured
    m = _REF["mask"]
    inside, outside = diff[m].mean(), diff[~m].mean()
    full = 150.0 if not dark else 140.0
    alpha = np.clip((inside - outside - 4) / (full - 8), 0, 1) if inside > 2 * outside + 3 else 0.0
    return float(alpha), dark, fill, textured


def build_ref(a):
    p = a[OY0:OY1, OX0:OX1].astype(np.float32)
    _REF["mask"] = np.abs(p - smooth_fill(p)).max(-1) > 40


def erase_old(a, fill, textured):
    p = a[OY0:OY1, OX0:OX1].astype(np.float32)
    if textured:
        # dark wave scenes: borrow texture from the strip just left of the logo
        w = OX1 - OX0
        src = a[OY0:OY1, OX0 - w:OX0].astype(np.float32)
        fill = src - smooth_fill(src) + fill            # keep local brightness, add texture
    # feather the edge of the patch so no seam shows
    h, w, _ = p.shape
    fy = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / 4.0, 0, 1)[:, None]
    fx = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 4.0, 0, 1)[None, :]
    k = (fy * fx)[..., None]
    a[OY0:OY1, OX0:OX1] = np.clip(p * (1 - k) + fill * k, 0, 255).astype(np.uint8)


def place_new(a, alpha, dark):
    rgb, al = LOGO_WHITE if dark else LOGO_NAVY
    reg = a[NEW_Y:NEW_Y + LH, NEW_X:NEW_X + NEW_W].astype(np.float32)
    k = al * alpha
    a[NEW_Y:NEW_Y + LH, NEW_X:NEW_X + NEW_W] = np.clip(reg * (1 - k) + rgb * k, 0, 255).astype(np.uint8)


# ---------- envelope V-lines: extend each line to the card edge ----------
def fix_env_lines(a):
    ai = a.astype(np.int16)
    R, G, B = ai[..., 0], ai[..., 1], ai[..., 2]
    m = (B > 150) & (R < 120) & (G > 130) & (B - R > 60)
    y0 = 150
    lbl, n = ndimage.label(m[y0:800])
    out = 0
    for i, sl in enumerate(ndimage.find_objects(lbl), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w < 150 or not (0.2 < h / w < 0.55):
            continue
        yy, xx = np.where(lbl[sl] == i)
        if len(xx) < 3 * w:
            continue
        pts = np.stack([xx + sl[1].start, yy + sl[0].start + y0], 1).astype(np.float32)
        c = pts.mean(0); _, _, vt = np.linalg.svd(pts - c, full_matrices=False); u = vt[0]
        t = (pts - c) @ u
        ends = [c + u * t.min(), c + u * t.max()]
        top, other = (ends[0], ends[1]) if ends[0][1] < ends[1][1] else (ends[1], ends[0])
        d = (top - other); d /= np.linalg.norm(d)
        thick = len(xx) / np.linalg.norm(ends[1] - ends[0])
        if not (2.0 <= thick <= 6.0):          # only the thin envelope lines
            continue
        col = np.median(ai[lbl == i] if False else a[y0:800][lbl == i], axis=0)
        ry, rx = int(round(top[1] + d[1] * 6)), int(round(top[0] + d[0] * 6))
        if not (0 <= rx < W and 0 <= ry < H):
            continue
        ref = a[ry, rx].astype(int)
        L = None
        for k in range(6, 95):
            x, y = int(round(top[0] + d[0] * k)), int(round(top[1] + d[1] * k))
            if not (0 <= x < W and 0 <= y < H):
                break
            if np.abs(a[y, x].astype(int) - ref).max() > 22:
                L = k - 2
                break
        if L is None or L < 4:
            continue
        end = top + d * L
        draw_aa_line(a, top - d * 1.0, end, thick, col)
        out += 1
    return out


def draw_aa_line(a, p0, p1, thick, col):
    x0, x1 = max(0, int(min(p0[0], p1[0]) - thick - 2)), min(W, int(max(p0[0], p1[0]) + thick + 2))
    y0, y1 = max(0, int(min(p0[1], p1[1]) - thick - 2)), min(H, int(max(p0[1], p1[1]) + thick + 2))
    if x1 <= x0 or y1 <= y0:
        return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    v = p1 - p0; ln = np.linalg.norm(v); v = v / ln
    px, py = xs - p0[0], ys - p0[1]
    t = np.clip(px * v[0] + py * v[1], 0, ln)
    dist = np.hypot(px - t * v[0], py - t * v[1])
    k = np.clip(thick / 2 + 0.5 - dist, 0, 1)[..., None]
    reg = a[y0:y1, x0:x1].astype(np.float32)
    a[y0:y1, x0:x1] = np.clip(reg * (1 - k) + np.array(col, np.float32) * k, 0, 255).astype(np.uint8)


# ---------- end card: logo + tagline + antier.com only ----------
_CARD = {}


def build_card():
    src = np.asarray(Image.open(os.path.join(HERE, "endcard_src.png")).convert("RGB")).astype(np.float32)
    L = lum(src)
    ink = L < 235                                            # logo + every line of text
    ink = ndimage.binary_dilation(ink, iterations=10)
    valid = (~ink).astype(np.float32)
    sig = 45
    num = np.stack([ndimage.gaussian_filter(src[..., c] * valid, sig) for c in range(3)], -1)
    den = ndimage.gaussian_filter(valid, sig)[..., None]
    bg = np.where(ink[..., None], num / np.maximum(den, 1e-3), src)
    bg = ndimage.gaussian_filter(bg, (2, 2, 0))
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
    logo = Image.open(os.path.join(HERE, "logo_navy.png")).convert("RGBA")
    lw = 640; lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    font = ImageFont.truetype(os.path.join(HERE, "..", "..", "..", "..", "brand", "fonts", "Figtree-Variable.ttf"), 46)
    try:
        font.set_variation_by_axes([600])
    except Exception:
        pass
    txt = "antier.com"
    d = ImageDraw.Draw(img)
    tb = d.textbbox((0, 0), txt, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    gap = 56
    total = lh + gap + th
    ly = (H - total) // 2
    img.paste(logo, ((W - lw) // 2, ly), logo)
    d.text(((W - tw) // 2 - tb[0], ly + lh + gap - tb[1]), txt, font=font, fill=NAVY)
    _CARD["img"] = np.asarray(img).astype(np.float32)


def end_card(a, t):
    if "img" not in _CARD:
        build_card()
    w = np.clip((t - END_T0) / (END_T1 - END_T0), 0, 1)
    w = w * w * (3 - 2 * w)
    return np.clip(a.astype(np.float32) * (1 - w) + _CARD["img"] * w, 0, 255).astype(np.uint8)


# ---------- Nigeria: real flag (green-white-green) instead of the diamond pattern ----------
NG_GREEN = np.array([0, 135, 81], np.float32)     # #008751
NG_WHITE = np.array([255, 255, 255], np.float32)


def nigeria_flag(a):
    ai = a.astype(np.int16)
    R, G, B = ai[..., 0], ai[..., 1], ai[..., 2]
    g = ((R < 80) & (G > 115) & (B > 50) & (B < 135) & (G - B > 35)) |         ((R < 40) & (G >= 70) & (G <= 112) & (B >= 38) & (B <= 75) & (G - R > 50) & (G - B > 20))
    if g.sum() < 300:
        return 0
    c = ndimage.binary_closing(g, iterations=4)
    c = ndimage.binary_fill_holes(c)
    lbl, n = ndimage.label(c)
    objs = ndimage.find_objects(lbl)
    boxes = []
    for i, sl in enumerate(objs, 1):
        area = int((lbl[sl] == i).sum())
        if area < 250:
            continue
        boxes.append([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, [i]])
    # merge regions that touch / sit inside each other (pattern split by a coin, dome split by a line)
    merged = True
    while merged:
        merged = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                A, Bx = boxes[i], boxes[j]
                if A[0] - 20 <= Bx[2] and Bx[0] - 20 <= A[2] and A[1] - 20 <= Bx[3] and Bx[1] - 20 <= A[3]:
                    boxes[i] = [min(A[0], Bx[0]), min(A[1], Bx[1]), max(A[2], Bx[2]), max(A[3], Bx[3]), A[4] + Bx[4]]
                    boxes.pop(j); merged = True; break
            if merged:
                break
    done = 0
    navy_full = (ai[..., 2] > ai[..., 1] + 8) & (ai.max(-1) < 150)
    protect = ndimage.binary_fill_holes(ndimage.binary_dilation(navy_full, iterations=2))
    for x0, y0, x1, y1, ids in boxes:
        w = x1 - x0
        if w < 18 or (y1 - y0) < 10:
            continue
        if w > 170 or (y1 - y0) > 120:      # only the small flag icons get the real flag; big areas keep the pattern
            continue
        core = np.isin(lbl[y0:y1, x0:x1], ids)
        px = ai[y0:y1, x0:x1][core]
        wht = ((px[:, 0] > 190) & (px[:, 1] > 190) & (px[:, 2] > 190)).mean()
        if wht < 0.08:                      # solid green shape, not the diamond pattern
            continue
        gsub = g[y0:y1, x0:x1]
        light = ai[y0:y1, x0:x1].min(-1) > 225
        hull = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(gsub, 14), iterations=12))[14:-14, 14:-14]
        if hull.mean() > 0.9:               # rectangle: fill it edge to edge, keep the rounded corners
            hh, ww = gsub.shape
            m = np.ones((hh, ww), bool)
            r = 14
            yy, xx = np.mgrid[0:hh, 0:ww]
            for cy, cx in ((0, 0), (0, ww - 1), (hh - 1, 0), (hh - 1, ww - 1)):
                cy0, cx0 = min(max(cy, r), hh - 1 - r), min(max(cx, r), ww - 1 - r)
                corner_pat = (gsub | light)[max(0, cy - 2):cy + 3, max(0, cx - 2):cx + 3].mean() > 0.5
                if not corner_pat:
                    zone = (np.abs(yy - cy) < r) & (np.abs(xx - cx) < r)
                    m &= ~(zone & (np.hypot(yy - cy0, xx - cx0) > r))
        else:                               # round shape (circle, dome): follow the curve
            pad = 20
            gp = np.pad(ndimage.binary_dilation(gsub, iterations=4), pad, mode="edge")
            sh = ndimage.binary_fill_holes(ndimage.binary_closing(gp, iterations=12))
            sh = ndimage.gaussian_filter(sh.astype(np.float32), 4) > 0.5
            m = sh[pad:-pad, pad:-pad]
        m &= ~protect[y0:y1, x0:x1]
        sub = m.astype(np.float32)
        k = ndimage.gaussian_filter(sub, 0.7)[..., None]
        xs = np.arange(w)
        stripe = np.where((xs >= w / 3) & (xs < 2 * w / 3), 1, 0)[None, :, None]
        flag = np.where(stripe == 1, NG_WHITE, NG_GREEN)
        reg = a[y0:y1, x0:x1].astype(np.float32)
        a[y0:y1, x0:x1] = np.clip(reg * (1 - k) + flag * k, 0, 255).astype(np.uint8)
        done += 1
    return done


# ---------- move the top-left pill ("A reading of both texts") clear of the logo ----------
PILL_T0, PILL_T1 = 156.4, 163.2
PX0, PX1, PY0, PY1, PDY = 20, 820, 88, 214, 80


def move_pill(a):
    Lr = lum(a[PY1:PY1 + 50, 100:800].astype(np.float32))
    if (Lr < 120).sum() > 40:            # other text right below: leave the frame alone
        return False
    src = a[PY0:PY1, PX0:PX1].astype(np.float32)
    if (lum(src) < 120).sum() < 300:      # no pill text in the box
        return False
    u0, u1 = PY0, PY1 + PDY
    whole = a[u0:u1, PX0:PX1].astype(np.float32)
    bg = smooth_fill(whole)
    h, w = src.shape[:2]
    fy = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / 8.0, 0, 1)[:, None]
    fx = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 8.0, 0, 1)[None, :]
    k = (fy * fx)[..., None]
    out = bg.copy()
    out[PDY:PDY + h] = src * k + bg[PDY:PDY + h] * (1 - k)
    # keep the outer edge of the union box identical to the frame
    H2, W2 = out.shape[:2]
    ey = np.clip(np.minimum(np.arange(H2), np.arange(H2)[::-1]) / 4.0, 0, 1)[:, None]
    ex = np.clip(np.minimum(np.arange(W2), np.arange(W2)[::-1]) / 4.0, 0, 1)[None, :]
    e = (ey * ex)[..., None]
    a[u0:u1, PX0:PX1] = np.clip(out * e + whole * (1 - e), 0, 255).astype(np.uint8)
    return True


# ---------- pills: after the dot is gone, shrink the label a little and centre it ----------
PILL_SCALE = 0.88


def _same(px, fill, tol=18):
    return np.abs(px.astype(np.int16) - fill.astype(np.int16)).max(-1) < tol


def centre_pill(a, box):
    y0, y1, x0, x1, fill, _ = box
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    # pill height from the column through the (removed) dot
    col = a[:, cx]
    top = cy
    while top > 0 and _same(col[top - 1], fill):
        top -= 1
    bot = cy
    while bot < H - 1 and _same(col[bot + 1], fill):
        bot += 1
    h = bot - top + 1
    if not (22 <= h <= 130):
        return False
    # the pill = connected fill-coloured region around the dot, inside a local window
    wy0, wy1 = max(0, top - 12), min(H, bot + 13)
    wx0, wx1 = max(0, cx - 3 * h), min(W, cx + 1500)
    win = a[wy0:wy1, wx0:wx1]
    same = _same(win, fill, 22)
    lbl, _ = ndimage.label(same)
    k = lbl[cy - wy0, cx - wx0]
    if k == 0:
        return False
    comp = lbl == k
    ys, xs = np.where(comp)
    if ys.min() <= 0 or ys.max() >= comp.shape[0] - 1:       # leaked into the background
        return False
    if xs.max() >= comp.shape[1] - 1 or xs.min() <= 0:
        return False
    body = ndimage.binary_fill_holes(comp)
    text = body & ~comp
    text = ndimage.binary_opening(text, iterations=0) if False else text
    tys, txs = np.where(text)
    if len(txs) < 30:
        return False
    pl, pr = xs.min(), xs.max()
    # one label size for the whole video: measure stroke thickness (all labels share one bold weight)
    d = np.abs(win.astype(np.int16) - fill.astype(np.int16)).max(-1) / (np.abs(255 - 2 * fill.astype(int)).max() + 1e-3)
    ink = (d > 0.5) & ndimage.binary_erosion(body, iterations=2)
    dt = ndimage.distance_transform_edt(ink)
    ridge = (dt >= ndimage.maximum_filter(dt, size=3)) & (dt > 1)
    sw = 2 * float(np.median(dt[ridge])) if ridge.any() else 8.0
    if sw >= 9.2:
        scale = PILL_SCALE * 8.0 / 10.0      # the larger labels (CBN, Class 2, CBK approval, dates)
    elif sw <= 7.4:
        scale = 1.0                          # already small (faded inactive pills)
    else:
        scale = PILL_SCALE
    tl, tr = txs.min(), txs.max() + 1
    ty0, ty1 = tys.min(), tys.max() + 1
    crop = Image.fromarray(win[ty0:ty1, tl:tr].copy())
    nw, nh = max(1, round(crop.width * scale)), max(1, round(crop.height * scale))
    small = np.asarray(crop.resize((nw, nh), Image.LANCZOS)).astype(np.float32)
    inside = ndimage.binary_erosion(body, iterations=2)
    # clear the old label (only inside the pill), then place the smaller label at the pill centre
    win[inside & ndimage.binary_dilation(text, iterations=2)] = fill
    pcx = (pl + pr) // 2
    tcy = (ty0 + ty1) // 2
    nx0, ny0 = pcx - nw // 2, tcy - nh // 2
    if nx0 < 0 or ny0 < 0 or nx0 + nw > win.shape[1] or ny0 + nh > win.shape[0]:
        return False
    m = inside[ny0:ny0 + nh, nx0:nx0 + nw][..., None]
    reg = win[ny0:ny0 + nh, nx0:nx0 + nw].astype(np.float32)
    win[ny0:ny0 + nh, nx0:nx0 + nw] = np.where(m, small, reg).astype(np.uint8)
    a[wy0:wy1, wx0:wx1] = win
    return True


# ---------- "Intermediary" card: left-align the word with the flag above it ----------
INT_T0, INT_T1 = 65.5, 74.0


def align_card_word(a):
    reg = a[300:700, 250:1100].astype(np.int16)
    R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
    red = (R > 150) & (G < 60) & (B < 60)
    if red.sum() < 200:
        return False
    ys, xs = np.where(red)
    fl, fb = xs.min() - 2 + 250, ys.max() + 300
    y0, y1 = fb + 25, min(H, fb + 160)
    dark = a[y0:y1, fl - 40:fl + 700].max(-1) < 80          # navy text only (border/connector are teal)
    if dark.sum() < 300:
        return False
    tys, txs = np.where(dark)
    tl, tr = txs.min() + fl - 40, txs.max() + fl - 40 + 1
    ty0, ty1 = tys.min() + y0 - 3, tys.max() + y0 + 4
    shift = fl - tl
    if abs(shift) < 6:
        return False
    word = a[ty0:ty1, tl - 3:tr + 3].copy()
    bgc = np.median(np.concatenate([a[ty0 - 4, tl - 3:tr + 3], a[ty1 + 3, tl - 3:tr + 3]]), axis=0).astype(np.uint8)
    a[ty0:ty1, tl - 3:tr + 3] = bgc
    a[ty0:ty1, tl - 3 + shift:tr + 3 + shift] = word
    return True


# ---------- trust-accounts scene: give the flag icon room below the logo ----------
TF_T0, TF_T1 = 103.5, 119.5
TF_DY = 60


def move_tl_flag(a):
    x0, x1, y0, y1 = 20, 420, 100, 330
    reg = a[y0:y1, x0:x1].astype(np.int16)
    sat = reg.max(-1) - reg.min(-1)
    L = lum(reg.astype(np.float32))
    ink = (sat > 90) | (L < 50)
    red = (reg[..., 0] > 150) & (reg[..., 1] < 60) & (reg[..., 2] < 60)
    if red.sum() < 150:
        return False
    lbl, _ = ndimage.label(ndimage.binary_dilation(ink, iterations=3))
    k = np.bincount(lbl[red]).argmax()
    ys, xs = np.where(lbl == k)
    fy0, fy1, fx0, fx1 = ys.min() + y0 - 6, ys.max() + y0 + 8, xs.min() + x0 - 6, xs.max() + x0 + 7
    if fy1 + TF_DY > H or (fx1 - fx0) > 220:
        return False
    patch = a[fy0:fy1, fx0:fx1].copy()
    ring = np.concatenate([a[fy0 - 4, fx0:fx1], a[fy1 + 3, fx0:fx1], a[fy0:fy1, fx0 - 4], a[fy0:fy1, fx1 + 3]])
    bgc = np.median(ring, axis=0).astype(np.uint8)
    a[fy0:fy1, fx0:fx1] = bgc
    a[fy0 + TF_DY:fy1 + TF_DY, fx0:fx1] = patch
    return True


def process(a, t=None):
    _caps.FRAME[0] = None if t is None else int(round(t * FPS))
    if t is not None and t >= END_T0:
        return end_card(a, t), 0, 0.0
    boxes = find_dots(a)
    a = paint(a, boxes)
    redraw_pills(a, boxes)
    nigeria_flag(a)
    if t is not None and PILL_T0 <= t <= PILL_T1:
        move_pill(a)
    alpha, dark, fill, textured = old_logo_alpha(a)
    if alpha > 0.02:
        erase_old(a, fill, textured)
        place_new(a, alpha, dark)
    if t is None or ENV_T0 <= t <= ENV_T1:
        fix_env_lines(a)
    if t is not None and INT_T0 <= t <= INT_T1:
        align_card_word(a)
    if t is not None and CAP_T0 <= t <= CAP_T1:
        caption_box(a)
    if t is not None and TF_T0 <= t <= TF_T1:
        move_tl_flag(a)
    return a, len(boxes), alpha


def _init_ref(src_frame):
    build_ref(src_frame)


STILL_T = [1.40,5.98,8.68,10.22,12.62,17.05,19.78,21.88,26.68,29.98,31.68,35.72,41.05,43.78,46.05,47.82,49.95,52.82,
           54.45,57.25,65.05,71.35,73.62,76.15,78.48,79.75,82.25,85.15,88.15,91.68,95.98,99.92,102.55,109.28,113.35,
           119.95,121.75,125.05,131.65,133.68,139.45,141.95,144.08,145.48,146.95,156.68,161.45,165.22,167.48,183.35,
           185.82,188.22,190.22,193.25,195.05,204.35]


def test(in_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    fs = sorted(f for f in os.listdir(in_dir) if f.endswith(".jpg"))
    _init_ref(np.asarray(Image.open(os.path.join(in_dir, fs[42])).convert("RGB")).copy())
    for f in fs:
        a = np.asarray(Image.open(os.path.join(in_dir, f)).convert("RGB")).copy()
        t = STILL_T[int(f[:2]) - 1]
        a, n, al = process(a, t)
        print(f[:2], "dots", n, "logo", round(al, 2))
        Image.fromarray(a).save(os.path.join(out_dir, f), quality=92)


def video(src, dst, ff, ref_jpg, f0=0, f1=10 ** 9):
    """Process frames [f0, f1) into a video-only file (audio is added when the parts are joined)."""
    _init_ref(np.asarray(Image.open(ref_jpg).convert("RGB")).copy())
    dec = subprocess.Popen([ff, "-v", "error", "-i", src, "-vf", f"select='between(n\,{f0}\,{f1 - 1})'",
                            "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", "30", "-i", "-", "-an",
                            "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", dst],
                           stdin=subprocess.PIPE)
    n = f0
    fs = W * H * 3
    while True:
        buf = dec.stdout.read(fs)
        if len(buf) < fs:
            break
        a, _, _ = process(np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(), n / FPS)
        enc.stdin.write(a.tobytes())
        n += 1
        if n % 300 == 0:
            print(f"frame {n}", flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"done: frames {f0}-{n}")


if __name__ == "__main__":
    if sys.argv[1] == "test":
        test(sys.argv[2], sys.argv[3])
    else:
        video(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7]))
