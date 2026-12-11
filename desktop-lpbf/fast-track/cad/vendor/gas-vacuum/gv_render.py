"""Before and after stills of the gas, vacuum and O2 parts (#351).

Before: what PR #294's model drew for this subsystem (envelopes and bare pipes), from a cache of its parts; after:
gv_parts' parts where gv_model puts them. Each zone is drawn from the same camera both times, with the box, cube,
bench and gantry faint behind. Then every part on its own, with its grade (FIDELITY.md) and what the old model had.

    git worktree add /tmp/gvbase 99c41ed5            # PR #294's head when this branch started
    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_render.py cache /tmp/gvbase    # -> /tmp/gvcache/<state>/
    xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_render.py
    # -> desktop-lpbf/fast-track/img/gas-vacuum/before-after-*.png, parts-*.png, exploded-*.png
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

import cadquery as cq
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(CAD))
import ft_model as M  # noqa: E402
import ft_render as R  # noqa: E402
import gv_model as GV  # noqa: E402
import gv_parts as GP_  # noqa: E402

IMG = CAD.parent / "img" / "gas-vacuum"
CACHE = pathlib.Path("/tmp/gvcache")
FONT = R.FONT

CACHE_CODE = r'''
import json, sys, pathlib
sys.path.insert(0, sys.argv[1])
import ft_model as M
out = pathlib.Path(sys.argv[2])
for st in ("FT-0", "FT-1", "FT-1V"):
    d = out / st
    d.mkdir(parents=True, exist_ok=True)
    idx = []
    for i, p in enumerate(M.build(st)):
        f = d / f"{i:03d}.brep"
        p.shape.exportBrep(str(f))
        b = p.shape.BoundingBox()
        idx.append(dict(name=p.name, color=p.color, opacity=p.opacity, file=f.name,
                        bbox=[b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax]))
    (d / "index.json").write_text(json.dumps(idx))
    print(st, len(idx), flush=True)
'''

# what the old model drew for this subsystem
OLD = ("Argon feed tube", "Exhaust branches", "Exhaust tee", "Exhaust main", "Exhaust hose", "Argon regulator",
       "Exhaust HEPA", "Trace O2", "Rotary-vane pump", "KF-25 pump hose", "KF-25 ports")
CTX = ("Bench top", "Saginaw SCE-16EL1208SSLP 304 box", "Gantry uprights", "Gantry braces", "T-slot base", "PC with",
       "Ideal Vacuum 12 in. cube frame", "Cube left plate", "Cube right plate", "Cube back plate", "Cube bottom plate",
       "Deck plate", "Well block", "Slot nozzle", "Exhaust collector 125", "Exhaust collector (MK-11)", "IPG YLR")

# zone: (file, state, title, world box (x0, x1, y0, y1, z0, z1), view vector[, only these names (after)])
ZONES = [
    ("supply-ft-1", "FT-1", "FT-1: two size 300 cylinders, Harris header and pigtails, 25GX regulator, hose",
     (-1250, -700, -450, 250, -1200, 700), (-0.9, -1.6, 0.7)),
    ("panel-ft-1", "FT-1", "FT-1: gas panel (RMC-104, G-01, G-02 with the needle valve, G-03, G-07) and the feed line",
     (-800, -180, -340, 0, -275, 230), (-0.6, -1.6, 0.9)),
    ("box-ft-1", "FT-1", "FT-1 (T3 bed): feed and exhaust lines inside the box, bulkheads",
     (-280, 230, -110, 210, -50, 150), (-0.5, -1.1, 1.6)),
    ("exhaust-ft-1", "FT-1", "FT-1: exhaust tee, CB75, HEPA on its cradle, G-06, AO 3000 and its sample line",
     (-330, 470, -220, 430, -280, 60), (0.5, -1.4, 0.9)),
    ("supply-ft-0", "FT-0", "FT-0: one size 300 cylinder with the 78595A5, gas panel without the RMC-104",
     (-1250, -180, -450, 250, -1200, 450), (-0.9, -1.6, 0.7)),
    ("box-ft-0", "FT-0", "FT-0 (Ø40 bed): feed and exhaust inside the box",
     (-280, 230, -110, 210, -50, 150), (-0.5, -1.1, 1.6)),
    ("vacuum-ft-1v", "FT-1V", "FT-1V: KF25 nipple, 4123K45, MH-QF-B80 bellows to the 4396K21, PVG-500, 9C-K25",
     (-1300, -150, -200, 300, -1200, 160), (-0.8, -1.5, 0.8), ("FT-1V", "KF-25 ports")),
    ("cube-ft-1v", "FT-1V", "FT-1V: feedthroughs on the cube's right plate, unions inside, feed and exhaust outside",
     (-60, 420, -330, 330, -280, 120), (0.9, -1.4, 0.9)),
]


def cache(base):
    """Build FT-0, FT-1 and FT-1V from an old checkout (its desktop-lpbf/fast-track/cad) and cache their parts."""
    cad = pathlib.Path(base) / "desktop-lpbf" / "fast-track" / "cad"
    subprocess.run([sys.executable, "-c", CACHE_CODE, str(cad), str(CACHE)], check=True, cwd=str(cad))


class Part:
    def __init__(self, name, shape, color, opacity=1.0):
        self.name, self.shape, self.color, self.opacity = name, shape, color, opacity


def old_parts(state):
    d = CACHE / state
    out = []
    for p in json.loads((d / "index.json").read_text()):
        if p["name"].startswith(OLD + CTX):
            out.append((p, d / p["file"]))
    return out


def _in(bb, z):
    return not (bb[3] < z[0] or bb[0] > z[1] or bb[4] < z[2] or bb[1] > z[3] or bb[5] < z[4] or bb[2] > z[5])


def _clip(shape, z):
    try:
        return shape.intersect(cq.Solid.makeBox(z[1] - z[0], z[3] - z[2], z[5] - z[4], cq.Vector(z[0], z[2], z[4])))
    except Exception:      # noqa: BLE001  (a failed boolean drops a faint context part, nothing else)
        return None


def _bb(s):
    b = s.BoundingBox()
    return [b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax]


def _plot(parts, ctx, z, view, cam=None, size=(820, 620)):
    pl = R.plotter(size)
    for p in ctx:
        s = _clip(p.shape, z)
        m = R.tess(s, 0.6) if s is not None and s.isValid() else None
        if m is not None and m.n_points:
            pl.add_mesh(m, color=R.hex2rgb(p.color), opacity=0.16, **R.MAT)
    R.add_parts(pl, parts)
    if cam is None:
        pl.view_vector(view, viewup=(0, 0, 1))
        pl.reset_camera(bounds=(z[0], z[1], z[2], z[3], z[4], z[5]))
        pl.camera.zoom(1.25)
        cam = pl.camera_position
    else:
        pl.camera_position = cam
    return R.shot(pl), cam


def _title(img, text, sub):
    return R.caption(img, text, sub)


def zone(file, state, title, z, view, cur, only=None):
    olds = old_parts(state)
    before = [Part(p["name"], cq.Shape.importBrep(str(f)), p["color"], p.get("opacity", 1.0))
              for p, f in olds if p["name"].startswith(OLD) and _in(p["bbox"], z)]
    ctx_b = [Part(p["name"], cq.Shape.importBrep(str(f)), p["color"]) for p, f in olds
             if p["name"].startswith(CTX) and _in(p["bbox"], z)]
    parts, gv_names = cur
    after = [p for p in parts if (p.name in gv_names or p.name.startswith("KF-25 ports")) and _in(_bb(p.shape), z)
             and (only is None or p.name.startswith(only))]
    ctx_a = [p for p in parts if p.name.startswith(CTX) and _in(_bb(p.shape), z)]
    ia, cam = _plot(after, ctx_a, z, view)
    ib, _ = _plot(before, ctx_b, z, view, cam)
    a = _title(ia, "After (#351)", f"{len(after)} parts: {title.split(': ', 1)[1]}")
    b = _title(ib, "Before (PR #294)", ", ".join(sorted({p.name.split(' (')[0].split(',')[0] for p in before}))[:120]
               or "not drawn")
    out = Image.new("RGB", (a.shape[1] + b.shape[1] + 6, max(a.shape[0], b.shape[0]) + 34), "#26323f")
    out.paste(Image.fromarray(b), (0, 34))
    out.paste(Image.fromarray(a), (b.shape[1] + 6, 34))
    ImageDraw.Draw(out).text((10, 8), title, fill="#ffffff", font=ImageFont.truetype(FONT, 18))
    out.save(IMG / f"before-after-{file}.png", optimize=True)
    print("wrote", f"before-after-{file}.png", len(before), "->", len(after), flush=True)


# --------------------------------------------------------------------------------------------------
# Every part on its own
# --------------------------------------------------------------------------------------------------
ENV = "inside the valve-panel box envelope"
TILES = [
    ("cylinder_300", "Size 300 argon cylinder, CGA 580 valve", GP_.cylinder_300, "not drawn"),
    ("harris_200", "Harris two-cylinder header and pigtails", GP_.harris_header_2, "not drawn"),
    ("nps_cga580_adapter", "NPS to CGA 580 adapter", GP_.nps_cga580_adapter, "not drawn"),
    ("harris_25gx", "Harris 25GX regulator", GP_.harris_25gx, ENV),
    ("mcm_78595A5", "McMaster 78595A5 flowmeter-regulator", GP_.mcm_78595A5, ENV),
    ("dwyer_rmc104", "Dwyer RMC-104 flowmeter", GP_.dwyer_rmc104, ENV),
    ("mcm_8077K237", "G-01: McMaster 8077K237 valve", GP_.mcm_8077K237, ENV),
    ("asco_8262", "G-02, G-03: ASCO 8262G022", GP_.asco_8262, ENV),
    ("mcm_7833K76", "Needle valve, McMaster 7833K76", GP_.mcm_7833K76, ENV),
    ("air_filter", "Breather on G-03's inlet", GP_.breather, ENV),
    ("gas_panel", "Gas panel plate and angles", GP_.gas_panel, ENV),
    ("ox6", "Macurco OX-6 (G-06, G-07)", GP_.ox6, "not drawn"),
    ("tube_fittings", "Bulkhead union, 3/8 in.", lambda: GP_.bulkhead_union(0.375), "not drawn (bare pipes)"),
    ("tube_fittings", "Bulkhead union, 1/2 in.", lambda: GP_.bulkhead_union(0.5), "not drawn (bare pipes)"),
    ("tube_fittings", "SS-810-6-6 reducing union", GP_.reducing_union, "not drawn (bare pipes)"),
    ("tube_fittings", "3/4 in. union tee (N2603)", GP_.union_tee, "a bare 'Exhaust tee' cylinder"),
    ("tube_fittings", "N2406-08-12 tube reducer", GP_.tube_reducer, "not drawn (bare pipes)"),
    ("tube_fittings", "Male connector, 3/8 in. x 1/4 MNPT", GP_.male_connector, "not drawn (bare pipes)"),
    ("swagelok_more", "SS-600-3 union tee", lambda: GP_.union_tee(0.375, **{k: v for k, v in GP_.TEE_3[0.375].items()
                                                                           if k != "pn"}), "not drawn"),
    ("swagelok_r_c", "SS-400-R-6 reducer", GP_.tube_reducer_small, "not drawn (bare pipes)"),
    ("swagelok_r_c", "SS-810-C cap", GP_.tube_cap, "not drawn"),
    ("cb75", "Control Devices CB75 check valve", GP_.cb75, "inside the HEPA cylinder envelope"),
    ("hex_nipple", "3/4 x 1/2 hex reducing nipple", GP_.hex_nipple, "not drawn"),
    ("mcm_5169K72", "HEPA housing 5169K72 and element", GP_.mcm_5169K72, "a cylinder envelope"),
    ("ao3000", "Alpha Omega Series 3000", GP_.ao3000, "a box envelope"),
    ("pmp24", "PMP-24 sample pump", GP_.pmp24, "not drawn"),
    ("kf25_stub", "KF25 weld stub", GP_.kf25_stub, "six bare KF-25 stubs"),
    ("kf25_ring", "KF25 centering ring", GP_.kf25_ring, "not drawn"),
    ("kf25_clamp", "KF25 wing-nut clamp", GP_.kf25_clamp, "not drawn"),
    ("kf25_tee", "KF25 tee", GP_.kf25_tee, "not drawn"),
    ("kf25_nipple", "KF25 full nipple, 4 in.", GP_.kf25_nipple, "not drawn"),
    ("kf25_elbow", "KF25 90 deg elbow", GP_.kf25_elbow, "not drawn"),
    ("kf_iso", "KF25-KF16 reducer", GP_.kf25_kf16_reducer, "not drawn"),
    ("pvg500", "Ideal Vacuum PVG-500", GP_.pvg500, "not drawn"),
    ("accuglass_9CK25", "Accu-Glass 9C-K25", GP_.accuglass_9ck25, "not drawn"),
    ("kf25_tube_ft", "KF25 tube feedthrough (made class)", GP_.kf25_blank_feedthrough, "a bare KF-25 stub"),
    ("mcm_4123K45", "McMaster 4123K45 KF25 ball valve", GP_.mcm_4123K45, "part of a bare KF-25 pipe"),
    ("mcm_4396K21", "McMaster 4396K21 rotary-vane pump", GP_.mcm_4396K21, "a box envelope"),
    ("kf25_flare_adapter", "KF25 to 3/8 in. flare adapter", GV.kf25_flare_adapter, "not drawn"),
]


def tile(key, title, build, before, size=(400, 300)):
    gp = build()
    pl = R.plotter(size)
    for k, s in gp.bodies.items():
        m = R.tess(s, 0.2)
        if m is not None:
            pl.add_mesh(m, color=R.hex2rgb(gp.colors.get(k, "#a8b1b9")), **R.MAT)
            fe = m.extract_feature_edges(feature_angle=40, boundary_edges=False, non_manifold_edges=False,
                                         manifold_edges=False)
            if fe.n_points:
                pl.add_mesh(fe, color=(0.12, 0.13, 0.15), line_width=1.0, opacity=0.45)
    pl.view_vector((-1.0, -1.3, 0.9), viewup=(0, 0, 1))
    pl.reset_camera()
    pl.camera.zoom(0.95)
    b = gp.shape().BoundingBox()
    grade = str(GP_.SOURCES.get(key, {}).get("grade", "-")).split(" ")[0]
    img = R.caption(R.shot(pl), f"{title} ({grade})", f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} mm; before: {before}")
    return img


def sheets(cols=4, rows=4):
    imgs = []
    for key, title, build, before in TILES:
        try:
            imgs.append(tile(key, title, build, before))
        except Exception as e:      # noqa: BLE001  (one part failing to draw shouldn't stop the sheet)
            print("tile failed", title, e, flush=True)
    per = cols * rows
    for k in range(0, len(imgs), per):
        chunk = imgs[k:k + per]
        h, w = chunk[0].shape[:2]
        sheet = Image.new("RGB", (cols * w + (cols - 1) * 4, ((len(chunk) - 1) // cols + 1) * (h + 4)), "#26323f")
        for i, im in enumerate(chunk):
            sheet.paste(Image.fromarray(im), ((i % cols) * (w + 4), (i // cols) * (h + 4)))
        f = IMG / f"parts-{k // per + 1}.png"
        sheet.save(f, optimize=True)
        print("wrote", f.name, flush=True)


# --------------------------------------------------------------------------------------------------
# Exploded: FT-1's exhaust train outside the box (extension 4)
# --------------------------------------------------------------------------------------------------
EXPLODE = ("Exhaust tee", "Exhaust male", "Exhaust check", "Exhaust hex", "Exhaust HEPA housing")
HEPA_OUT = {"lid": 170.0, "bail clips": 170.0, "hepa element": 95.0}   # mm along the can's axis, toward its lid (+x)


def _label(nm):
    """A short label: the part number in the name's last parentheses (else its first words)."""
    body = nm.rsplit(": ", 1)[1] if nm.startswith("Exhaust HEPA") and ": " in nm else ""
    m = re.findall(r"\(([^()]*)\)", nm.split(": ")[0] if body else nm)
    pn = m[-1] if m else nm.split(",")[0].replace("Exhaust ", "")
    pn = pn.replace("Brennan ", "").replace("Control Devices ", "").replace("McMaster ", "")
    if body:
        return {"hepa element": "9179K14 element"}.get(body, f"5169K72 {body}")
    return "hex nipple, 3/4 x 1/2 MNPT (50785K class)" if "hex reducing nipple" in nm else pn


def _exploded(state, pick, f, extra, label, file, title, sub, view=(1.0, -1.3, 0.75), zoom=1.05):
    """Each picked part (whole, as placed) moved away from their common center by (f - 1) times its offset, plus
    extra(body name) for single bodies (the HEPA's lid and element)."""
    M.build(state)
    color = {nm: c for lay in GV.LAST for nm, _, c, *_ in lay.rows}
    items = [(lb, gp.parts(lb)) for lay in GV.LAST for lb, gp in lay.gps if pick(lb)]
    items += [(lb, [(lb, r.shape, color[lb])]) for lay in GV.LAST for lb, r in lay.routes if pick(lb)]
    ctr = {lb: np.array(cq.Compound.makeCompound([b[1] for b in bodies]).BoundingBox().center.toTuple())
           for lb, bodies in items}
    c0 = np.mean(list(ctr.values()), axis=0)
    parts, pts, labels, seen = [], [], [], set()
    for lb, bodies in items:
        for nm, s, c in bodies:
            d = (ctr[lb] - c0) * (f - 1) + np.array(extra(nm))
            parts.append(Part(nm, s.translate(cq.Vector(*d)), c))
            if label(nm) and label(nm) not in seen:
                seen.add(label(nm))
                pts.append(np.array(s.BoundingBox().center.toTuple()) + d)
                labels.append(label(nm))
    pl = R.plotter((1200, 860))
    R.add_parts(pl, parts)
    pl.add_point_labels(np.array(pts), labels, font_size=15, point_size=0, shape_opacity=0.75, always_visible=True,
                        text_color="white", shape_color="#26323f", margin=4)
    pl.view_vector(view, viewup=(0, 0, 1))
    pl.reset_camera()
    pl.camera.zoom(zoom)
    Image.fromarray(R.caption(R.shot(pl), title, sub)).save(IMG / file, optimize=True)
    print("wrote", file, len(parts), "parts", flush=True)


def exploded(state="FT-1", f=2.3):
    _exploded(state, lambda nm: nm.startswith(EXPLODE), f,
              lambda nm: (next((v for k, v in HEPA_OUT.items() if nm.endswith(": " + k)), 0.0), 0.0, 0.0),
              lambda nm: None if nm.endswith(": bail clips") else _label(nm), "exploded-exhaust-ft-1.png",
              f"{state}: the exhaust train outside the box, exploded",
              "flow: both 1/2 in. lines into the tee's run, down its branch through the CB75 (flow down) and the "
              "hex nipple into the HEPA's side port; the element out through the lid's end")


VAC = ("FT-1V pump nipple", "FT-1V pump line", "FT-1V pump valve on", "FT-1V pump isolation", "FT-1V gauge",
       "FT-1V Pirani")


def _vac_label(nm):
    """One label a part (its part number), none on the rings and clamps."""
    if any(w in nm for w in ("centering ring", "wing-nut clamp", "KF16 joint")):
        return None
    m = re.findall(r"\(([^()]*)\)", nm)
    pn = m[-1].replace("McMaster ", "").replace("Ideal Vacuum ", "") if m else nm.split(",")[0]
    return {"class": "KF25 full nipple, 3 in.", "P101227": "KF25-KF16 reducer (P101227)"}.get(pn, pn)


def exploded_vacuum(state="FT-1V", f=2.6):
    _exploded(state, lambda nm: nm.startswith(VAC), f,
              lambda nm: (0.0, 0.0, 55.0) if nm.endswith("wing-nut clamp") or "KF16 joint" in nm else (0.0, 0.0, 0.0),
              _vac_label, "exploded-vacuum-ft-1v.png", f"{state}: the pump line and the gauge on the cube's left plate, "
              "exploded", "from the plate (right) outward: KF25 ring and clamp (lifted), 3 in. nipple, ring and clamp, elbow, "
              "4123K45 (on to the bellows); and KF25 ring and clamp, KF25-KF16 reducer, KF16 joint, PVG-500",
              view=(-0.25, -1.0, 0.5), zoom=0.9)


def main():
    if sys.argv[1:2] == ["cache"]:
        cache(sys.argv[2])
        return
    IMG.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1:] or ["zones", "parts", "exploded"]
    if "zones" in what:
        built = {}
        for file, state, title, z, view, *only in ZONES:
            if state not in built:
                parts = M.build(state)
                built[state] = (parts, {nm for lay in GV.LAST for nm, *_ in lay.rows})
            zone(file, state, title, z, view, built[state], only[0] if only else None)
    if "parts" in what:
        sheets()
    if "exploded" in what:
        exploded()
        exploded_vacuum()


if __name__ == "__main__":
    main()
