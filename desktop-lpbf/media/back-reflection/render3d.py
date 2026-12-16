"""3D renders for the back-reflection video (issue 451): the FT-1 beam path inside the CAD, with rays traced by the
second study's own tracer (desktop-lpbf/analysis/optics/back-reflection/sim/beamline.py).

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv312/bin/python render3d.py [hero|flythrough|stray|parts|
        inputblock|head_tilt|offset|all]

Writes 1920 x 1080 stills to $BRV_SCRATCH/stills/ and 30 fps H.264 clips to $BRV_SCRATCH/clips/ (default /tmp/brv).
Clip lengths follow the scene's narration: LEAD + speech (out/narration.json) + TAIL, with anims.py's LEAD and TAIL
(what compose.py cuts), and the motion is cued to the narrated words (out/words.json, via timing.t_word).

What is drawn, and from where:
  - CAD: the per-part meshes that cad_meshes.py tessellates from fast-track/cad/out/ft-1.step (machine frame: z up,
    the powder plane at z = 0, the lens axis at (0, -30)). Nothing in the CAD is redrawn by hand.
  - Rays: beamline.py's model of the beam path, surface by surface: the fiber end, the collimator above the port, the
    45 deg fold mirror, the turret, the head's entrance, galvo 1 (X) and galvo 2 (Y) at the galvo angles that
    beamline.solve_galvos finds for the aim point, the ideal f-theta lens (inside its barrel the ray is just joined
    from the first surface to the exit), the four glass faces with Snell refraction, and the plate. Returning rays go
    back up the same chain and stop where beamline.trace_return bins them (stack, tube, lens nose, inside the lens,
    beside a mirror in the head, entrance, turret, fold mount, collimator housing, fiber end).
  - The tracer's own elements, drawn because the CAD doesn't carry them at the tracer's positions: the two galvo
    mirrors (ellipses of the tracer's outline half-sizes, turned to the galvo angles), the fold mirror (Ø38 at 45 deg),
    and a stand-in for the collimator at the tracer's position (a translucent cylinder above the port, its Ø10 clear
    aperture, its focus 35.7 mm up as the fiber end; all estimates in beamline.SRC). The CAD's own collimator
    ("Collimator (L2 if the fibre has none)") lies horizontally beside the mirror block, and the process fiber runs to
    it; both are left out so the picture matches the trace.
  - "Square to the beam": in the fly-through the plate's surface at the aim point is turned so its normal points back
    up the chief ray, the cat's-eye case of the narration; it is drawn as a small polished disk (the tracer's plate
    plane at that point). The level-plate case (`offset`) uses the T3 substrate itself.
  - Stray light: the mean watts on each part over the T3 blanks from out/stray.json (k 0.58), on a log scale in the
    palette's sequential blue ramp; the mapping from stray.json's parts to CAD parts is STRAY_MAP below.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BR = ROOT / "desktop-lpbf" / "analysis" / "optics" / "back-reflection"
sys.path.insert(0, str(BR / "sim"))
import beamline as B  # noqa: E402

SCR = Path(os.environ.get("BRV_SCRATCH", "/tmp/brv"))
CAD, CLIPS, STILLS = SCR / "cad", SCR / "clips", SCR / "stills"
W, H, FPS = 1920, 1080, 30
sys.path.insert(0, str(HERE))
try:
    from anims import LEAD, TAIL           # seconds of picture before and after each passage, as compose.py cuts
except Exception:                          # noqa: BLE001  (anims.py moved or broke: its values on 2026-12-16)
    LEAD, TAIL = 0.4, 0.6
import timing  # noqa: E402


def cue(sid, pattern, k=0, default=None):
    """Clip time of the k-th narrated word matching the regex (timing.t_word + LEAD); default (a clip time) if the
    word isn't heard in out/words.json."""
    try:
        return LEAD + timing.t_word(sid, pattern, k)
    except (KeyError, OSError, ValueError):
        if default is None:
            raise
        return default


def rising(ts, gap=0.02):
    """The times made strictly increasing (keyframe interpolation needs it if a cue lands out of order)."""
    out = []
    for t in ts:
        out.append(t if not out else max(t, out[-1] + gap))
    return out

ORANGE, BLUE, AQUA, INK, INK2 = "#f47230", "#257de0", "#00b894", "#191919", "#666666"
ALU, ALU2, ALU3, STEEL, PEEK, GLASS = "#d9dde2", "#c4c9d0", "#aeb4bc", "#b9bec5", "#c9ad85", "#bfe9f2"
HOUSING = "#d3d7dd"                        # the scan head housing, drawn nearly clear
SEQ = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd",
       "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]            # the palette's sequential blue, steps 100-700
FONT = Path("/usr/share/fonts/opentype/inter/Inter-Medium.otf")
FONT_SB = Path("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")

CFG = B.Config(k2=0.72)                    # mid-bracket telecentricity (the tracer's default)
AIM = (0.0, -14.0)                         # the front edge of the nearest blank: 16 mm from the lens axis


# --------------------------------------------------------------------------------------------------------------
# CAD
# --------------------------------------------------------------------------------------------------------------
_PARTS: dict[str, pv.PolyData] = {}


def cad() -> dict[str, pv.PolyData]:
    if not _PARTS:
        for r in json.loads((CAD / "index.json").read_text()):
            z = np.load(CAD / r["file"])
            V, F = z["V"].astype(float), z["F"].astype(np.int64)
            m = pv.PolyData(V, np.hstack([np.full((len(F), 1), 3), F]).ravel())
            _PARTS[r["name"]] = m.compute_normals(split_vertices=True, feature_angle=35, auto_orient_normals=False)
    return _PARTS


def part(key: str) -> pv.PolyData:
    hits = [n for n in cad() if key in n]
    assert len(hits) == 1, (key, hits)
    return cad()[hits[0]]


HEAD = "SCANLAB_hurrySCAN_25"
LENS = "LINOS_F_Theta"
TURRET = "input_turret"
BLOCK = "input_mirror_block"
STACK = ["Cover_slide_holder", "Inner_clamp_ring", "Window_ring", "Window_retaining_flange", "Window_stack_screws"]
GLASSES = ["Cover_slide__", "Window__"]
TUBE = ["Beam_tube_centre_section", "Beam_tube_lens_collar"]
BED = ["Substrate_112", "Well_block_136", "Slot_nozzle", "PEEK_base_plate_under_the_slot", "Porous_strip",
       "Deflector_pin", "Exhaust_collector", "PEEK_base_plate_under_the_exhaust"]
BEDCOL = {"Substrate_112": "#c7ccd3", "Well_block_136": ALU3, "PEEK_base_plate_under_the_slot": PEEK,
          "PEEK_base_plate_under_the_exhaust": PEEK, "Porous_strip": "#9aa1aa"}


def clipped(m: pv.PolyData, normal, origin) -> pv.PolyData:
    """The mesh with the half on the normal's side removed (an open cutaway)."""
    out = m.clip(normal=normal, origin=origin, invert=True)
    return out.extract_surface() if out.n_points else out


# --------------------------------------------------------------------------------------------------------------
# Rays, from beamline.py
# --------------------------------------------------------------------------------------------------------------
def geom(cfg=CFG):
    cY, cX = B.mirror_centres(cfg)
    xe = cX[0] - B.ENTR_X
    xf = xe - B.FOLD_A
    zp = B.Z_MIR + B.PORT_B
    zc = zp + B.COLL_ABOVE_PORT
    return dict(cY=cY, cX=cX, xe=xe, xf=xf, zp=zp, zc=zc, zfib=zc + cfg.fc)


def offsets(n_outer=12, n_inner=4):
    """Ray offsets (y, z) in the collimated beam at the entrance: the chief ray, a ring at the 1/e2 radius, an inner
    ring at half of it."""
    a = np.linspace(0, 2 * np.pi, n_outer, endpoint=False)
    b = np.linspace(0, 2 * np.pi, n_inner, endpoint=False) + np.pi / max(n_inner, 1)
    return np.vstack([[0.0, 0.0], B.WC * np.c_[np.cos(a), np.sin(a)], 0.5 * B.WC * np.c_[np.cos(b), np.sin(b)]])


def forward(cfg, xy, offs, normal=None):
    """Forward polylines (n, m, 3) from the fiber end to the plate at the bed point xy, the directions at the plate,
    and the galvo angles. normal: None for the level plate z = plate_z; else the unit normal of the plate's plane
    through (xy, plate_z)."""
    g = geom(cfg)
    phi1, phi2 = B.solve_galvos(cfg.with_(plate_z=0.0), [xy])
    phi1, phi2 = float(phi1[0]), float(phi2[0])
    n = len(offs)
    cY, cX = g["cY"], g["cX"]
    fib = np.tile([g["xf"], cX[1], g["zfib"]], (n, 1))
    coll = np.c_[g["xf"] - offs[:, 1], cX[1] + offs[:, 0], np.full(n, g["zc"])]
    fold = np.c_[g["xf"] - offs[:, 1], cX[1] + offs[:, 0], B.Z_MIR + offs[:, 1]]
    p, d = B.input_ray(cfg, n, offs)
    pts = [fib, coll, fold, p.copy()]
    nX, nY = B.mirror_normals(np.full(n, phi1), np.full(n, phi2))
    t = B.hit_plane(p, d, cX, nX)
    p = p + t[:, None] * d
    d = B.reflect(d, nX)
    pts.append(p.copy())
    t = B.hit_plane(p, d, cY, nY)
    p = p + t[:, None] * d
    d = B.reflect(d, nY)
    pts.append(p.copy())
    t = (B.Z_FIRST - p[:, 2]) / d[:, 2]
    pts.append(p + t[:, None] * d)
    q, e = B.lens_in(cfg, p, d)
    t = (B.LENS_BOT - q[:, 2]) / e[:, 2]
    pp, dd = q + t[:, None] * e, e
    pts.append(pp.copy())
    for _nm, z, c, nrm, nb, na, _R in B.plates(cfg)[::-1]:
        t = B.hit_plane(pp, dd, np.array([c[0], c[1], z]), nrm)
        pp = pp + t[:, None] * dd
        pts.append(pp.copy())
        dd, _ = B.refract(dd, np.broadcast_to(nrm, dd.shape), na, nb)
    if normal is None:
        t = (cfg.plate_z - pp[:, 2]) / dd[:, 2]
    else:
        t = B.hit_plane(pp, dd, np.array([xy[0], xy[1], cfg.plate_z]), np.asarray(normal, float))
    pp = pp + t[:, None] * dd
    pts.append(pp.copy())
    return np.stack(pts, 1), dd, (phi1, phi2)


def returns(cfg, p0, d0, phi):
    """Polylines of rays leaving the plate (p0, d0 going up), each cut where beamline.trace_return bins it.
    Returns (list of (m_i, 3) arrays, bins)."""
    phi1, phi2 = phi
    n = len(p0)
    res = B.trace_return(cfg, p0, d0, phi1, phi2)
    bins = res["bin"]
    g = geom(cfg)
    cY, cX = g["cY"], g["cX"]
    st = [p0.copy()]
    pp, dd = p0.copy(), d0.copy()
    for _nm, z, c, nrm, nb, na, _R in B.plates(cfg):
        t = B.hit_plane(pp, dd, np.array([c[0], c[1], z]), nrm)
        pp = pp + np.where(np.isfinite(t), t, 0.0)[:, None] * dd
        st.append(pp.copy())
        dd, _ = B.refract(dd, np.broadcast_to(nrm, dd.shape), nb, na)
    t = (B.LENS_BOT - pp[:, 2]) / dd[:, 2]
    st.append(pp + t[:, None] * dd)                                        # 5: lens exit
    pc, dc = B.lens_out(cfg, pp, dd)
    t = (B.Z_FIRST - pc[:, 2]) / dc[:, 2]
    st.append(pc + t[:, None] * dc)                                        # 6: lens first surface
    t = (B.Z_MIR + 22.0 - pc[:, 2]) / dc[:, 2]
    beside = pc + t[:, None] * dc                    # a ray that misses the Y mirror flies on into the head
    nX, nY = B.mirror_normals(np.full(n, phi1), np.full(n, phi2))
    t = B.hit_plane(pc, dc, cY, nY)
    hp = pc + np.where(np.isfinite(t), t, 0.0)[:, None] * dc
    st.append(hp)                                                          # 7: Y mirror plane
    d3 = B.reflect(dc, nY)
    t = B.hit_plane(hp, d3, cX, nX)
    hx = hp + np.where(np.isfinite(t), t, 0.0)[:, None] * d3
    st.append(hx)                                                          # 8: X mirror plane
    d4 = B.reflect(d3, nX)
    t = (g["xe"] - hx[:, 0]) / d4[:, 0]
    he = hx + t[:, None] * d4
    st.append(he)                                                          # 9: entrance face
    nF = B.unit([1.0, 0.0, 1.0])
    t = B.hit_plane(he, d4, np.array([g["xf"], cX[1], B.Z_MIR]), nF)
    hf = he + np.where(np.isfinite(t), t, 0.0)[:, None] * d4
    st.append(hf)                                                          # 10: fold mirror
    d5 = B.reflect(d4, nF[None, :])
    t = (g["zp"] - hf[:, 2]) / d5[:, 2]
    st.append(hf + t[:, None] * d5)                                        # 11: port face
    t = (g["zc"] - hf[:, 2]) / d5[:, 2]
    st.append(hf + t[:, None] * d5)                                        # 12: collimator lens
    ang = d5[:, :2] / d5[:, 2:3]
    st.append(np.c_[g["xf"] + cfg.fc * ang[:, 0], cX[1] + cfg.fc * ang[:, 1], np.full(n, g["zfib"])])  # 13
    S = np.stack(st, 1)
    out = []
    for i in range(n):
        b = int(bins[i])
        if b in (0, 1):                     # stopped by the stack or the tube: end at the first z it leaves them
            z_end = _first_block_z(cfg, S[i], b)
            k = 5 if b == 1 else 1
            poly = [q for q in S[i, :k] if q[2] <= z_end] + [_at_z(S[i], z_end)]
        elif b == 2:
            poly = list(S[i, :6])
        elif b == 3:
            poly = list(S[i, :7])
        elif b == 4:
            poly = list(S[i, :7]) + [beside[i]]
        elif b == 5:
            poly = list(S[i, :9])
        elif b == 6:
            poly = list(S[i, :10])
        elif b == 7:
            poly = list(S[i, :10]) + [_turret_stop(cfg, g, S[i, 8], S[i, 9])]
        elif b == 8:
            poly = list(S[i, :11])
        elif b == 9:
            r_port = math.hypot(S[i, 11, 0] - g["xf"], S[i, 11, 1] - cX[1])
            poly = list(S[i, :12 if r_port > cfg.r_port else 13])
        else:
            poly = list(S[i, :14])
        out.append(np.array(poly))
    return out, bins


def _at_z(poly, z):
    """The point at height z on a polyline that rises through it."""
    for a, b in zip(poly[:-1], poly[1:]):
        if (a[2] - z) * (b[2] - z) <= 0 and a[2] != b[2]:
            return a + (z - a[2]) / (b[2] - a[2]) * (b - a)
    return poly[-1]


def _first_block_z(cfg, poly, b):
    """Height where a return first leaves the stack's (b = 0) or the tube's (b = 1) openings."""
    for z0, z1, c, r, bb in B.stack_apertures(cfg):
        if bb != b:
            continue
        for z in (z0, 0.5 * (z0 + z1), z1):
            q = _at_z(poly, z)
            if math.hypot(q[0] - c[0], q[1] - c[1]) > r:
                return z
    return poly[5][2] if b == 1 else poly[1][2]


def _turret_stop(cfg, g, hx, he):
    d = (he - hx) / np.linalg.norm(he - hx)
    for a_ in (41.4, 71.5):
        t = (g["xe"] - a_ - hx[0]) / d[0]
        q = hx + t * d
        if math.hypot(q[1] - g["cX"][1], q[2] - g["cX"][2]) > cfg.r_turret:
            return q
    return he


def cut_polys(polys, L):
    """Each polyline cut at path length L from its start (a light front)."""
    out = []
    for P in polys:
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        cum = np.r_[0.0, np.cumsum(seg)]
        if L <= 0:
            continue
        if L >= cum[-1]:
            out.append(P)
            continue
        k = int(np.searchsorted(cum, L))
        f = (L - cum[k - 1]) / max(seg[k - 1], 1e-12)
        out.append(np.vstack([P[:k], P[k - 1] + f * (P[k] - P[k - 1])]))
    return out


def length(P):
    return float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))


def tubes(polys, radius):
    """One tube mesh for a list of polylines (skips degenerate ones)."""
    blocks = []
    for P in polys:
        P = np.asarray(P, float)
        keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]
        P = P[keep]
        if len(P) < 2:
            continue
        line = pv.lines_from_points(P)
        blocks.append(line.tube(radius=radius, n_sides=12, capping=True))
    if not blocks:
        return None
    m = blocks[0]
    for b in blocks[1:]:
        m = m.merge(b)
    return m


# --------------------------------------------------------------------------------------------------------------
# The tracer's own elements
# --------------------------------------------------------------------------------------------------------------
def ellipse_plate(center, normal, e_ax, a_in, a_ax, thick=1.6):
    normal = B.unit(normal)
    e_ax = B.unit(e_ax)
    e_in = B.unit(np.cross(normal, e_ax))
    cyl = pv.Cylinder(center=(0, 0, 0), direction=(0, 0, 1), radius=1.0, height=thick, resolution=72, capping=True)
    P = np.array(cyl.points)
    P[:, 0] *= a_in
    P[:, 1] *= a_ax
    R = np.c_[e_in, e_ax, normal]
    cyl.points = P @ R.T + np.asarray(center, float) - normal * thick / 2
    return cyl.compute_normals(split_vertices=True, feature_angle=40)


def mirrors(cfg, phi):
    g = geom(cfg)
    nX, nY = B.mirror_normals(np.array(phi[0]), np.array(phi[1]))
    ym = ellipse_plate(g["cY"], -nY, B.AY_ROT, cfg.r_mirror_y[0] * math.sqrt(2), cfg.r_mirror_y[1])
    xm = ellipse_plate(g["cX"], -nX, B.AX_ROT, cfg.r_mirror_x * math.sqrt(2), cfg.r_mirror_x)
    fold = ellipse_plate([g["xf"], g["cX"][1], B.Z_MIR], -B.unit([1.0, 0.0, 1.0]), [0.0, 1.0, 0.0], cfg.r_fold,
                         cfg.r_fold, thick=3.0)
    return xm, ym, fold


def collimator(cfg):
    """Stand-in for the collimator at the tracer's position (an estimate): a translucent body from the port face to
    just above the fiber end, its Ø10 clear aperture as a glass disk, and the fiber leaving the top."""
    g = geom(cfg)
    x, y = g["xf"], g["cX"][1]
    body = pv.Cylinder(center=(x, y, 0.5 * (g["zp"] + g["zfib"] + 8)), direction=(0, 0, 1), radius=12.0,
                       height=g["zfib"] + 8 - g["zp"], resolution=72)
    lens = pv.Cylinder(center=(x, y, g["zc"]), direction=(0, 0, 1), radius=cfg.r_coll, height=1.2, resolution=60)
    fiber = pv.Cylinder(center=(x, y, g["zfib"] + 8 + 45), direction=(0, 0, 1), radius=2.6, height=90, resolution=36)
    return body, lens, fiber


# --------------------------------------------------------------------------------------------------------------
# Plotting helpers
# --------------------------------------------------------------------------------------------------------------
def plotter(box=False):
    """White background, soft key and fill lights and a weak headlight. box: lights from the open (+x) side, one
    above and one below the door, for looking into the build box, whose ceiling and far walls face away from the
    usual key light."""
    p = pv.Plotter(off_screen=True, window_size=(W, H))
    p.set_background("white")
    p.enable_anti_aliasing("ssaa")
    p.enable_depth_peeling(number_of_peels=6, occlusion_ratio=0.0)
    p.remove_all_lights()
    if box:
        p.add_light(pv.Light(position=(900, -250, -350), focal_point=(-80, 40, 120), intensity=0.55,
                             light_type="scene light"))
        p.add_light(pv.Light(position=(700, 350, 900), focal_point=(-80, 40, 60), intensity=0.45,
                             light_type="scene light"))
        p.add_light(pv.Light(light_type="headlight", intensity=0.4))
        return p
    p.add_light(pv.Light(position=(600, -900, 1400), focal_point=(0, 0, 150), intensity=0.75, light_type="scene light"))
    p.add_light(pv.Light(position=(-900, 300, 700), focal_point=(0, 0, 150), intensity=0.35, light_type="scene light"))
    p.add_light(pv.Light(light_type="headlight", intensity=0.35))
    return p


def add(p, m, color=ALU, opacity=1.0, **kw):
    if m is None or m.n_points == 0:
        return None
    # always smooth: the normals are split at 35 deg, so flat faces stay flat. (Flat shading renders near-black
    # here: VTK's derivative normals under Mesa on Xvfb.)
    kw.setdefault("smooth_shading", True)
    return p.add_mesh(m, color=color, opacity=opacity, specular=kw.pop("specular", 0.25), specular_power=18,
                      ambient=kw.pop("ambient", 0.22), diffuse=kw.pop("diffuse", 0.8), **kw)


def add_optics(p, cfg, phi, cut=None, head_op=0.14, lens_op=0.32, stack_op=1.0, tube_op=1.0, with_bed=True,
               with_input=True):
    """The optical train and the bed. cut: (normal, origin) for a cutaway of the tube and the stack."""
    add(p, part(HEAD), HOUSING, head_op)
    if with_input:
        add(p, part(TURRET), ALU2, 0.38)
        add(p, part(BLOCK), ALU2, 0.25)
        body, lens, fiber = collimator(cfg)
        add(p, body, "#9fb3c8", 0.28)
        add(p, lens, GLASS, 0.6, specular=0.6)
        add(p, fiber, "#4d5560", 1.0)
    xm, ym, fold = mirrors(cfg, phi)
    for m in (xm, ym, fold):
        add(p, m, "#e8ebef", 1.0, specular=0.9, diffuse=0.55, ambient=0.5)
    lensm = part(LENS)
    add(p, clipped(lensm, *cut) if cut else lensm, "#6f7782", lens_op)
    for k in TUBE + STACK:
        m = part(k)
        add(p, clipped(m, *cut) if cut else m, ALU, tube_op if k in TUBE else stack_op)
    for k in GLASSES:
        m = part(k)
        add(p, clipped(m, *cut) if cut else m, GLASS, 0.28, specular=0.7)
    if with_bed:
        for k in BED:
            add(p, part(k), BEDCOL.get(k, ALU2), 1.0)


def set_cam(p, pos, foc, up=(0, 0, 1), angle=35.0):
    p.camera.position = tuple(pos)
    p.camera.focal_point = tuple(foc)
    p.camera.up = tuple(up)
    p.camera.view_angle = angle
    p.renderer.ResetCameraClippingRange()
    near, far = p.camera.clipping_range
    p.camera.clipping_range = (max(0.5, near * 0.2), far * 1.5)


def aim_cam(p, foc, direction, dist, angle=32.0, shift_px=(0.0, 0.0)):
    """Camera at foc + dist * unit(direction), looking at foc; shift_px moves the subject right/down on screen."""
    foc = np.asarray(foc, float)
    d = B.unit(direction)
    right = B.unit(np.cross(-d, [0.0, 0.0, 1.0]))
    up = np.cross(right, -d)
    mm_per_px = 2 * dist * math.tan(math.radians(angle) / 2) / H
    f2 = foc - right * shift_px[0] * mm_per_px + up * shift_px[1] * mm_per_px
    set_cam(p, f2 + dist * d, f2, angle=angle)


def project(p, pts):
    """World points -> pixel (x, y) in the rendered image (origin top left)."""
    out = []
    r = p.renderer
    for q in np.atleast_2d(pts):
        r.SetWorldPoint(float(q[0]), float(q[1]), float(q[2]), 1.0)
        r.WorldToDisplay()
        x, y, _ = r.GetDisplayPoint()
        out.append([round(x, 1), round(H - y, 1)])
    return out


def shot(p):
    p.render()
    return np.asarray(p.screenshot(return_img=True))[:, :, :3]


def encoder(path, fps=FPS):
    path.parent.mkdir(parents=True, exist_ok=True)
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)


def scene_seconds(sid, fallback):
    f = HERE / "out" / "narration.json"
    try:
        return LEAD + json.loads(f.read_text())["passages"][sid]["seconds"] + TAIL
    except (OSError, KeyError, ValueError):
        return fallback


def frame_times(T):
    """All frame times, or only those in $BRV_FRAMES (comma-separated seconds) for a quick look: those are saved as
    PNGs in $BRV_SCRATCH/check/ and no clip is written."""
    sel = os.environ.get("BRV_FRAMES")
    if sel:
        return [float(x) for x in sel.split(",")], True
    return [i / FPS for i in range(int(round(T * FPS)))], False


class Sink:
    def __init__(self, name, preview):
        self.name, self.preview = name, preview
        self.enc = None if preview else encoder(CLIPS / f"{name}.mp4")

    def write(self, img, t):
        if self.preview:
            (SCR / "check").mkdir(parents=True, exist_ok=True)
            Image.fromarray(img).save(SCR / "check" / f"{self.name}_{t:05.2f}.png")
        else:
            self.enc.stdin.write(img.tobytes())

    def close(self):
        if self.enc:
            self.enc.stdin.close()
            self.enc.wait()


def keyed(times, values):
    """Shape-preserving (PCHIP) interpolation of keyframe values (each a vector) over time."""
    return PchipInterpolator(np.asarray(times, float), np.asarray(values, float), axis=0, extrapolate=True)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def square_normal(cfg, xy):
    """Unit normal pointing back up the chief ray at the bed point xy (a surface square to the beam)."""
    ch = B.chief_angles(cfg, np.array([xy]))
    return -ch["d"][0]


# --------------------------------------------------------------------------------------------------------------
# 1. Hero still
# --------------------------------------------------------------------------------------------------------------
def hero():
    cfg = CFG
    offs = offsets()
    xy = (12.0, 6.0)
    F, _, phi = forward(cfg, xy, offs)
    p = plotter()
    cut = ((0.55, -0.83, 0.0), (0.0, -30.0, 0.0))
    add_optics(p, cfg, phi, cut=cut, tube_op=1.0)
    add(p, tubes(list(F), 0.75), ORANGE, 1.0, specular=0.3, ambient=0.45)
    aim_cam(p, (-75, -40, 268), (0.63, -0.73, 0.26), 1300, angle=30, shift_px=(180, 0))
    img = shot(p)
    STILLS.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img).save(STILLS / "hero.png")
    p.close()
    print("hero.png")


# --------------------------------------------------------------------------------------------------------------
# 2. Fly-through
# --------------------------------------------------------------------------------------------------------------
def flythrough(seconds=None):
    """Cued to the catseye narration's words: the faint path shows on "Here's FT-1's beam path"; the light front
    reaches each element as it's named (collimator, fold mirror, galvo mirrors, f-theta lens, window, cover slide,
    plate); the camera pulls back on "a lens with a mirror at its focus is a cat's eye"; the return runs from the plate
    on "Light that comes back" to the fiber end on "fiber end". Defaults are the 2026-12-16 word times (clip s)."""
    cfg = CFG
    T = seconds or scene_seconds("catseye", 25.341)
    offs = offsets()
    nrm = square_normal(cfg, AIM)
    F, dd, phi = forward(cfg, AIM, offs, normal=nrm)
    d0 = B.reflect(dd, np.broadcast_to(nrm, dd.shape))
    R, bins = returns(cfg, F[:, -1], d0, phi)
    Lr = max(length(P) for P in R)
    cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(F[0], axis=0), axis=1))]
    c = dict(coll=cue("catseye", "collimator", 0, 3.92), fold=cue("catseye", "fold", 0, 4.82),
             galvo=cue("catseye", "galvo", 0, 5.84), mirrors=cue("catseye", "mirrors", 0, 6.2),
             lens=cue("catseye", "lens", 0, 7.34), window=cue("catseye", "window", 0, 8.1),
             cover=cue("catseye", "cover", 0, 8.82), plate=cue("catseye", "plate", 0, 9.78),
             light=cue("catseye", "light", 0, 13.78), fiber=cue("catseye", "fiber", 0, 16.9))
    # front arrivals at: fiber end, collimator, fold, entrance, X, Y, lens top, lens exit, window (2 faces),
    # cover slide (2 faces), plate
    t_coll, t_fold, t_x, t_y, t_exit = c["coll"] + 0.03, c["fold"] + 0.03, c["galvo"] + 0.01, c["mirrors"], \
        c["lens"] + 0.01
    tf = rising([t_coll - 0.95, t_coll, t_fold, t_fold + 0.6 * (t_x - t_fold), t_x, t_y, t_y + 0.35 * (t_exit - t_y),
                 t_exit, c["window"] - 0.05, c["window"], c["cover"] + 0.03, c["cover"] + 0.08, c["plate"] - 0.03])
    Lof = PchipInterpolator(tf, cum)
    t_r0, t_r1 = c["light"] - 0.08, c["fiber"]
    t_wide = max(tf[-1] + 2.5, t_r0 - 0.3)
    # camera keyframes: (time, focal point, direction from it to the camera, distance, view angle)
    K = [
        (0.0, (-60, -40, 290), (-0.30, -0.88, 0.36), 1380, 32),
        (min(2.2, tf[0] - 0.8), (-105, -48, 360), (-0.48, -0.74, 0.46), 820, 34),
        (t_coll - 0.4, (-167, -60, 452), (-0.65, -0.56, 0.52), 300, 38),
        (t_coll + 0.1, (-167, -60, 445), (-0.66, -0.58, 0.48), 265, 38),
        (t_fold, (-160, -60, 397), (-0.64, -0.63, 0.42), 240, 38),
        (tf[3] + 0.05, (-100, -58, 386), (-0.58, -0.70, 0.40), 230, 38),
        (t_x + 0.3, (-25, -50, 382), (-0.48, -0.78, 0.40), 210, 38),
        (t_y + 0.45, (0, -36, 365), (-0.36, -0.86, 0.36), 205, 38),
        (t_exit, (0, -30, 318), (-0.26, -0.92, 0.30), 245, 38),
        (tf[9], (0, -27, 160), (-0.28, -0.91, 0.30), 215, 38),
        (tf[11], (0, -23, 128), (-0.34, -0.86, 0.38), 190, 38),
        (tf[12], (0, -15, 6), (-0.50, -0.62, 0.60), 125, 38),
        (tf[12] + 0.85, (0, -16, 14), (-0.52, -0.66, 0.54), 165, 38),
        (t_wide, (-60, -40, 272), (-0.40, -0.87, 0.30), 1250, 32),
        (t_wide + 3.8, (-60, -40, 272), (-0.50, -0.81, 0.28), 1250, 32),
        (T, (-60, -40, 272), (-0.62, -0.74, 0.25), 1250, 32),
    ]
    K = [(t, *rest) for t, (_, *rest) in zip(rising([k[0] for k in K], 0.1), K)]
    tk = np.array([k[0] for k in K])
    foc = keyed(tk, [k[1] for k in K])
    dirk = keyed(tk, [B.unit(k[2]) for k in K])
    distk = keyed(tk, [math.log(k[3]) for k in K])
    angk = keyed(tk, [k[4] for k in K])
    p = plotter()
    add_optics(p, cfg, phi, cut=((0.0, -1.0, 0.0), (0.0, -30.0, 0.0)), head_op=0.12)
    disk = ellipse_plate(F[0, -1] + nrm * 0.25, nrm, [1.0, 0.0, 0.0], 7.0, 7.0, thick=0.5)
    add(p, disk, "#eef1f5", 1.0, specular=1.0, diffuse=0.5)
    times, preview = frame_times(T)
    sink = Sink("flythrough", preview)
    acts = {}

    def put(key, mesh, color, opacity=1.0):
        if acts.get(key) is not None:
            p.remove_actor(acts[key])
        acts[key] = add(p, mesh, color, opacity, specular=0.3, ambient=0.45) if mesh is not None else None

    for t in times:
        Fc, dist = foc(t), float(math.exp(distk(t)))
        P = Fc + dist * B.unit(dirk(t))
        rad = float(np.clip(0.0016 * dist, 0.22, 1.35))
        # the whole path, faint, on "Here's FT-1's beam path"; it fades as the light front sets off
        g_op = 0.45 * ease((t - 0.6) / 0.8) * (1.0 - ease((t - (tf[0] - 0.4)) / 0.6))
        put("ghost", tubes(list(F), 0.7 * rad) if g_op > 0.01 else None, ORANGE, g_op)
        Lnow = 0.0 if t < tf[0] else (float(Lof(t)) if t < tf[-1] else 1e9)
        put("fwd", tubes(cut_polys(list(F), Lnow), rad) if Lnow > 0 else None, ORANGE)
        Lr_now = Lr * ease((t - t_r0) / (t_r1 - t_r0)) if t >= t_r0 else 0.0
        put("ret", tubes(cut_polys(R, Lr_now + (1e9 if t >= t_r1 else 0.0)), rad * 1.45) if Lr_now > 0 else None,
            BLUE)
        set_cam(p, P, Fc, angle=float(angk(t)))
        sink.write(shot(p), t)
    sink.close()
    p.close()
    if preview:
        return
    meta = dict(seconds=round(T, 3), aim=AIM, k2=cfg.k2, plate="square to the chief ray (cat's eye)",
                lead_s=LEAD, tail_s=TAIL, word_cues_s={k: round(v, 2) for k, v in c.items()},
                front_arrivals_s=dict(zip(["fiber end", "collimator", "fold mirror", "head entrance", "galvo X",
                                           "galvo Y", "lens first surface", "lens exit", "window top",
                                           "window bottom", "cover slide top", "cover slide bottom", "plate"],
                                          [round(t, 2) for t in tf])),
                return_s=[round(t_r0, 2), round(t_r1, 2)],
                return_bins={B.BINS[b]: int((bins == b).sum()) for b in np.unique(bins)})
    (CLIPS / "flythrough.json").write_text(json.dumps(meta, indent=1))
    print("flythrough.mp4", meta)


# --------------------------------------------------------------------------------------------------------------
# Offset: the level plate at the same point, whose return misses the input path (a still for the "center" slide)
# --------------------------------------------------------------------------------------------------------------
def offset():
    cfg = CFG
    offs = offsets()
    F, dd, phi = forward(cfg, AIM, offs)
    d0 = B.reflect(dd, np.broadcast_to([0.0, 0.0, 1.0], dd.shape))
    R, bins = returns(cfg, F[:, -1], d0, phi)
    p = plotter()
    add_optics(p, cfg, phi, cut=((0.0, -1.0, 0.0), (0.0, -30.0, 0.0)), head_op=0.12)
    add(p, tubes(list(F), 1.0), ORANGE, 1.0, ambient=0.45)
    add(p, tubes(R, 1.4), BLUE, 1.0, ambient=0.45)
    aim_cam(p, (-60, -40, 272), (-0.55, -0.78, 0.30), 1250, angle=32)
    Image.fromarray(shot(p)).save(STILLS / "offset.png")
    anchors = dict(aim=project(p, [[AIM[0], AIM[1], 0.0]])[0],
                   y_mirror=project(p, [geom(cfg)["cY"]])[0],
                   return_ends=project(p, [P[-1] for P in R]))
    (STILLS / "offset_anchors.json").write_text(json.dumps(
        dict(anchors, bins={B.BINS[b]: int((bins == b).sum()) for b in np.unique(bins)}), indent=1))
    p.close()
    print("offset.png", {B.BINS[b]: int((bins == b).sum()) for b in np.unique(bins)})


# --------------------------------------------------------------------------------------------------------------
# 3. Stray light: watts on each part
# --------------------------------------------------------------------------------------------------------------
# stray.json part -> CAD parts (whole parts unless noted). The slide holder's three entries (underside, bore, outer
# wall) are summed onto the one CAD part. The lens nose is the LINOS part's vertices below z 303 (the exit face and
# its rim). "into the lens" has no CAD surface and isn't drawn. The CAD's hopper sits on the recoater carriage at
# x 62-92, not at the parked position stray.json uses (-64, 76.5), so it stays gray.
STRAY_MAP = {
    "door underside (steel)": ["Box_door"],
    "box walls": ["Saginaw_SCE_16EL1208SSLP"],
    "slide holder underside (6061)": ["Cover_slide_holder"],
    "slide holder bore (6061)": ["Cover_slide_holder"],
    "slide holder outer wall (6061)": ["Cover_slide_holder"],
    "window clamp ring and seat (6061, FKM O-rings)": ["Inner_clamp_ring", "Window_ring", "Window_retaining_flange"],
    "flange and beam tube (6061)": ["Beam_tube_centre_section"],
    "lens collar (6061)": ["Beam_tube_lens_collar"],
    "lens nose (outside the Ø70 exit)": ["LINOS_F_Theta"],
    "slot nozzle (6061 on PEEK)": ["Slot_nozzle", "PEEK_base_plate_under_the_slot", "Porous_strip", "Deflector_pin"],
    "exhaust collector (6061 on PEEK)": ["Exhaust_collector", "PEEK_base_plate_under_the_exhaust"],
    "camera window (MK-19, FESH1000 behind it)": ["Camera_port_window"],
}
VMIN, VMAX = 0.5, 150.0
BOXY = ("Box_door", "Saginaw_SCE_16EL1208SSLP", "Deck_plate")


def seq_color(w):
    if not w or w <= 0:
        return None
    x = (math.log10(max(w, VMIN)) - math.log10(VMIN)) / (math.log10(VMAX) - math.log10(VMIN))
    x = min(max(x, 0.0), 1.0) * (len(SEQ) - 1)
    i = min(int(x), len(SEQ) - 2)
    f = x - i
    a = np.array([int(SEQ[i][k:k + 2], 16) for k in (1, 3, 5)])
    b = np.array([int(SEQ[i + 1][k:k + 2], 16) for k in (1, 3, 5)])
    c = (a + f * (b - a)) / 255.0
    return tuple(c)


def part_watts(mean_w):
    out = {}
    for sp, keys in STRAY_MAP.items():
        for k in keys:
            out[k] = out.get(k, 0.0) + float(mean_w.get(sp, 0.0))
    return out


def stray_cues():
    """When each part takes its color (clip s), cued to the stray narration's words: "A polished plate's mirror beam
    walks over the slide holder, the window's clamp ring, the beam tube and the lens nose, up to 320 watts on one
    part. A blasted plate spreads about 250 watts, nearly half of it onto the door ..." Defaults are the 2026-12-16
    word times."""
    t_rays = cue("stray", "polished", 0, 4.98) - 0.05
    at = {"Cover_slide_holder": cue("stray", "slide", 0, 7.0) - 0.1}
    for k in ("Inner_clamp_ring", "Window_ring", "Window_retaining_flange"):
        at[k] = cue("stray", "window'?s?", 0, 8.12) - 0.1
    for k in ("Beam_tube_centre_section", "Beam_tube_lens_collar"):
        at[k] = cue("stray", "beam", 1, 9.4) - 0.1
    at["LINOS_F_Theta"] = cue("stray", "lens", 0, 10.2) - 0.1
    return dict(rays=(t_rays, t_rays + 1.6), polished=at, rest=cue("stray", "up", 0, 11.14) - 0.05,
                blasted=cue("stray", "blasted", 0, 14.0) - 0.15, door=cue("stray", "nearly", 0, 16.98) - 0.05)


def stray(seconds=None):
    cfg = B.Config(k2=0.58)
    T = seconds or scene_seconds("stray", 21.693)
    q = stray_cues()
    POLISHED_AT, POLISHED_REST, BLASTED_AT, DOOR_AT, RAYS_AT = (q["polished"], q["rest"], q["blasted"], q["door"],
                                                                q["rays"])
    st = json.loads((BR / "out" / "stray.json").read_text())
    cases = [("polished plate", st["surfaces"]["polished k 0.58"]["mean_W"]),
             ("glass-bead-blasted plate", st["surfaces"]["blasted k 0.58"]["mean_W"])]
    watts = [part_watts(w) for _, w in cases]
    cut = ((1.0, 0.0, 0.0), (0.0, 0.0, 0.0))          # keep x < 0: the camera looks in from +x
    names = ["Box_door", "Saginaw_SCE_16EL1208SSLP", "Cover_slide_holder", "Inner_clamp_ring", "Window_ring",
             "Window_retaining_flange", "Window_stack_screws", "Beam_tube_centre_section", "Beam_tube_lens_collar",
             "LINOS_F_Theta", "Slot_nozzle", "PEEK_base_plate_under_the_slot", "Porous_strip", "Deflector_pin",
             "Exhaust_collector", "PEEK_base_plate_under_the_exhaust", "Camera_port_window", "Camera_port_ring",
             "Substrate_112", "Well_block_136", "Hopper__30", "Deck_plate"]
    meshes = {k: clipped(part(k), *cut) for k in names}
    glass = {k: clipped(part(k), *cut) for k in GLASSES}
    # traced specular returns from a level polished plate at a few blank points (straight up through thin glass)
    offs = offsets(8, 0)
    pts_xy = [(-40.0, -6.0), (-22.0, 12.0), (-8.0, -10.0), (-30.0, 26.0), (-48.0, 20.0), (-14.0, 28.0)]
    targets = pv.merge([part(k) for k in ["Box_door", "Cover_slide_holder", "Inner_clamp_ring", "Window_ring",
                                           "Window_retaining_flange", "Beam_tube_centre_section",
                                           "Beam_tube_lens_collar", "LINOS_F_Theta"]])
    inc, refl = [], []
    for xy in pts_xy:
        F, dd, phi = forward(cfg, xy, offs)
        d0 = B.reflect(dd, np.broadcast_to([0.0, 0.0, 1.0], dd.shape))
        for j in range(len(F)):
            a = F[j, -1]
            hit, _ = targets.ray_trace(a + d0[j] * 0.5, a + d0[j] * 600.0, first_point=True)
            b = hit if len(hit) else a + d0[j] * 320.0
            refl.append(np.vstack([a, b]))
            inc.append(F[j, 7:])                       # from the lens exit down to the plate
    L_refl = max(length(P) for P in refl)
    gray = {k: (np.array([0xd5, 0xd9, 0xde]) if k in ("Substrate_112", "Well_block_136", "Deck_plate")
                else np.array([0xe9, 0xeb, 0xee])) / 255.0 for k in names}
    p = plotter(box=True)
    base = {}
    for k, m in meshes.items():
        if k in BOXY:       # big sheet parts whose tessellated walls aren't quite flat: mostly ambient, no gloss
            base[k] = add(p, m, tuple(gray[k]), 1.0, specular=0.0, ambient=0.62, diffuse=0.42)
        elif k in BED:      # the bed's open cut faces look into its insides: lift them
            base[k] = add(p, m, tuple(gray[k]), 1.0, ambient=0.45, diffuse=0.6)
        else:
            base[k] = add(p, m, tuple(gray[k]), 1.0)
    for k, m in glass.items():
        add(p, m, GLASS, 0.25, specular=0.7)
    add(p, tubes(inc, 0.45), ORANGE, 1.0, ambient=0.45)
    nose = meshes["LINOS_F_Theta"]
    nose_mask = np.array(nose.points)[:, 2] < 303.0

    def target(k, case):
        c = seq_color(watts[case].get(k, 0.0))
        return gray[k] if c is None else np.array(c)

    def color_at(k, t):
        """Each part's color at clip time t: gray, blending into its polished color when named, then into its
        blasted color at the switch; the door goes back to gray at the switch and takes its blasted color when the
        narration gets to it."""
        if t < BLASTED_AT:
            t0 = POLISHED_AT.get(k, POLISHED_REST)
            return gray[k] + ease((t - t0) / 0.45) * (target(k, 0) - gray[k])
        if k == "Box_door":
            g0 = target(k, 0) + ease((t - BLASTED_AT) / 0.4) * (gray[k] - target(k, 0))
            return g0 + ease((t - DOOR_AT) / 0.45) * (target(k, 1) - g0)
        return target(k, 0) + ease((t - BLASTED_AT) / 0.5) * (target(k, 1) - target(k, 0))

    font_l = ImageFont.truetype(str(FONT_SB), 52)
    legend = legend_image()

    def overlay(img, t):
        im = Image.fromarray(img).convert("RGBA")
        ov = Image.new("RGBA", im.size, (255, 255, 255, 0))
        d = ImageDraw.Draw(ov)
        if t >= RAYS_AT[0]:
            which = 0 if t < BLASTED_AT else 1
            t0 = RAYS_AT[0] if which == 0 else BLASTED_AT
            a = int(255 * ease((t - t0) / 0.5))
            d.text((96, 86), cases[which][0], font=font_l, fill=(25, 25, 25, a), anchor="lt")
        la = ease((t - POLISHED_AT["Cover_slide_holder"]) / 0.5)
        if la > 0:
            lg = legend.copy()
            lg.putalpha(lg.getchannel("A").point(lambda v: int(v * la)))
            ov.alpha_composite(lg, (96, 180))
        return np.asarray(Image.alpha_composite(im, ov).convert("RGB"))

    times, preview = frame_times(T)
    sink = Sink("stray", preview)
    # a cutaway "dollhouse" view into the box from the open +x side, a little below the door, drifting slowly
    K = [(0.0, (-40, 40, 150), (1.0, -0.28, -0.30), 960), (T, (-40, 40, 150), (1.0, 0.0, -0.33), 920)]
    tk = [k[0] for k in K]
    foc = keyed(tk, [k[1] for k in K])
    dirk = keyed(tk, [B.unit(k[2]) for k in K])
    distk = keyed(tk, [k[3] for k in K])

    def cam(t):
        """Camera position and focal point at t, the subject shifted 230 px right of center (the key sits left)."""
        d, dist = B.unit(dirk(t)), float(distk(t))
        right = B.unit(np.cross(-d, [0.0, 0.0, 1.0]))
        f2 = foc(t) - right * 230 * 2 * dist * math.tan(math.radians(15.0)) / H
        return f2 + dist * d, f2
    a_ref = None
    base = {k: act for k, act in base.items() if act is not None}   # parts wholly on the cut side (the hopper)
    nose_act = base.pop("LINOS_F_Theta")
    nose_rgb = None
    for t in times:
        for k, act in base.items():
            act.prop.color = tuple(np.clip(color_at(k, t), 0, 1))
        # the lens nose: only the exit face and its rim take the color
        c = color_at("LINOS_F_Theta", t)
        key = tuple(np.round(c, 3))
        if key != nose_rgb:
            rgb = np.tile(gray["LINOS_F_Theta"], (nose.n_points, 1))
            rgb[nose_mask] = c
            nose.point_data["rgb"] = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
            p.remove_actor(nose_act)
            nose_act = p.add_mesh(nose, scalars="rgb", rgb=True, smooth_shading=True, ambient=0.22, diffuse=0.8,
                                  specular=0.25)
            nose_rgb = key
        if a_ref is not None:
            p.remove_actor(a_ref)
            a_ref = None
        if RAYS_AT[0] <= t < BLASTED_AT:
            L = L_refl * ease((t - RAYS_AT[0]) / (RAYS_AT[1] - RAYS_AT[0]))
            if L > 0:
                a_ref = add(p, tubes(cut_polys(refl, L), 0.55), AQUA, 1.0, ambient=0.45)
        set_cam(p, *cam(t), angle=30)
        sink.write(overlay(shot(p), t), t)
    sink.close()
    p.close()
    if preview:
        return
    meta = dict(seconds=round(T, 3), k2=0.58, vmin_W=VMIN, vmax_W=VMAX, scale="log10, palette sequential blue",
                cases={c: {k: round(v, 2) for k, v in pw.items()} for (c, _), pw in zip(cases, watts)},
                lead_s=LEAD, tail_s=TAIL, polished_at_s={k: round(v, 2) for k, v in POLISHED_AT.items()},
                polished_rest_at_s=round(POLISHED_REST, 2), blasted_at_s=round(BLASTED_AT, 2),
                door_at_s=round(DOOR_AT, 2), rays_at_s=[round(t, 2) for t in RAYS_AT], stray_map=STRAY_MAP,
                note="reflected rays (aqua) from a level polished plate at six blank points, traced to the first part "
                     "they hit (glass treated as thin, as run_stray.py does); shown for the polished case only")
    (CLIPS / "stray.json").write_text(json.dumps(meta, indent=1))
    print("stray.mp4", round(T, 2), "s")


def legend_image(width=480, bar_h=30):
    """The color scale (mean W on each part, log scale) as an RGBA image: a two-line title, the ramp, and
    1/10/100 W ticks."""
    f_t = ImageFont.truetype(str(FONT_SB), 44)
    f_s = ImageFont.truetype(str(FONT), 40)
    lines = [("mean watts on each part", f_t), ("simulated, log scale", f_s)]
    Wl = max([width + 40] + [int(f.getlength(t)) + 8 for t, f in lines])
    im = Image.new("RGBA", (Wl, 250), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.text((0, 0), lines[0][0], font=f_t, fill=INK, anchor="lt")
    d.text((0, 56), lines[1][0], font=f_s, fill=INK2, anchor="lt")
    y0 = 128
    lo, hi = math.log10(VMIN), math.log10(VMAX)
    for x in range(width):
        w = 10 ** (lo + (hi - lo) * x / (width - 1))
        c = tuple(int(255 * v) for v in seq_color(w))
        d.line([(x, y0), (x, y0 + bar_h)], fill=c + (255,))
    for w, lab in [(1, "1 W"), (10, "10 W"), (100, "100 W")]:
        x = (math.log10(w) - lo) / (hi - lo) * (width - 1)
        d.line([(x, y0 + bar_h), (x, y0 + bar_h + 10)], fill=INK, width=3)
        d.text((x, y0 + bar_h + 16), lab, font=f_s, fill=INK, anchor="mt")
    return im


# --------------------------------------------------------------------------------------------------------------
# 4-6. Stills with anchors
# --------------------------------------------------------------------------------------------------------------
def parts_still():
    cfg = CFG
    cut = ((1.0, 0.0, 0.0), (0.0, 0.0, 0.0))
    p = plotter()
    for k, col in [("Box_door", "#dde1e6"), ("Saginaw_SCE_16EL1208SSLP", "#e6e8eb"), ("Cover_slide_holder", ALU),
                   ("Inner_clamp_ring", ALU2), ("Window_ring", ALU), ("Window_retaining_flange", ALU2),
                   ("Window_stack_screws", "#8b929b"), ("Beam_tube_centre_section", ALU),
                   ("Beam_tube_lens_collar", ALU2), ("LINOS_F_Theta", "#6f7782"), ("Camera_port_ring", ALU3),
                   ("Substrate_112", "#c7ccd3"), ("Well_block_136", ALU3), ("Slot_nozzle", ALU2),
                   ("PEEK_base_plate_under_the_slot", PEEK), ("Porous_strip", "#9aa1aa"),
                   ("Exhaust_collector", ALU2), ("PEEK_base_plate_under_the_exhaust", PEEK), ("Deck_plate", "#d5d9de")]:
        if k in BOXY:
            add(p, clipped(part(k), *cut), col, 1.0, specular=0.0, ambient=0.62, diffuse=0.42)
        else:
            add(p, clipped(part(k), *cut), col, 1.0)
    for k in GLASSES + ["Camera_port_window"]:
        add(p, clipped(part(k), *cut), GLASS, 0.35, specular=0.7)
    aim_cam(p, (-40, -35, 140), (0.86, -0.30, 0.42), 720, angle=30, shift_px=(160, 0))
    img = shot(p)
    Image.fromarray(img).save(STILLS / "parts.png")

    def center(k):
        b = part(k).bounds
        return [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    ring = part("Window_ring").bounds
    tube = part("Beam_tube_centre_section").bounds
    hold = part("Cover_slide_holder").bounds
    noz = part("Slot_nozzle").bounds
    win = part("Window__").bounds
    anchors = dict(
        o_rings=project(p, [[0.0, win[2] - 1.0, 0.5 * (win[4] + win[5])]])[0],   # the window's seat, cut face
        camera_port=project(p, [[*center("Camera_port_window")[:2], part("Camera_port_ring").bounds[5]]])[0],
        slide_holder=project(p, [[0.0, hold[2] + 4.0, 0.5 * (hold[4] + hold[5])]])[0],
        beam_tube=project(p, [[0.0, tube[2] + 2.0, 230.0]])[0],
        nozzle=project(p, [[0.0, 0.5 * (noz[2] + noz[3]), noz[5]]])[0],
    )
    anchors["note"] = ("pixel (x, y) from the top left. Points on the cut face (x = 0) of the window seat (window "
                       "ring z %.1f-%.1f; the FKM O-rings sit in this seat, not modeled), the slide holder, the beam "
                       "tube and the slot nozzle, and the top of the camera port on the door; the camera looks in "
                       "from +x, above the door" % (ring[4], ring[5]))
    (STILLS / "parts_anchors.json").write_text(json.dumps(anchors, indent=1))
    p.close()
    print("parts.png", anchors)


def inputblock():
    cfg = CFG
    offs = offsets()
    F, _, phi = forward(cfg, (12.0, 6.0), offs)
    g = geom(cfg)
    p = plotter()
    add(p, part(HEAD), HOUSING, 0.14)
    add(p, part(TURRET), ALU2, 0.38)
    add(p, part(BLOCK), ALU2, 0.25)
    body, lens, fiber = collimator(cfg)
    add(p, body, "#9fb3c8", 0.3)
    add(p, lens, GLASS, 0.6, specular=0.6)
    add(p, fiber, "#4d5560", 1.0)
    xm, ym, fold = mirrors(cfg, phi)
    for m in (xm, ym, fold):
        add(p, m, "#e8ebef", 1.0, specular=0.9, diffuse=0.55, ambient=0.5)
    add(p, tubes([P[:7] for P in F], 0.45), ORANGE, 1.0, ambient=0.45)
    aim_cam(p, (-112, -60, 425), (-0.62, -0.62, 0.48), 560, angle=32, shift_px=(260, 0))
    Image.fromarray(shot(p)).save(STILLS / "inputblock.png")
    anchors = dict(collimator=project(p, [[g["xf"], g["cX"][1], g["zc"]]])[0],
                   port_face=project(p, [[g["xf"], g["cX"][1], g["zp"]]])[0],
                   head_entrance=project(p, [[g["xe"], g["cX"][1], B.Z_MIR]])[0],
                   fiber_end=project(p, [[g["xf"], g["cX"][1], g["zfib"]]])[0],
                   note="tracer positions (beamline.py): collimator lens 20 mm above the port face (estimate)")
    (STILLS / "inputblock_anchors.json").write_text(json.dumps(anchors, indent=1))
    p.close()
    print("inputblock.png", anchors)


def head_tilt():
    cfg = CFG
    cut = ((-1.0, 0.0, 0.0), (0.0, 0.0, 0.0))          # remove the near half (x < 0); the camera is at -x
    p = plotter()
    add(p, clipped(part(HEAD), *cut), HOUSING, 0.3)
    for k, col, op in [(LENS, "#6f7782", 0.55), ("Beam_tube_lens_collar", ALU2, 1.0),
                       ("Beam_tube_centre_section", ALU, 1.0), ("Window_retaining_flange", ALU2, 1.0),
                       ("Window_ring", ALU, 1.0), ("Inner_clamp_ring", ALU2, 1.0), ("Cover_slide_holder", ALU, 1.0),
                       ("Substrate_112", "#c7ccd3", 1.0), ("Well_block_136", ALU3, 1.0), ("Slot_nozzle", ALU2, 1.0),
                       ("PEEK_base_plate_under_the_slot", PEEK, 1.0), ("Exhaust_collector", ALU2, 1.0),
                       ("PEEK_base_plate_under_the_exhaust", PEEK, 1.0)]:
        add(p, clipped(part(k), *cut), col, op)
    for k in GLASSES:
        add(p, clipped(part(k), *cut), GLASS, 0.35, specular=0.7)
    axis = pv.Line((0.0, -30.0, 0.0), (0.0, -30.0, 520.0)).tube(radius=0.9, n_sides=12)
    add(p, axis, INK, 1.0, ambient=0.6)
    p.enable_parallel_projection()
    set_cam(p, (-1500.0, -30.0, 240.0), (0.0, -30.0, 240.0))
    p.camera.parallel_scale = 305.0
    Image.fromarray(shot(p)).save(STILLS / "head_tilt.png")
    anchors = dict(bed_point=project(p, [[0.0, -30.0, 0.0]])[0], seat=project(p, [[0.0, -30.0, B.FLANGE_A]])[0],
                   lens_exit=project(p, [[0.0, -30.0, B.LENS_BOT]])[0],
                   plate_center=project(p, [[0.0, 8.5, 0.0]])[0],
                   mm_per_px=round(2 * 305.0 / H, 4),
                   note="orthographic, looking along +x: screen right is -y (toward the nozzle); datum A z = %.2f"
                        % B.FLANGE_A)
    (STILLS / "head_tilt_anchors.json").write_text(json.dumps(anchors, indent=1))
    p.close()
    print("head_tilt.png", anchors)


JOBS = {"hero": hero, "flythrough": flythrough, "stray": stray, "parts": parts_still, "inputblock": inputblock,
        "head_tilt": head_tilt, "offset": offset}

if __name__ == "__main__":
    STILLS.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    todo = sys.argv[1:] or ["all"]
    for job in (list(JOBS) if todo == ["all"] else todo):
        JOBS[job]()
