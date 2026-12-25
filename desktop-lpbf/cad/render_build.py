"""Animated build of the low-profile desktop LPBF (lpbf_low.py, M50 module), from the parts as they arrive to the
finished machine on its VLM tray (issue #260, PR #266).

Chapters, each written as its own GIF, plus one MP4 of the whole run:
  1-kit        what arrives: stock for the machined parts, sheet for the welded parts, and the bought parts, by kind
  2-machining  the chamber body hogged out of a 6061-T6 block one operation at a time; the build module's spigot,
               flange and cylinder turned, cut and bored, TIG-welded and honed; the heater block, plate and piston
               head turned and drilled; then every other machined and sheet-metal part as one batch
  3-module     the heated build module: cartridges and thermocouples into the block, Macor break and shields,
               piston head and seals, screws, the plate twisted onto its bayonet, the stack into the bore, the gland
               flange screwed on, the rod end's feedthrough block and the striker
  4-process    the process module: base and feet, legs, chamber, plenums and overflow, Z stage, recoater (rail
               screws), the build module in along its swap path and its thumb screws, the lid on its O-ring with 20 M5
               screws in a star pattern, window stack, dosing and reservoir, door, optics bridge and scan head, guard
  5-tray       rack units in and screwed, the gas and vacuum module, hoses and lines, the tray dock; a closing orbit
  6-alloys, 7-powder: version 5, below

What is drawn here and not in lpbf_low.py: stock blanks (part bounding box plus a machining allowance, rounded up to a
stock size), cutting tools, weld beads and most screws. The model has no fasteners except the lid screws, so the
other screws mark where a joint is bolted, not a drawn hole pattern.

Run (headless):  xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/cad/render_build.py [chapter ...] [--quick]
  chapter: kit machining module process tray (default: all).  --quick: a few frames per step, for checking views.
Writes desktop-lpbf/cad/img/sequence/<n>-<chapter>.gif and build.mp4.

Version 4 (2026-11-30, for a talk): 4K frames streamed straight to H.264, one file per chapter, then joined:
  xvfb-run -a -s "-screen 0 3840x2160x24" python desktop-lpbf/cad/render_build.py machining --res=3840x2160 --stream=/tmp/v4
  (one process per chapter or group of chapters can run side by side), then
  python desktop-lpbf/cad/render_build.py --stream=/tmp/v4 --concat-only     ->  /tmp/v4/build.mp4 and /tmp/v4/build.json
  python desktop-lpbf/cad/render_build.py --stream=/tmp/v5 --post            ->  (version 5) img/sequence/build.mp4 at 1080p,
                                                                                 the GIFs, build-sheet.png, build-v5-sheet.jpg
  --res=WxH: frame size (default 880x540; labels, edge lines and captions scale with the height).
  --stream=DIR: frames go through ffmpeg into DIR/<n>-<chapter>.mp4 at 18 frames/s (ordinary shots twice, so they keep
  version 3's 9 frames/s pacing; camera orbits and 4th-axis indexing are rendered at the full 18), with a caption log
  <n>-<chapter>.json for the YouTube chapters. No GIFs or contact sheet in this mode.
What changed from version 3: captions are drawn by PIL over the frame (sharp, wrapped, on a soft panel) instead of VTK
text that ran off the right edge; the machining chapter holds one camera per setup (version 3 swung the camera 10-14 deg
per operation and snapped back, and jumped between the 4th axis's index and cut views), the cutter follows a smooth
serpentine instead of a new pseudo-random spot each frame, lathe work no longer spins 47 deg a frame, and the routine
early operations run 2-4x faster; the people are posed with relaxed hands (render_scale.POSES["relaxed"]) and a softer face.

Version 5 (2026-12-06): the model is built with the monitoring hardware (lpbf_low.build(monitoring=True)), so the frame's
machining carries the left- and back-wall ports (render_machining's MON:* ops) and the process chapter fits the viewport,
the purge tube with its lever, the back-wall light, the lid camera, the coaxial cage, the side camera and its hood, the
guard's light traps, fans and bulkhead, and the AE path (module chapter) and digitizer (tray chapter). The overflow bin
on its two cam shafts replaces version 4's funnel, KF-40 port, jar and toggle clamp, and the door's balance springs and
friction pack go on before the door. The brush cartridge comes from a second build(brush=True) (its parts exist only
there): it is in the kit and the machining batch, then stays off the machine (Stage.swap_in) until chapter 6. Two new
chapters:
  6-alloys     between alloys (powder-recovery.md): the door opened and left where it stops, the purge lever drawing
               the tube back out of the left liner, the blade cartridge out and the brush cartridge in, one sweep of the
               floor into the bin, the cranks' half turn and the bin sliding out
  7-powder     the step from the atomizer's collection pot to a reservoir and back from the bin, in a glovebox (modules.md
               3.1; proposed: decision 17 is open), drawn with simple shapes
The finale lists any part that would only appear in the closing blanket show (it should list none).
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import time

import cadquery as cq
import numpy as np
import pyvista as pv
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
MONITORING = True       # version 5: the model with the monitoring hardware (render_machining's MON:* ops read this)
BRUSH_KEYS = ("Brush holder", "Recoater brush strips", "Recoater brush bristles", "Brush-strip screws")
BRUSH_REG = {}          # joints.REGISTRY["blade"] of the brush build: the brush strips' four screws
import fasteners as FS  # noqa: E402
import joints as J  # noqa: E402
import lpbf_low as M  # noqa: E402
import module_params as MP  # noqa: E402
import render_low as R  # noqa: E402
import render_scale as RS  # noqa: E402  (soda can, steel rule, person, dimension lines)
import render_machining as RMACH  # noqa: E402  (chapter 2's chamber: frame + floor plate on a VF-4 with a 4th axis)

pv.OFF_SCREEN = True
OUT = HERE / "img" / "sequence"
GW, GH = 880, 540
QUICK = "--quick" in sys.argv


def _opt(name, default=None):
    """--name=value from the command line."""
    for a in sys.argv[1:]:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


if _opt("--res"):
    GW, GH = (int(v) for v in _opt("--res").lower().split("x"))
UI = GH / 540.0                    # every size below was tuned at 880 x 540
STREAM = _opt("--stream")          # a directory: chapters go straight to <n>-<chapter>.mp4 through ffmpeg
OUT_FPS = 18                       # stream mode: ordinary shots are written twice (version 3's 9 frames/s), fine moves once
R.EDGE_W = max(1.0, 0.75 * UI)     # feature edges: version 3 drew 1 px lines at 540 lines
RS.UI = UI
FONTS = {False: ["/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
         True: ["/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]}
INCH = 25.4
STOCK_COL = "#cfd4d9"      # mill-finish stock
SS_STOCK = "#b4bcc4"
TOOL_COL = "#d9b44a"       # TiN-coated cutter
HOLDER_COL = "#3a3f45"


def hexc(h):
    return R.hex2rgb(h) if isinstance(h, str) else h


def nf(n):
    """frames for a step (fewer with --quick)."""
    return max(2, n // 4) if QUICK else n


# ------------------------------------------------------------------ small matrix helpers
def T(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def rot3(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def Rax(axis, deg, c=(0, 0, 0)):
    m = np.eye(4)
    m[:3, :3] = rot3(axis, deg)
    c = np.asarray(c, float)
    m[:3, 3] = c - m[:3, :3] @ c
    return m


def align(n):
    """3x3 rotation taking +z to the unit vector n."""
    z = np.array([0.0, 0.0, 1.0])
    n = np.asarray(n, float) / np.linalg.norm(n)
    v, c = np.cross(z, n), float(np.dot(z, n))
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def ease(t):
    return R.ease(t)


def bbox(shape):
    b = shape.BoundingBox()
    return np.array([b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax])


def up(v, step):
    return step * math.ceil(v / step - 1e-9)


# ------------------------------------------------------------------ meshes drawn here
_FMESH = {}


def fastener_mesh(pn):
    """The McMaster part's light shape (fasteners.py), tessellated once: bearing plane at z = 0, head toward +z."""
    if pn not in _FMESH:
        _FMESH[pn] = R.tess(FS.shape(pn), 0.04, 0.3)
    return _FMESH[pn]


def reg(key, pn=None):
    """(part number, [(point, axis head->tip)]) of a joint in joints.REGISTRY; pn picks one of its extra parts."""
    r = J.REGISTRY[key]
    if pn is None or pn == r["pn"]:
        return r["pn"], r["items"]
    for q, it in r["extra"]:
        if q == pn:
            return q, it
    raise KeyError(f"{key}: {pn}")


def end_mill(d, flute=None, holder_d=None):
    """Tip at the origin, spindle along +z."""
    flute = flute or 2.5 * d
    hd = holder_d or max(28.0, 1.8 * d)
    m1 = pv.Cylinder(center=(0, 0, flute / 2), direction=(0, 0, 1), radius=d / 2, height=flute, resolution=20)
    m2 = pv.Cylinder(center=(0, 0, flute + 15), direction=(0, 0, 1), radius=d / 2 * 0.95, height=30, resolution=20)
    m3 = pv.Cone(center=(0, 0, flute + 42), direction=(0, 0, -1), height=24, radius=hd / 2, resolution=24)
    m4 = pv.Cylinder(center=(0, 0, flute + 70), direction=(0, 0, 1), radius=hd / 2, height=34, resolution=24)
    return [(m1, TOOL_COL), (m2, "#9aa3ab"), ((m3 + m4).triangulate(), HOLDER_COL)]


def drill(d, L=60.0):
    tip = pv.Cone(center=(0, 0, d * 0.3), direction=(0, 0, -1), height=d * 0.6, radius=d / 2, resolution=16)
    body = pv.Cylinder(center=(0, 0, d * 0.6 + L / 2), direction=(0, 0, 1), radius=d / 2, height=L, resolution=16)
    chuck = pv.Cylinder(center=(0, 0, d * 0.6 + L + 12), direction=(0, 0, 1), radius=max(9.0, d), height=24, resolution=20)
    return [((tip + body).triangulate(), TOOL_COL), (chuck, HOLDER_COL)]


def lathe_tool():
    """Insert tip at the origin, shank along +x."""
    ins = pv.Box((0, 10, -5, 5, -2, 2))
    shank = pv.Box((10, 90, -10, 10, -10, 10))
    return [(ins, TOOL_COL), (shank, HOLDER_COL)]


def arc_tube(r, z, phi_deg, rad=1.6, c=(0, 0, 0)):
    n = max(3, int(phi_deg / 6) + 2)
    th = np.radians(np.linspace(0, phi_deg, n))
    pts = np.c_[c[0] + r * np.cos(th), c[1] + r * np.sin(th), np.full(n, z)]
    return pv.Spline(pts, n * 2).tube(radius=rad, n_sides=10)


def coil(R_ring, r_tube, turns=1, pitch=0.0):
    n = 120 * max(1, int(turns))
    th = np.linspace(0, 2 * math.pi * turns, n)
    pts = np.c_[R_ring * np.cos(th), R_ring * np.sin(th), pitch * th / (2 * math.pi)]
    return pv.Spline(pts, n).tube(radius=r_tube, n_sides=12)


# ------------------------------------------------------------------ captions (PIL, over the rendered frame)
_FONT = {}
_OVL = {}


def _font(bold, px):
    if (bold, px) not in _FONT:
        from PIL import ImageFont
        f = None
        for path in FONTS[bold]:
            try:
                f = ImageFont.truetype(path, px)
                break
            except OSError:
                continue
        _FONT[(bold, px)] = f or ImageFont.load_default(size=px)
    return _FONT[(bold, px)]


def _wrap(draw, text, font, width):
    text = text.replace("  ", "\u2002")          # keep the wide gap after a chapter number ("2  Machining")
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if not cur or draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def caption_panels(title, sub, W, H):
    """[(x0, y0, rgba patch)]: the title top left and the sub caption bottom left, each wrapped to the frame's width on a
    soft white panel. Sizes are pixels at 1080 lines, scaled to H. Cached per caption."""
    key = (title, sub, W, H)
    if key in _OVL:
        return _OVL[key]
    from PIL import ImageDraw
    s = H / 1080.0
    pad, gap, rad = round(16 * s), round(9 * s), round(9 * s)
    scratch = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    out = []
    for text, bold, px, col, where in ((title, True, 33, (29, 39, 51, 255), "top"),
                                       (sub, False, 28, (36, 46, 56, 255), "bottom")):
        if not text or not text.strip():
            continue
        f = _font(bold, max(8, round(px * s)))
        lines = _wrap(scratch, text, f, W - 2 * pad - 2 * gap)
        asc, desc = f.getmetrics()
        lh = round((asc + desc) * 1.1)
        tw = int(math.ceil(max(scratch.textlength(ln, font=f) for ln in lines)))
        pw, ph = tw + 2 * gap, lh * len(lines) + 2 * gap - round((asc + desc) * 0.1)
        patch = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(patch)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=rad, fill=(255, 255, 255, 200))
        for k, ln in enumerate(lines):
            d.text((gap, gap + k * lh), ln, font=f, fill=col)
        y0 = pad if where == "top" else H - pad - ph
        out.append((pad, y0, np.asarray(patch, dtype=np.float32)))
    if len(_OVL) > 48:
        _OVL.pop(next(iter(_OVL)))
    _OVL[key] = out
    return out


def with_captions(img, title, sub):
    """The frame with its captions blended in (only the panels' pixels are touched)."""
    out = np.array(img, dtype=np.uint8, copy=True)
    H, W = out.shape[:2]
    for x0, y0, patch in caption_panels(title, sub, W, H):
        h, w = patch.shape[:2]
        h, w = min(h, H - y0), min(w, W - x0)
        a = patch[:h, :w, 3:4] / 255.0
        reg = out[y0:y0 + h, x0:x0 + w].astype(np.float32)
        out[y0:y0 + h, x0:x0 + w] = np.clip(reg * (1 - a) + patch[:h, :w, :3] * a + 0.5, 0, 255).astype(np.uint8)
    return out


class FrameSink:
    """Frames straight into ffmpeg (H.264 at OUT_FPS), so a 4K chapter never sits in memory, with a log of the captions
    (title, sub, first frame, frames) for the YouTube chapters."""

    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.n = 0
        self.log = []
        self.last = None
        self.proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{GW}x{GH}", "-r", str(OUT_FPS),
             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-tune", "animation", "-pix_fmt", "yuv420p",
             "-g", str(2 * OUT_FPS), "-movflags", "+faststart", str(self.path)], stdin=subprocess.PIPE)

    def write(self, img, reps, title, sub):
        if img.shape[:2] != (GH, GW):
            img = np.asarray(Image.fromarray(img).resize((GW, GH), Image.LANCZOS))
        b = np.ascontiguousarray(img, dtype=np.uint8).tobytes()
        for _ in range(reps):
            self.proc.stdin.write(b)
        if self.log and self.log[-1][0] == title and self.log[-1][1] == sub:
            self.log[-1][3] += reps
        else:
            self.log.append([title, sub, self.n, reps])
        self.n += reps
        self.last = img

    def close(self):
        self.proc.stdin.close()
        if self.proc.wait():
            raise RuntimeError(f"ffmpeg failed on {self.path}")
        self.path.with_suffix(".json").write_text(json.dumps({"fps": OUT_FPS, "frames": self.n, "size": [GW, GH],
                                                              "captions": self.log}, indent=1))
        print(f"wrote {self.path.name}: {self.n} frames ({self.n / OUT_FPS:.1f} s), {self.path.stat().st_size / 1e6:.1f} MB")


class _Fine:
    """with st.fine() as k: render k times the frames, each written once (stream mode: k = 2 at 18 frames/s)."""

    def __init__(self, st):
        self.st = st

    def __enter__(self):
        self.prev = self.st.rep
        if self.st.sink is not None:
            self.st.rep = 1
            return 2
        return 1

    def __exit__(self, *exc):
        self.st.rep = self.prev
        return False


# ------------------------------------------------------------------ the stage
class Stage:
    """The model's parts (all added once, shown and moved per frame) plus extra meshes; a frame list."""

    def __init__(self, parts, size=(GW, GH)):
        self.parts = parts
        self.sc = R.Scene(parts, size)
        self.pl = self.sc.pl
        self.frames = []
        self.extra = {}
        self.shown = set()
        self.mat = {}
        self.opac = {}
        self.hidden = set()          # parts never drawn in this animation (replaced by drawn screws)
        self.title, self.sub = "", ""
        self.sink = None             # FrameSink in stream mode
        self.rep = 1                 # frames written per shot (2 in stream mode, 1 inside st.fine())
        self.swap_in = set()         # version 5: the brush cartridge's parts, off the machine until chapter 6
        self.swap_out = set()        # the blade cartridge it replaces there

    def find(self, *keys, exclude=()):
        return [i for i, p in enumerate(self.parts) if any(k in p.name for k in keys) and not any(x in p.name for x in exclude)]

    def apply(self):
        for i, (a, e, s, p) in self.sc.actors.items():
            v = i in self.shown and i not in self.hidden
            m = self.mat.get(i, np.eye(4))
            op = self.opac.get(i, p.opacity)
            a.SetVisibility(v)
            a.user_matrix = m
            a.prop.opacity = op
            if e is not None:
                e.SetVisibility(v and op > 0.3)
                e.user_matrix = m
            if s is not None and s != "empty":
                s.SetVisibility(False)

    def add(self, key, mesh, color, opacity=1.0, edges=False, glow=False, **kw):
        self.remove(key)
        if mesh is None or mesh.n_points == 0:
            return
        props = dict(R.MAT)
        if glow:
            props.update(ambient=1.0, diffuse=0.0, specular=0.0)
        props.update(kw)
        acts = [self.pl.add_mesh(mesh, color=hexc(color), opacity=opacity, **props)]
        if edges:
            fe = mesh.extract_feature_edges(feature_angle=40, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
            if fe.n_points:
                acts.append(self.pl.add_mesh(fe, color=(0.12, 0.13, 0.15), line_width=R.EDGE_W, opacity=0.45))
        self.extra[key] = acts

    def add_multi(self, key, pieces):
        """pieces: [(mesh, color)] drawn as one movable group."""
        self.remove(key)
        acts = []
        for mesh, col in pieces:
            acts.append(self.pl.add_mesh(mesh, color=hexc(col), **R.MAT))
        self.extra[key] = acts

    def remove(self, key):
        for a in self.extra.pop(key, []):
            self.pl.remove_actor(a)

    def clear_extra(self, prefix=""):
        for k in [k for k in self.extra if k.startswith(prefix)]:
            self.remove(k)

    def move(self, key, m):
        for a in self.extra.get(key, []):
            a.user_matrix = m

    def show_extra(self, key, v=True):
        for a in self.extra.get(key, []):
            a.SetVisibility(v)

    def caption(self, text, sub=""):
        """Drawn over each frame by with_captions() (version 3 drew VTK text, which ran off the frame's right edge)."""
        self.title, self.sub = text, sub or ""

    def fine(self):
        return _Fine(self)

    def cam(self, focal, dist, az, el):
        self.sc.cam(R.orbit(focal, dist, az, el), focal)

    def shot(self, n=1):
        self.apply()
        img = with_captions(self.sc.shot(), self.title, self.sub)
        if self.sink is not None:
            self.sink.write(img, n * self.rep, self.title, self.sub)
            return
        for _ in range(n):
            self.frames.append(img)


class Screws:
    """The real screws of one joint (joints.REGISTRY), driven in along their axes, spinning, one after another."""

    def __init__(self, st, key, pn, items, color="#a9b1b9", order=None, offset=None):
        body = fastener_mesh(pn)
        self.st = st
        self.L = float(FS.CATALOG[pn].get("L", 10.0))
        off = np.zeros(3) if offset is None else np.asarray(offset, float)
        self.items = []
        for P, ax in items:
            n = -np.asarray(ax, float) / np.linalg.norm(ax)        # from the tip toward the head: the way it backs out
            a = st.pl.add_mesh(body, color=hexc(color), **R.MAT)
            self.items.append((a, np.asarray(P, float) + off, n))
        self.order = order or list(range(len(self.items)))
        self.last = [np.eye(4)] * len(self.items)
        st.extra[key] = [it[0] for it in self.items]
        self.set_all(0.0, visible=False)

    def set_one(self, j, u, visible=True):
        a, P, n = self.items[j]
        if u < 0.3:                      # approach along the axis, no spin
            off, spin = self.L + 40.0 * (1 - u / 0.3), 0.0
        else:
            w = (u - 0.3) / 0.7
            off, spin = self.L * (1 - w), 330.0 * w
        m = np.eye(4)
        m[:3, :3] = align(n) @ rot3((0, 0, 1), spin)
        m[:3, 3] = P + n * off
        self.last[j] = m
        a.user_matrix = m
        a.SetVisibility(visible)

    def shift(self, m):
        """Move every (seated) screw by m, e.g. with the sub-assembly they hold."""
        for j, it in enumerate(self.items):
            it[0].user_matrix = m @ self.last[j]

    def set_all(self, u, visible=True):
        for j in range(len(self.items)):
            self.set_one(j, u, visible)

    def drive(self, frames_each=6, overlap=0.5, shoot=None):
        """Drive every screw in `order`; shoot() renders one frame. Screws start `overlap` of a screw apart."""
        n = len(self.order)
        stride = max(1, int(round(frames_each * (1 - overlap))))
        total = stride * (n - 1) + frames_each
        if QUICK:
            total = min(total, 4)
        for f in range(total):
            for k, j in enumerate(self.order):
                if QUICK:
                    u = (f + 1) / total
                else:
                    u = (f + 1 - k * stride) / frames_each
                if u <= 0:
                    self.set_one(j, 0.0, visible=False)
                else:
                    self.set_one(j, min(u, 1.0))
            shoot()
        return self


def drive(st, key, shoot, pn=None, frames=5, overlap=0.5, order=None, offset=None, color="#a9b1b9", star=False):
    """Drive the screws of joint `key` (or its part `pn`)."""
    q, items = reg(key, pn)
    if star:
        order = star_order(np.array([np.asarray(P, float) for P, _ in items]))
    return Screws(st, f"s-{key}-{q}", q, items, color=color, order=order, offset=offset).drive(nf(frames), overlap, shoot)


def star_order(points):
    """Indices of bolts around a ring in a star (cross) tightening pattern: each next bolt opposite the last."""
    c = np.mean(points, axis=0)
    ang = [math.atan2(p[1] - c[1], p[0] - c[0]) for p in points]
    ring = list(np.argsort(ang))
    n = len(ring)
    order, used = [], set()
    step = [0, n // 2, n // 4, 3 * n // 4, n // 8, 5 * n // 8, 3 * n // 8, 7 * n // 8]
    for base in range(n):
        for s in step:
            k = (base + s) % n
            if k not in used:
                used.add(k)
                order.append(int(ring[k]))
    return order[:n]


# ------------------------------------------------------------------ classification and stock
def kind(p):
    """'stock' (machined from bar, block or plate), 'sheet' (cut, bent and welded), 'bought', 'context' or 'skip'."""
    n = p.name
    if "context" in p.tags:
        return "context"
    if "fastener" in p.tags:
        return "fastener"
    sheet_keys = ("inlet plenum +", "outlet plenum under", "liners", "Dose chute", "Gas knife", "Reservoir M (", "Reservoir M shutter",
                  "Radiation shields", "Laser guard panels", "Sliding guard door", "Rack side panels", "Umbilical duct",
                  "Operator panel box", "Overflow bin (316L", "Lift-out wall liner", "Liner pull tab", "LW cover-slide clip",
                  "LW purge channel", "light trap", "Hood duct", "Side camera hood", "Guard exhaust plenum", "Guard bulkhead plate",
                  "light shroud", "Upper-slot plenum (")
    if any(k in n for k in sheet_keys):
        return "sheet"
    if any(k in n for k in ("Thorlabs", "SM1-class")):        # bought optomechanics, even where drawn as 6061
        return "bought"
    if any(k in n for k in ("Overflow bin cam shafts", "Overflow bin cam crank", "Overflow bin cam lobes", "Overflow bin crank grip",
                            "Door balance shaft", "LW purge stop bracket", "LW purge lever")):
        return "stock"
    if p.mat in ("al6061", "mic6", "macor") and not p.mcm.startswith(("KF", "9572", "TSLOT", "SHEET")):
        return "stock"
    if p.mat == "ss316l" and any(k in n for k in ("Build module", "bottom flange", "Rod end", "Hollow piston rod")):
        return "stock"
    if "Striker" in n:
        return "stock"
    return "bought"


ROUND_KEYS = ("Build plate", "Heater block", "Piston head", "Window flange", "Window retaining", "Field-stop", "Hollow piston rod",
              "Rod end", "Striker", "bottom flange", "Macor", "Recoater floating bearing", "Recoater fixed bearing",
              "Recoater motor standoff", "Roller shaft seal", "Hinge pins", "dowel", "cam shafts", "cam lobes", "crank grip",
              "Door balance shaft")


def stock_blank(p):
    """(cq shape, label) for the stock a part is machined from (one blank per solid of a compound)."""
    sols = p.shape.Solids()
    if len(sols) > 1:
        bl = [_blank(s, p.name) for s in sols]
        return M.comp([b for b, _ in bl]), bl[0][1]
    return _blank(p.shape, p.name)


def _blank(shape, name):
    class _P:
        pass
    p = _P()
    p.shape, p.name = shape, name
    if any(k in name for k in ("square tube", "Hollow piston rod", "Enclosed beam tube")):
        b = bbox(shape)      # bought as tube and cut to length: the blank is the tube, a little long
        return shape.translate(cq.Vector(0, 0, 0)), "tube, cut to length"
    b = bbox(p.shape)
    dx, dy, dz = b[1] - b[0], b[3] - b[2], b[5] - b[4]
    c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2)
    if any(k in p.name for k in ROUND_KEYS):
        # axis = the longest-symmetric direction: these parts are all turned about z, except bearing housings (x)
        if any(k in p.name for k in ("Recoater floating", "Recoater fixed", "Recoater motor standoff", "Hinge pins")):
            D = up(max(dy, dz) + 3.0, INCH / 8)
            L = dx + 4.0
            s = M.cyl(D / 2, (b[0] - 2.0, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2), "x", L)
            return s, f"Ø{D / INCH:.3g} in. bar"
        D = up(max(dx, dy) + 3.0, INCH / 8)
        L = dz + 4.0
        s = M.cyl(D / 2, (c[0], c[1], b[4] - 2.0), "z", L)
        return s, f"Ø{D / INCH:.3g} in. bar"
    t = min(dx, dy, dz)
    # plate: thinnest dimension rounded up to a stock thickness, the others get a saw allowance
    thick = [x * INCH for x in (0.25, 0.375, 0.5, 0.625, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0)]
    tt = next((x for x in thick if x >= t + 1.5), t + 3.0)
    ext = [dx + 6.0, dy + 6.0, dz + 6.0]
    k = int(np.argmin([dx, dy, dz]))
    ext[k] = tt
    lo = [b[0] - (ext[0] - dx) / 2, b[2] - (ext[1] - dy) / 2, b[4] - (ext[2] - dz) / 2]
    s = M.box(lo[0], lo[0] + ext[0], lo[1], lo[1] + ext[1], lo[2], lo[2] + ext[2])
    return s, f"{tt / INCH:.3g} in. plate"


def sheet_blank(p):
    b = bbox(p.shape)
    dx, dy, dz = b[1] - b[0], b[3] - b[2], b[5] - b[4]
    area = max(p.shape.Area() / 2.0, 1.0)
    w = math.sqrt(area * max(dx, dy) / max(min(dx, dy), 1.0))
    h = area / w
    cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
    return M.box(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, b[4], b[4] + 1.5)


def union_bbox(shapes):
    """(x0, x1, y0, y1, z0, z1) round several cq shapes."""
    bs = np.array([bbox(sh) for sh in shapes])
    return (bs[:, 0].min(), bs[:, 1].max(), bs[:, 2].min(), bs[:, 3].max(), bs[:, 4].min(), bs[:, 5].max())


def tess(shape, tol=0.4):
    try:
        return R.tess(shape, tol, 0.4)
    except Exception:
        return None


def halfspace_keep(R_shape, axis, s):
    """The part of the removed volume the tool has not reached yet, when it has gone fraction s along axis."""
    b = bbox(R_shape)
    pad = 2.0
    lo, hi = b[0::2] - pad, b[1::2] + pad
    k = "xyz".index(axis[-1])
    sign = -1 if axis[0] == "-" else 1
    if sign < 0:   # tool moves toward -axis from the top: keep below the cut level
        cut = b[2 * k + 1] - s * (b[2 * k + 1] - b[2 * k])
        hi = hi.copy()
        hi[k] = cut
    else:
        cut = b[2 * k] + s * (b[2 * k + 1] - b[2 * k])
        lo = lo.copy()
        lo[k] = cut
    if hi[k] - lo[k] < 1e-3:
        return None, cut
    keep = M.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    try:
        return R_shape.intersect(keep), cut
    except Exception:
        return None, cut


def zigzag(f, b, axis, n=12):
    """The cutter's position over the removed volume's footprint at frame f of n: a serpentine, back and forth along the
    first cross axis with one step-over per pass (version 3 jumped to a new pseudo-random spot every frame)."""
    k = "xyz".index(axis[-1])
    others = [i for i in range(3) if i != k]
    passes = 1 if n < 6 else 2 if n < 10 else 3
    u = min(passes - 1e-6, (f + 0.5) / max(1, n) * passes)
    p = int(u)
    w = u - p
    along = w if p % 2 == 0 else 1.0 - w
    across = (p + 0.5) / passes
    pos = np.zeros(3)
    for i, v in zip(others, (along, across)):
        lo, hi = b[2 * i], b[2 * i + 1]
        m = min(6.0, (hi - lo) / 4)
        pos[i] = lo + m + v * (hi - lo - 2 * m)
    return pos, k


def machine_op(st, key, before, after, axis, tool, frames, color, caption, sub, cam, spin=None, tool_offset=0.0):
    """Animate one operation: `before` -> `after` (cq shapes); the removed volume shrinks along `axis` while a tool
    rides the cut. tool: 'mill' (end mill along the cut axis), 'drill', 'lathe', 'jet' or None. spin: rotate everything
    about the z axis through (x, y) = spin (a lathe)."""
    removed = None
    try:
        removed = before.cut(after)
    except Exception:
        pass
    am = tess(after)
    st.add(key, am, color, edges=True)
    rb = bbox(removed) if removed is not None else bbox(before)
    tool_pieces = None
    if tool == "mill":
        d = float(np.clip(min(rb[1] - rb[0], rb[3] - rb[2], rb[5] - rb[4]) * 0.5, 3.0, 16.0))
        tool_pieces = end_mill(d)
    elif tool == "drill":
        tool_pieces = drill(5.0)
    elif tool == "lathe":
        tool_pieces = lathe_tool()
    elif tool == "jet":
        tool_pieces = [(pv.Cylinder(center=(0, 0, 40), direction=(0, 0, 1), radius=6, height=80), HOLDER_COL),
                       (pv.Line((0, 0, 0), (0, 0, -30)).tube(radius=0.8), "#7fd3ff")]
    if tool_pieces:
        st.add_multi(key + "-tool", tool_pieces)
    st.caption(caption, sub)
    for f in range(frames):
        s = ease((f + 1) / frames)
        rest, cut = (None, 0.0)
        if removed is not None and s < 1.0:
            rest, cut = halfspace_keep(removed, axis, s)
        st.add(key + "-rest", tess(rest) if rest is not None else None, STOCK_COL if color != SS_STOCK else SS_STOCK)
        if tool_pieces:
            pos, k = zigzag(f, rb, axis, frames)
            done = s >= 1.0
            pos[k] = cut if not done else (rb[2 * k + 1] + 30 if axis[0] == "-" else rb[2 * k] - 30)
            if tool == "lathe":
                m = T((rb[1] + 0.5, (rb[2] + rb[3]) / 2, cut if not done else rb[5] + 20))
            elif tool == "jet":
                pos[2] = rb[5] + 3.0
                m = T(pos)
            else:
                n = np.zeros(3)
                n[k] = 1.0 if axis[0] == "-" else -1.0     # spindle points away from the material
                m = np.eye(4)
                m[:3, :3] = align(n)
                m[:3, 3] = pos + n * tool_offset
            st.move(key + "-tool", m)
        # spin (a lathe) is no longer drawn: 47 deg a frame at 9 frames/s read as a wobble, and a turned part looks the same
        cam(f / max(1, frames - 1))
        st.shot()
    st.remove(key + "-rest")
    st.remove(key + "-tool")
    return am


# ------------------------------------------------------------------ chapter 1: what arrives
CATS = [
    ("stock", "Stock to machine: 6061-T6 and MIC-6 plate and bar; 316L bar, tube and plate; 17-4 PH, 303 and 416 bar; Macor and acetal rod"),
    ("sheet", "Sheet to cut, bend and TIG-weld: 304 / 316L sheet and shim, 5052 guard panels"),
    ("motion", "Motion: rails, ball screws, servos, stepper, Z actuator, magnet, hinges, latches"),
    ("gas", "Vacuum and gas: KF fittings, clamps, valves, hoses, pump, blower, filter, O2 / dew point, argon"),
    ("optics", "Laser and optics: 500 W fiber laser, galvo, f-theta lens, collimator, shutter, windows, fiber"),
    ("elec", "Electronics, heaters and sensors: UPS, PC, DIN drawer, cartridges, thermocouples, sensors, camera"),
    ("frame", "Frames: {rack_u}U rack, T-slot guard frame, leveling mounts"),     # main() fills in the model's rack height
    ("seal", "Seals and fasteners: FKM O-rings and cord, felt and PTFE seals, and the McMaster screws, inserts and pins, by part number"),
]
# where each zone's label sits on the floor (mm: x from the zone's left edge, y toward the back from its front edge, or from its
# back edge for "back"). Labels are wider than the narrow zones and the rows run downhill to the right in the overview: in
# version 5 "Frames" sat on "Seals and fasteners", "Laser and optics" ran into the electronics label, and the rack units at the
# front of the electronics zone hid both. So the vacuum and gas label goes behind its zone, the optics' takes two lines that
# end before the rack, the electronics' sits a line lower, below the rack, the frames', motion's and seals' stand clear of their
# parts, and the stock's starts past the steel rule's "0 10 cm".
KIT_LABEL_AT = {"stock": (700.0, -110.0, "front"), "motion": (0.0, -400.0, "front"), "gas": (0.0, 140.0, "back"),
                "optics": (-120.0, -110.0, "front"), "elec": (0.0, -330.0, "front"), "seal": (0.0, -250.0, "front"),
                "frame": (0.0, -400.0, "front")}
KIT_FLOOR_LABEL = {"optics": "Laser and\noptics"}
KIT_ROW_GAP = 760.0          # between rows of zones (version 5: 260, no room for labels in front of a row)


def rack_units(parts):
    """The rack's height in U, read off the model's rack frame name ("19 in. rack frame (12U, 560 mm tall)"), so the
    captions follow the model (they said 10U for two rounds after the rack grew to 11U)."""
    for p in parts:
        m = re.search(r"rack frame \((\d+)U", p.name)
        if m:
            return int(m.group(1))
    raise ValueError("no rack frame in the model")


def kit_cat(p, k):
    n = p.name
    if k in ("stock",):
        return "stock"
    if k == "sheet":
        return "sheet"
    if any(x in n for x in ("rack frame", "Guard frame", "Leveling", "Guard door rail")):
        return "frame"
    if "purge fitting" in n:
        return "gas"
    if p.mat == "fkm" or any(x in n for x in ("O-ring", "Bore seal", "wiper", "Locating dowel")):
        return "seal"
    if any(x in n for x in ("laser source", "galvo", "f-theta", "Collimator", "shutter", "window", "Cover slide", "fiber",
                            "OD 7+", "Enclosed beam")):
        return "optics"
    if "DIN-rail" not in n and any(x in n for x in ("rail", "carriage", "ball screw", "ball nut", "servo", "stepper", "Z actuator", "Pot magnet",
                            "Hinge", "hinge", "latch", "Draw-latch", "Z carriage", "blade", "Door balance", "Door friction",
                            "Door drive", "crank grip", "retaining rings")):
        return "motion"
    if any(x in n for x in ("camera", "Camera")):
        return "elec"
    if any(x in n for x in ("KF", "pump", "blower", "HEPA", "O2", "Argon", "valve", "hoses", "line",
                            "Pressure transducer", "relief", "exhaust", "Chilled", "purge tube")):
        return "gas"
    return "elec"


def fastener_pile(p):
    """The fasteners of one part laid out in a grid, standing up: what arrives in the bag."""
    shp = FS.shape(p.mcm)
    b = shp.BoundingBox()
    n = len(p.shape.Solids())
    sp = max(b.xlen, b.ylen) + 3.0
    cols = max(1, math.ceil(math.sqrt(n)))
    return M.comp([shp.translate(cq.Vector((k % cols) * sp, (k // cols) * sp, -b.zmin)) for k in range(n)])


def kit_layout(st, z0=0.0):
    """Lay every part (or its stock / sheet blank / a coil for hoses) out on the floor, packed by category.
    Returns {part index: offset 4x4} for parts drawn as themselves, and the extra meshes it added."""
    items = {c: [] for c, _ in CATS}
    for i, p in enumerate(st.parts):
        k = kind(p)
        if k == "fastener":
            pile = fastener_pile(p)
            items["seal"].append(dict(i=i, shape=pile, color="#a9b1b9", b=bbox(pile), what="pile"))
            continue
        if k in ("context", "skip"):
            continue
        c = kit_cat(p, k)
        b = bbox(p.shape)
        long_thin = any(x in p.name for x in ("hoses", "Argon line", "O2 sample", "Process fiber", "Chilled-water", "Argon supply",
                                              "Pump exhaust"))
        if long_thin:
            r = 13.0 if "hoses" in p.name else 6.0 if "Chilled" in p.name else 4.0 if "fiber" in p.name else 3.2
            ring = 150.0 if r > 5 else 110.0
            mesh = coil(ring, r, turns=3, pitch=2.2 * r)
            mb = np.array(mesh.bounds)
            items[c].append(dict(i=i, mesh=mesh, color=p.color, b=mb, what="coil"))
            continue
        if k == "stock":
            s, lab = stock_blank(p)
            items[c].append(dict(i=i, shape=s, color=SS_STOCK if p.mat == "ss316l" or "Striker" in p.name else STOCK_COL,
                                 b=bbox(s), what="stock", label=lab))
        elif k == "sheet":
            s = sheet_blank(p)
            items[c].append(dict(i=i, shape=s, color=SS_STOCK if p.mat.startswith("ss") else STOCK_COL, b=bbox(s), what="sheet"))
        else:
            items[c].append(dict(i=i, b=b, what="part"))
    # pack each category into a zone (shelves), then the zones into rows
    gap = 25.0
    zones = []
    for c, title in CATS:
        its = sorted(items[c], key=lambda it: -(it["b"][3] - it["b"][2]))
        Wz = {"stock": 2300.0, "sheet": 1700.0, "gas": 1300.0, "frame": 1300.0}.get(c, 900.0)
        x = y = 0.0
        row_h = 0.0
        for it in its:
            w, h = it["b"][1] - it["b"][0], it["b"][3] - it["b"][2]
            if x > 0 and x + w > Wz:
                x, y = 0.0, y + row_h + gap
                row_h = 0.0
            it["at"] = (x, y)
            x += w + gap
            row_h = max(row_h, h)
        zw = max([it["at"][0] + it["b"][1] - it["b"][0] for it in its] + [200.0])
        zh = y + row_h
        zones.append(dict(c=c, title=title, items=its, w=zw, h=zh))
    # zones in rows across ~4.6 m
    X = Y = 0.0
    rowh = 0.0
    for z in zones:
        if X > 0 and X + z["w"] > 5600.0:
            X, Y = 0.0, Y + rowh + KIT_ROW_GAP
            rowh = 0.0
        z["at"] = (X, Y)
        X += z["w"] + 260.0
        rowh = max(rowh, z["h"])
    total_w = max(z["at"][0] + z["w"] for z in zones)
    total_h = max(z["at"][1] + z["h"] for z in zones)
    offs, labels = {}, []
    x_shift, y_shift = -total_w / 2, -total_h / 2
    for z in zones:
        zx, zy = z["at"][0] + x_shift, z["at"][1] + y_shift
        # y grows toward the back: put the first row at the front
        for it in z["items"]:
            tx, ty = zx + it["at"][0], zy + it["at"][1]
            b = it["b"]
            d = np.array([tx - b[0], ty - b[2], z0 - b[4]])
            it["off"] = d
            if it["what"] == "part":
                offs[it["i"]] = T(d)
        lx, ly, edge = KIT_LABEL_AT.get(z["c"], (0.0, -110.0, "front"))
        labels.append(((zx + lx, zy + ly + (z["h"] if edge == "back" else 0.0), z0 + 5.0), KIT_FLOOR_LABEL.get(z["c"], z["title"].split(":")[0])))
        z["centre"] = (zx + z["w"] / 2, zy + z["h"] / 2, z0)
    return zones, offs, labels, (total_w, total_h)


def scale_refs_kit(st, zones, tw, th):
    """A 1.75 m person at the front left of the layout, a soda can and a 300 mm rule beside the stock, and the chamber's
    blank dimensioned (the first animation gave no sense of size)."""
    z = zones[0]
    zx, zy = z["centre"][0] - z["w"] / 2, z["centre"][1] - z["h"] / 2
    pieces, labels = RS.steel_rule((zx, zy - 150.0, 0.0), (1, 0, 0))
    RS.add_refs(st, "kit-scale", pieces + RS.soda_can((zx - 110.0, zy + 40.0, 0.0)), labels)
    RS.add_refs(st, "kit-person", RS.person((-tw / 2 - 420.0, -th / 2 + 200.0, 0.0), facing=(0.3, -1.0, 0.0), pose="relaxed",
                                            colours=RS.SOFT_FACE))
    for it in z["items"]:
        if it["what"] == "stock" and st.parts[it["i"]].name.startswith("Process chamber body"):
            b = np.asarray(it["b"], float) + np.repeat(np.asarray(it["off"], float), 2)
            RS.add_dims(st, "kit-dims", RS.box_dims(b, pad=70.0))
            break


def chapter_kit(st):
    st.shown.clear()
    st.mat.clear()
    zones, offs, labels, (tw, th) = kit_layout(st)
    print(f"kit layout {tw:.0f} x {th:.0f} mm")
    floor = pv.Plane(center=(0, 0, -1.0), direction=(0, 0, 1), i_size=tw + 900, j_size=th + 900)
    st.add("kit-floor", floor, "#e9edf1", ambient=0.5)
    for z in zones:
        for it in z["items"]:
            if it["what"] == "part":
                continue
            mesh = it.get("mesh")
            if mesh is None:
                mesh = tess(it["shape"])
            if mesh is None:
                continue
            mesh = mesh.translate(it["off"], inplace=False)
            st.add(f"kit-{it['i']}", mesh, it["color"], edges=it["what"] != "coil")
            st.show_extra(f"kit-{it['i']}", False)
    focal = (0.0, 0.0, 0.0)
    dist = 1.15 * max(tw / 0.873, th / 0.536)
    scale_refs_kit(st, zones, tw, th)
    shown_extra = []
    for zi, z in enumerate(zones):
        for it in z["items"]:
            if it["what"] == "part":
                st.shown.add(it["i"])
                st.mat[it["i"]] = offs[it["i"]]
            else:
                shown_extra.append(f"kit-{it['i']}")
                st.show_extra(f"kit-{it['i']}", True)
        lab = labels[zi]
        st.pl.add_point_labels([lab[0]], [lab[1]], font_size=round(13 * UI), text_color="#1d2733", shape=None, show_points=False,
                               always_visible=True, name=f"kitlab{zi}")
        st.caption("1  What arrives: stock, sheet and bought parts for one machine (M50 module)", z["title"])
        st.cam(focal, dist, 4 + zi * 0.5, 62)
        st.shot(1 if QUICK else 4)
    with st.fine() as kf:            # camera moves: twice the frames at 18 frames/s in stream mode
        n28 = nf(28) * kf
        for f in range(n28):
            t = f / max(1, n28 - 1)
            st.caption("1  What arrives: stock, sheet and bought parts for one machine (M50 module)",
                       "Gray blocks and bars are stock for the custom parts; everything else arrives finished")
            st.cam(focal, dist * (1 - 0.25 * ease(t)), 8 + 20 * ease(t), 62 - 18 * ease(t))
            st.shot()
        # a closer look at each kind, one after another
        prev = np.array(focal, float)
        prev_d = dist * 0.75
        for zi, z in enumerate(zones):
            c = np.array(z["centre"], float)
            dz = float(np.clip(1.25 * max(z["w"] / 0.873, z["h"] / 0.536), 900.0, 3200.0))
            nz = nf(14) * kf
            for f in range(nz):
                t = ease(min(1.0, (f + 1) / (0.45 * nz)))
                zc = z if t > 0.6 or zi == 0 else zones[zi - 1]      # caption switches once the camera gets there
                head = zc["title"].split(":")[0]
                st.caption("1  What arrives: " + head[0].lower() + head[1:], zc["title"].split(": ", 1)[-1])
                st.cam(prev + (c - prev) * t, prev_d + (dz - prev_d) * t, 18 + 6 * f / nz, 50)
                st.shot()
            prev, prev_d = c, dz
    for zi in range(len(zones)):
        st.pl.remove_actor(f"kitlab{zi}")
    RS.remove_refs(st, "kit-scale")
    RS.remove_refs(st, "kit-person")
    RS.remove_dims(st, "kit-dims")
    st.clear_extra("kit-")
    st.shown.clear()
    st.mat.clear()


# ------------------------------------------------------------------ chapter 2: machining
def chapter_machining(st):
    st.shown.clear()
    st.mat.clear()
    # --- the chamber: through-frame and floor plate, setup by setup on a VF-4 with an HRT210 (render_machining.py) ---
    res = RMACH.chapter_chamber(st, sys.modules[__name__])
    print("chamber ops vs model:", {k: f"{100 * v:.3f} %" for k, v in res.items()})

    # --- the build module body: spigot from bar, flange from plate, cylinder from tube; TIG-weld; hone ---
    body = st.parts[st.find("Build module M50")[0]].shape
    zf = -MP.FLOOR_T
    zfb = zf - MP.FLANGE_T
    big = 300.0
    spig = body.intersect(M.box(-big, big, -big, big, zf, 1.0))
    flange = body.intersect(M.box(-big, big, -big, big, zfb, zf))
    lower = body.intersect(M.box(-big, big, -big, big, -400, zfb))
    r_tube = MP.MODULES["M50"]["bore"] / 2 + MP.MODULES["M50"]["wall"]
    tube = lower.intersect(M.cyl(r_tube + 0.005, (0, 0, -400), "z", 400 + zfb + 1))
    collar = lower.cut(M.cyl(r_tube + 0.005, (0, 0, -401), "z", 402 + zfb))
    tb = bbox(tube)
    cb_ = bbox(collar)
    col_stock = M.box(-cb_[1] - 3, cb_[1] + 3, -cb_[1] - 3, cb_[1] + 3, cb_[4], cb_[4] + 0.5 * INCH)       # 1/2 in. 316 plate
    spig_stock = M.cyl(2 * INCH, (0, 0, zf - 3.0), "z", MP.FLOOR_T + 6.0)                       # 4 in. 316 bar (9260K5)
    fl_stock = M.box(-70, 70, -62, 62, zfb, zfb + 0.5 * INCH)                                  # 1/2 in. 316 plate
    tube_stock = M.tube(2.25 * INCH / 2, 2.25 * INCH / 2 - 0.25 * INCH, (0, 0, tb[4] - 4.0), "z", tb[5] - tb[4] + 4.0)
    sep = {"spig": np.array([0, 0, 140.0]), "flange": np.array([0, 0, 60.0]), "tube": np.array([0, 0, -40.0]), "collar": np.array([0, 0, -110.0])}
    focal = (0.0, 0.0, -10.0)
    cap0 = "2  Machining: the M50 build module's spigot, flange and cylinder (316L)"
    st.caption(cap0, "Stock: 4 in. 316 bar (McMaster 9260K5), 1/2 in. 316 plate, 2-1/4 x 1/4 in. 316 tube (11119N55)")
    st.add("m-spig", tess(spig_stock).translate(sep["spig"], inplace=False), SS_STOCK, edges=True)
    st.add("m-fl", tess(fl_stock).translate(sep["flange"], inplace=False), SS_STOCK, edges=True)
    st.add("m-tube", tess(tube_stock).translate(sep["tube"], inplace=False), SS_STOCK, edges=True)
    st.add("m-col", tess(col_stock).translate(sep["collar"], inplace=False), SS_STOCK, edges=True)
    for f in range(nf(6)):
        st.cam(focal + np.array([0, 0, 40]), 820, -26, 22)
        st.shot()
    st.remove("m-spig")

    def camf(t):
        """one camera for the whole module body (version 3 swung 8 deg per operation and snapped back)"""
        st.cam(focal + np.array([0, 0, 40]), 820, -26, 22)

    def shifted(shape, v):
        return shape.translate(cq.Vector(*v))

    machine_op(st, "m-spig", shifted(spig_stock, sep["spig"]), shifted(spig, sep["spig"]), "-z", "lathe", nf(6), SS_STOCK,
               cap0, "Lathe: turn the spigot from the bar: Ø95.8 OD with its O-ring groove, Ø50.8 bore (rough), faces", camf, spin=(0, 0))
    st.add("m-spig", tess(shifted(spig, sep["spig"])), "#a2abb3", edges=True)
    st.remove("m-fl")
    machine_op(st, "m-fl", shifted(fl_stock, sep["flange"]), shifted(flange, sep["flange"]), "+x", "jet", nf(5), SS_STOCK,
               cap0, "Waterjet the Ø100 flange with its two screw tabs and dowel lugs; ream the dowel holes", camf)
    st.add("m-fl", tess(shifted(flange, sep["flange"])), "#a2abb3", edges=True)
    st.remove("m-tube")
    machine_op(st, "m-tube", shifted(tube_stock, sep["tube"]), shifted(tube, sep["tube"]), "-z", "lathe", nf(6), SS_STOCK,
               cap0, "Lathe: bore the tube from 1.75 to ~50.5 mm and turn the OD to 56.8 mm (3 mm wall)", camf, spin=(0, 0))
    st.add("m-tube", tess(shifted(tube, sep["tube"])), "#a2abb3", edges=True)
    st.remove("m-col")
    machine_op(st, "m-col", shifted(col_stock, sep["collar"]), shifted(collar, sep["collar"]), "+x", "jet", nf(5), SS_STOCK,
               cap0, "Waterjet the bottom collar ring; drill and tap its six M4 holes for the gland plate", camf)
    st.add("m-col", tess(shifted(collar, sep["collar"])), "#a2abb3", edges=True)
    # stack
    for f in range(nf(8)):
        t = ease((f + 1) / nf(8))
        st.move("m-spig", T(-sep["spig"] * t))
        st.move("m-fl", T(-sep["flange"] * t))
        st.move("m-tube", T(-sep["tube"] * t))
        st.move("m-col", T(-sep["collar"] * t))
        st.caption(cap0, "Stack on a fixture: spigot, flange, tube and collar on one mandrel so the bores line up")
        camf(0.5)
        st.shot()
    # weld: two circumferential seams
    zst_ = M.ML.zlevels()["z_stop"] if hasattr(M, "ML") else -92.0
    seams = [(28.6, zfb - 0.2), (48.2, zf - 0.2), (r_tube, zst_ + MP.COLLAR_T + 0.2)]   # tube under the flange; spigot; collar
    torch = [(pv.Cylinder(center=(0, 0, 45), direction=(0, 0, 1), radius=7, height=60), HOLDER_COL),
             (pv.Cone(center=(0, 0, 8), direction=(0, 0, -1), height=16, radius=7), "#c96f2a")]
    st.add_multi("torch", torch)
    nw = nf(16)
    for f in range(nw):
        t = (f + 1) / nw
        for j, (r, z) in enumerate(seams):
            phi = float(np.clip(t * 3 - j, 0, 1)) * 360.0
            if phi > 0:
                st.add(f"weld{j}", arc_tube(r, z, phi, 1.5), "#ff9a3c", glow=(phi < 360))
                if phi < 360:
                    a = math.radians(phi)
                    m = np.eye(4)
                    m[:3, :3] = align((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.8))
                    m[:3, 3] = (r * math.cos(a), r * math.sin(a), z)
                    st.move("torch", m)
        st.caption(cap0, "TIG-weld the flange and the bottom collar to the tube and the spigot to the flange (316L filler); stress-relieve; face the collar and tube end")
        camf(0.5 + 0.2 * t)
        st.shot()
    st.remove("torch")
    for j in range(3):
        st.add(f"weld{j}", arc_tube(seams[j][0], seams[j][1], 360.0, 1.5), "#8f8a80")
    # hone
    hone = [(pv.Cylinder(center=(0, 0, 0), direction=(0, 0, 1), radius=24.8, height=30, resolution=24), "#6b5b45"),
            (pv.Cylinder(center=(0, 0, 120), direction=(0, 0, 1), radius=6, height=210), HOLDER_COL)]
    st.add_multi("hone", hone)
    for a in st.extra.get("m-tube", []) + st.extra.get("m-spig", []) + st.extra.get("m-fl", []) + st.extra.get("m-col", []):
        a.prop.opacity = 0.45
    zb = bbox(body)
    nh = nf(12)
    for f in range(nh):
        z = zb[5] - 15 - (zb[5] - zb[4] - 30) * (0.5 - 0.5 * math.cos(f / nh * 4 * math.pi))
        st.move("hone", Rax((0, 0, 1), 37 * f) @ T((0, 0, z)))
        st.caption(cap0, "Hone the bore after welding: Ø50.80 H7, Ra <= 0.4 µm, so the plate keeps its 0.15 mm gap")
        camf(0.7)
        st.shot()
    st.remove("hone")
    for k in ("m-spig", "m-fl", "m-tube", "m-col", "weld0", "weld1", "weld2"):
        st.remove(k)

    # --- heater block, plate and piston head: turn then drill, side by side ---
    names = [("Heater block M50", -110.0), ("Build plate M50", 0.0), ("Piston head M50", 110.0)]
    cap1 = "2  Machining: heater block, build plate and piston head (6061-T6 from 2-1/4 in. bar)"
    shapes = []
    for nm, x in names:
        p = st.parts[st.find(nm)[0]]
        b = bbox(p.shape)
        sh = p.shape.translate(cq.Vector(x, 0, -(b[4] + b[5]) / 2))
        bb = bbox(sh)
        stock = M.cyl(2.25 * INCH / 2, (x, 0, bb[4] - 2.5), "z", bb[5] - bb[4] + 5.0)
        env = M.cyl((bb[1] - bb[0]) / 2, (x, 0, bb[4]), "z", bb[5] - bb[4])
        shapes.append((nm, x, sh, stock, env))
    focal = (0.0, 0.0, 0.0)

    def camh(t):
        """one camera for the three parts (version 3 swung 10 deg per operation and snapped back)"""
        st.cam(focal, 400, -16, 30)

    for j, (nm, x, sh, stock, env) in enumerate(shapes):
        st.add(f"h{j}", tess(stock), STOCK_COL, edges=True)
    for j, (nm, x, sh, stock, env) in enumerate(shapes):
        st.remove(f"h{j}")
        machine_op(st, f"h{j}", stock, env, "-z", "lathe", nf(4), STOCK_COL, cap1,
                   f"Lathe: face and turn {nm.split(' M50')[0].lower()} to size", camh, spin=(x, 0))
    for j, (nm, x, sh, stock, env) in enumerate(shapes):
        st.remove(f"h{j}")
        axis = "+z" if "Heater" in nm or "Piston" in nm else "-z"
        sub = {"Heater block M50": "Mill: drill 3 cartridge bores Ø6.1 and 3 thermocouple holes from below; bayonet socket from the top",
               "Build plate M50": "Mill: bayonet spigot and lugs underneath, rim groove for the gripper and the PTFE wiper",
               "Piston head M50": "Mill: bore-seal groove, rod socket, lead pockets under the heaters"}[nm]
        machine_op(st, f"h{j}", env, sh, axis, "drill" if axis == "+z" else "mill", nf(5), STOCK_COL, cap1, sub, camh)
        st.add(f"h{j}", tess(sh), "#b9c0c7", edges=True)
    for f in range(nf(5)):
        camh(1.0)
        st.shot()
    for j in range(3):
        st.remove(f"h{j}")

    # --- batch: every other machined part and every sheet part ---
    done = ("Process chamber body", "Build module M50", "Heater block", "Build plate", "Piston head")
    batch = [(i, p) for i, p in enumerate(st.parts) if kind(p) in ("stock", "sheet") and not any(k in p.name for k in done)]
    # lay them out in a grid on a bench, at their own size
    gap = 40.0
    x = y = 0.0
    rowh = 0.0
    lay = []
    for i, p in sorted(batch, key=lambda ip: -(bbox(ip[1].shape)[3] - bbox(ip[1].shape)[2])):
        b = bbox(p.shape)
        w, h = b[1] - b[0], b[3] - b[2]
        if x > 0 and x + w > 1900:
            x, y, rowh = 0.0, y + rowh + gap, 0.0
        lay.append((i, p, np.array([x - b[0], y - b[2], -b[4]])))
        x += w + gap
        rowh = max(rowh, h)
    W, Hh = 1900.0, y + rowh
    cap2 = "2  Machining: the other custom parts (CNC mill and lathe), and the sheet parts (laser-cut, bent, TIG-welded)"
    blanks = []
    for i, p, off in lay:
        o = off - np.array([W / 2, Hh / 2, 0])
        if kind(p) == "stock":
            s, _ = stock_blank(p)
        else:
            s = sheet_blank(p)
        blanks.append((i, p, o, s))
        mb = tess(s)
        if mb is not None:
            st.add(f"b{i}", mb.translate(o, inplace=False), SS_STOCK if p.mat.startswith("ss") else STOCK_COL, edges=True)
    with st.fine() as kf:
        nb = nf(14) * kf
        for f in range(nb):
            t = ease((f + 1) / nb)
            for i, p, o, s in blanks:
                if f == nb // 2:
                    st.remove(f"b{i}")
                    st.shown.add(i)
                    st.mat[i] = T(o)
                elif f < nb // 2:
                    for a in st.extra.get(f"b{i}", []):
                        a.prop.opacity = 1.0 - 0.6 * (f / (nb / 2))
            st.caption(cap2, "Base plates (MIC-6), legs, lid, door and its balance parts, optics bridge and posts, Z parts, recoater "
                             "parts and the brush cartridge, the overflow bin and its cam parts, window stack, dosing parts, reservoir, "
                             "liners, plenums, guard panels, the monitoring brackets, clamps and light traps")
            st.cam((0, 0, 0), 3900 - 500 * t, -10 + 20 * t, 50)
            st.shot()
        for f in range(nf(8) * kf):
            st.cam((0, 0, 0), 3400, 10 + f / kf, 50)
            st.shot()
    for i, p, o, s in blanks:
        st.remove(f"b{i}")
    st.shown.clear()
    st.mat.clear()


def orbit_cam(st, default_focal):
    """cam(t, d, az, el, f, daz): a view orbiting daz deg over a step (t 0 -> 1). Consecutive steps from the same view
    carry on one slow orbit; version 3 restarted each one, so the view snapped back daz deg between them."""
    state = {"key": None, "base": 0.0, "t": 0.0}

    def cam(t, d, az, el, f=None, daz=10):
        fo = np.asarray(f if f is not None else default_focal, float)
        key = (d, az, el, tuple(np.round(fo, 3)), daz)
        if key != state["key"]:
            state.update(key=key, base=0.0)
        elif t < state["t"] - 1e-9:
            state["base"] += state["t"]
        state["t"] = t
        st.cam(fo, d, az + daz * (state["base"] + t), el)
    return cam


# ------------------------------------------------------------------ chapter 3: the build module
def screw_items_from_solids(shape, face, n, sel=None):
    """One screw per solid of a compound, at the solid's centre on its `face` ('zmin', 'zmax', 'ymin', ...)."""
    out = []
    for s in shape.Solids():
        b = bbox(s)
        if sel and not sel(b):
            continue
        c = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])
        ax = "xyz".index(face[0])
        c[ax] = b[2 * ax] if face.endswith("min") else b[2 * ax + 1]
        out.append((c, n))
    return out


def fly(st, idxs, frames, frm, cam, caption, sub, xf=None, extra=None):
    """Parts idxs fly in from offset frm (3-vector or callable(i) -> 4x4 at t=0) to place."""
    for i in idxs:
        st.shown.add(i)
    for f in range(frames):
        t = ease((f + 1) / frames)
        for i in idxs:
            if xf is not None:
                st.mat[i] = xf(i, t)
            else:
                v = np.asarray(frm(i) if callable(frm) else frm, float)
                st.mat[i] = T(v * (1 - t))
            st.opac[i] = st.parts[i].opacity * (0.35 + 0.65 * t)
        if extra:
            extra(t)
        st.caption(caption, sub)
        cam(t)
        st.shot()
    for i in idxs:
        st.opac.pop(i, None)
        if xf is None:
            st.mat.pop(i, None)


def chapter_module(st):
    st.shown.clear()
    st.mat.clear()
    cap = "3  Assembly: the heated M50 build module"

    def cam(t, d=300, az=-35, el=18, fz=125.0):
        st.cam((0.0, 0.0, fz), d, az + 12 * t, el)

    F = st.find
    blk, cart, tc = F("Heater block M50"), F("Cartridge heaters M50"), F("Type K thermocouples M50")   # no thermal cutoff (electrical.md 13.4)
    mac, shd, head, seal = F("Macor standoff rings M50"), F("Radiation shields M50"), F("Piston head M50"), F("Bore seal M50")
    bins, springs = F("Heater-block helical inserts M50"), F("Disc springs under the stack screws M50")
    glo = F("Module M50 gland-plate O-ring")
    rod, rodend, strk = F("Hollow piston rod M50"), F("Rod end M50"), F("Striker disc M50")
    plate, wiper = F("Build plate M50"), F("Plate rim wiper M50")
    body, oring, bfl, handle = F("Build module M50"), F("Spigot O-ring"), F("Module M50 bottom flange"), F("Module M50 handle")
    lift = np.array([0, 0, 170.0])          # the piston stack is built above the cylinder, then lowered in
    stack = blk + bins + cart + tc + mac + shd + head + springs + seal + rod + plate + wiper

    def rise(dz):
        return lambda i, t: T(lift + np.array([0, 0, dz * (1 - t)]))

    fly(st, blk, nf(8), None, lambda t: cam(0.1 * t), cap, "Heater block (6061-T6) with its bayonet socket", xf=rise(45))
    fly(st, bins, nf(6), None, lambda t: cam(0.1, el=-6), cap, "Three M3 helical inserts (McMaster 91732A647) into the block's underside", xf=rise(-40))
    fly(st, cart, nf(10), None, lambda t: cam(0.1 + 0.1 * t, el=6), cap,
        "3 x 50 W, 24 V cartridge heaters (McMaster 3714N36) slide up into their Ø6.1 bores", xf=rise(-90))
    fly(st, tc, nf(10), None, lambda t: cam(0.2 + 0.1 * t, el=6), cap,
        "Type K thermocouples (control, edge, limit; McMaster 3871K606); the limit one trips the latching limit controller", xf=rise(-100))
    fly(st, mac + shd, nf(10), None, lambda t: cam(0.3 + 0.1 * t, el=10), cap,
        "Thermal break: three Macor standoffs, each three rings cut from 8489K75 rod, with the two polished 316 shields between them", xf=rise(-70))
    fly(st, head, nf(10), None, lambda t: cam(0.4 + 0.1 * t, el=10), cap, "Piston head: the cool side of the break", xf=rise(-80))
    fly(st, springs, nf(6), None, lambda t: cam(0.45, el=-10), cap, "A disc spring in each slotted counterbore of the head", xf=rise(-40))
    st.caption(cap, "M3 x 25 316 screws up through the head's radial slots, the Macor rings and shields, into the block's inserts")
    sc = drive(st, "stack_M50", lambda: (cam(0.5, el=-10), st.shot()), frames=7, offset=lift)
    def seal_xf(i, t):
        s_ = 0.86 + 0.14 * t
        return T(lift + np.array([0, 0, -40 * (1 - t)])) @ np.diag([s_, s_, 1.0, 1.0])
    fly(st, seal, nf(8), None, lambda t: cam(0.55), cap, "Bore seal: aramid felt and a carbon-filled PTFE scraper, stretched into its groove", xf=seal_xf)
    fly(st, rod, nf(8), None, lambda t: cam(0.6, d=520, fz=95), cap, "Hollow 316 piston rod; the heater and thermocouple leads run down inside it",
        xf=rise(-120))
    st.caption(cap, "Two M4 cup-point set screws (316) hold the rod in the head's socket")
    sc_rod = drive(st, "rod_M50", lambda: (cam(0.62, d=420, el=4, fz=95), st.shot()), frames=6, offset=lift)
    fly(st, wiper, nf(6), None, lambda t: cam(0.65, d=520, fz=110), cap, "PTFE rim wiper snapped onto the plate", xf=rise(90))

    def plate_xf(i, t):
        drop = np.array([0, 0, 60 * (1 - min(1.0, t / 0.6))])
        tw = 60.0 * (1 - max(0.0, (t - 0.6) / 0.4))      # lugs enter the slots 60 deg off, then turn to lock
        return T(lift + drop) @ Rax((0, 0, 1), tw)
    fly(st, plate, nf(14), None, lambda t: cam(0.7 + 0.1 * t, d=400, el=30, fz=150), cap,
        "Build plate onto the bayonet (graphite foil between), turned 60° to lock", xf=plate_xf)
    fly(st, body, nf(10), (0, 0, -140), lambda t: cam(0.8, d=700, fz=40), cap,
        "Welded and honed module body: spigot, flange, Ø50.8 cylinder and the bottom collar")
    fly(st, glo + bfl, nf(8), (0, 0, -80), lambda t: cam(0.8, d=700, el=4, fz=0), cap,
        "Gland plate with its double FKM rod gland (2-114) and a 1.78 mm FKM face O-ring, up against the collar")
    st.caption(cap, "Six M4 x 16 316 screws into the welded collar: the plate comes off to change the rod seals or clean out powder")
    drive(st, "gland_M50", lambda: (cam(0.85, d=600, el=-30, fz=-60), st.shot()), frames=5, star=True)
    fly(st, handle, nf(6), (0, -80, 0), lambda t: cam(0.85, d=600, el=-20, fz=-60), cap, "Handle under the gland plate, with an I-section grip block in front for the robot's gripper")
    drive(st, "handle_M50", lambda: (cam(0.86, d=600, el=-30, fz=-60), st.shot()), frames=5)

    def oring_xf(i, t):
        s_ = 0.9 + 0.1 * t
        return T((0, 0, 40 * (1 - t))) @ np.diag([s_, s_, 1.0, 1.0])
    fly(st, oring, nf(8), None, lambda t: cam(0.85, d=650, fz=20), cap, "FKM 2-238 O-ring into the spigot's groove", xf=oring_xf)
    nl = nf(16)
    for f in range(nl):
        t = ease((f + 1) / nl)
        for i in stack:
            st.mat[i] = T(lift * (1 - t))
        sc.shift(T(-lift * t))
        sc_rod.shift(T(-lift * t))
        st.caption(cap, "The heater stack goes into the bore from the top; the rod passes down through the gland")
        cam(0.9, d=650, fz=60 - 60 * t)
        st.shot()
    for i in stack:
        st.mat.pop(i, None)
    fly(st, rodend + strk, nf(10), (0, 0, -80), lambda t: cam(0.95, d=620, el=-12, fz=-80), cap,
        "Rod end: a 316L block welded to the rod, seven Solid Sealing weld-in feedthroughs on its front face "
        "(3 x FA11631 + 3 x FA11632 type K, 1 x FA10443 4-pin power); the 416 striker disc for the Z stage's pot magnet")
    st.caption(cap, "Three M3 x 10 316 flat-head screws hold the striker, flush with the magnet face")
    drive(st, "striker_M50", lambda: (cam(0.97, d=420, el=-30, fz=-120), st.shot()), frames=5)
    zpa = F("Zero-point arms M50", "Zero-point clamping pins M50")      # round 6: the module side of the two zero-point clamps
    fly(st, zpa, nf(10), (0, 0, -80), lambda t: cam(0.98, d=760, el=-14, fz=-80), cap,
        "Zero-point arms under the flange's two ears, each with a clamping pin (SCHUNK SPC mini 20 class) for the clamps under the floor")
    ae = F("AE waveguide M50", "AE cartridge M50", "AE spring M50", "AE sensor in the cartridge M50", "AE coaxial feedthrough M50")
    if ae:      # version 5: the monitoring hardware's acoustic-emission path (it rides with the piston)
        fly(st, ae, nf(10), (0, 0, -120), lambda t: cam(0.99, d=520, el=-16, fz=-100), cap,
            "Monitoring: the acoustic-emission path: a Ø3 316 waveguide up the hollow rod to the plate's spigot, a spring-loaded "
            "cartridge with a PICO sensor in the rod end, and a Microdot weld-in feedthrough for its cable")
    st.caption(cap, "Done: the module leaves and returns as one unit; S25 and L75 modules are built the same way")
    mb = union_bbox([st.parts[i].shape for i in body + bfl + handle + plate + rod + rodend])
    RS.add_refs(st, "mod-scale", RS.soda_can((mb[1] + 95.0, (mb[2] + mb[3]) / 2 + 40.0, mb[4])))
    RS.add_dims(st, "mod-dims", RS.box_dims(mb, which="xz", pad=45.0))
    with st.fine() as kf:            # version 3: 180 deg in 16 frames (11 deg a frame); now 3.5 s, smooth
        n = nf(32) * kf
        for f in range(n):
            st.cam((0.0, 0.0, -45.0), 700, -20 + 180 * ease((f + 1) / n), 14)
            st.shot()
    RS.remove_refs(st, "mod-scale")
    RS.remove_dims(st, "mod-dims")
    st.clear_extra("s-")
    st.clear_extra("weld")
    st.shown.clear()
    st.mat.clear()
    # from here on the module's screws are drawn as the model's own parts
    st.hidden.difference_update(i for i, p in enumerate(st.parts) if "fastener" in p.tags and p.group in ("module", "piston"))


# ------------------------------------------------------------------ version 5: the overflow bin, the wall ports
def drive_if(st, key, shoot, **kw):
    """drive() for a joint that may not be in this model's joints.REGISTRY (skipped, with a note, if it isn't)."""
    if key not in J.REGISTRY:
        print(f"note: no joint {key!r} in joints.REGISTRY; its screws are not driven")
        return None
    return drive(st, key, shoot, **kw)


def bin_state(st, state):
    """st.mat for the overflow bin's moving groups (bin, bincam, bincrank, bincrankl) at state {group: value}."""
    for i, p in enumerate(st.parts):
        if p.group in ("bin", "bincam", "bincrank", "bincrankl"):
            loc = M.part_location(p, state)
            if loc is None:
                st.mat.pop(i, None)
            else:
                st.mat[i] = R.loc_matrix(loc)


def released(t):
    """the bin's state t of the way from clamped (0) to released (1): both cranks a half turn, lobes and bin 3 mm down"""
    rel = M.BIN_RELEASED
    return {"bincam": rel["bincam"] * t, "bincrank": rel["bincrank"] * t, "bincrankl": rel["bincrankl"] * t,
            "bin": M.BIN["lift"] * t}


def chapter_bin_fit(st, cap, cam, ex):
    """Process chapter, version 5: the overflow bin under the floor (powder-recovery.md section 8): brackets, the front support
    and the sensor, the cam shafts with their lobes and cranks (released), the bin in over the shafts, the cranks' half turn."""
    F = st.find
    fb = (100.0, -45.0, -50.0)
    brk = F("Overflow bin cam brackets")
    fly(st, brk, nf(8), ex, lambda t: cam(t, 650, az=-24, el=6, f=fb), cap,
        "Overflow bin (powder-recovery.md): four 6061 cam brackets under the floor, each shimmed once so the clamped bin's "
        "flange meets the floor")
    st.caption(cap, "Two counterbored M4 x 12 316 screws up through each bracket into M4 x 6 helical inserts in the floor")
    drive_if(st, "bin_brackets", lambda: (cam(0.5, 600, az=-24, el=4, f=fb), st.shot()), frames=4, overlap=0.6)
    fs = (140.0, -100.0, -45.0)
    sup = F("Overflow bin shaft front support", "Overflow-bin sensor bracket", "Overflow-bin present sensor")
    fly(st, sup, nf(8), ex, lambda t: cam(t, 480, az=24, el=4, f=fs), cap,
        "On the front-right leg: the right shaft's front support (a C-shaped Ø5 bore) and the bin-present sensor on its bracket")
    st.caption(cap, "M4 screws from the front into the leg")
    drive_if(st, "bin_front_support", lambda: (cam(0.5, 450, az=26, el=4, f=fs), st.shot()), frames=4)
    drive_if(st, "jar_sensor", lambda: (cam(0.6, 450, az=26, el=4, f=fs), st.shot()), frames=4)
    cams = F("Overflow bin cam shafts", "Overflow bin shaft retaining rings", "Overflow bin cam lobes", "Overflow bin cam crank",
             "Overflow bin crank grip")
    rel = released(1.0)

    def shaft_xf(i, t):
        loc = M.part_location(st.parts[i], rel)
        return T((0, -220.0 * (1 - t), 0)) @ (R.loc_matrix(loc) if loc is not None else np.eye(4))
    fly(st, cams, nf(12), None, lambda t: cam(t, 700, az=-30, el=6, f=fb), cap,
        "Two Ø5 17-4 PH cam shafts slide in from the front through the brackets' bores, each with two eccentric lobes and a crank "
        "with an acetal grip at its front end; E-rings behind the back ends are the bin's stop", xf=shaft_xf)
    binp = [i for i, p in enumerate(st.parts) if p.group == "bin"]
    st.shown.update(binp)
    hi, lift = M.MOTION["bin"]["hi"], M.BIN["lift"]
    n = nf(16)
    for f in range(n):
        t = ease((f + 1) / n)
        loc = R.loc_matrix(M.group_location("bin", hi - (hi - lift) * t))
        for i in binp:
            st.mat[i] = loc
        st.caption(cap, "The overflow bin (welded 316L, ~260 cm³, FKM 2-047 face O-ring) slides in over the two shafts to its stop, "
                        "with its grip block in front for the robot")
        cam(t, 700, az=-30, el=6, f=fb)
        st.shot()
    n = nf(14)
    for f in range(n):
        bin_state(st, released(1.0 - ease((f + 1) / n)))
        st.caption(cap, "Each crank turned half a turn: the lobes lift the bin 3 mm and press its O-ring onto the floor round the slot")
        cam((f + 1) / n, 420, az=-14, el=8, f=(100.0, -135.0, -52.0))
        st.shot()
    for i in cams + binp:
        st.mat.pop(i, None)
    pre = F("AE preamplifier")
    if pre:
        fly(st, pre, nf(8), ex, lambda t: cam(t, 900, az=-40, el=-6, f=(-200.0, -200.0, -130.0)), cap,
            "Monitoring: the acoustic-emission preamplifier (40 dB) on the process base plate, under the chamber's front left")


def chapter_walls_monitoring(st, cap, cam, ex):
    """Process chapter, version 5: the monitoring parts on the left and back walls (the ports machined in chapter 2)."""
    F = st.find
    lws = F("LW cover slide (", "LW cover-slide clip", "LW purge channel")
    if not lws:
        return
    fly(st, lws, nf(8), ex, lambda t: cam(t, 650, az=-20, el=42, f=(-135.0, -18.0, 40.0)), cap,
        "Monitoring, left wall: a Ø30 fused-silica cover slide in a clip on the left liner, with a purge channel folded onto the clip")
    lwv = F("LW viewport gasket", "LW viewport window", "LW window clamp ring")
    fly(st, lwv, nf(8), ex, lambda t: cam(t, 650, az=-75, el=14, f=(-160.0, -19.0, 34.0)), cap,
        "The left wall's viewport from outside: an Ø40 x 4 mm fused-silica window on FKM gaskets, under a 6061 clamp ring (4 x M4)")
    purge = F("LW purge fitting", "LW purge tube", "LW purge stop bracket", "LW purge lever", "LW purge needle valve")
    fly(st, purge, nf(10), ex, lambda t: cam(t, 700, az=-62, el=24, f=(-185.0, -50.0, 80.0)), cap,
        "Purge tube: 1/8 in. 316, straight through an SAE-4 fitting with a sliding O-ring seal into the liner's Ø5 hole, a needle "
        "valve on its riser; a lever with its knob at the front draws it 10 mm out")
    bw = F("BW window gasket", "BW light window", "BW window clamp frame", "BW LED")
    fly(st, bw, nf(10), ex, lambda t: cam(t, 700, az=-150, el=20, f=(-135.0, 125.0, 40.0)), cap,
        "Monitoring, back wall: a fused-silica light window in a clamp frame, and an 850 nm LED with an asphere and a heat sink "
        "on a bracket above it")


# ------------------------------------------------------------------ chapter 4: the process module
def chapter_process(st):
    st.shown.clear()
    st.mat.clear()
    F = st.find
    cap = "4  Assembly: the process module"
    focal = np.array([0.0, 0.0, 20.0])
    _cam = orbit_cam(st, focal)

    def cam(t, d=1500, az=-28, el=24, f=None, daz=10):
        _cam(t, d, az, el, f, daz)

    def ex(i):
        return np.asarray(st.parts[i].explode, float)

    base, feet = F("Base plate, process"), F("Leveling mounts, process")
    fly(st, feet + base, nf(10), (0, 0, 250), lambda t: cam(t, 1900, el=30), cap,
        "MIC-6 base plate on four leveling mounts (McMaster 5537T983); their M8 stems thread up into the plate")
    legs = F("Chamber legs")
    fly(st, legs, nf(8), ex, lambda t: cam(0.6, 1800), cap, "Chamber legs (6061: three 30 x 30, and an 18 x 36 one at the front right beside the overflow bin's lane; each with a bore up its middle)")
    st.caption(cap, "Two M6 x 25 316 screws up through the base plate into each leg")
    drive(st, "legs_base", lambda: (cam(0.6, 1500, el=-20), st.shot()), frames=4, overlap=0.6)
    # the chamber is a through-frame on a bolted floor plate (chamber-construction.md): floor plate first, then its O-ring cord,
    # then the frame over the plate's pad onto the dowels, then the 18 floor screws from below
    flr = F("Chamber floor plate") + F("Helical inserts for the module screws", "Z-flange helical inserts", "Leg helical inserts",
                                      "Outlet-plenum helical inserts", "Overflow-bin bracket helical inserts", "Floor-plate dowels",
                                      "Zero-point post helical inserts")
    fly(st, flr, nf(10), ex, lambda t: cam(0.7, 1600), cap,
        "Floor plate (20 mm 6061) with its helical inserts and two pressed Ø6 dowels, onto the legs")
    st.caption(cap, "One M6 x 25 up each leg's bore into the floor plate, through the access holes in the base plate")
    drive(st, "legs", lambda: (cam(0.75, 1300, el=-24), st.shot()), frames=5)
    ring = F("Floor O-ring")
    fly(st, ring, nf(8), ex, lambda t: cam(0.7, 1000, el=50), cap,
        "Floor O-ring: 3.53 mm FKM cord with a vulcanized splice, pressed into the pad's 4.6 x 2.65 mm face gland")
    ch = F("Process chamber body") + F("Lid screw helical inserts")
    fly(st, ch, nf(12), ex, lambda t: cam(0.7, 1600), cap, "Through-frame lowered over the floor plate's 4 mm pad onto the two dowels")
    # scale: the chamber's outside dimensioned while it is on screen, and a soda can on the base plate from here on
    cb = union_bbox([st.parts[i].shape for i in F("Process chamber body", "Chamber floor plate")])
    RS.add_dims(st, "proc-dims", RS.box_dims(cb, pad=70.0))
    bp = union_bbox([st.parts[i].shape for i in base])
    RS.add_refs(st, "proc-can", RS.soda_can((bp[0] + 55.0, bp[2] + 55.0, bp[5])))
    st.caption(cap, f"The chamber is {cb[1] - cb[0]:.0f} x {cb[3] - cb[2]:.0f} x {cb[5] - cb[4]:.0f} mm outside (a soda can stands on the base plate)")
    for f in range(nf(8)):
        cam(0.7 + 0.04 * f, 1300, el=26)
        st.shot()
    st.caption(cap, "18 M4 x 16 316 screws up through U-notches in the floor plate into the frame's skirt (~1.1 N m), metal to metal")
    drive(st, "floor", lambda: (cam(0.75, 1300, el=-24), st.shot()), frames=3, overlap=0.75)
    RS.remove_dims(st, "proc-dims")
    under = F("outlet plenum", "Outlet plenum port", "Outlet plenum O-ring", "Module-present sensor", "Locating dowel")
    fly(st, under, nf(10), ex, lambda t: cam(t, 1300, az=-20, el=-14), cap,
        "Under the floor: the cross-flow outlet plenum, dowel pins and the module-present sensor")
    # version 5: the overflow bin on two cam shafts (powder-recovery.md), in place of version 4's funnel, KF-40 port, jar and clamp
    chapter_bin_fit(st, cap, cam, ex)
    # round 6 (hot-swap.md 3.2a): the two zero-point clamps that hold the module up, in place of its captive M6
    zp = F("Zero-point posts", "Zero-point module plates", "Zero-point clamping modules", "Zero-point push-in fittings",
           "Zero-point release valve", "Zero-point release-air line")
    fly(st, zp, nf(12), ex, lambda t: cam(t, 1200, az=-34, el=-12, f=(0, 0, -90)), cap,
        "Two SCHUNK NSE-HT mini 88-20 zero-point clamps under the floor, each on a plate and two posts; "
        "a 3/2 valve on the base plate opens them with 6 bar")
    # 2026-12-09: the LED bar is out of the chamber (decisions.md item 7); the upper slot's plenum, riser and valve go on with the
    # inlet plenum (item 8). The ports in the default model are still drawn by chapter_walls_monitoring (to be checked on re-render)
    inside = F("Lift-out wall liner", "Upper-slot", "Plate-height through-beam", "Fibre-head O-rings", "inlet plenum", "Inlet plenum port",
               "Inlet plenum O-ring", "Inlet-plenum helical inserts", "Inlet-plenum locating dowels", "Vacuum port",
               "Vacuum-port adapter helical inserts", "Vacuum-port adapter locating dowels", "Liner pull tab")
    fly(st, inside, nf(12), ex, lambda t: cam(t, 1300, az=-24, el=40), cap,
        "Lift-out 316L wall liners, through-beam fibers; inlet plenum and KF-25 ports welded on; the upper slot's plenum, riser and valve")
    chapter_walls_monitoring(st, cap, cam, ex)
    # recoater
    rail = F("Recoater guide rail", "Rail-hole bonded seal washers")
    fly(st, rail, nf(8), ex, lambda t: cam(t, 900, az=-8, el=38), cap, "Recoater: 15 mm guide rail on the back wall (McMaster 6709K33)")
    drive(st, "rail", lambda: (cam(0.6, 800, az=-8, el=34), st.shot()), frames=5, overlap=0.6)
    rec = F("Recoater carriage (", "Recoater ball screw", "Recoater ball nut", "Recoater carriage block", "Recoater fixed bearing",
            "Recoater floating bearing", "Recoater motor standoff", "Recoater servo", "Recoater motor bracket", "Recoater arm",
            "Recoater feedthrough spacer ring", "Recoater feedthrough O-rings", "Recoater shaft coupling", "Recoater bearing-cap O-ring",
            "Bearing-cap helical inserts", "Bearing-cap locating dowels", "Recoater position magnet", "Recoater sensor posts",
            "Recoater sensor clamps", "Recoater home and over-travel sensors", "Blade-cartridge dowels", "Blade-cartridge ball plungers")
    fly(st, rec, nf(14), ex, lambda t: cam(t, 1000, az=-10, el=36), cap,
        "Carriage, M12 ball screw (4566N101) through the side-wall bores and its bearings, ball nut, ClearPath servo")
    hold = F("Blade holder", "HSS recoater blade", "Blade-cartridge grip fin")
    fly(st, hold, nf(8), ex, lambda t: cam(t, 800, az=-30, el=36), cap, "Quick-swap blade holder and the HSS blade")
    st.caption(cap, "Blade: two M3 x 8 316 screws into the holder, heads 11-17 mm up, above the powder heap")
    drive(st, "blade", lambda: (cam(0.7, 600, az=30, el=24, f=(-100, 0, 20)), st.shot()), frames=5)
    # Z stage under the floor
    zst = F("Z mounting flange", "Z actuator", "Z bracket", "Z servo", "Z carriage", "Z lift arm", "Pot magnet", "Z sensor flag",
            "Z sensor bracket", "Z home and lower-limit sensors")
    fly(st, zst, nf(14), ex, lambda t: cam(t, 1200, az=-40, el=-12, f=(0, 40, -90)), cap,
        "Folded Z stage hung from the chamber floor: actuator, 2:1 belt fold, servo, lift arm with the pot magnet")
    st.caption(cap, "Z flange: four counterbored M5 x 12 316 screws into the floor's inserts")
    drive(st, "zmount", lambda: (cam(0.6, 1000, az=-40, el=-16, f=(0, 40, -90)), st.shot()), frames=5, order=[0, 3, 1, 2])
    # the build module comes in along its swap path (reverse), then the arm rises and the magnet takes the striker
    mod = [i for i, p in enumerate(st.parts) if p.group in ("module", "piston")]
    st.shown.update(mod)
    L = M.MOTION["module"]["hi"]
    nm_ = nf(22)
    for f in range(nm_):
        t = ease((f + 1) / nm_)
        loc = R.loc_matrix(M.group_location("module", L * (1 - t)))
        for i in mod:
            st.mat[i] = loc
        for i in F("Z carriage", "Z lift arm", "Pot magnet"):
            st.mat[i] = T((0, 0, MP.ZSTAGE_RELEASE))
        st.caption(cap, "The M50 module goes in along its swap path: in under the chamber, up into the Ø96 floor port; its two "
                        "clamping pins go up into the open zero-point clamps")
        cam(t, 1100, az=-34, el=-4, f=(0, -80, -60), daz=14)
        st.shot()
    for i in mod:
        st.mat.pop(i, None)
    # round 6: no screws here any more (the captive M6 are gone): the clamps' springs lock the pins when the release air is vented
    nz = nf(8)
    for f in range(nz):
        t = ease((f + 1) / nz)
        for i in F("Z carriage", "Z lift arm", "Pot magnet"):
            st.mat[i] = T((0, 0, MP.ZSTAGE_RELEASE * (1 - t)))
        st.caption(cap, "Air off: the zero-point clamps' springs lock both pins and hold the module up (2 x 0.5 kN; the dowels locate it); "
                        "the Z arm rises and its magnet takes the striker")
        cam(0.9, 900, az=-30, el=-18, f=(0, 0, -60))
        st.shot()
    for i in F("Z carriage", "Z lift arm", "Pot magnet"):
        st.mat.pop(i, None)
    # gas knife and chute under the lid line, then the lid
    pre = F("Gas knife", "Dose chute", "Lid O-ring")
    fly(st, pre, nf(10), ex, lambda t: cam(t, 1200, az=-20, el=46), cap, "Gas knife and dose chute; the FKM cord pressed into the lid gland")
    lid = F("Chamber lid (") + F("Window-flange helical inserts", "Metering-base helical inserts")
    fly(st, lid, nf(10), ex, lambda t: cam(t, 1200, az=-20, el=46), cap, "Lid (6061-T6, 16 mm), with its helical inserts, onto the O-ring")
    st.caption(cap, "Twenty M5 x 25 316 screws into M5 helical inserts, tightened in a star pattern")
    drive(st, "lid", lambda: (cam(0.5, 1000, az=-16, el=55), st.shot()), frames=5, overlap=0.8, star=True)
    win = F("Field-stop", "Window flange", "Window-flange O-ring")
    fly(st, win, nf(8), ex, lambda t: cam(t, 700, az=-20, el=48, f=(0, 0, 130)), cap, "Field stop and window flange")
    st.caption(cap, "Six counterbored M4 x 16 316 screws into M4 x 4 inserts (the drawer slot is 5 mm under the lid top)")
    drive(st, "window", lambda: (cam(0.5, 600, az=-20, el=50, f=(0, 0, 140)), st.shot()), frames=5, order=[0, 3, 1, 4, 2, 5])
    win2 = F("Window O-ring", "Ø2 in. fused-silica window", "Window retaining ring", "Window clamp ring, upper")
    fly(st, win2, nf(10), ex, lambda t: cam(t, 700, az=-20, el=48, f=(0, 0, 130)), cap, "FKM O-ring, Ø2 in. fused-silica window, retaining ring")
    drive(st, "window_ring", lambda: (cam(0.6, 600, az=-20, el=50, f=(0, 0, 140)), st.shot()), frames=5, order=[0, 3, 1, 4, 2, 5])
    drw = F("Cover-slide drawer", "Cover slide (", "Drawer O-ring", "Drawer-closed sensor", "Drawer latches", "Drawer latch receptacles",
            "Drawer latch wing head")
    fly(st, drw, nf(10), ex, lambda t: cam(t, 800, az=-30, el=30, f=(0, -60, 120)), cap,
        "Cover-slide drawer slides into the lid's front edge (fused-silica slide, FKM seal)")
    dose = F("Metering base", "NFC reader", "Dovetail rails", "Roller shaft seal", "Dosing stepper", "Side reservoir port",
             "Reservoir-docked sensor", "Load cell", "Roller shaft: magnetic-fluid", "Roller feedthrough O-ring", "Roller drive coupling", "Metering-base O-ring",
             "Metering-base dock-face O-ring")
    fly(st, dose, nf(12), ex, lambda t: cam(t, 800, az=-40, el=40, f=(-90, 0, 170)), cap,
        "Dosing: metering base with its fluted roller and stepper, dovetail dock on a load cell, NFC reader")
    drive(st, "dose", lambda: (cam(0.6, 700, az=-40, el=44, f=(-90, 0, 170)), st.shot()), frames=5, order=[0, 3, 1, 2])
    res = [i for i, p in enumerate(st.parts) if p.group == "cartridge"]
    fly(st, res, nf(12), None, lambda t: cam(t, 800, az=-40, el=30, f=(-90, -40, 200)), cap,
        "Reservoir M (97 cm³) slides in on the dovetail; the dock's cam opens its shutter",
        xf=lambda i, t: T((0, -160 * (1 - t), 0)))
    for i in res:
        st.mat.pop(i, None)
    top = F("Camera viewport", "Layer camera", "Pressure transducer", "Overpressure relief", "Camera adapter O-ring", "Camera window")
    fly(st, top, nf(10), ex, lambda t: cam(t, 900, az=-10, el=40), cap, "Layer camera on its viewport, pressure transducer, relief valve")
    # the lid camera's Pi stands on the optics bridge (monitoring_parts), so it goes on with PB2, after the bridge
    lp = F("LP adapter boss", "LP adapter O-ring", "LP window", "LP cover slide", "LP camera", "G-10 thermal break ring",
           exclude=("LP camera's Pi",))
    if lp:
        fly(st, lp, nf(10), ex, lambda t: cam(t, 650, az=-30, el=34, f=(-55, 80, 185)), cap,
            "Monitoring, on the lid: a camera looking down at the plate through its own fused-silica window and cover slide in a "
            "boss on the lid, its filters on a G-10 ring")
    # door: hinges, then the door swings shut from open
    hk = F("Door hinge knuckles on the chamber", "Hinge pins", "Draw-latch strikes")
    fly(st, hk, nf(8), ex, lambda t: cam(t, 1000, az=-12, el=12, f=(0, -100, 40)), cap, "Hinge knuckles on the chamber front, latch strikes on its sides")
    # version 5 (decisions.md item 11): the door's balance: a torsion spring at each end of the hinge axis, a friction pack at the right
    bal = F("Door balance springs", "Door balance spring covers", "Door balance housing, right", "Door friction facings",
            "Door balance spring seat, left", "Door drive bracket", "Door drive:")
    fly(st, bal, nf(10), ex, lambda t: cam(t, 950, az=-30, el=14, f=(0, -120, 0)), cap,
        "Door balance: a torsion spring at each end of the hinge axis under a cover, the right one's fixed end in a housing with the "
        "friction facings; the pneumatic door drive and its bracket on the left")
    door = [i for i, p in enumerate(st.parts) if p.group == "door"]
    st.shown.update(door)
    nd = nf(16)
    for f in range(nd):
        t = ease((f + 1) / nd)
        ang = M.P["door_open_deg"] * (1 - t)
        m = R.loc_matrix(M.group_location("door", ang)) if ang > 0 else np.eye(4)
        for i in door:
            st.mat[i] = T((0, -200 * (1 - min(1.0, 2 * t)), 0)) @ m if t < 0.5 else m
        st.caption(cap, "Drop-down door on its hinges (FKM face seal): the springs balance it, the friction pack on the right holds it "
                        "wherever it is left; two draw latches close it")
        cam(t, 1000, az=-12, el=12, f=(0, -100, 40))
        st.shot()
    for i in door:
        st.mat.pop(i, None)
    # the hinge and latch screws follow McMaster 1151A87's and 1807A61's own hole patterns, which the model doesn't draw yet
    # optics bridge
    posts = F("Optics bridge posts")
    fly(st, posts, nf(8), ex, lambda t: cam(t, 1700, az=-30, el=26, f=(-50, 0, 60)), cap,
        "Optics bridge posts (60 x 60 x 5 square tube, end caps welded in) on the base plate")
    drive(st, "bridge_base", lambda: (cam(0.5, 1600, az=-30, el=-16, f=(-50, 0, -100)), st.shot()), frames=4, overlap=0.6)
    bridge = F("Optics bridge (")
    fly(st, bridge, nf(10), ex, lambda t: cam(t, 1700, az=-30, el=30, f=(-50, 0, 120)), cap, "Optics bridge (6061, 25 mm): first mode 128 Hz in the FEA, with the vendors' optics masses")
    drive(st, "bridge", lambda: (cam(0.5, 1500, az=-30, el=40, f=(-50, 0, 150)), st.shot()), frames=4, overlap=0.6)
    galvo = F("2-axis galvo", "Galvo riser plate", "f-theta adapter ring", "f-theta focus shims")
    fly(st, galvo, nf(10), ex, lambda t: cam(t, 1100, az=-25, el=30, f=(-60, 0, 230)), cap,
        "2-axis galvo scan head on its riser plate on the bridge; the f-theta adapter ring and focus shims under the bridge")
    pb2 = F("PB2 process-module box", "PB2 vent fan", "LP camera's Pi")
    if pb2:
        fly(st, pb2, nf(8), ex, lambda t: cam(t, 1100, az=-30, el=32, f=(60, 110, 230)), cap,
            "PB2, the process module's electronics box on the bridge (Pi 5, NFC and load-cell boards, sensor amplifier, M12 "
            "junction), with a 40 mm vent fan; the lid camera's own Raspberry Pi 5 beside it")
    lens = F("f-theta lens")

    def lens_xf(i, t):
        return T((0, 0, -60 * (1 - t))) @ Rax((0, 0, 1), 540 * (1 - t))
    fly(st, lens, nf(12), None, lambda t: cam(t, 900, az=-25, el=12, f=(0, 0, 200)), cap,
        "f = 160 mm f-theta lens threads up into the galvo through the bridge", xf=lens_xf)
    for i in lens:
        st.mat.pop(i, None)
    calib = F("Calibration power head", "Calibration stand for the power head")
    if calib:
        fly(st, calib, nf(8), ex, lambda t: cam(t, 800, az=-25, el=40, f=(0, 0, 60)), cap,
            "The water-cooled 500 W power head on its stand on the plate, for the laser's power calibration")
    beam = F("Enclosed beam tube", "Safety shutter", "Collimator", "Process fiber", "Coaxial-monitoring dichroic", "Fold mirror")
    fly(st, beam, nf(12), ex, lambda t: cam(t, 1300, az=-30, el=30, f=(-150, 0, 230)), cap,
        "Beam tube, safety shutter and beam dump, collimator (QBH) on its V-mount, armored process fiber")
    cox = F("Coaxial cube", "Coaxial lens tubes", "Coaxial camera", "Photodiode B", "Photodiode A", "Cage rods", "Beam trap on cube 1")
    if cox:
        fly(st, cox, nf(12), ex, lambda t: cam(t, 800, az=-35, el=30, f=(-270, -60, 265)), cap,
            "Monitoring, on the bridge: the coaxial cage after the scan head's dichroic cube: two more cubes, a camera arm, photodiode "
            "arms at 700 and 900 nm, cage rods and a beam trap")
    scam = F("G-10 thermal break under", "Side camera bracket", "Side camera wedge", "Side high-speed camera", "Side camera lens",
             "Side camera filters")
    if scam:
        fly(st, scam, nf(12), ex, lambda t: cam(t, 950, az=-55, el=18, f=(-250, -30, 40)), cap,
            "Monitoring: the side high-speed camera (Chronos 2.1-HD) on a 6061 bracket with a fixed 13° wedge, over a G-10 thermal "
            "break, looking in through the left-wall viewport")
    guard = F("Guard frame", "Laser guard panels", "Guard door rail", "Guard door carriages", "Guard door stiffeners", "Sliding guard door", "OD 7+", "Guard-locking", "Operator panel box",
              "E-stop", "Key switch", "Emission indicator", "Reset button", "Guard-door handle", "AprilTag plates", "Guard-position switch")
    fly(st, guard, nf(14), ex, lambda t: cam(t, 2200, az=-26, el=24, f=(0, 0, 80)), cap,
        "Class 1 laser guard: T-slot frame, 1.5 mm aluminum panels, sliding door with an OD 7+ window, guard lock")
    gmon = F("Guard inlet light trap", "Guard exhaust light trap", "Guard inlet filter", "Hood duct", "Side camera hood", "Hood fan",
             "Guard exhaust plenum", "Guard exhaust fans")
    if gmon:
        fly(st, gmon, nf(12), ex, lambda t: cam(t, 2000, az=-150, el=26, f=(-60, 120, 120)), cap,
            "Monitoring, on the guard: chevron light traps over its air inlet and exhaust, a foam filter, two exhaust fans in a "
            "plenum, and a hood with a fan over the side camera")
    bulk = F("Guard bulkhead")
    if bulk:
        fly(st, bulk, nf(10), ex, lambda t: cam(t, 1300, az=-150, el=24, f=(-310, 210, 290)), cap,
            "The guard's cable bulkhead: isolated BNC, RJ45 and M12 feedthroughs and a split cable entry behind a light shroud")
    RS.remove_refs(st, "proc-can")


# ------------------------------------------------------------------ chapter 5: rack, gas, dock; finale
def chapter_tray(st):
    F = st.find
    cap = "5  Assembly: rack and gas modules, hoses and the tray dock"
    if not st.shown:      # run on its own: the process module is already built
        st.hidden.clear()
        st.shown.update(i for i, p in enumerate(st.parts) if (p.step <= 9 or p.step == 12) and i not in st.swap_in)
        st.shown.difference_update(F("Rack side panels", "19 in. rack", "UPS", "Fiber laser source", "Scan + laser", "DIN-rail",
                                     "Operator panel", "E-stop", "Key switch", "Emission", "Reset"))

    def ex(i):
        return np.asarray(st.parts[i].explode, float)

    _cam = orbit_cam(st, (0, 0, 40))

    def cam(t, d=3600, az=20, el=26, f=(0, 0, 40), daz=10):
        _cam(t, d, az, el, f, daz)

    tray = F("VLM tray")
    fly(st, tray, nf(10), (0, 0, -260), lambda t: cam(t, 3800, az=20, el=30), cap, "The finished process module stands on the VLM tray (2450 x 864 mm)")
    rack = F("19 in. rack frame")
    fly(st, rack, nf(8), (0, 0, 300), lambda t: cam(t, 2200, az=-30, el=22, f=(-700, 0, 40)), cap, f"{rack_units(st.parts)}U 19 in. rack on the left of the tray")
    units = F("UPS (", "Fiber laser source", "Scan + laser controller", "DIN-rail drawer")
    for i in units:
        fly(st, [i], nf(7), ex, lambda t: cam(0.3, 2000, az=-26, el=16, f=(-700, -100, 40)), cap,
            "Rack: " + st.parts[i].name.split(" (")[0] + {"L1": " (as quoted: 4U, air-cooled)"}.get(st.parts[i].bom, "")
            + "; cage-nut screws not drawn")
    dig = F("Digitizer PicoScope", "Sync breakout box")
    if dig:
        din = F("DIN-rail drawer")          # they sit inside the drawer: drawn see-through while they go in, then solid again
        for i in din:
            st.opac[i] = 0.22
        fly(st, dig, nf(8), (0, -300, 0), lambda t: cam(0.35, 1700, az=-26, el=30, f=(-760, 150, 190)), cap,
            "Monitoring: a PicoScope 4444 digitizer and the sync breakout box on the 4U drawer's floor (the drawer drawn see-through)")
        for i in din:
            st.opac.pop(i, None)
    rest = F("Rack side panels", "Operator panel", "E-stop", "Key switch", "Emission indicator", "Reset button")
    fly(st, [i for i in rest if i not in st.shown], nf(8), ex, lambda t: cam(t, 2200, az=-30, el=20, f=(-700, 0, 40)), cap,
        "Vented side panels; operator panel with E-stop, key switch, emission lamp and reset")
    gasb = F("Base plate, gas", "Leveling mounts, gas")
    fly(st, gasb, nf(8), ex, lambda t: cam(t, 2400, az=24, el=28, f=(700, 0, 0)), cap,
        "Gas and vacuum module: MIC-6 base on McMaster 5537T983 leveling mounts (units' own screws not drawn)")
    gas = [i for i, p in enumerate(st.parts) if p.step == 10 and i not in gasb]
    fly(st, gas, nf(16), ex, lambda t: cam(t, 2400, az=24, el=28, f=(700, 0, 0)), cap,
        "Dry scroll pump, sealed blower, cyclone + HEPA housing, O2 / dew-point box, argon manifold and regulator")
    hoses = [i for i, p in enumerate(st.parts) if p.step == 11]
    fly(st, hoses, nf(14), ex, lambda t: cam(t, 2600, az=10, el=34, f=(350, 0, 20)), cap,
        "KF-25 bellows for the gas loop and vacuum, vacuum valve, 1/4 in. argon and 1/8 in. O2 sample lines")
    dock = [i for i, p in enumerate(st.parts) if p.step == 13]
    fly(st, dock, nf(12), ex, lambda t: cam(t, 3600, az=18, el=30), cap, "Tray dock (power, Ethernet, argon, water, exhaust) and umbilicals")
    late = [i for i in range(len(st.parts)) if st.parts[i].step <= 13 and i not in st.shown and i not in st.hidden
            and i not in st.swap_in]
    print(f"finale: {len(late)} parts appear only in the closing show" + "".join(f"\n  {i} step {st.parts[i].step}: {st.parts[i].name[:90]}"
                                                                           for i in late))
    st.shown.update(i for i in range(len(st.parts)) if st.parts[i].step <= 13 and i not in st.swap_in)
    bb = M.envelope([p for i, p in enumerate(st.parts) if i not in st.swap_in])
    st.caption(f"The desktop LPBF on its VLM tray: {bb.zmax - M.Z_TRAY:.0f} mm tall, three modules side by side",
               "From stock and parts to a finished machine")
    ox, oy = M.TRAY["outer"][0] / 2, M.TRAY["outer"][1] / 2
    # the tray is presented in the VLM's opening with its floor 857 mm above the room floor (byu-vcl PR 318): the person
    # stands on the room floor at the tray's right end, so the tray is at hip height
    floor_z = M.Z_TRAY - 857.0
    # version 4: 100 mm further out and 170 mm toward the front than version 3's (420, -150), where the 864 mm dimension
    # line crossed his hand; the closing turn is aimed 40 mm further right, 180 mm lower and from 100 mm further back, so he
    # stays in frame, feet included
    px, py = ox + 520.0, -320.0
    RS.add_refs(st, "tray-person", RS.person((px, py, floor_z), facing=(-1.0, -0.15, 0.0), pose="relaxed",
                                             colours=RS.SOFT_FACE)
                + [(pv.Plane(center=(px, py, floor_z), direction=(0, 0, 1), i_size=900, j_size=900), "#e3e7eb")],
                [((px - 150.0, py - 350.0, floor_z + 30.0), "room floor, 857 mm below the tray")])
    RS.add_dims(st, "tray-dims", [((-ox, -oy, M.Z_TRAY), (ox, -oy, M.Z_TRAY), (0, -260.0, 0), None),
                                  ((ox, -oy, M.Z_TRAY), (ox, oy, M.Z_TRAY), (260.0, 0, 0), None),
                                  ((-ox, -oy, M.Z_TRAY), (-ox, -oy, bb.zmax), (-200.0, -200.0, 0), None)], font_size=13)
    with st.fine() as kf:            # version 3: a full turn in 36 frames (10 deg a frame); now 8 s, smooth
        n = nf(72) * kf
        for f in range(n):
            st.cam((340.0, 0.0, -330.0), 4800, 28 + 360 * f / n, 18)
            st.shot()
    RS.remove_refs(st, "tray-person")
    RS.remove_dims(st, "tray-dims")
    st.clear_extra("s-")


# ------------------------------------------------------------------ chapter 6 (version 5): between alloys
def finished_machine(st):
    """The machine as chapter 5 leaves it, for the chapters after it (each may run on its own). From here on the model's own
    fasteners are drawn (chapter 5 drops the screws drawn in the earlier chapters)."""
    st.shown = set(i for i, p in enumerate(st.parts) if p.step <= 13 and i not in st.swap_in)
    st.mat.clear()
    st.opac.clear()
    st.hidden = set(st.swap_in)


def cutaway(st):
    """Parts left out of chapter 6's views, so the chamber can be seen into: the lid and everything above it or set into it
    (its screws, O-ring and cover-slide drawer: bottoms within 10 mm of the lid's underside), the optics bridge's posts, the
    calibration power head, and the guard with what stands on it (step 12)."""
    lid0 = M.P["lid_z0"]
    posts = set(st.find("Optics bridge posts", "Optics-post base screws", "Calibration power head", "Calibration stand"))
    out = [i for i in st.shown if st.parts[i].step == 12 or i in posts or bbox(st.parts[i].shape)[4] >= lid0 - 10.0]
    st.shown.difference_update(out)
    return out


def path_at(pts, u):
    """point a fraction u (0..1) of the way along a polyline, by length"""
    pts = [np.asarray(p, float) for p in pts]
    seg = [np.linalg.norm(b - a) for a, b in zip(pts[:-1], pts[1:])]
    s = u * sum(seg)
    for (a, b), d in zip(zip(pts[:-1], pts[1:]), seg):
        if s <= d or d == seg[-1]:
            return a + (b - a) * (min(s / d, 1.0) if d > 0 else 0.0)
        s -= d
    return pts[-1]


def chapter_alloys(st):
    """Between alloys (powder-recovery.md, operation U4, robot-ops.md): the door left where it stops, the blade cartridge out and
    the alloy's brush cartridge in, one stroke into the bin, the cranks' half turn and the bin out, then the purge lever and the
    left liner."""
    finished_machine(st)
    cutaway(st)
    F = st.find
    cap = "6  Between alloys: clean-out (lid, optics, bridge posts and guard not drawn)"
    door = [i for i, p in enumerate(st.parts) if p.group == "door"]
    rec = [i for i, p in enumerate(st.parts) if p.group == "recoater" and i not in st.swap_in]
    fin = F("Blade-cartridge grip fin")
    blade = sorted(st.swap_out) + fin
    brush = sorted(st.swap_in) + fin
    dmax = M.P["door_open_deg"]
    z0 = bbox(st.parts[F("Chamber floor plate")[0]].shape)[5]

    def door_at(a):
        m = R.loc_matrix(M.group_location("door", a)) if a > 0 else np.eye(4)
        for i in door:
            st.mat[i] = m

    def view(f, d, az, el):
        st.cam(np.asarray(f, float), d, az, el)

    # the door: part way, held, then fully open
    fd = (0.0, -120.0, 30.0)
    st.caption(cap, "After the last build of an alloy: the chamber door, opened part way, stays where it is left. A torsion spring at "
                    "each end of the hinge axis balances it; the friction pack at the right end holds it")
    with st.fine() as kf:
        n = nf(14) * kf
        for f in range(n):
            door_at(0.45 * dmax * ease((f + 1) / n))
            view(fd, 900, -24 + 6 * f / n, 16)
            st.shot()
        for f in range(nf(14) * kf):            # held: nothing moves but the camera
            view(fd, 900, -18 + 4 * f / (nf(14) * kf), 16)
            st.shot()
        n = nf(8) * kf
        for f in range(n):
            door_at(dmax * (0.45 + 0.55 * ease((f + 1) / n)))
            view(fd, 900, -14, 16)
            st.shot()
    # the cartridge swap: forward off the dowels, up over the sill, out through the door (robot-ops.md patch 5)
    out_path = [(0, 0, 0), (0, -27.0, 0), (0, -27.0, 30.0), (0, -320.0, 30.0)]
    fc = (-100.0, -70.0, 20.0)
    with st.fine() as kf:
        n = nf(16) * kf
        for f in range(n):
            v = path_at(out_path, ease((f + 1) / n))
            for i in blade:
                st.mat[i] = T(v)
            st.caption(cap, "The blade cartridge slides 27 mm forward off its two dowels and ball plungers, over the sill and out "
                            "through the door")
            view(fc, 650, -22, 34)
            st.shot()
    for i in blade:
        st.shown.discard(i)
        st.mat.pop(i, None)
    st.shown.update(brush)
    st.hidden.difference_update(st.swap_in)
    with st.fine() as kf:
        n = nf(16) * kf
        for f in range(n):
            v = path_at(out_path, 1.0 - ease((f + 1) / n))
            for i in brush:
                st.mat[i] = T(v)
            st.caption(cap, "The alloy's brush cartridge goes in its place: the same holder blank, a strip brush on each long face")
            view(fc, 650, -22, 34)
            st.shot()
    for i in brush:
        st.mat.pop(i, None)
    with st.fine() as kf:
        n = nf(10) * kf
        for f in range(n):
            door_at(dmax * (1 - ease((f + 1) / n)))
            st.caption(cap, "Door shut")
            view(fd, 900, -14, 22)
            st.shot()
    for i in door:
        st.mat.pop(i, None)
    # one stroke: the powder the blade left on the floor goes ahead of the brushes into the slot
    xpark, hi = M.P["x_park"], M.MOTION["recoater"]["hi"]
    ox0, oy0, oy1 = M.P["ovf_x0"], -60.0, 72.0
    recb = rec + list(st.swap_in)
    with st.fine() as kf:
        n = nf(24) * kf
        for f in range(n):
            v = hi * ease((f + 1) / n)
            m = R.loc_matrix(M.group_location("recoater", v))
            for i in recb:
                if i in st.shown:
                    st.mat[i] = m
            xb = xpark + 14.0 + v               # the front strip's bristle face
            if xb < ox0:
                st.add("al-film", pv.Box((xb + 6.0, ox0, oy0, oy1, z0, z0 + 1.0)), "#5d6268")
                hp = min(8.0, 2.0 + 6.0 * v / max(1.0, ox0 - xpark))
                st.add("al-heap", pv.Box((xb, xb + 6.0, oy0, oy1, z0, z0 + hp)), "#4f5459")
            else:
                st.remove("al-film")
                st.remove("al-heap")
            st.caption(cap, "One stroke, door shut: the brushes sweep the floor, the strip under the dose chute and the park pocket "
                            "into the overflow slot (estimated carry-over into the next alloy 2.7-106 mg; nothing measured)")
            view((0.0, 0.0, 0.0), 720, -12 + 6 * f / n, 66)
            st.shot()
    st.remove("al-film")
    st.remove("al-heap")
    # the bin: the cranks' half turn (right one first), the bin down off its O-ring and out to the front
    fbin = (105.0, -110.0, -50.0)
    with st.fine() as kf:
        n = nf(16) * kf
        for f in range(n):
            u = (f + 1) / n
            r = ease(min(1.0, u / 0.6))                 # the right crank first, then the left
            l = ease(max(0.0, (u - 0.4) / 0.6))
            rel = M.BIN_RELEASED
            bin_state(st, {"bincrank": rel["bincrank"] * r, "bincrankl": rel["bincrankl"] * l,
                           "bincam": rel["bincam"] * min(r, l), "bin": M.BIN["lift"] * min(r, l)})
            st.caption(cap, "The robot turns each crank half a turn, the right one first: the lobes drop 3 mm and the bin comes down "
                            "off its O-ring")
            view((100.0, -135.0, -52.0), 420, -10 + 6 * u, 8)
            st.shot()
    binp = [i for i, p in enumerate(st.parts) if p.group == "bin"]
    hib = M.MOTION["bin"]["hi"]
    with st.fine() as kf:
        n = nf(18) * kf
        for f in range(n):
            u = ease((f + 1) / n)
            loc = R.loc_matrix(M.group_location("bin", M.BIN["lift"] + (hib - M.BIN["lift"]) * u))
            for i in binp:
                st.mat[i] = loc
            st.caption(cap, "By its grip block the bin slides out to the front over the two shafts, to be capped for the glovebox "
                            "(chapter 7); the brush cartridge goes back to the alloy's kit")
            view((105.0, -150.0 - 70.0 * u, -55.0), 700, 26, 6)
            st.shot()
    # the purge lever, then the left liner (operations.md M3.6-M3.8)
    try:
        import monitoring_parts as MON
        lv = MON.REPORT["LW"]["purge_tube"]["lever"]
        pin = np.array(lv["pin"][:2] + [0.0], float)
    except Exception as e:  # noqa: BLE001
        print("note: no purge lever in this model:", e)
        return
    lever = F("LW purge lever")
    tube = F("LW purge tube", "LW purge needle valve")
    stroke = 10.0
    sleeve = np.array(bbox(st.parts[F("LW purge tube's key sleeve")[0]].shape), float)
    fork = np.array([(sleeve[0] + sleeve[1]) / 2, (sleeve[2] + sleeve[3]) / 2, 0.0])
    swing = 2 * math.degrees(math.asin(stroke / 2 / max(1.0, np.linalg.norm((fork - pin)[:2]))))
    sgn = 1.0 if (Rax((0, 0, 1), swing, pin)[:3, :3] @ (fork - pin))[0] < (fork - pin)[0] else -1.0
    fp = (-195.0, -80.0, 100.0)
    with st.fine() as kf:
        n = nf(8) * kf
        for f in range(n):
            door_at(dmax * ease((f + 1) / n))
            st.caption(cap, "Door open again: the left liner is next")
            view(fp, 560, -22, 28)
            st.shot()
        n = nf(14) * kf
        for f in range(n):
            u = ease((f + 1) / n)
            for i in lever:
                st.mat[i] = Rax((0, 0, 1), sgn * swing * u, pin)
            for i in tube:
                st.mat[i] = T((-stroke * u, 0, 0))
            st.caption(cap, "First a person turns the purge lever: its knob moves 29 mm to the right and draws the purge tube 10 mm "
                            "back out of the liner's Ø5 hole")
            view(fp, 450, -5, 55)
            st.shot()
    liner = F("Lift-out wall liner, left", "LW cover slide (", "LW cover-slide clip", "LW purge channel", "Liner pull tab, left")
    lx = bbox(st.parts[F("Lift-out wall liner, left")[0]].shape)[1]
    din = -105.0 - lx
    lpath = [(0, 0, 0), (4.0, 0, 0), (4.0, -21.0, 0), (din, -21.0, 0), (din, -21.0, -6.0), (din, -330.0, -6.0)]
    with st.fine() as kf:
        n = nf(22) * kf
        for f in range(n):
            v = path_at(lpath, ease((f + 1) / n))
            for i in liner:
                st.mat[i] = T(v)
            st.caption(cap, "The left liner leaves through the door with its cover slide, clip and purge channel: 4 mm off the wall, "
                            "21 mm forward, in, down 6 mm and out (the robot's liner job, or a person)")
            view((-110.0, -120.0, 50.0), 800, -22, 30)
            st.shot()


# ------------------------------------------------------------------ chapter 7 (version 5): the powder step, proposed
GB = dict(x0=-600.0, x1=600.0, y0=-350.0, y1=350.0, z0=900.0, z1=1650.0)


def _cyl(c, r, h, d=(0, 0, 1), res=48):
    """cylinder with its base center at c, axis d"""
    d = np.asarray(d, float) / np.linalg.norm(d)
    return pv.Cylinder(center=np.asarray(c, float) + d * h / 2, direction=d, radius=r, height=h, resolution=res)


def glovebox(st):
    """The glovebox, its airlock and stand, drawn with boxes and cylinders (not designed here: BOM line P1)."""
    x0, x1, y0, y1, z0, z1 = (GB[k] for k in ("x0", "x1", "y0", "y1", "z0", "z1"))
    t = 5.0
    body = [pv.Box((x0, x1, y1 - t, y1, z0, z1)), pv.Box((x0, x0 + t, y0, y1, z0, z1)), pv.Box((x1 - t, x1, y0, y1, z0, z1)),
            pv.Box((x0, x1, y0, y1, z1 - t, z1)), pv.Box((x0, x1, y0, y1, z0 - 25, z0))]
    frame = [pv.Box((x0, x1, y0, y0 + 30, z1 - 60, z1)), pv.Box((x0, x1, y0, y0 + 30, z0, z0 + 50)),
             pv.Box((x0, x0 + 50, y0, y0 + 30, z0, z1)), pv.Box((x1 - 50, x1, y0, y0 + 30, z0, z1))]
    legs = [pv.Box((x, x + 50, y, y + 50, 0, z0 - 25)) for x in (x0 + 30, x1 - 80) for y in (y0 + 30, y1 - 80)]
    shelf = [pv.Box((x0 + 30, x1 - 30, y0 + 30, y1 - 30, 150, 175))]
    lock = [_cyl((x1, 0, 1180), 190, 420, d=(1, 0, 0)), _cyl((x1 + 420, 0, 1180), 205, 14, d=(1, 0, 0)),
            pv.Box((x1 + 434, x1 + 446, -60, 60, 1170, 1190)), pv.Box((x1 + 120, x1 + 300, -150, 150, 0, 1000))]
    st.add_multi("pw-box", [(b, "#c9ced3") for b in body] + [(b, "#7a838b") for b in frame + legs + shelf]
                 + [(b, "#b4bcc4") for b in lock])
    st.add("pw-glass", pv.Box((x0 + 50, x1 - 50, y0 + 8, y0 + 14, z0 + 50, z1 - 60)), "#cfe3ee", opacity=0.14)
    gl = []
    for gx in (-260.0, 260.0):      # glove ports: a ring on the window and a short cuff (the gloves themselves are not drawn)
        gl += [pv.Disc(center=(gx, y0 + 4, 1300), inner=100, outer=118, normal=(0, 1, 0), c_res=64),
               pv.Tube(pointa=(gx, y0 + 14, 1300), pointb=(gx, y0 + 44, 1300), radius=101, n_sides=48).triangulate()]
    st.add("pw-gloves", gl[0].merge(gl[1:]), "#3a4047", opacity=0.55)
    st.add("pw-floor", pv.Plane(center=(0, 0, -1.0), direction=(0, 0, 1), i_size=4200, j_size=3000), "#e9edf1", ambient=0.5)


def _mound(r, h):
    return pv.Sphere(radius=1.0, theta_resolution=40, phi_resolution=20).scale([r, r, h], inplace=False)


def chapter_powder(st):
    """modules.md section 3.1 (decisions.md item 17, open): the atomizer's collection pot to a reservoir, and back from the bin,
    in a glovebox; simple shapes, nothing designed or built."""
    st.shown.clear()
    st.mat.clear()
    st.opac.clear()
    F = st.find
    cap = "7  Powder from the atomizer to a reservoir and back (proposed: decision 17 is open)"
    zf = GB["z0"]
    glovebox(st)
    RS.add_refs(st, "pw-person", RS.person((-1050.0, -520.0, 0.0), facing=(0.45, -1.0, 0.0), pose="relaxed", colours=RS.SOFT_FACE))
    steel, dark, pw = "#b9c0c7", "#3a3f45", "#5d6268"
    # the things in the box (one kit per alloy, and what is shared)
    st.add_multi("pw-pot", [(_cyl((0, 0, 0), 38, 150), steel), (_cyl((0, 0, 150), 62, 16), "#9aa3ab")])
    st.add("pw-potcap", _cyl((0, 0, 166), 50, 9), "#9aa3ab")
    pan_c = np.array([-330.0, 40.0, zf])
    st.add_multi("pw-pan", [(_cyl(pan_c, 150, 30), "#9aa3ab")])
    sv_c = np.array([-20.0, 130.0, zf])
    rings = [(_cyl(sv_c + (0, 0, 52 * k), 101.5, 50), "#c9ced3" if k % 2 else "#b4bcc4") for k in range(4)]
    rings += [(_cyl(sv_c + (0, 0, 52 * k - 2), 104, 4), dark) for k in range(1, 5)]
    st.add_multi("pw-sieve", rings)
    jars = []
    for k, x in enumerate((230.0, 320.0, 410.0)):
        c = np.array([x, 200.0, zf])
        jars.append(c)
        st.add(f"pw-jar{k}", _cyl(c, 36, 95), "#c7a869", opacity=0.55)
        st.add(f"pw-lid{k}", _cyl(c + (0, 0, 95), 38, 12), dark)
    bal_c = np.array([300.0, -80.0, zf])
    st.add_multi("pw-bal", [(pv.Box((bal_c[0] - 130, bal_c[0] + 130, bal_c[1] - 130, bal_c[1] + 130, zf, zf + 45)), "#d9dde1"),
                            (pv.Box((bal_c[0] - 60, bal_c[0] + 60, bal_c[1] - 132, bal_c[1] - 128, zf + 12, zf + 34)), "#2f5f8a"),
                            (pv.Box((bal_c[0] - 70, bal_c[0] + 70, bal_c[1] - 50, bal_c[1] + 50, zf + 45, zf + 105)), "#6f777e")])
    # the model's reservoir M, as drawn at the dock, moved onto the stand
    res = [i for i, p in enumerate(st.parts) if p.group == "cartridge"]
    rb = union_bbox([st.parts[i].shape for i in res])
    r0 = np.array([(rb[0] + rb[1]) / 2, (rb[2] + rb[3]) / 2, rb[4]])
    st.add_multi("pw-res", [(tess(st.parts[i].shape).translate(-r0, inplace=False), st.parts[i].color) for i in res])
    res_at = bal_c + (0, 0, 105.0)
    st.move("pw-res", T(res_at))
    rh = rb[5] - rb[4]
    funnel = pv.Cone(center=(0, 0, 40), direction=(0, 0, -1), height=80, radius=46, resolution=48).merge(_cyl((0, 0, -30), 7, 30))
    st.add("pw-funnel", funnel, steel)
    st.show_extra("pw-funnel", False)
    nfc = np.array([500.0, -220.0, zf])
    st.add("pw-nfc", pv.Box((-35, 35, -22, 22, 0, 12)), dark)
    st.move("pw-nfc", T(nfc))
    can_c = np.array([470.0, 60.0, zf])
    st.add_multi("pw-can", [(_cyl((0, 0, 0), 80, 215), "#9aa3ab"), (_cyl((0, 0, 215), 84, 14), dark)])
    st.move("pw-can", T(can_c))
    # the overflow bin, as drawn, with a cap over its mouth
    bins = F("Overflow bin (316L", "Overflow bin grip fin", "Overflow bin O-ring")
    bb_ = union_bbox([st.parts[i].shape for i in bins])
    b0 = np.array([(bb_[0] + bb_[1]) / 2, (bb_[2] + bb_[3]) / 2, bb_[4]])
    st.add_multi("pw-bin", [(tess(st.parts[i].shape).translate(-b0, inplace=False), st.parts[i].color) for i in bins])
    st.add("pw-bincap", pv.Box((-24, 24, -84, 84, bb_[5] - bb_[4], bb_[5] - bb_[4] + 3)), dark)
    st.show_extra("pw-bin", False)
    st.show_extra("pw-bincap", False)

    def view(f, d, az, el):
        st.cam(np.asarray(f, float), d, az, el)

    wide = (0.0, 0.0, 1150.0)
    st.caption(cap, "A person at a glovebox under argon (BOM line P1); simple shapes, nothing here designed or tried yet "
                    "(modules.md 3.1)")
    lock_out = np.array([GB["x1"] + 560.0, 0.0, 1080.0])
    st.move("pw-pot", T(lock_out))
    st.move("pw-potcap", T(lock_out))
    with st.fine() as kf:
        n = nf(24) * kf
        for f in range(n):
            u = ease((f + 1) / n)
            view(wide, 3600 - 900 * u, -20 + 8 * u, 16)
            st.shot()
    # 1-2: the capped pot through the airlock
    pot_path = [lock_out, (GB["x1"] + 200.0, 0, 1080.0), (GB["x1"] - 150.0, -100.0, 1080.0), (GB["x1"] - 150.0, -100.0, zf)]
    with st.fine() as kf:
        n = nf(22) * kf
        for f in range(n):
            st.move("pw-pot", T(path_at(pot_path, ease((f + 1) / n))))
            st.move("pw-potcap", T(path_at(pot_path, ease((f + 1) / n))))
            st.caption(cap, "The atomizer's capped 3 in. tri-clamp pot (316L, PR 331) comes off the tower below 60 °C and goes in "
                            "through the glovebox's airlock")
            view((300.0, 0.0, 1080.0), 2300, -8, 14)
            st.shot()
    # 3: emptied onto the alloy's pan
    pour = pan_c + (60.0, -40.0, 120.0)
    st.add("pw-heap", _mound(1.0, 1.0), pw)
    st.show_extra("pw-heap", False)
    with st.fine() as kf:
        n = nf(26) * kf
        for f in range(n):
            u = (f + 1) / n
            a = ease(min(1.0, u / 0.45))
            tip = ease(max(0.0, min(1.0, (u - 0.45) / 0.3)))
            p_ = np.array(pot_path[-1]) + (pour - np.array(pot_path[-1])) * a
            st.move("pw-pot", T(p_) @ Rax((0, 1, 0), -115.0 * tip, (0, 0, 150)))
            st.move("pw-potcap", T(np.array(pot_path[-1]) + (90.0, -60.0, 0.0) + (0, 0, -166.0)) if a > 0.05 else T(p_))
            g = max(0.0, (u - 0.6) / 0.4)
            if g > 0:
                st.show_extra("pw-heap", True)
                st.move("pw-heap", T(pan_c + (0, 0, 30)) @ np.diag([110 * g + 1, 110 * g + 1, 38 * g + 1, 1]))
            st.caption(cap, "In the box: cap off, the pot emptied onto the alloy's pan; the catch puck and liner are tapped out "
                            "and go back to the atomizer with the pot")
            view((-150.0, 20.0, 1000.0), 1500, -10, 24)
            st.shot()
    st.move("pw-pot", T(np.array([GB["x0"] + 140.0, 220.0, zf])))
    st.move("pw-potcap", T(np.array([GB["x0"] + 140.0, 220.0, zf])))
    # 4: sieved by hand
    with st.fine() as kf:
        n = nf(26) * kf
        for f in range(n):
            u = (f + 1) / n
            g = 1.0 - ease(min(1.0, u / 0.5))
            st.move("pw-heap", T(pan_c + (0, 0, 30)) @ np.diag([110 * g + 1, 110 * g + 1, 38 * g + 1, 1]))
            shake = 5.0 * math.sin(2 * math.pi * 6 * u) * (u > 0.3)
            st.move("pw-sieve", T((shake, 0, 0)))
            st.caption(cap, "Sieved by hand, 50-100 g a load, lid on: scalp (No. 60), 63 µm, the lower cut and the pan; each "
                            "fraction weighed")
            view((-150.0, 60.0, 1020.0), 1400, -6, 22)
            st.shot()
    st.show_extra("pw-heap", False)
    st.move("pw-sieve", np.eye(4))
    # 5: oversize and fines into jars
    for k in (0, 1):
        st.add(f"pw-fill{k}", _cyl(jars[k] + (0, 0, 2), 33, 1.0), pw)
    with st.fine() as kf:
        n = nf(16) * kf
        for f in range(n):
            u = ease((f + 1) / n)
            for k, h in ((0, 30.0), (1, 18.0)):
                st.move(f"pw-fill{k}", T(jars[k] + (0, 0, 2)) @ np.diag([1, 1, max(0.02, h * u), 1]) @ T(-(jars[k] + (0, 0, 2))))
            st.caption(cap, "Oversize and shot into the alloy's oversize jar (back to the atomizer's charge), fines into its fines jar")
            view((300.0, 160.0, 1000.0), 1000, 14, 14)
            st.shot()
    # 6: the reservoir filled by mass through the alloy's funnel
    st.show_extra("pw-funnel", True)
    with st.fine() as kf:
        n = nf(22) * kf
        for f in range(n):
            u = ease(min(1.0, (f + 1) / (0.5 * n)))
            st.move("pw-funnel", T(res_at + (0, 0, rh + 60 * (1 - u))))
            if f > n // 2:
                g = (f - n // 2) / (n - n // 2)
                st.add("pw-stream", _cyl(res_at + (0, 0, rh - 2), 3.0, 30.0), pw)
                st.add("pw-fheap", _mound(30 * (1 - g) + 1, 14 * (1 - g) + 1).translate(res_at + (0, 0, rh + 60), inplace=False), pw)
            st.caption(cap, "Reservoir on the stand (the dock's dovetail) on the balance, lid off, the alloy's funnel in: filled by "
                            "mass to 80 % of its volume, 41 / 104 / 251 g for S / M / L; lid on")
            view(res_at + (0, 0, 60), 650, 12, 14)
            st.shot()
    st.remove("pw-stream")
    st.remove("pw-fheap")
    st.show_extra("pw-funnel", False)
    # 7-8: surplus jar, the tag, the can, out
    st.add("pw-fill2", _cyl(jars[2] + (0, 0, 2), 33, 1.0), pw)
    with st.fine() as kf:
        n = nf(18) * kf
        for f in range(n):
            u = ease((f + 1) / n)
            st.move("pw-fill2", T(jars[2] + (0, 0, 2)) @ np.diag([1, 1, max(0.02, 40 * u), 1]) @ T(-(jars[2] + (0, 0, 2))))
            st.move("pw-nfc", T(nfc + (res_at + (60.0, -20.0, 40.0) - nfc) * ease(min(1.0, u * 1.6))))
            st.caption(cap, "The rest of the in-size powder into the surplus jar; the reservoir's NFC tag written with a USB reader: "
                            "alloy, lot, tare, net mass, date")
            view(res_at + (60, 40, 60), 800, 12, 14)
            st.shot()
    st.move("pw-nfc", T(nfc))
    can_out = [res_at, res_at + (0, 0, 260.0), can_c + (0, 0, 260.0), can_c + (0, 0, 20.0)]
    with st.fine() as kf:
        n = nf(16) * kf
        for f in range(n):
            st.move("pw-res", T(path_at(can_out, ease((f + 1) / n))))
            st.caption(cap, "Lid on, shutter shut, into the transfer can")
            view((380.0, 0.0, 1050.0), 1300, -6, 22)
            st.shot()
    st.show_extra("pw-res", False)
    lock_in = np.array([GB["x1"] + 200.0, 0.0, 1080.0])
    with st.fine() as kf:
        n = nf(18) * kf
        for f in range(n):
            p_ = path_at([can_c, can_c + (0, 0, 120.0), lock_in, lock_out], ease((f + 1) / n))
            st.move("pw-can", T(p_))
            st.caption(cap, "Out through the airlock; at the printer the can is opened and the reservoir slides onto the dock within "
                            "two minutes, where the reader checks its tag and the load cell its mass")
            view((420.0, 0.0, 1100.0), 2200, -8, 14)
            st.shot()
    st.show_extra("pw-can", False)
    # 10-11: the way back
    st.show_extra("pw-bin", True)
    st.show_extra("pw-bincap", True)
    bin_path = [lock_out, lock_in, (GB["x1"] - 160.0, 0.0, 1080.0), sv_c + (60.0, 0.0, 330.0)]
    with st.fine() as kf:
        n = nf(30) * kf
        for f in range(n):
            u = (f + 1) / n
            p_ = path_at(bin_path, ease(min(1.0, u / 0.7)))
            tip = ease(max(0.0, (u - 0.7) / 0.3))
            st.move("pw-bin", T(p_) @ Rax((1, 0, 0), 120.0 * tip, (0, 0, 40.0)))
            st.move("pw-bincap", T(p_))
            st.show_extra("pw-bincap", u < 0.66)
            st.caption(cap, "The way back: after the brush pass the bin is capped, comes in through the airlock and is emptied "
                            "through the same stack; in-size powder goes back to the same alloy, logged as reused once more")
            view((100.0, 80.0, 1150.0), 1250, -4, 12)
            st.shot()
    st.caption(cap, "One kit per alloy in a labeled tote: its reservoirs, overflow bin and ring, brush cartridge, funnel, scoop, "
                    "pans and jars (BOM line P2, an estimate); the pot, sieve stack, balance and stand are shared")
    with st.fine() as kf:
        n = nf(20) * kf
        for f in range(n):
            view((-50.0, -150.0, 950.0), 3000 + 300 * ease((f + 1) / n), -10 - 4 * ease((f + 1) / n), 14)
            st.shot()
    RS.remove_refs(st, "pw-person")
    st.clear_extra("pw-")


# ------------------------------------------------------------------ output
GIF_W = 720
CACHE = pathlib.Path("/tmp/render-build-frames")      # per-chapter frames, so one chapter can be redone and the MP4 rebuilt


def save_gif(frames, path, ms=110, colors=160, hold_last=10):
    """Downscaled GIF (GIF_W wide) with one palette per file."""
    h = round(frames[0].shape[0] * GIF_W / frames[0].shape[1])
    ims = [Image.fromarray(f).resize((GIF_W, h), Image.LANCZOS) for f in frames]
    ims += [ims[-1]] * hold_last
    sample = Image.fromarray(np.concatenate([np.asarray(i)[::3, ::3] for i in ims[:: max(1, len(ims) // 16)]], axis=0))
    pal = sample.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    q = [i.quantize(palette=pal, dither=Image.Dither.NONE) for i in ims]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=False, disposal=1)
    print(f"wrote {path.name}: {len(q)} frames, {path.stat().st_size / 1e6:.2f} MB")


def contact_sheet(chapters, path, per=3):
    """Key frames of every chapter in a grid (per frames per chapter, one row each)."""
    rows = []
    for name, fr in chapters:
        idx = [round((k + 1) * (len(fr) - 1) / per) for k in range(per)]
        rows.append([Image.fromarray(fr[i]).resize((440, 270), Image.LANCZOS) for i in idx])
    sheet = Image.new("RGB", (440 * per, 270 * len(rows)), "white")
    for r, row in enumerate(rows):
        for c, im in enumerate(row):
            sheet.paste(im, (440 * c, 270 * r))
    sheet.save(path)
    print("wrote", path.name)


# ------------------------------------------------------------------ main
CHAPTERS = [("kit", chapter_kit), ("machining", chapter_machining), ("module", chapter_module), ("process", chapter_process),
            ("tray", chapter_tray), ("alloys", chapter_alloys), ("powder", chapter_powder)]


def concat_stream(d):
    """Join the chapter files in d (stream mode) into d/build.mp4 without re-encoding, and their caption logs into
    d/build.json with each run's start in seconds."""
    d = pathlib.Path(d)
    files = [d / f"{k + 1}-{name}.mp4" for k, (name, _) in enumerate(CHAPTERS)]
    missing = [f.name for f in files if not f.is_file()]
    if missing:
        raise SystemExit(f"missing chapter files: {missing}")
    (d / "concat.txt").write_text("".join(f"file '{f.resolve()}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "concat.txt"), "-c", "copy",
                    "-movflags", "+faststart", str(d / "build.mp4")], check=True)
    runs, n0 = [], 0
    for f in files:
        j = json.loads(f.with_suffix(".json").read_text())
        for title, sub, first, n in j["captions"]:
            runs.append({"t": round((n0 + first) / j["fps"], 2), "s": round(n / j["fps"], 2), "title": title, "sub": sub})
        n0 += j["frames"]
    (d / "build.json").write_text(json.dumps({"fps": OUT_FPS, "frames": n0, "seconds": round(n0 / OUT_FPS, 2), "runs": runs}, indent=1))
    print(f"wrote build.mp4: {n0} frames, {n0 / OUT_FPS:.1f} s, {(d / 'build.mp4').stat().st_size / 1e6:.1f} MB")


def post_stream(d, sheet=True):
    """Version 5: from the 4K chapter files in d (after --concat-only) write the committed files into OUT: build.mp4 at 1920 x 1080
    (H.264, CRF 21, or up to 23 to stay under 50 MB), the chapter GIFs (720 px wide, 9 frames/s, <= 200 frames a part, ffmpeg palettegen/paletteuse; the old ones
    are removed), build-sheet.png (three frames a chapter), build-v5-sheet.jpg (one frame every 5 s) and build-v5-captions.json."""
    from PIL import ImageDraw, ImageFont
    d = pathlib.Path(d)

    def ff(*args):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True)

    def frame_at(path, t, w, h):
        tmp = d / "_frame.png"
        ff("-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=lanczos", tmp)
        return Image.open(tmp).convert("RGB")

    for crf in (21, 22, 23):        # the committed copy stays under 50 MB
        ff("-i", d / "build.mp4", "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
           "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT / "build.mp4")
        mb = (OUT / "build.mp4").stat().st_size / 1e6
        print(f"wrote build.mp4 (1920 x 1080, CRF {crf}): {mb:.1f} MB")
        if mb < 48.0:
            break
    for g in OUT.glob("[1-9]-*.gif"):
        g.unlink()
    for k, (name, _) in enumerate(CHAPTERS):
        src = d / f"{k + 1}-{name}.mp4"
        j = json.loads(src.with_suffix(".json").read_text())
        n9 = math.ceil(j["frames"] / j["fps"] * 9)
        parts = max(1, math.ceil(n9 / 200))
        per = math.ceil(n9 / parts)
        for p in range(parts):
            out = OUT / f"{k + 1}-{name}{'' if parts == 1 else '-' + 'abcdefgh'[p]}.gif"
            ff("-ss", f"{p * per / 9:.3f}", "-t", f"{per / 9:.3f}", "-i", src, "-vf",
               f"fps=9,scale={GIF_W}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];"
               "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", "-loop", "0", out)
            print(f"wrote {out.name}: {out.stat().st_size / 1e6:.2f} MB")
    if not sheet:
        return
    tw, th = 480, 270
    im = Image.new("RGB", (3 * tw, th * len(CHAPTERS)), "white")
    for r, (name, _) in enumerate(CHAPTERS):
        src = d / f"{r + 1}-{name}.mp4"
        j = json.loads(src.with_suffix(".json").read_text())
        dur = j["frames"] / j["fps"]
        for c in range(3):
            im.paste(frame_at(src, min(dur - 0.6, (c + 1) * dur / 3), tw, th), (tw * c, th * r))
    im.save(OUT / "build-sheet.png", optimize=True)
    print("wrote build-sheet.png", im.size)
    j = json.loads((d / "build.json").read_text())
    ts = [5.0 * k for k in range(int(j["seconds"] // 5) + 1)]
    cols, tw, th, lab = 6, 640, 360, 30
    im = Image.new("RGB", (cols * tw, math.ceil(len(ts) / cols) * (th + lab)), "white")
    dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONTS[True][0], 22) if pathlib.Path(FONTS[True][0]).is_file() else ImageFont.load_default()
    for k, t in enumerate(ts):
        x, y = tw * (k % cols), (th + lab) * (k // cols)
        im.paste(frame_at(d / "build.mp4", min(t, j["seconds"] - 0.1), tw, th), (x, y + lab))
        dr.text((x + 8, y + 4), f"{int(t // 60)}:{int(t % 60):02d}", fill="#1d2733", font=font)
    im.save(OUT / "build-v5-sheet.jpg", quality=82)
    print("wrote build-v5-sheet.jpg", im.size)
    shutil.copy(d / "build.json", OUT / "build-v5-captions.json")
    print("wrote build-v5-captions.json")


def main(argv):
    if STREAM and "--concat-only" in argv:
        concat_stream(STREAM)
        return
    if STREAM and "--post" in argv:          # version 5: the committed 1080p copy, GIFs, sheets and caption log
        post_stream(STREAM)
        return
    want = [a for a in argv if not a.startswith("--")] or [c for c, _ in CHAPTERS]
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    # version 5: the brush cartridge's parts exist only in build(brush=True). That build goes first, because joints.REGISTRY and
    # joints.CUTS (the screws driven here and the holes render_machining re-cuts) are cleared by each build and must be the
    # main model's. Its blade-key screws (the brush strips') are kept apart in BRUSH_REG.
    bparts = M.build(module="M50", brush=True)
    BRUSH_REG.update(J.REGISTRY.get("blade", {}))
    brush = [p for p in bparts if p.name.startswith(BRUSH_KEYS)]
    parts = M.build(module="M50", monitoring=True)
    n_main = len(parts)
    parts += brush
    print(f"{n_main} parts (monitoring) + {len(brush)} of the brush cartridge in {time.time() - t0:.1f} s")
    CATS[:] = [(c, title.replace("{rack_u}", str(rack_units(parts)))) for c, title in CATS]
    st = Stage(parts)
    st.swap_in = set(range(n_main, len(parts)))
    st.swap_out = set(st.find("Blade holder", "HSS recoater blade", "Blade screws"))
    st.hidden.update(i for i, p in enumerate(parts) if "fastener" in p.tags
                     and FS.CATALOG[p.mcm]["kind"] in ("shcs", "fhcs", "set", "captive"))
    sheets = []
    for k, (name, fn) in enumerate(CHAPTERS):
        if name not in want:
            continue
        t1 = time.time()
        st.frames = []
        if STREAM:
            st.sink, st.rep = FrameSink(pathlib.Path(STREAM) / f"{k + 1}-{name}.mp4"), 2
            st.title, st.sub = "", ""
            fn(st)
            st.sink.write(st.sink.last, 10 * st.rep, st.title, st.sub)      # hold the last frame ~1.1 s, as version 3 did
            st.sink.close()
            st.sink, st.rep = None, 1
            print(f"{name}: {time.time() - t1:.0f} s")
            continue
        fn(st)
        nparts = max(1, math.ceil(len(st.frames) / 200))
        per = math.ceil(len(st.frames) / nparts)
        for j in range(nparts):
            tag = "" if nparts == 1 else "-" + "abcdef"[j]
            save_gif(st.frames[j * per:(j + 1) * per], OUT / f"{k + 1}-{name}{tag}{'-quick' if QUICK else ''}.gif")
        sheets.append((name, st.frames))
        print(f"{name}: {len(st.frames)} frames in {time.time() - t1:.0f} s")
        if not QUICK:
            cdir = CACHE / f"{k + 1}-{name}"
            shutil.rmtree(cdir, ignore_errors=True)
            cdir.mkdir(parents=True)
            for j, fr in enumerate(st.frames + [st.frames[-1]] * 10):
                Image.fromarray(fr).save(cdir / f"{j:05d}.png")
        if QUICK:
            Image.fromarray(st.frames[len(st.frames) // 2]).save(OUT / f"{k + 1}-{name}-mid-quick.png")
    if STREAM:
        print(f"total {time.time() - t0:.0f} s")
        return
    if sheets and not QUICK and len(want) == len(CHAPTERS):
        contact_sheet(sheets, OUT / "build-sheet.png")
    dirs = [CACHE / f"{k + 1}-{name}" for k, (name, _) in enumerate(CHAPTERS)]
    if not QUICK and all(d.is_dir() for d in dirs) and shutil.which("ffmpeg"):
        seq = CACHE / "all"
        shutil.rmtree(seq, ignore_errors=True)
        seq.mkdir()
        n = 0
        for d in dirs:
            for f in sorted(d.glob("*.png")):
                (seq / f"{n:05d}.png").symlink_to(f)
                n += 1
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "9", "-i", str(seq / "%05d.png"), "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "24", "-movflags", "+faststart", str(OUT / "build.mp4")], check=True)
        print(f"wrote build.mp4: {(OUT / 'build.mp4').stat().st_size / 1e6:.1f} MB, {n} frames")
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
