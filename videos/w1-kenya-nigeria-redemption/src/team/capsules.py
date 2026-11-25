"""Redraw every capsule (pill label) to one spec: same height, padding, radius and label size.

The team's render draws each capsule to fit its own text, so sizes and padding differ
from slide to slide. Here each capsule is erased (background filled back in from its
surroundings) and drawn again around its label at the standard size.

Alignment is kept: capsules that shared a left edge keep sharing it, same for right
edges; every other capsule stays centred where it was. On textured backgrounds (the
dark dot-wave scenes) the capsule is kept and only the label is re-set.
"""
import numpy as np
from PIL import Image
from scipy import ndimage

W, H = 1920, 1080
CAP_H = 88          # box height
CAP_PADX = 30       # left / right padding
BOX_R = 4           # corner radius
ALIGN_TOL = 30
PILL_SCALE = 0.88   # standard label size relative to the team's usual label


def _same(px, fill, tol=18):
    return np.abs(px.astype(np.int16) - fill.astype(np.int16)).max(-1) < tol


def _lum(c):
    c = np.asarray(c, np.float32)
    return 0.3 * c[..., 0] + 0.59 * c[..., 1] + 0.11 * c[..., 2]


def pill_info(a, box):
    y0, y1, x0, x1, fill, _ = box
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    col = a[:, cx]
    top = cy
    while top > 0 and _same(col[top - 1], fill):
        top -= 1
    bot = cy
    while bot < H - 1 and _same(col[bot + 1], fill):
        bot += 1
    h = bot - top + 1
    if not (22 <= h <= 130):
        return None
    wy0, wy1 = max(0, top - 30), min(H, bot + 40)
    wx0, wx1 = max(0, cx - 3 * h), min(W, cx + 1500)
    win = a[wy0:wy1, wx0:wx1]
    comp = None
    for tol in (22, 12, 7):                           # stricter match when the capsule is close to the background
        lbl, _ = ndimage.label(_same(win, fill, tol))
        k = lbl[cy - wy0, cx - wx0]
        if k == 0:
            return None
        c = lbl == k
        ys, xs = np.where(c)
        leaked = (ys.min() <= 0 or ys.max() >= c.shape[0] - 1 or xs.min() <= 0 or xs.max() >= c.shape[1] - 1
                  or xs.max() - xs.min() > 1000 or ys.max() - ys.min() > 130)
        if not leaked:
            comp = c
            break
    if comp is None:
        return None
    body = ndimage.binary_fill_holes(comp)
    text = body & ~comp
    if text.sum() < 30:
        return None
    # capsule ends are a slightly different shade: grow within the capsule's rows with a looser match
    band = np.zeros_like(comp)
    band[max(0, ys.min() - 3):ys.max() + 4] = True
    loose, _ = ndimage.label(_same(win, fill, 70) & band)
    ids = np.unique(loose[comp]); ids = ids[ids > 0]
    grown = ndimage.binary_fill_holes(np.isin(loose, ids) | body)
    gy, gx = np.where(grown)
    if gx.max() - gx.min() <= 1.3 * (xs.max() - xs.min()) and gx.min() > 0 and gx.max() < comp.shape[1] - 1:
        body = grown
        ys, xs = gy, gx
    # label size group from stroke thickness (all labels use one bold weight)
    draw = np.abs(win.astype(np.int16) - fill.astype(np.int16)).max(-1).astype(np.float32)
    inner = ndimage.binary_erosion(body, iterations=2)
    peak = np.percentile(draw[inner], 99.5) if inner.any() else 1.0
    d = draw / max(peak, 1.0)                          # relative to this label's own contrast (fades keep their size)
    ink = (d > 0.5) & inner
    dt = ndimage.distance_transform_edt(ink)
    ridge = (dt >= ndimage.maximum_filter(dt, size=3)) & (dt > 1)
    sw = 2 * float(np.median(dt[ridge])) if ridge.any() else 8.0
    scale = PILL_SCALE * 8.0 / 10.0 if sw >= 9.2 else (1.0 if sw <= 7.4 else PILL_SCALE)
    tys, txs = np.where(text)
    ringm = ndimage.binary_dilation(body, iterations=12) & ~ndimage.binary_dilation(body, iterations=5)
    bgc = np.median(win[ringm], axis=0) if ringm.any() else fill
    contrast = float(abs(_lum(fill) - _lum(bgc)) + np.abs(fill.astype(np.float32) - bgc).max())
    return dict(win=(wy0, wy1, wx0, wx1), body=body, text=text, fill=fill, scale=scale, contrast=contrast,
                lw=int(txs.max() - txs.min() + 1),
                pl=wx0 + xs.min(), pr=wx0 + xs.max(), pt=wy0 + ys.min(), pb=wy0 + ys.max(),
                tbox=(wy0 + tys.min(), wy0 + tys.max() + 1, wx0 + txs.min(), wx0 + txs.max() + 1))


import os
_HERE = os.path.dirname(os.path.abspath(__file__))
_TPL = {}
FLAG_H, FLAG_GAP = 30, 12


def _flag(name):
    key = "flag_" + name
    if key not in _TPL:
        im = Image.open(os.path.join(_HERE, "..", "assets", name + "_flag.png")).convert("RGB")
        w = round(im.width * FLAG_H / im.height)
        _TPL[key] = np.asarray(im.resize((w, FLAG_H), Image.LANCZOS)).astype(np.float32)
    return _TPL[key]


def _ink_sig(lab, fill):
    """Shape signature of a label: ink mask resized to 24 x 120."""
    d = np.abs(lab - np.asarray(fill, np.float32)).max(-1)
    m = (d > 60).astype(np.float32)
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((120, 24), Image.BILINEAR)).astype(np.float32) / 255


def which_flag(lab, fill):
    """'kenya' / 'nigeria' when the label reads exactly that word (matched against saved templates)."""
    sig = _ink_sig(lab, fill)
    ar = lab.shape[1] / lab.shape[0]
    best, bname = 0.0, None
    for name in ("kenya", "nigeria"):
        p = os.path.join(_HERE, f"tpl_{name}.npz")
        if not os.path.exists(p):
            continue
        if name not in _TPL:
            z = np.load(p); _TPL[name] = (z["sig"], float(z["ar"]))
        tsig, tar = _TPL[name]
        if abs(ar - tar) / tar > 0.10:
            continue
        a_, b_ = sig - sig.mean(), tsig - tsig.mean()
        ncc = float((a_ * b_).sum() / (np.sqrt((a_ ** 2).sum() * (b_ ** 2).sum()) + 1e-6))
        if ncc > best:
            best, bname = ncc, name
    return bname if best > 0.85 else None


def rrect_alpha(hh, ww, x0, y0, w, h, r):
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    cx = np.clip(xx, x0 + r, x0 + w - r)
    cy = np.clip(yy, y0 + r, y0 + h - r)
    return np.clip(0.5 - (np.hypot(xx - cx, yy - cy) - r), 0, 1)


# ---------- tracking: keep each box steady while it is on screen (no frame-to-frame jitter) ----------
TRACKS = []          # dicts: cx, cy, last, mode, anchor, geom, ext, lsize, flag
FRAME = [None]       # current frame index (set by the caller); None = single stills, no tracking
STICK = 14           # px: geometry changes smaller than this keep the previous box


def _match(i):
    n = FRAME[0]
    if n is None:
        return None
    cx, cy = (i["pl"] + i["pr"]) / 2, (i["pt"] + i["pb"]) / 2
    best, bd = None, 1e9
    for tr in TRACKS:
        if n - tr["last"] > 4:
            continue
        d = abs(tr["cx"] - cx) + abs(tr["cy"] - cy)
        if d < 45 and d < bd:
            best, bd = tr, d
    if best is None:
        best = dict(cx=cx, cy=cy, last=n, mode=None, anchor=None, geom=None, ext=None, lsize=None, flag="?")
        TRACKS.append(best)
    best["cx"], best["cy"], best["last"] = cx, cy, n
    e = (i["pl"], i["pt"], i["pr"], i["pb"])
    best["ext"] = e if best["ext"] is None else (min(best["ext"][0], e[0]), min(best["ext"][1], e[1]),
                                                   max(best["ext"][2], e[2]), max(best["ext"][3], e[3]))
    TRACKS[:] = [t for t in TRACKS if n - t["last"] <= 30]
    return best


WEAK = [None]        # optional hook: info -> True when the capsule is mid-fade (handled by stream.py)
DECIDE = [None]      # optional hook: info -> dict(scale=?, anchor=?) fixed once per label by stream.py
LAST = []            # infos (with decisions) of the last call, for stream.py
RENDERED = []        # centres of capsules drawn in the last call


def redraw_pills(a, boxes):
    infos = [i for i in (pill_info(a, b) for b in boxes) if i is not None]
    if WEAK[0] is not None:
        infos = [i for i in infos if not WEAK[0](i)]
    RENDERED[:] = [((i["pl"] + i["pr"]) / 2, (i["pt"] + i["pb"]) / 2) for i in infos]
    LAST[:] = infos
    for i in infos:
        d = DECIDE[0](i) if DECIDE[0] is not None else None
        if d and d.get("scale"):
            i["scale"] = d["scale"]
        i["fixed_anchor"] = d.get("anchor") if d else None
        i["ref_geom"] = d.get("geom") if d else None
    for i in infos:
        i["track"] = _match(i)
    for i in infos:                                   # take label crops before anything is erased
        ty0, ty1, tl, tr = i["tbox"]
        crop = Image.fromarray(a[max(0, ty0 - 2):ty1 + 2, max(0, tl - 2):tr + 2].copy())
        nw, nh = max(1, round(crop.width * i["scale"])), max(1, round(crop.height * i["scale"]))
        tr = i["track"]
        if tr is not None:
            if tr["lsize"] is not None and abs(tr["lsize"][0] - nw) <= 6 and abs(tr["lsize"][1] - nh) <= 4:
                nw, nh = tr["lsize"]
            tr["lsize"] = (nw, nh)
        i["label"] = np.asarray(crop.resize((nw, nh), Image.LANCZOS)).astype(np.float32)

    for i in infos:                                   # erase old capsules
        wy0, wy1, wx0, wx1 = i["win"]
        body, fill = i["body"], i["fill"].astype(np.float32)
        win = a[wy0:wy1, wx0:wx1].astype(np.float32)
        light = fill.mean() > 128
        tr = i["track"]
        if tr is not None and tr["ext"] is not None:      # everything the old capsule covered while tracked
            body = body.copy()
            ex0, ey0, ex1, ey1 = tr["ext"]
            rx0, rx1 = max(0, ex0 - wx0), min(body.shape[1], ex1 - wx0 + 1)
            ry0, ry1 = max(0, ey0 - wy0), min(body.shape[0], ey1 - wy0 + 1)
            if False:
                body[ry0:ry1, rx0:rx1] = True
        erase = ndimage.binary_dilation(body, iterations=20)
        if light:                                     # soft drop shadow under light capsules
            erase |= ndimage.binary_dilation(np.roll(body, 8, axis=0), iterations=12)
        near = ndimage.binary_dilation(body, iterations=8)
        if light:
            near |= ndimage.binary_dilation(np.roll(body, 8, axis=0), iterations=12)
        ring = ndimage.binary_dilation(near, iterations=10) & ~near     # texture test close to the capsule
        bgpx = win[ring]
        i["light"] = light
        edge = ndimage.binary_dilation(body, iterations=3) & ~body
        ringc = np.median(win[edge], axis=0) if edge.any() else fill
        i["ringc"] = ringc
        i["has_ring"] = (not light) and len(bgpx) > 0 and _lum(ringc) > _lum(fill) + 50 and _lum(ringc) > _lum(bgpx.mean(0)) + 30
        low_contrast = len(bgpx) > 0 and abs(_lum(fill) - _lum(bgpx.mean(0))) < 30
        want_cover = len(bgpx) == 0 or (bgpx.std(0).max() > 28 and _lum(bgpx.mean(0)) < 70) or low_contrast
        if tr is not None:
            if tr["mode"] is None:
                tr["mode"] = "cover" if want_cover else "redraw"
            want_cover = tr["mode"] == "cover"
        if want_cover:
            i["mode"] = "cover"
            if low_contrast:
                i["pl"] -= 6; i["pr"] += 6; i["pt"] -= 6; i["pb"] += 6                       # textured background: the new box covers the old capsule
            continue
        i["mode"] = "redraw"
        # fill the erased area column by column: blend between the pixels just above and just below it
        bg = win.copy()
        hh = win.shape[0]
        cols = np.where(erase.any(0))[0]
        for x in cols:
            ys = np.where(erase[:, x])[0]
            t0, t1 = ys.min(), ys.max()
            a0 = win[max(0, t0 - 4):max(1, t0 - 1), x].mean(0) if t0 >= 2 else None
            a1 = win[min(hh - 1, t1 + 2):min(hh, t1 + 5), x].mean(0) if t1 <= hh - 3 else None
            if a0 is None and a1 is None:
                continue
            a0 = a1 if a0 is None else a0
            a1 = a0 if a1 is None else a1
            tt = np.linspace(0, 1, t1 - t0 + 1)[:, None]
            bg[t0:t1 + 1, x] = a0 * (1 - tt) + a1 * tt
        bg = ndimage.gaussian_filter(bg, (1.5, 6, 0))       # smooth column-to-column noise
        k = np.clip(ndimage.gaussian_filter(erase.astype(np.float32), 7) * 1.6, 0, 1)[..., None]
        a[wy0:wy1, wx0:wx1] = np.clip(win * (1 - k) + bg * k, 0, 255).astype(np.uint8)

    for i in infos:                                   # alignment groups
        i["anchor"] = "c"
        # a coin (navy outline) right before the capsule: keep the box starting next to it
        y_a, y_b = i["pt"], i["pb"]
        side = a[y_a:y_b, max(0, i["pl"] - 70):max(1, i["pl"] - 4)].astype(np.int16)
        if side.size and ((side[..., 2] > side[..., 1] + 8) & (side.max(-1) < 150)).sum() > 60:
            i["anchor"] = "l"
            continue
        for j in infos:
            if j is i:
                continue
            if abs(i["pl"] - j["pl"]) <= ALIGN_TOL:
                i["anchor"] = "l"
            elif abs(i["pr"] - j["pr"]) <= ALIGN_TOL:
                i["anchor"] = "r"
    for i in infos:
        if i.get("fixed_anchor"):
            i["anchor"] = i["fixed_anchor"]
            continue
        tr = i["track"]
        if tr is not None:
            if tr["anchor"] is None or (tr["anchor"] == "c" and i["anchor"] != "c"):
                tr["anchor"] = i["anchor"]
            i["anchor"] = tr["anchor"]

    for i in infos:                                   # draw the box
        lab = i["label"]
        nh, nw = lab.shape[:2]
        fill = i["fill"].astype(np.float32)
        tr = i["track"]
        if tr is not None and tr["flag"] != "?":
            flag = tr["flag"]
        else:
            flag = which_flag(lab, i["fill"])
            if tr is not None:
                tr["flag"] = flag
        fl = _flag(flag) if flag else None
        extra = (fl.shape[1] + FLAG_GAP) if fl is not None else 0
        group = nw + extra
        if i["mode"] == "cover":
            x0c, y0c = i["pl"] - 2, i["pt"] - 2
            cw, ch = max(i["pr"] - i["pl"] + 5, group + 2 * CAP_PADX), i["pb"] - i["pt"] + 5
            if cw > i["pr"] - i["pl"] + 5:
                x0c = (i["pl"] + i["pr"]) // 2 - cw // 2
            gx = x0c + (cw - group) // 2
        else:
            cw, ch = group + 2 * CAP_PADX, CAP_H
            cyp = (i["pt"] + i["pb"]) // 2
            if i["anchor"] == "l":
                x0c = i["pl"]
            elif i["anchor"] == "r":
                x0c = i["pr"] - cw
            else:
                x0c = (i["pl"] + i["pr"]) // 2 - cw // 2
            y0c = cyp - ch // 2
            gx = x0c + CAP_PADX
        if tr is not None:
            g = tr["geom"]
            if g is not None and abs(g[2] - cw) <= STICK and abs(g[3] - ch) <= STICK:
                # keep the size; follow real movement, ignore 1-3 px measurement jitter
                ncx, ncy = x0c + cw / 2, y0c + ch / 2
                ocx, ocy = g[0] + g[2] / 2, g[1] + g[3] / 2
                cxk = ocx if abs(ncx - ocx) <= 3 else ncx
                cyk = ocy if abs(ncy - ocy) <= 3 else ncy
                cw, ch = g[2], g[3]
                x0c, y0c = int(round(cxk - cw / 2)), int(round(cyk - ch / 2))
                gx = x0c + (cw - group) // 2 if i["mode"] == "cover" else x0c + CAP_PADX
            tr["geom"] = (x0c, y0c, cw, ch)
        rg = i.get("ref_geom")
        if rg is not None and i["mode"] == rg[5]:
            rx0, ry0, rcw, rch, rgx, _ = rg
            full_group = rcw - 2 * CAP_PADX if rg[5] != "cover" else None
            if full_group is not None and group < 0.92 * full_group and abs((x0c + cw / 2) - (rx0 + rcw / 2)) < rcw * 0.6:
                x0c, y0c, cw, ch, gx = rx0, ry0, rcw, rch, rgx
        i["geom_out"] = (x0c, y0c, cw, ch, gx, i["mode"])
        X0, Y0 = max(0, x0c - 24), max(0, y0c - 24)
        X1, Y1 = min(W, x0c + cw + 24), min(H, y0c + ch + 30)
        reg = a[Y0:Y1, X0:X1].astype(np.float32)
        hh, ww = reg.shape[:2]
        if i["light"]:
            sh = rrect_alpha(hh, ww, x0c - X0, y0c - Y0 + 5, cw, ch, BOX_R)
            sh = ndimage.gaussian_filter(sh, 7)[..., None] * 0.14
            reg = reg * (1 - sh) + np.array([20, 40, 70], np.float32) * sh
        if i["has_ring"]:
            ra = rrect_alpha(hh, ww, x0c - X0 - 2, y0c - Y0 - 2, cw + 4, ch + 4, BOX_R + 1)[..., None]
            reg = reg * (1 - ra) + i["ringc"] * ra
        al = rrect_alpha(hh, ww, x0c - X0, y0c - Y0, cw, ch, BOX_R)[..., None]
        reg = reg * (1 - al) + fill * al
        lx = gx - X0
        if fl is not None:
            fh, fw = fl.shape[:2]
            fy = y0c - Y0 + (ch - fh) // 2
            if lx >= 1 and fy >= 1 and lx + fw + 1 <= ww and fy + fh + 1 <= hh:
                reg[fy - 1:fy + fh + 1, lx - 1:lx + fw + 1] = np.array([170, 178, 190], np.float32)   # hairline edge
                reg[fy:fy + fh, lx:lx + fw] = fl
            lx += extra
        ly = y0c - Y0 + (ch - nh) // 2
        if lx >= 0 and ly >= 0 and lx + nw <= ww and ly + nh <= hh:
            reg[ly:ly + nh, lx:lx + nw] = lab
        a[Y0:Y1, X0:X1] = np.clip(reg, 0, 255).astype(np.uint8)
    return infos


# ---------- the big frosted caption ("One coin product, two legal routes") ----------
def caption_box(a, scale=0.8):
    y0, y1 = 760, 1075
    band = a[y0:y1].astype(np.int16)
    L = _lum(band)
    sat = band.max(-1) - band.min(-1)
    light = (L > 185) & (sat < 45)
    lbl, n = ndimage.label(light)
    pick = None
    for k, sl in enumerate(ndimage.find_objects(lbl), 1):
        w, h = sl[1].stop - sl[1].start, sl[0].stop - sl[0].start
        if w > 900 and 90 <= h <= 200:
            pick = (k, sl)
            break
    if pick is None:
        return False
    k, sl = pick
    comp = lbl == k
    body = ndimage.binary_fill_holes(comp)
    text = body & ~comp
    if text.sum() < 500:
        return False
    bx0, bx1, by0, by1 = sl[1].start, sl[1].stop, sl[0].start + y0, sl[0].stop + y0
    glass = np.median(a[y0:y1][comp], axis=0).astype(np.float32)
    ty, tx = np.where(text)
    t0, t1, l0, l1 = ty.min() + y0 - 2, ty.max() + y0 + 3, tx.min() - 2, tx.max() + 3
    crop = a[t0:t1, l0:l1].astype(np.float32)
    # unmix the label from the glass colour so it can sit on a clean box
    Lc, Lg = _lum(crop), _lum(glass)
    al = np.clip((Lg - Lc) / max(1.0, Lg - Lc.min()), 0, 1)
    al = np.clip(al * 1.15, 0, 1)
    col = (crop - (1 - al[..., None]) * glass) / np.maximum(al[..., None], 1e-3)
    col = np.clip(col, 0, 255)
    lab = Image.fromarray(np.concatenate([col, al[..., None] * 255], -1).astype(np.uint8), "RGBA")
    nw, nh = round(lab.width * scale), round(lab.height * scale)
    lab = np.asarray(lab.resize((nw, nh), Image.LANCZOS)).astype(np.float32)
    # square-cornered box over the old capsule (fills its rounded ends), frosted tint kept
    X0, Y0, X1, Y1 = bx0 - 4, by0 - 4, bx1 + 4, by1 + 4
    reg = a[Y0:Y1, X0:X1].astype(np.float32)
    hh, ww = reg.shape[:2]
    ra = rrect_alpha(hh, ww, 0, 0, ww, hh, BOX_R)[..., None]
    soft = ndimage.gaussian_filter(reg, (6, 6, 0))
    reg = reg * (1 - ra) + (soft * 0.25 + glass * 0.75) * ra
    # clear the old text area and place the smaller label in the centre
    reg_txt = ndimage.binary_dilation(text[by0 - 4 - y0:by1 + 4 - y0, bx0 - 4:bx1 + 4], iterations=14)
    reg[reg_txt] = glass
    inner = ra[..., 0] > 0.5
    smooth = ndimage.gaussian_filter(reg, (18, 18, 0))
    reg[inner] = smooth[inner] * 0.5 + glass * 0.5          # even frosted fill, no traces of the old letters
    ox, oy = (ww - nw) // 2, (hh - nh) // 2
    la = lab[..., 3:4] / 255
    reg[oy:oy + nh, ox:ox + nw] = reg[oy:oy + nh, ox:ox + nw] * (1 - la) + lab[..., :3] * la
    a[Y0:Y1, X0:X1] = np.clip(reg, 0, 255).astype(np.uint8)
    return True
