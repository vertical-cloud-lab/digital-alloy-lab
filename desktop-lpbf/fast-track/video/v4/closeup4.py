#!/usr/bin/env python3
"""Video v4 (#363): the close-ups of the lasing, and the dose before each layer as #413 runs it.

Drawn in 2D, to scale, from:
- the scan programs in ../../process/out: rung2_single_tracks.npz (FT-0), build_first_coupons_15mm.npz (FT-1, FT-1V)
  and build_t3_three_bars_11mm.npz (FT-1T3), with the RTC timing in their own metadata;
- the melt-pool model in ../../process/meltpool.py, with its calibrated absorptance (process_window.json): width, depth
  and length of the pool for each power and speed (estimates);
- the spot from the same file's optics (1/e2 radius 38 um, a 76 um spot: estimate);
- the dose sequence of PR 418 (#413, control/README.md there): on the Ø40 the hopper doses parked, a 0.11 s pulse, the
  brake, 0.24 s for the heap to choke the 1.5 mm slit, then the stroke with the vibrator off; ~0.09 g, ~1.8 layers'
  worth (issue 388's DEM, estimate). The T3 keeps the moving pulse: 0.15 s, 0.60 g, 2.0 layers' worth (#355's DEM).
- the bed geometry in ../../cad/ft_model.py (Ø40 bore, Ø39.8 plate, 80 x 80 well, overflow slot at x 22-29, hopper
  parks at -31.1 and +35.5; the T3 plate 112 x 51 in a 136 x 91 well, parks -64 and +76.5, overflow at x 58-63).

  python closeup4.py plan                      # clip lengths
  python closeup4.py stills ft1 2 12 30        # stills at those clip times -> $FT_VIDEO/stills/cu-ft1-<t>.png
  python closeup4.py render ft1                # -> $FT_VIDEO/ch/cu-ft1.mp4
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(FT, "process"))
import meltpool as MP  # noqa: E402

OUT = os.environ.get("FT_VIDEO", "/tmp/ft-video4")
FPS = 30
W, H = 1920, 1080
VW = 1440                                     # the view; the panel is the 480 px on the right
WP = W - VW
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_F = {}


def font(sz, bold=False):
    k = (sz, bold)
    if k not in _F:
        _F[k] = ImageFont.truetype(BOLD if bold else FONT, sz)
    return _F[k]


def wrap(d, text, f, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            line = t
        else:
            if line:
                out.append(line)
            line = w
    if line:
        out.append(line)
    return out


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def loglerp(a, b, u):
    return math.exp(lerp(math.log(a), math.log(b), u))


# ------------------------------------------------------------------------------------------------ process numbers
PW = json.load(open(os.path.join(FT, "process", "out", "process_window.json")))
A_ABS = PW["calibration"]["A"]
W0_UM = MP.W0[5.0] * 1e6                       # 1/e2 radius, um
_POOL = {}


def pool(P, v_mm_s, T0):
    k = (round(P, 1), round(v_mm_s, 1), T0)
    if k not in _POOL:
        _POOL[k] = MP.track(MP.ALSI10MG, P, v_mm_s / 1000.0, A_ABS, T0)
    return _POOL[k]


RHO_ALSI = 2.67                                 # mg/mm3
PACK = 0.5                                      # powder packing, the configurations table's basis


# ------------------------------------------------------------------------------------------------ programs
class Program:
    def __init__(self, name, T0):
        d = np.load(os.path.join(FT, "process", "out", name + ".npz"))
        self.name = name
        self.seg = np.cumsum(d["seg_delta_um"].astype(np.int64), axis=0) / 1000.0
        self.kind = d["kind"].astype(int)
        self.part = d["part"].astype(int)
        self.lp = d["layer_ptr"].astype(int)
        self.meta = json.loads(str(d["meta"]))
        self.parts = self.meta["parts"]
        self.psets = self.meta["psets"]
        self.tm = self.meta["timing"]
        self.T0 = T0
        self.nl = len(self.lp) - 1
        self._lay = {}

    def layer(self, li):
        """Times (s) of each mark in layer li: rows of (t0, t1, x0, y0, x1, y1, P, v, W_mm, L_mm, D_um)."""
        if li in self._lay:
            return self._lay[li]
        tm = self.tm
        a, b = self.lp[li], self.lp[li + 1]
        t, prev, rows = 0.0, None, []
        for i in range(a, b):
            x0, y0, x1, y1 = self.seg[i]
            if prev is not None:
                jl = math.hypot(x0 - prev[0], y0 - prev[1])
                if jl > 1e-6:
                    t += jl / tm["v_jump"] + (tm["jump_delay"] if jl > tm["jump_limit"] else tm["jump_delay_min"])
            ps = self.psets[self.parts[self.part[i]]["pset"]]
            con = self.kind[i] == 1
            P = ps["P_contour"] if con else ps["P_hatch"]
            v = ps["v_contour"] if con else ps["v_hatch"]
            pl = pool(P, v, self.T0)
            t += tm["laser_on_delay"]
            L = math.hypot(x1 - x0, y1 - y0)
            rows.append((t, t + L / v, x0, y0, x1, y1, P, v, pl["W_um"] / 1000, pl["L_um"] / 1000, pl["D_um"]))
            t += L / v + tm["laser_off_delay"]
            prev = (x1, y1)
        arr = np.array(rows, dtype=float)
        self._lay[li] = (arr, t)
        return self._lay[li]

    def beam(self, li, tau):
        """(x, y, on, row index) at program time tau in layer li."""
        arr, T = self.layer(li)
        i = int(np.searchsorted(arr[:, 0], tau, side="right")) - 1
        if i < 0:
            return arr[0, 2], arr[0, 3], False, -1
        t0, t1, x0, y0, x1, y1 = arr[i, :6]
        if tau <= t1:
            u = (tau - t0) / max(t1 - t0, 1e-12)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, True, i
        if i + 1 < len(arr):
            n0 = arr[i + 1, 0]
            u = min(max((tau - t1) / max(n0 - t1, 1e-12), 0), 1)
            return x1 + (arr[i + 1, 2] - x1) * u, y1 + (arr[i + 1, 3] - y1) * u, False, i
        return x1, y1, False, i


# ------------------------------------------------------------------------------------------------ beds
BEDS = {
    "d40": dict(well=(-40.0, 40.0, -40.0, 40.0), bore=20.0, plate=19.9, ovf=(22.0, 29.0, -11.0, 11.0),
                hop=(20.0, 46.0), parks=(-31.1, 35.5), hx_rest=35.5, cy=0.0,
                sec=(-52.0, 52.0)),
    "t3": dict(well=(-68.0, 68.0, 8.5 - 45.5, 8.5 + 45.5), rect=(-56.0, 56.0, 8.5 - 25.5, 8.5 + 25.5), rr=4.9,
               ovf=(58.0, 63.0, 8.5 - 14.25, 8.5 + 14.25), hop=(30.0, 57.0), parks=(-64.0, 76.5), hx_rest=76.5,
               cy=8.5, sec=(-80.0, 92.0)),
}


# ------------------------------------------------------------------------------------------------ textures
POWDER = np.array([182, 178, 170], float)
METAL = np.array([206, 211, 217], float)
METAL_EDGE = (150, 156, 163)
HOT = [(0.0, (255, 250, 226)), (0.12, (255, 214, 120)), (0.3, (255, 150, 50)), (0.55, (205, 80, 34)),
       (0.8, (150, 96, 80)), (1.0, (206, 211, 217))]


def hot(u):
    u = min(max(u, 0.0), 1.0)
    for (a, ca), (b, cb) in zip(HOT, HOT[1:]):
        if u <= b:
            f = (u - a) / (b - a)
            return tuple(int(ca[j] + (cb[j] - ca[j]) * f) for j in range(3))
    return HOT[-1][1]


class Textures:
    """World-anchored powder: a coarse noise over the bed (20 px/mm) and grains near the close-up (400 px/mm)."""

    def __init__(self, ext, fine_box, seed=7):
        rng = np.random.default_rng(seed)
        self.ext = ext
        self.cs = 20.0
        x0, x1, y0, y1 = ext
        nx, ny = int((x1 - x0) * self.cs), int((y1 - y0) * self.cs)
        n = rng.normal(0, 1, (ny, nx)).astype(np.float32)
        img = Image.fromarray(np.clip(128 + 40 * n, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
        n = (np.asarray(img).astype(np.float32) - 128) / 40.0
        rgb = np.clip(POWDER[None, None, :] + 11 * n[..., None], 0, 255).astype(np.uint8)
        self.coarse = Image.fromarray(rgb)
        self.fs = 400.0
        self.fbox = fine_box
        fx0, fx1, fy0, fy1 = fine_box
        fw, fh = int((fx1 - fx0) * self.fs), int((fy1 - fy0) * self.fs)
        im = Image.new("RGB", (fw, fh), (150, 146, 139))      # the gaps: close to the coarse powder's mean
        d = ImageDraw.Draw(im)
        area = (fx1 - fx0) * (fy1 - fy0)
        ng = int(area / (0.028 ** 2) * 0.95)
        xs = rng.uniform(fx0, fx1, ng)
        ys = rng.uniform(fy0, fy1, ng)
        ds = np.clip(rng.lognormal(math.log(0.030), 0.35, ng), 0.012, 0.070)
        order = np.argsort(ds)[::-1]
        for i in order:
            cx, cy = (xs[i] - fx0) * self.fs, (fy1 - ys[i]) * self.fs
            r = ds[i] / 2 * self.fs
            g = int(rng.uniform(150, 200))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(g - 40, g - 42, g - 46))
            d.ellipse((cx - r * 0.8, cy - r * 0.85, cx + r * 0.6, cy + r * 0.55), fill=(g, g - 2, g - 6))
            d.ellipse((cx - r * 0.45, cy - r * 0.5, cx - r * 0.05, cy - r * 0.1), fill=(min(g + 45, 255),) * 3)
        self.fine = im

    def view(self, vw, s, cx, cy, size):
        """The powder for the view (s px/mm about (cx, cy)), as an RGB image of size."""
        w, h = size
        out = None
        for img, sc, (x0, x1, y0, y1) in ((self.coarse, self.cs, self.ext), (self.fine, self.fs, self.fbox)):
            if img is self.fine and s < 120:
                continue
            # the world rect of the view
            wx0, wx1 = cx - w / 2 / s, cx + w / 2 / s
            wy0, wy1 = cy - h / 2 / s, cy + h / 2 / s
            box = ((wx0 - x0) * sc, (y1 - wy1) * sc, (wx1 - x0) * sc, (y1 - wy0) * sc)
            layer = img.transform((w, h), Image.EXTENT, box, resample=Image.BILINEAR)
            if out is None:
                out = layer
            else:
                a = ease((s - 120) / 120)
                # only where the fine texture covers the view
                m = Image.new("L", (w, h), 0)
                md = ImageDraw.Draw(m)
                fx0, fy0 = (x0 - cx) * s + w / 2, (cy - y1) * s + h / 2
                fx1, fy1 = (x1 - cx) * s + w / 2, (cy - y0) * s + h / 2
                fe = 40                                       # a feathered edge, so the region has no border
                md.rectangle((fx0 + fe, fy0 + fe, fx1 - fe, fy1 - fe), fill=int(255 * a))
                m = m.filter(ImageFilter.GaussianBlur(fe / 2))
                out = Image.composite(layer, out, m)
        return out


# ------------------------------------------------------------------------------------------------ drawing helpers
class View:
    def __init__(self, cx, cy, s, ox=0, oy=0, w=VW, h=H):
        self.cx, self.cy, self.s, self.ox, self.oy, self.w, self.h = cx, cy, s, ox, oy, w, h

    def p(self, x, y):
        return (self.ox + self.w / 2 + (x - self.cx) * self.s, self.oy + self.h / 2 - (y - self.cy) * self.s)

    def box(self, x0, x1, y0, y1):
        a, b = self.p(x0, y1), self.p(x1, y0)
        return (a[0], a[1], b[0], b[1])


def band(d, v, x0, y0, x1, y1, wmm, fill, caps=True):
    a, b = v.p(x0, y0), v.p(x1, y1)
    wpx = max(wmm * v.s, 1.0)
    d.line((a, b), fill=fill, width=int(round(wpx)))
    if wpx >= 4 and caps:
        r = wpx / 2
        for q in (a, b):
            d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=fill)


def nice_bar(s, target=200):
    for L in (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50):
        if L * s >= target * 0.6:
            return L
    return 50


def scale_bar(d, s, x=None, y=H - 46, label_unit=None):
    L = nice_bar(s)
    px = L * s
    x1 = VW - 40 if x is None else x + px
    x0 = x1 - px
    d.rectangle((x0 - 10, y - 30, x1 + 10, y + 14), fill=(20, 24, 30, 170))
    d.line((x0, y, x1, y), fill=(255, 255, 255), width=4)
    d.line((x0, y - 7, x0, y + 7), fill=(255, 255, 255), width=2)
    d.line((x1, y - 7, x1, y + 7), fill=(255, 255, 255), width=2)
    txt = f"{L * 1000:.0f} µm" if L < 1 else f"{L:g} mm"
    d.text(((x0 + x1) / 2 - d.textlength(txt, font=font(18, True)) / 2, y - 28), txt, font=font(18, True),
           fill=(255, 255, 255))


def rot_ellipse(cx, cy, a, b, ang, n=40):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + a * math.cos(t) * ca - b * math.sin(t) * sa, cy + a * math.cos(t) * sa + b * math.sin(t) * ca)
            for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def label(d, xy, text, f=None, fill=(255, 255, 255), bg=(15, 18, 22, 185), anchor="l"):
    f = f or font(18)
    w = d.textlength(text, font=f)
    x, y = xy
    if anchor == "r":
        x -= w
    elif anchor == "c":
        x -= w / 2
    d.rectangle((x - 6, y - 3, x + w + 6, y + f.size + 5), fill=bg)
    d.text((x, y), text, font=f, fill=fill)


# ------------------------------------------------------------------------------------------------ the bed, top view
def draw_bed(im, v, bed, tex, hx=None, fresh=True, ghost_parts=None, part_fill=None):
    d = ImageDraw.Draw(im, "RGBA")
    B = BEDS[bed]
    d.rectangle(v.box(*B["well"]), fill=(122, 128, 136), outline=(90, 96, 104), width=2)
    # the plate: powder inside its outline
    mask = Image.new("L", (VW, H), 0)
    md = ImageDraw.Draw(mask)
    if bed == "d40":
        d.ellipse(v.box(-B["bore"], B["bore"], -B["bore"], B["bore"]), fill=(40, 40, 44))
        md.ellipse(v.box(-B["plate"], B["plate"], -B["plate"], B["plate"]), fill=255)
    else:
        x0, x1, y0, y1 = B["rect"]
        bb = v.box(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1)
        d.rounded_rectangle(bb, radius=max(B["rr"] * v.s, 1), fill=(40, 40, 44))
        md.rounded_rectangle(v.box(x0, x1, y0, y1), radius=max(B["rr"] * v.s, 1), fill=255)
    pw = tex.view(v, v.s, v.cx, v.cy, (VW, H))
    if not fresh:
        pw = Image.blend(pw, Image.new("RGB", (VW, H), (150, 148, 142)), 0.35)
    im.paste(pw, (0, 0), mask)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle(v.box(*B["ovf"]), fill=(28, 28, 32), outline=(70, 70, 76))
    if hx is not None:
        hw, hl = B["hop"]
        d.rectangle(v.box(hx - hw / 2, hx + hw / 2, B["cy"] - hl / 2, B["cy"] + hl / 2), fill=(70, 76, 84, 235),
                    outline=(170, 176, 184), width=2)
        if v.s * hw > 60:
            c = v.p(hx, B["cy"] + hl / 2)
            label(d, (c[0], c[1] - 30), "hopper", font(16), anchor="c")
    return d


# ------------------------------------------------------------------------------------------------ the dose, section view
def dose_scene(im, bed, ph, info):
    """Section along the recoater axis (x) through the hopper: ph = dict(hx, vib, heap, stream, layer, ovf, dz,
    laid_to, title, sub). Heights to scale except the layer (drawn x14) and the heap (x3)."""
    d = ImageDraw.Draw(im, "RGBA")
    B = BEDS[bed]
    xa, xb = B["sec"]
    s = (VW - 80) / (xb - xa) * 0.85
    v = View((xa + xb) / 2, 17.0, s)
    zs = lambda z: v.p(0, z)[1]  # noqa: E731
    # the well block in section, the bore, the plate stack
    if bed == "d40":
        px0, px1 = -B["plate"], B["plate"]
        bx = B["bore"]
    else:
        px0, px1 = B["rect"][0], B["rect"][1]
        bx = px1 + 0.1
    wx0, wx1 = B["well"][0], B["well"][1]
    ex = 40.0                                         # layer exaggeration in z
    dz = ph.get("dz", 0.0)                            # the plate's step down, mm (true)
    d.rectangle(v.box(wx0, -bx, -22, 0), fill=(122, 128, 136), outline=(90, 96, 104), width=2)
    d.rectangle(v.box(bx, wx1, -22, 0), fill=(122, 128, 136), outline=(90, 96, 104), width=2)
    o0, o1 = B["ovf"][0], B["ovf"][1]
    d.rectangle(v.box(o0, o1, -22, 0), fill=(28, 28, 32))
    # the overflow pile
    if ph.get("ovf", 0) > 0:
        hgt = min(ph["ovf"], 1.0) * 3.0
        d.polygon([v.p(o0 + 0.3, -21.5), v.p(o1 - 0.3, -21.5), v.p((o0 + o1) / 2, -21.5 + hgt)], fill=POWDER_T)
    top = -dz * ex
    d.rectangle(v.box(px0, px1, -21, top - 0.0), fill=(96, 100, 108), outline=(70, 74, 80))
    d.rectangle(v.box(px0, px1, top - 0.03 * ex, top), fill=(160, 165, 172))  # the last scanned layer (fused)
    # the fresh layer, laid up to laid_to
    lt = ph.get("laid_to", None)
    if lt is not None and lt > px0:
        d.rectangle(v.box(px0, min(lt, px1), top, 0.0), fill=POWDER_T)
    # the hopper (schematic): walls, lips to a 1.5 mm slit with the lips 1.0 mm above the powder plane
    hx = ph["hx"] + (0.25 * math.sin(ph.get("t", 0) * 2 * math.pi * 25) if ph.get("vib") else 0.0)
    hw = B["hop"][0]
    slit, lip = (1.5, 1.0)
    wall = [v.p(hx - hw / 2, 35), v.p(hx - hw / 2, 12), v.p(hx - slit / 2, lip), v.p(hx + slit / 2, lip),
            v.p(hx + hw / 2, 12), v.p(hx + hw / 2, 35)]
    inner = [v.p(hx - hw / 2 + 0.8, 33), v.p(hx - hw / 2 + 0.8, 12.4), v.p(hx - slit / 2 - 0.2, lip + 1.0),
             v.p(hx + slit / 2 + 0.2, lip + 1.0), v.p(hx + hw / 2 - 0.8, 12.4), v.p(hx + hw / 2 - 0.8, 33)]
    d.polygon(wall, fill=(150, 156, 164))
    d.polygon(inner, fill=POWDER_T)
    d.line(wall, fill=(60, 64, 70), width=3)
    # the vibrator on the hopper's +y face, drawn on its side
    vb = v.box(hx - 6, hx + 6, 35, 48)
    d.rectangle(vb, fill=(60, 64, 72), outline=(200, 205, 210))
    d.text((vb[2] + 8, vb[1] + 4), "vibrator (12 V)", font=font(15), fill=(220, 226, 232))
    if ph.get("vib"):
        for k in range(3):
            xx = vb[0] - 10 - 8 * k
            d.arc((xx - 10, vb[1], xx + 10, vb[3]), 120, 240, fill=(255, 210, 80), width=3)
        d.text((vb[2] + 8, vb[1] + 26), "ON", font=font(18, True), fill=(255, 210, 80))
    else:
        d.text((vb[2] + 8, vb[1] + 26), "off", font=font(16), fill=(150, 160, 172))
    # the cord blade (Ø3) at the hopper's trailing side, touching the powder plane
    cx = hx - hw / 2 - 2.0
    c = v.p(cx, 1.5)
    r = 1.5 * s
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(205, 80, 60), outline=(120, 40, 30))
    # the stream and the heap ahead of the cord (area to scale x3 in z)
    if ph.get("stream"):
        for k in range(14):
            zz = lip - (k * 0.37 + (ph.get("t", 0) * 9) % 0.37)
            if zz < 0:
                continue
            q = v.p(hx + 0.4 * math.sin(k * 2.3), zz)
            d.ellipse((q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2), fill=(200, 196, 188))
    heap = ph.get("heap", 0.0)                         # cross-section, mm2
    if heap > 0.01:
        hh = math.sqrt(heap * math.tan(math.radians(30)))    # a 30 degree repose triangle: area = h^2 / tan
        half = hh / math.tan(math.radians(30))
        hc = ph.get("heap_x", hx)
        hzz = 1.0
        d.polygon([v.p(hc - half, 0), v.p(hc + half, 0), v.p(hc, hh * hzz)], fill=POWDER_T, outline=(120, 116, 110))
    # dimension notes
    f = font(17)
    q = v.p(hx - hw / 2, 26)
    label(d, (q[0] - 10, q[1]), "hopper (%s, schematic)" % ("MK-08" if bed == "d40" else "MK-28"), f, anchor="r")
    if heap > 0.01 and not ph.get("vib") and abs(ph.get("heap_x", hx) - hx) < 0.5:
        q = v.p(hx, 0)
        label(d, (q[0] + 40, q[1] + 30), "the heap, ~1 mm high, reaches the lips and chokes the slit", font(16),
              fill=(255, 230, 150))
        d.line((q[0] + 38, q[1] + 34, q[0] + 6, q[1] + 4), fill=(255, 230, 150), width=2)
    label(d, (max(c[0] - 30, 10), c[1] + 26), "Ø3 silicone cord (the blade)", font(15))
    pl = v.p((px0 + px1) / 2, -12)
    label(d, (pl[0], pl[1]), "substrate on the heater plate, on the piston", font(16), anchor="c")
    lo = v.p((o0 + o1) / 2, -24)
    label(d, (lo[0], lo[1] + 4), "overflow", font(15), anchor="c")
    for nm, xp in (("left park", B["parks"][0]), ("right park", B["parks"][1])):
        q = v.p(xp, -26)
        d.line((q[0], q[1] - 10, q[0], q[1] - 46), fill=(241, 196, 15), width=2)
        label(d, (q[0], q[1] - 6), f"{nm}  x {xp:+.1f}", font(15), fill=(241, 196, 15), anchor="c")
    # an x scale
    sb = nice_bar(s, 160)
    x0 = 60
    y0 = H - 100
    d.line((x0, y0, x0 + sb * s, y0), fill=(255, 255, 255), width=4)
    d.text((x0, y0 - 26), f"{sb:g} mm (to scale, but the layer drawn {ex:g}× in height)", font=font(16, True),
           fill=(255, 255, 255))
    if ph.get("title"):
        lower(im, ph["title"], ph.get("sub"))
    return v


POWDER_T = (182, 178, 170)


def lower(im, text, sub=None):
    d = ImageDraw.Draw(im, "RGBA")
    f = font(28, True)
    lines = wrap(d, text, f, VW - 80)[:2]
    subl = wrap(d, sub, font(20), VW - 80)[:2] if sub else []
    h = 18 + 36 * len(lines) + 28 * len(subl)
    d.rectangle((0, 20, VW, 20 + h + 10), fill=(15, 18, 22, 200))
    yy = 30
    for ln in lines:
        d.text((30, yy), ln, font=f, fill=(255, 255, 255))
        yy += 36
    for ln in subl:
        d.text((30, yy), ln, font=font(20), fill=(210, 216, 222))
        yy += 28


# ------------------------------------------------------------------------------------------------ the section across a track
def track_section(im, box, Wum, Dum, layer_um, on, P, v, T0):
    """Inset: a section across the track at the beam, to scale (1 px = 1/s um)."""
    d = ImageDraw.Draw(im, "RGBA")
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(18, 21, 26, 235), outline=(90, 98, 110), width=2)
    s = (x1 - x0 - 40) / 420.0                       # px per um: 420 um across
    cx = x0 + 0.68 * (x1 - x0)
    zt = y0 + 92 + layer_um * s                      # z = 0 (the substrate or last layer's top)
    d.rectangle((x0 + 2, zt, x1 - 2, y1 - 2), fill=(104, 108, 116))
    rng = np.random.default_rng(3)
    xx = x0 + 6
    while xx < x1 - 6:                                # one layer of grains, D50 ~30 um
        dg = float(np.clip(rng.lognormal(math.log(30), 0.3), 14, 60)) * s
        zc = zt - dg / 2 - rng.uniform(0, max(layer_um * s - dg, 0) + 1)
        if abs(xx + dg / 2 - cx) > Wum / 2 * s * 1.05 or not on:
            d.ellipse((xx, zc - dg / 2, xx + dg, zc + dg / 2), fill=(178, 174, 166), outline=(120, 116, 110))
        xx += dg * 0.92
    # the pool (half ellipse below z = 0, its cap to the layer top)
    a, b = Wum / 2 * s, Dum * s
    col = (255, 196, 90) if on else (196, 200, 206)
    d.pieslice((cx - a, zt - b, cx + a, zt + b), 0, 180, fill=col)
    d.chord((cx - a, zt - layer_um * s * 0.55, cx + a, zt + layer_um * s * 0.55), 180, 360, fill=col)
    # the beam: 76 um across at the focus, nearly parallel over this height
    w0 = W0_UM * s
    if on:
        d.rectangle((cx - w0, y0 + 30, cx + w0, zt - layer_um * s * 0.5), fill=(190, 150, 255, 110))
        d.line((cx - w0, y0 + 30, cx - w0, zt - layer_um * s * 0.5), fill=(210, 180, 255), width=2)
        d.line((cx + w0, y0 + 30, cx + w0, zt - layer_um * s * 0.5), fill=(210, 180, 255), width=2)
    # labels
    f = font(15)
    d.text((x0 + 10, y0 + 8), "Section across the track, to scale", font=font(16, True), fill=(230, 234, 240))
    d.text((x0 + 10, y0 + 30), f"beam Ø{2 * W0_UM:.0f} µm (1/e², optics model)", font=f, fill=(210, 180, 255))
    d.text((x0 + 10, zt + 14), f"pool {Wum:.0f} µm wide,", font=f, fill=(255, 214, 140))
    d.text((x0 + 10, zt + 32), f"{Dum:.0f} µm deep (model)", font=f, fill=(255, 214, 140))
    label(d, (x0 + 10, y0 + 52), f"powder layer {layer_um:.0f} µm", f, fill=(220, 216, 208))
    # 50 um bar
    bx0, by = x1 - 20 - 50 * s, y1 - 16
    d.line((bx0, by, x1 - 20, by), fill=(255, 255, 255), width=3)
    d.text((bx0, by - 20), "50 µm", font=font(14, True), fill=(255, 255, 255))


# ------------------------------------------------------------------------------------------------ the lasing, top view
def draw_marks(im, v, arr, tau, k_slow, upto=None, wscale=1.0, cold_only=False):
    """Draw the marks of a layer up to program time tau; the last ones hot, fading with screen time."""
    d = ImageDraw.Draw(im, "RGBA")
    if len(arr) == 0:
        return d
    g = min(0.6 / k_slow, 0.35)                       # program seconds that still glow (0.6 s on screen)
    n = int(np.searchsorted(arr[:, 0], tau, side="right")) if upto is None else upto
    # view culling
    xm0, xm1 = v.cx - VW / 2 / v.s - 1, v.cx + VW / 2 / v.s + 1
    ym0, ym1 = v.cy - H / 2 / v.s - 1, v.cy + H / 2 / v.s + 1
    for i in range(n):
        t0, t1, x0, y0, x1, y1, P, vv, wmm, lmm, dum = arr[i]
        if max(x0, x1) < xm0 or min(x0, x1) > xm1 or max(y0, y1) < ym0 or min(y0, y1) > ym1:
            continue
        te = min(t1, tau)
        u = (te - t0) / max(t1 - t0, 1e-12)
        xe, ye = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        wm = wmm * wscale
        if cold_only or tau - te > g:
            band(d, v, x0, y0, xe, ye, wm, tuple(METAL.astype(int)))
            continue
        # hot part: split by age
        nseg = 22
        for j in range(nseg):
            ta, tb = t0 + (te - t0) * j / nseg, t0 + (te - t0) * (j + 1) / nseg
            age = (tau - tb) / g
            ua, ub = (ta - t0) / max(t1 - t0, 1e-12), (tb - t0) / max(t1 - t0, 1e-12)
            band(d, v, x0 + (x1 - x0) * ua, y0 + (y1 - y0) * ua, x0 + (x1 - x0) * ub, y0 + (y1 - y0) * ub, wm,
                 hot(0.3 + 0.7 * age), caps=(j == 0 or j == nseg - 1))
    if v.s > 150:                                     # ripples on the fused track
        for i in range(n):
            t0, t1, x0, y0, x1, y1, P, vv, wmm, lmm, dum = arr[i]
            if max(x0, x1) < xm0 or min(x0, x1) > xm1 or max(y0, y1) < ym0 or min(y0, y1) > ym1:
                continue
            te = min(t1, tau - g * 0.8)
            if te <= t0:
                continue
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-6:
                continue
            tx, ty = (x1 - x0) / L, (y1 - y0) / L
            nx, ny = -ty, tx
            u_end = (te - t0) / max(t1 - t0, 1e-12)
            step = 0.022
            for q in np.arange(0.01, L * u_end, step):
                px, py = x0 + tx * q, y0 + ty * q
                if px < xm0 or px > xm1 or py < ym0 or py > ym1:
                    continue
                hw = wmm / 2 * 0.86
                a = v.p(px - nx * hw - tx * hw * 0.55, py - ny * hw - ty * hw * 0.55)
                b = v.p(px, py)
                c = v.p(px + nx * hw - tx * hw * 0.55, py + ny * hw - ty * hw * 0.55)
                d.line((a, b, c), fill=(170, 175, 182), width=2)
    return d


def draw_beam(im, v, x, y, on, row, arr):
    d = ImageDraw.Draw(im, "RGBA")
    c = v.p(x, y)
    if on and row >= 0:
        t0, t1, x0, y0, x1, y1, P, vv, wmm, lmm, dum = arr[row]
        ang = math.atan2(-(y1 - y0), x1 - x0)
        a, b = lmm / 2 * v.s, wmm / 2 * v.s
        r0 = W0_UM / 1000 * v.s
        back = lmm / 2 - W0_UM / 1000 * 0.6
        pc = (c[0] - math.cos(ang) * back * v.s, c[1] - math.sin(ang) * back * v.s)
        if a > 3:
            d.polygon(rot_ellipse(pc[0], pc[1], a * 1.5, b * 1.6, ang), fill=(255, 140, 40, 70))
            d.polygon(rot_ellipse(pc[0], pc[1], a, b, ang), fill=(255, 236, 190, 255), outline=(255, 170, 60))
            d.ellipse((c[0] - r0, c[1] - r0, c[0] + r0, c[1] + r0), outline=(200, 160, 255), width=3)
        else:
            for rr, al in ((16, 50), (9, 110), (4, 255)):
                d.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), fill=(255, 220, 140, al))
    else:
        r = max(W0_UM / 1000 * v.s, 3)
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=(200, 160, 255, 160), width=2)


def pool_labels(d, v, x, y, row, arr):
    if row < 0 or v.s < 150:
        return
    t0, t1, x0, y0, x1, y1, P, vv, wmm, lmm, dum = arr[row]
    c = v.p(x, y)
    off = wmm / 2 * v.s + 40
    side = "r" if c[0] > VW * 0.5 else "l"
    lx = c[0] - 30 if side == "r" else c[0] + 30
    label(d, (lx, c[1] - off - 54), f"laser spot Ø{2 * W0_UM:.0f} µm (1/e², optics model)", font(17),
          fill=(214, 190, 255), anchor=side)
    label(d, (lx, c[1] - off - 28), f"melt pool {wmm * 1000:.0f} × {lmm * 1000:.0f} µm (model, estimate)",
          font(17), fill=(255, 220, 150), anchor=side)
    label(d, (lx, c[1] + off), f"track ≈ pool width, {wmm * 1000:.0f} µm", font(17), anchor=side)


# ------------------------------------------------------------------------------------------------ the panel
def panel(clip, t, lines, extra=None):
    im = Image.new("RGB", (WP, H), (24, 28, 34))
    d = ImageDraw.Draw(im)
    x, y, Wt = 24, 22, WP - 48
    d.text((x, y), "Desktop LPBF fast track · v4", font=font(17), fill=(150, 160, 172))
    y += 28
    for ln in wrap(d, clip["chapter"], font(23, True), Wt):
        d.text((x, y), ln, font=font(23, True), fill=(236, 240, 244))
        y += 30
    y += 6
    d.text((x, y), clip["date"], font=font(19, True), fill=(241, 196, 15))
    y += 30
    d.line((x, y, x + Wt, y), fill=(60, 68, 78), width=2)
    y += 14
    for kind, txt in lines:
        if kind == "h":
            for ln in wrap(d, txt, font(20, True), Wt):
                d.text((x, y), ln, font=font(20, True), fill=(255, 255, 255))
                y += 27
            y += 4
        elif kind == "k":
            k, val = txt
            d.text((x, y), k, font=font(16), fill=(150, 160, 172))
            y += 21
            for ln in wrap(d, val, font(18, True), Wt):
                d.text((x, y), ln, font=font(18, True), fill=(225, 232, 240))
                y += 24
            y += 6
        elif kind == "e":
            for ln in wrap(d, txt, font(16), Wt):
                d.text((x, y), ln, font=font(16), fill=(255, 205, 120))
                y += 21
            y += 6
        elif kind == "t":
            for ln in wrap(d, txt, font(17), Wt):
                d.text((x, y), ln, font=font(17), fill=(200, 208, 216))
                y += 23
            y += 6
        elif kind == "sp":
            y += 10
        if y > H - 120:
            break
    d.line((x, H - 92, x + Wt, H - 92), fill=(60, 68, 78), width=2)
    for i, ln in enumerate(wrap(d, "Source: " + clip["source"], font(13), Wt)[:4]):
        d.text((x, H - 84 + 17 * i), ln, font=font(13), fill=(130, 140, 152))
    return im


def slow_text(k):
    if k >= 1.5:
        return f"slowed {k:,.0f}×"
    if k > 0.7:
        return "real time"
    return f"sped up {1 / k:,.0f}×"


# ------------------------------------------------------------------------------------------------ clips
CLIPS = {
    "ft0": dict(stage="FT-0", chapter="FT-0 close-up: the first single tracks", date="Rung 2 of the first light",
                prog="rung2_single_tracks", T0=25.0, bed="d40", layer_um=50.0, dose=None,
                source="process/out/rung2_single_tracks.npz (RTC timing in its metadata); process/meltpool.py, "
                       "calibrated A 0.20; process/README.md rungs 2-3"),
    "ft1": dict(stage="FT-1", chapter="FT-1 close-up: the dose, the spread and the first coupons",
                date="First build on the Ø40 bed", prog="build_first_coupons_15mm", T0=200.0, bed="d40",
                layer_um=30.0, dose="parked",
                source="process/out/build_first_coupons_15mm.npz; process/meltpool.py; the dose: PR 418 (#413) "
                       "control/README.md, issue 388's DEM; build time: process/out/build_times_v2.csv"),
    "t3": dict(stage="FT-1T3", chapter="FT-1T3 close-up: the T3 dose and the three tensile bars",
               date="The T3 bed's first build", prog="build_t3_three_bars_11mm", T0=200.0, bed="t3", layer_um=30.0,
               dose="moving",
               source="process/out/build_t3_three_bars_11mm.npz; process/meltpool.py; the dose: control/README.md "
                      "§1.5 (#355's DEM)"),
    "ft1v": dict(stage="FT-1V", chapter="FT-1V close-up: the coupons again, in the cube",
                 date="The Ø40 bed under the cube's argon", prog="build_first_coupons_15mm", T0=200.0, bed="d40",
                 layer_um=30.0, dose="parked",
                 source="process/out/build_first_coupons_15mm.npz; process/meltpool.py; the dose: PR 418 (#413) "
                        "control/README.md, issue 388's DEM"),
}


def dose_beats(clip):
    """The dose and spread, as beats of (duration on screen, program seconds, fn(u) -> state)."""
    bed = clip["bed"]
    B = BEDS[bed]
    L0, R0 = B["parks"]
    if bed == "d40":
        layer_area = math.pi * B["plate"] ** 2
        plate_x = (-B["plate"], B["plate"])
    else:
        layer_area = 112 * 51
        plate_x = (B["rect"][0], B["rect"][1])
    hl = B["hop"][1]
    layer_mg = layer_area * 0.03 * PACK * RHO_ALSI
    if bed == "t3":
        layer_mg = 300.0                              # #355's DEM: 0.60 g a stroke is 2.0x its layer
    if clip["dose"] == "parked":
        dose_mg = 90.0
        pulse, choke = 0.11, 0.24
        txt_pulse = (f"Pulse: the vibrator runs {pulse:.2f} s with the hopper parked beside the plate. The 1.5 mm slit "
                     f"lets out ~{dose_mg / 1000:.2f} g (DEM, estimate).")
        txt_choke = f"Brake, then {choke:.2f} s more: the heap under the slit chokes it, so the flow stops by itself."
    else:
        dose_mg = 600.0
        pulse, choke = 0.15, 0.0
        txt_pulse = ("Pulse: the vibrator starts at the left park and the stage follows 0.05 s later; braked at "
                     "0.15 s, the slit lays ~10.8 mg/mm over the first 12 mm (DEM, estimate).")
        txt_choke = ""
    A_heap = dose_mg / (RHO_ALSI * PACK) / hl         # mm2 of heap section along the slit
    spread_v = 40.0                                   # mm/s (build_times_v2.csv)
    ret_v = 100.0
    beats = []

    def st(**k):
        return k

    # return over the scanned layer, vibrator off
    tr = (R0 - L0) / ret_v
    beats.append((3.0, tr, lambda u: st(hx=lerp(R0, L0, ease(u)), vib=False, heap=0, laid_to=None, dz=0.0,
                                        title="Return over the scanned layer, the vibrator off",
                                        sub=f"{slow_text(3.0 / tr)} · the hopper and its cord go back to the left "
                                            "park")))
    beats.append((2.0, 0.3, lambda u: st(hx=L0, vib=False, heap=0, laid_to=None, dz=0.03 * ease(u),
                                         title="The plate steps down one layer, 30 µm",
                                         sub="the piston (Zaber X-VSR20A) pulls the rod down; the layer is drawn 40× "
                                             "in height")))
    if clip["dose"] == "parked":
        beats.append((4.0, pulse, lambda u: st(hx=L0, vib=True, stream=True, heap=A_heap * u, laid_to=None, dz=0.03,
                                               title=f"Pulse {pulse:.2f} s: ~{dose_mg / 1000:.2f} g, about "
                                                     f"{dose_mg / layer_mg:.1f} layers' worth",
                                               sub=f"{slow_text(4.0 / pulse)} · {txt_pulse}")))
        beats.append((3.5, choke, lambda u: st(hx=L0, vib=False, stream=u < 0.25, heap=A_heap, laid_to=None, dz=0.03,
                                               title="Brake, wait for the heap to choke the slit",
                                               sub=f"{slow_text(3.5 / choke)} · {txt_choke}")))
        ts = (R0 - L0) / spread_v

        def stroke(u):
            hx = lerp(L0, R0, u)
            cord = hx - B["hop"][0] / 2 - 2.0
            used = 0.0
            if cord > plate_x[0]:
                used = min((cord - plate_x[0]) / (plate_x[1] - plate_x[0]), 1.0) * layer_mg / dose_mg
            left = max(1.0 - used, 0.0)
            past = cord > B["ovf"][0]
            return st(hx=hx, vib=False, heap=0 if past else A_heap * left, heap_x=cord + 3.0, laid_to=cord, dz=0.03,
                      ovf=left if past else 0.0,
                      title="The stroke, with the vibrator off: the cord spreads the heap",
                      sub=f"{slow_text(5.0 / ts)} · ~{layer_mg / 1000:.3f} g fills the 30 µm layer; the rest, "
                          f"~{(dose_mg - layer_mg) / 1000:.2f} g, falls into the overflow cup")
        beats.append((5.0, ts, stroke))
    else:
        ts = (R0 - L0) / spread_v
        lay = 12.0

        def stroke(u):
            hx = lerp(L0, R0, u)
            cord = hx - B["hop"][0] / 2 - 2.0
            on = (hx - L0) < lay
            got = min((hx - L0) / lay, 1.0)
            used = 0.0
            if cord > plate_x[0]:
                used = min((cord - plate_x[0]) / (plate_x[1] - plate_x[0]), 1.0) * layer_mg / dose_mg
            left = max(got - used, 0.0)
            past = cord > B["ovf"][0]
            return st(hx=hx, vib=on, stream=on, heap=0 if past else A_heap * left, heap_x=cord + 3.0, laid_to=cord,
                      dz=0.03, ovf=left if past else 0.0,
                      title=("Pulse on the move: 0.15 s, ~0.60 g, 2.0 layers' worth" if on else
                             "The stroke, with the vibrator braked: the cord spreads the strip"),
                      sub=f"{slow_text(7.0 / ts)} · " + (txt_pulse if on else
                                                         f"~{layer_mg / 1000:.2f} g fills the 30 µm layer; the rest "
                                                         "falls into the overflow"))
        beats.append((7.0, ts, stroke))
    beats.append((2.0, 0.2, lambda u: st(hx=R0, vib=False, heap=0, laid_to=99, dz=0.03, ovf=1 - layer_mg / dose_mg,
                                         title="A fresh layer: the camera takes its picture, then the laser",
                                         sub="the hopper waits at the right park, clear of the beam")))
    return beats, dict(layer_mg=layer_mg, dose_mg=dose_mg, pulse=pulse, choke=choke)


class Clip:
    def __init__(self, key):
        self.key = key
        self.c = CLIPS[key]
        c = self.c
        self.prog = Program(c["prog"], c["T0"])
        self.bed = c["bed"]
        B = BEDS[self.bed]
        arr, T = self.prog.layer(0)
        self.arr1, self.T1 = arr, T
        # the close-up target: the first mark's start, 1/3 in
        x0, y0, x1, y1 = arr[0, 2:6]
        self.zx, self.zy = x0 + (x1 - x0) * 0.12, y0 + (y1 - y0) * 0.12
        ext = (B["well"][0] - 5, B["well"][1] + 5, B["well"][2] - 5, B["well"][3] + 5)
        fb = (self.zx - 3.0, self.zx + 4.5, self.zy - 2.6, self.zy + 2.0)
        self.tex = Textures(ext, fb)
        self.s_plate = 0.86 * min(VW / (B["well"][1] - B["well"][0]), H / (B["well"][3] - B["well"][2]))
        if key == "ft0":
            self.s_plate = 28.0                       # the track field, with room for each line's label
        self.s_zoom = 380.0 if key == "ft0" else 300.0
        self.beats = []
        if c["dose"]:
            db, self.dinfo = dose_beats(c)
            self.beats.append(("intro", 4.0))
            for dur, prog_s, fn in db:
                self.beats.append(("dose", dur, prog_s, fn))
        else:
            self.dinfo = None
            self.beats.append(("intro", 6.0))
        self.beats.append(("zoomin", 3.5))
        self.k_in = 1000.0 if key == "ft0" else 800.0
        self.t_slow = 9.0
        self.beats.append(("slow", self.t_slow))
        self.beats.append(("zoomout", 5.0))
        self.k_end = 40.0 if key == "ft0" else (2.0 if key != "t3" else 0.3)
        self.beats.append(("rest", None))
        if self.prog.nl > 1:
            self.beats.append(("stack", 12.0))
        self.beats.append(("result", 5.0))
        self._plan()

    def _plan(self):
        """Program time against screen time for the lasing beats, and each beat's start."""
        dt = 1.0 / FPS
        tau, t = 0.0, 0.0
        self.taus = []
        self.starts = []
        for b in self.beats:
            self.starts.append(t)
            kind = b[0]
            if kind in ("intro", "dose", "result", "zoomin", "stack"):
                n = int(round(b[1] * FPS))
                for _ in range(n):
                    self.taus.append((kind, tau, 1.0))
                t += n * dt
            elif kind == "slow":
                n = int(round(b[1] * FPS))
                for _ in range(n):
                    self.taus.append((kind, tau, self.k_in))
                    tau += dt / self.k_in
                t += n * dt
            elif kind == "zoomout":
                n = int(round(b[1] * FPS))
                for j in range(n):
                    k = loglerp(self.k_in, self.k_end, ease(j / n))
                    self.taus.append((kind, tau, k))
                    tau += dt / k
                t += n * dt
            elif kind == "rest":
                n = 0
                while tau < self.T1 + 0.02:
                    self.taus.append((kind, tau, self.k_end))
                    tau += dt / self.k_end
                    n += 1
                t += n * dt
            self.T_end = t
        self.n = len(self.taus)

    def beat_at(self, f):
        t = f / FPS
        k = 0
        for i, s in enumerate(self.starts):
            if t >= s - 1e-9:
                k = i
        return k, t - self.starts[k]

    # ---------------------------------------------------------------- frames
    def frame(self, f):
        kind, tau, kslow = self.taus[f]
        bi, tl = self.beat_at(f)
        b = self.beats[bi]
        im = Image.new("RGB", (VW, H), (30, 34, 40))
        c = self.c
        B = BEDS[self.bed]
        lines = []
        arr = self.arr1
        if kind == "dose":
            dur = b[1]
            u = min(tl / dur, 1.0)
            ph = b[3](u)
            ph["t"] = tl
            dose_scene(im, self.bed, ph, self.dinfo)
            di = self.dinfo
            lines += [("h", "The dose and the spread, before every layer"),
                      ("k", ("Hopper", "MK-08, re-cut on PR 418 (#413) to a 1.5 mm slit, lips 1.0 mm above the "
                                       "powder plane" if c["dose"] == "parked" else "MK-28 (the T3's), 1.5 mm slit")),
                      ("k", ("One layer", (f"30 µm over the plate: ~{di['layer_mg'] / 1000:.3f} g of AlSi10Mg at "
                                           "50 % packing") if c["dose"] == "parked" else
                             "30 µm over the 112 × 51 plate: ~0.30 g in #355's DEM")),
                      ("k", ("Dose", f"~{di['dose_mg'] / 1000:.2f} g, {di['dose_mg'] / di['layer_mg']:.1f} layers' "
                                     "worth; the extra makes sure the cord reaches the far edge with powder left")),
                      ("e", "Estimates from the DEM (issue 388 for the parked dose, #355 for the T3's). The pulse is set "
                            "per powder lot on the bench: weigh the dose at 0, 0.06, 0.11, 0.16 and 0.25 s "
                            "(dose_calibration), then 20 strokes, CV under 15 %."),
                      ]
            if c["dose"] == "parked":
                lines.append(("t", "Why parked: moving off with the vibrator on drags a sheet of powder out of the "
                                   "slit. The old 3.0 mm slot kept leaking ~6 g a stroke."))
                lines.append(("t", "PR 418 is not merged yet, so the assembly chapters still show the old hopper."))
        else:
            # the view for this frame
            s, cx, cy = self.view_at(f, kind, tl, b, tau)
            v = View(cx, cy, s)
            hx = B["hx_rest"] if c["dose"] else None    # FT-0 has no hopper
            fresh = True
            if kind == "stack":
                self.stack_frame(im, v, tl, b[1], lines)
            else:
                draw_bed(im, v, self.bed, self.tex, hx=hx, fresh=fresh)
                d = ImageDraw.Draw(im, "RGBA")
                if kind == "intro":
                    self.plan_overlay(d, v, ease(tl / 1.5))
                if kind in ("zoomin", "intro", "result") and kind != "result":
                    pass
                draw_marks(im, v, arr, tau, kslow, upto=len(arr) if kind == "result" else None,
                           cold_only=kind in ("intro", "result"))
                x, y, on, row = self.prog.beam(0, tau)
                if kind not in ("intro", "result"):
                    draw_beam(im, v, x, y, on, row, arr)
                    d = ImageDraw.Draw(im, "RGBA")
                    pool_labels(d, v, x, y, row, arr)
                d = ImageDraw.Draw(im, "RGBA")
                if kind == "result":
                    self.result_overlay(d, v)
                scale_bar(d, s)
                # the section inset while lasing
                if kind in ("slow", "zoomout", "rest"):
                    r = arr[max(row, 0)]
                    track_section(im, (30, H - 330, 30 + 600, H - 30), r[8] * 1000, r[10], c["layer_um"], on,
                                  r[6], r[7], c["T0"])
                    d = ImageDraw.Draw(im, "RGBA")
                    label(d, (VW - 40, 30 + 0), slow_text(kslow), font(26, True), fill=(255, 230, 150), anchor="r")
                    label(d, (VW - 40, 74), f"program time {tau * 1000:,.1f} ms of {self.T1 * 1000:,.0f}", font(18),
                          anchor="r")
                lines += self.lase_lines(kind, row, arr, tau)
                if kind == "intro":
                    lower(im, self.intro_title(), self.intro_sub())
        pim = panel(c, f / FPS, lines)
        out = Image.new("RGB", (W, H))
        out.paste(im, (0, 0))
        out.paste(pim, (VW, 0))
        return out

    def intro_title(self):
        k = self.key
        if k == "ft0":
            return "Rung 2: 25 single tracks on a 50 µm powder layer, cold plate"
        if k == "t3":
            return "FT-1T3: three tensile-bar blanks, 104 × 13 mm, 11 mm tall: 366 layers"
        if k == "ft1v":
            return "FT-1V: the same five coupons, now under argon in the vacuum cube"
        return "FT-1: five coupons, 15 mm tall: 500 layers of 30 µm"

    def intro_sub(self):
        k = self.key
        if k == "ft0":
            return ("9 mm each, 1.1 mm apart: 155 to 355 W (5 steps) × 0.62 to 2.50 m/s (5 steps). "
                    "Rung 3 repeats it at 200 °C.")
        if k == "t3":
            return "Hatch 0.10 mm, 255 W at 1.25 m/s, contour 150 W at 0.8 m/s; each layer turned 67°."
        return ("A, d, e: 255 W, 1.25 m/s, hatch 0.10 mm. B: hatch 0.12 mm. C: 1.0 m/s. "
                "Contours 150 W at 0.8 m/s; each layer turned 67°.")

    def view_at(self, f, kind, tl, b, tau):
        Bd = BEDS[self.bed]
        pcx, pcy = (Bd["well"][0] + Bd["well"][1]) / 2, (Bd["well"][2] + Bd["well"][3]) / 2
        sp, sz = self.s_plate, self.s_zoom
        if kind in ("intro", "result", "stack"):
            return sp, pcx, pcy
        x, y, on, row = self.prog.beam(0, tau)
        if kind == "zoomin":
            u = ease(tl / b[1])
            return loglerp(sp, sz, u), lerp(pcx, self.zx, u), lerp(pcy, self.zy, u)
        fx, fy = self.follow(f)
        if kind == "slow":
            return sz, fx, fy
        if kind == "zoomout":
            u = ease(tl / b[1])
            return loglerp(sz, sp, u), lerp(fx, pcx, u), lerp(fy, pcy, u)
        return sp, pcx, pcy

    def follow(self, f):
        """The close-up's center: the beam, smoothed (critically damped), from the zoom target."""
        if not hasattr(self, "_fol"):
            self._fol = {}
            px, py, vx, vy = self.zx, self.zy, 0.0, 0.0
            w = 2 * math.pi * 0.35
            dt = 1.0 / FPS
            for g in range(self.n):
                kind, tau, k = self.taus[g]
                if kind in ("slow", "zoomout"):
                    x, y, on, row = self.prog.beam(0, tau)
                    ax = w * w * (x - px) - 2 * w * vx
                    ay = w * w * (y - py) - 2 * w * vy
                    vx += ax * dt
                    vy += ay * dt
                    px += vx * dt
                    py += vy * dt
                self._fol[g] = (px, py)
        return self._fol[f]

    def plan_overlay(self, d, v, a):
        al = int(200 * a)
        if self.key == "ft0":
            for i, p in enumerate(self.prog.parts):
                x0, x1 = p["cx"] - p["sx"] / 2, p["cx"] + p["sx"] / 2
                q0, q1 = v.p(x0, p["cy"]), v.p(x1, p["cy"])
                d.line((q0, q1), fill=(80, 200, 255, al), width=2)
                if i % 5 == 0:
                    P = self.prog.psets[p["pset"]]["P_hatch"]
                    label(d, (q0[0] - 14, q0[1] - 11), f"{P:.0f} W", font(15), anchor="r",
                          bg=(15, 18, 22, int(170 * a)), fill=(255, 255, 255, int(255 * a)))
            top = self.prog.parts[0]
            for j in range(5):
                vv = self.prog.psets[self.prog.parts[j]["pset"]]["v_hatch"] / 1000
                q = v.p(top["cx"] - 4.5 + j * 2.25, top["cy"] + 2.3)
                label(d, (q[0], q[1] - 10), f"{vv:.2f}", font(13), anchor="c", bg=(15, 18, 22, int(150 * a)),
                      fill=(255, 255, 255, int(255 * a)))
            q = v.p(0, 13.2 + 4.0)
            label(d, (q[0], q[1] - 10), "speed, m/s, by line within each power", font(14), anchor="c",
                  bg=(15, 18, 22, int(150 * a)), fill=(255, 255, 255, int(255 * a)))
        else:
            for p in self.prog.parts:
                bb = v.box(p["cx"] - p["sx"] / 2, p["cx"] + p["sx"] / 2, p["cy"] - p["sy"] / 2, p["cy"] + p["sy"] / 2)
                d.rectangle(bb, outline=(80, 200, 255, al), width=2)
                ps = self.prog.psets[p["pset"]]
                nm = p["name"] + ("" if self.key == "t3" else f"  {p['pset']}")
                label(d, (bb[0] + 4, bb[1] + 4), nm, font(15), bg=(15, 18, 22, int(170 * a)),
                      fill=(255, 255, 255, int(255 * a)))
        B = BEDS[self.bed]
        q = v.p((B["well"][0] + B["well"][1]) / 2, B["well"][2] - 1.0)
        label(d, (q[0], q[1] + 6), "gas flows to the back (+y); the recoater strokes along +x", font(15), anchor="c")

    def result_overlay(self, d, v):
        if self.key == "ft0":
            for i, p in enumerate(self.prog.parts):
                ps = self.prog.psets[p["pset"]]
                pl = pool(ps["P_hatch"], ps["v_hatch"], self.c["T0"])
                q = v.p(p["cx"] + p["sx"] / 2, p["cy"])
                ball = pl["L_um"] / pl["W_um"] > math.pi
                txt = f"{ps['P_hatch']:.0f} W {ps['v_hatch'] / 1000:.2f} m/s: {pl['W_um']:.0f} × {pl['D_um']:.0f} µm"
                label(d, (q[0] + 12, q[1] - 9), txt + (" (balling?)" if ball else ""), font(14),
                      fill=(255, 220, 150))

    def lase_lines(self, kind, row, arr, tau):
        c = self.c
        out = []
        if kind == "zoomin":
            out.append(("h", "Into the first track"))
            out.append(("t", "Down to the scale of the melt pool: the powder grains are ~20-60 µm (D50 ~30 µm, "
                             "drawn), the scale bar is in the corner."))
            return out
        if kind == "intro":
            out.append(("h", "The program, as the controller will run it"))
            out.append(("k", ("Scan program", f"process/out/{c['prog']}.npz: {len(arr)} marks in layer 1, "
                                              f"{self.T1:.2f} s with the jumps and delays")))
            if self.key == "ft0":
                out.append(("t", "Every line runs along +x and the field is scanned from the back (+y) to the front. "
                                 "The tracks are then cut and measured: their widths and depths calibrate the model "
                                 "for the cube set."))
            else:
                out.append(("t", "Each part: the hatch first (a meander), then its contour. The next layer turns the "
                                 "hatch 67°, skipping ±30° of the gas direction."))
            return out
        if row >= 0:
            t0, t1, x0, y0, x1, y1, P, vv, wmm, lmm, dum = arr[row]
            part = self.prog.parts[self.prog.part[self.prog.lp[0] + row]]
            kd = "contour" if self.prog.kind[self.prog.lp[0] + row] == 1 else ("track" if self.key == "ft0"
                                                                               else "hatch")
            out.append(("h", f"{part['name']}: {kd} {row + 1} of {len(arr)}"))
            out.append(("k", ("Laser", f"{P:.0f} W, IPG fiber laser, 1070 nm; {vv / 1000:.2f} m/s")))
            out.append(("k", ("Spot", f"Ø{2 * W0_UM:.0f} µm at 1/e² (optics model, estimate)")))
            out.append(("k", ("Melt pool", f"{wmm * 1000:.0f} µm wide, {lmm * 1000:.0f} µm long, {dum:.0f} µm deep")))
            out.append(("e", f"Pool from the melt-pool model in process/meltpool.py (absorptance {A_ABS:.2f} fitted to "
                             f"published AlSi10Mg tracks), plate at {c['T0']:.0f} °C: estimates until the tracks are "
                             "cut and measured."))
            if self.key != "ft0":
                hatch = self.prog.psets[part["pset"]]["hatch"]
                out.append(("k", ("Hatch", f"{hatch:.2f} mm between tracks: each overlaps the last by "
                                           f"{max(wmm - hatch, 0) * 1000:.0f} µm")))
        out.append(("k", ("Time", f"{slow_text(self.taus[0][2] if False else 1)}")) if False else ("sp", ""))
        return out

    def stack_frame(self, im, v, tl, dur, lines):
        """Layers 2..N: each frame shows one layer's marks, the hatch turning 67° a layer; the height grows."""
        nl = self.prog.nl
        u = tl / dur
        # the first 2 s at 2 layers a second, then accelerating to the last
        if tl < 3.0:
            li = 1 + int(tl * 2)
        else:
            li = int(round(lerp(7, nl - 1, ((tl - 3.0) / (dur - 3.0)) ** 1.6)))
        li = min(max(li, 1), nl - 1)
        arr, T = self.prog.layer(li)
        draw_bed(im, v, self.bed, self.tex, hx=BEDS[self.bed]["hx_rest"] if self.c["dose"] else None)
        draw_marks(im, v, arr, T + 1, 1000.0, cold_only=True)
        d = ImageDraw.Draw(im, "RGBA")
        for i in range(len(arr)):
            x0, y0, x1, y1 = arr[i, 2:6]
            d.line((v.p(x0, y0), v.p(x1, y1)), fill=(150, 156, 163), width=1)
        scale_bar(d, v.s)
        z = (li + 1) * 0.03
        label(d, (VW - 40, 30), f"layer {li + 1} of {nl}", font(30, True), fill=(255, 230, 150), anchor="r")
        label(d, (VW - 40, 76), f"height {z:.2f} mm", font(22), anchor="r")
        # a side view of the parts growing
        x0, y0, x1, y1 = 30, H - 250, 30 + 520, H - 30
        d.rectangle((x0, y0, x1, y1), fill=(18, 21, 26, 235), outline=(90, 98, 110), width=2)
        d.text((x0 + 10, y0 + 8), "Side view, to scale", font=font(16, True), fill=(230, 234, 240))
        B = BEDS[self.bed]
        sx = (x1 - x0 - 40) / (B["well"][1] - B["well"][0])
        zb = y1 - 30
        hmax = max(p["height"] for p in self.prog.parts)
        szz = min(sx, (y1 - y0 - 70) / hmax)
        d.rectangle((x0 + 20, zb, x1 - 20, zb + 8), fill=(104, 108, 116))
        for p in self.prog.parts:
            hh = min(z, p["height"])
            a = x0 + 20 + (p["cx"] - p["sx"] / 2 - B["well"][0]) * sx
            bq = x0 + 20 + (p["cx"] + p["sx"] / 2 - B["well"][0]) * sx
            d.rectangle((a, zb - hh * szz, bq, zb), fill=(190, 196, 204), outline=(120, 126, 134))
        d.text((x1 - 170, y0 + 8), f"{hmax:.0f} mm at the end", font=font(15), fill=(200, 208, 216))
        bt = self.build_time()
        lines += [("h", f"Layer {li + 1} of {nl}"),
                  ("t", "Every layer: return, step down 30 µm, dose, spread, camera, scan; and a dwell if the plate is "
                        "above 205 °C. The hatch turns 67° each layer."),
                  ("k", ("This layer", f"{len(arr)} marks, {T:.1f} s of scanning")),
                  ("k", ("Whole build", bt)),
                  ("e", "Build time: process/out/build_times_v2.csv (estimate; the dwell depends on how much of the "
                        "beam the plate absorbs).")]

    def build_time(self):
        if self.key == "t3":
            return "~366 layers; see process/out/ft1t3-optics.md for its build time"
        return "0.9 h with no dwell; 1.2-4.4 h with the dwell the plate needs"


# ------------------------------------------------------------------------------------------------ the T3's build time
def t3_time():
    p = os.path.join(FT, "process", "out", "ft1t3-optics.json")
    try:
        j = json.load(open(p))
    except Exception:
        return None
    s = json.dumps(j)
    return s[:200]


# ------------------------------------------------------------------------------------------------ CLI
def render(key, out=None):
    cl = Clip(key)
    out = out or os.path.join(OUT, "ch", f"cu-{key}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import time
    t0 = time.time()
    for f in range(cl.n):
        pr.stdin.write(cl.frame(f).tobytes())
        if f % (FPS * 10) == 0:
            print(f"  cu-{key}: {f / FPS:6.1f}/{cl.n / FPS:.1f} s ({time.time() - t0:.0f} s elapsed)", flush=True)
    pr.stdin.close()
    pr.wait()
    print(f"cu-{key}: {cl.n / FPS:.1f} s -> {out}", flush=True)


def main():
    a = sys.argv[1:]
    if not a or a[0] == "plan":
        for k in CLIPS:
            cl = Clip(k)
            print(k, f"{cl.n / FPS:.1f} s", [(b[0], round(s, 1)) for b, s in zip(cl.beats, cl.starts)],
                  f"layer 1 {cl.T1:.3f} s")
        return
    if a[0] == "stills":
        cl = Clip(a[1])
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        for t in a[2:]:
            f = min(int(float(t) * FPS), cl.n - 1)
            p = os.path.join(OUT, "stills", f"cu-{a[1]}-{float(t):05.1f}.png")
            cl.frame(f).save(p)
            print(p)
        return
    if a[0] == "render":
        for k in a[1:]:
            render(k)


if __name__ == "__main__":
    main()
