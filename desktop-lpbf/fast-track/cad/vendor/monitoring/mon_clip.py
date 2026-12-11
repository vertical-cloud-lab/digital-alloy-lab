"""The before-and-after clip of the PicoScope 4824A and the XE-3450-001 patches (#363, fidelity wave 2, child 7):
https://youtu.be/y_5_-glUoDM (unlisted; supersedes 1ulfh9p75qU, before the PicoScope's corner bumpers, and
mdXRuid4ZyU, before the patch's rounded corners).

    xvfb-run -a -s "-screen 0 1920x1080x24" python3 mon_clip.py prep     # FT-1, FT-1V built once: meshes -> /tmp/mon-clip,
                                                                          # the joints' gaps -> out/joints-mon6-mon8.json
    xvfb-run -a -s "-screen 0 1920x1080x24" python3 mon_clip.py render   # the frames and clip.mp4 in /tmp/mon-clip

"Before" is mon_parts.py as #363 found it (184e3951), read with git show. Needs pyvista, Pillow and ffmpeg (or
imageio-ffmpeg). Xvfb's default 8-bit screen breaks VTK's OpenGL, hence the -s.
"""
import importlib.util
import json
import math
import pathlib
import pickle
import shutil
import subprocess
import sys

import numpy as np

MONDIR = pathlib.Path(__file__).resolve().parent
CAD = MONDIR.parents[1]
OUT = pathlib.Path("/tmp/mon-clip")
BEFORE = "184e3951"                     # mon_parts.py before this wave
FR = OUT / "frames"
W, H, FPS = 1280, 720, 30
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tess(shape, tol=0.08, ang=0.25):
    vs, fs = shape.tessellate(tol, ang)
    V = np.array([[v.x, v.y, v.z] for v in vs], dtype=np.float32)
    F = np.array(fs, dtype=np.int32)
    return V, F


def bbox(shape):
    b = shape.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def inter(b, r):
    return b[1] > r[0] and b[0] < r[1] and b[3] > r[2] and b[2] < r[3] and b[5] > r[4] and b[4] < r[5]


def joints(M, MOP, parts):
    """Gaps (mm) at this slice's joints, and the nearest other parts to the leads and plugs."""
    import cadquery as cq

    def one(prefix):
        c = [p for p in parts if p.name.startswith(prefix)]
        return c[0] if c else None

    def d(a, b):
        return None if a is None or b is None else round(a.shape.distance(b.shape), 3)

    pat, lead = one("Surface thermocouples: beam tube"), one("Surface thermocouples' leads")
    plug, pico = one("Surface thermocouples' miniature plugs"), one("Digitizer: PicoScope")
    tube, ring = one("Beam tube centre section"), one("Window ring")
    out = dict(patch_to_tube=d(pat, tube), patch_to_ring=d(pat, ring), lead_to_patch=d(lead, pat),
               plug_to_lead=d(plug, lead), pico_to_bench=d(pico, one("Bench top")),
               mon10_to_pico=d(one("Closed-loop box: Hammond"), pico))
    if pat is not None:
        sol = pat.shape.Solids()
        out["patch_solids"] = len(sol)
        out["each_patch"] = [dict(to_tube=round(s_.distance(tube.shape), 3) if tube else None,
                                  to_ring=round(s_.distance(ring.shape), 3) if ring else None) for s_ in sol]
    if pico is not None:
        (ux, uy, uz), _ = MOP.pico_usb_port()
        px, py = MOP.BENCH["pico"]
        v = cq.Vertex.makeVertex(px + ux, py + uy, M.P["bench_z"] + uz)
        tw = [p for p in parts if p.name.startswith("PC with the RTC4")]
        out["usb_port_to_pc"] = {p.name: round(v.distance(p.shape), 2) for p in tw}
    for tag, me in (("lead", lead), ("plug", plug), ("picoscope", pico)):
        if me is None:
            continue
        b = me.shape.BoundingBox()
        near = []
        for p in parts:
            if p is me or p.name.startswith("Surface thermocouples"):
                continue
            q = p.shape.BoundingBox()
            if q.xmin > b.xmax + 30 or q.xmax < b.xmin - 30 or q.ymin > b.ymax + 30 or q.ymax < b.ymin - 30 \
                    or q.zmin > b.zmax + 30 or q.zmax < b.zmin - 30:
                continue
            near.append((round(me.shape.distance(p.shape), 2), p.name))
        out[f"{tag}_nearest"] = sorted(near)[:6]
    return out


def prep():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "old").mkdir(exist_ok=True)
    old = subprocess.run(["git", "show", f"{BEFORE}:desktop-lpbf/fast-track/cad/vendor/monitoring/mon_parts.py"],
                         cwd=MONDIR, capture_output=True, text=True, check=True).stdout
    (OUT / "old" / "mon_parts_old.py").write_text(old)
    sys.path.insert(0, str(CAD))
    import ft_model as M
    MOP = M.MOP
    rec = {}
    orig_on, orig_leads = MOP.patch_on, MOP.patch_leads

    def rec_on(axis_pt, axis, toward, r):
        rec.setdefault("on", []).append(dict(axis_pt=list(axis_pt), axis=list(axis), toward=list(toward), r=r))
        return orig_on(axis_pt, axis, toward, r)

    def rec_leads(ring, flange_top, tube, tcs):
        out = orig_leads(ring, flange_top, tube, tcs)
        rec["leads"] = dict(ring=list(ring), flange_top=flange_top, tube=list(tube), info=out[2])
        return out

    MOP.patch_on, MOP.patch_leads = rec_on, rec_leads
    info = {}
    for st in ("FT-1", "FT-1V"):
        rec.clear()
        parts = M.build(st)
        info[st] = json.loads(json.dumps(rec, default=str))
        info[st]["joints"] = joints(M, MOP, parts)
        print(st, "joints", json.dumps(info[st]["joints"], indent=1)[:3000], flush=True)
        if st != "FT-1":
            continue
        tc = [p for p in parts if p.name.startswith("Surface thermocouples")]
        tb = [bbox(p.shape) for p in tc]
        reg_tube = (min(b[0] for b in tb) - 140, max(b[1] for b in tb) + 140, min(b[2] for b in tb) - 140,
                    max(b[3] for b in tb) + 140, min(b[4] for b in tb) - 60, max(b[5] for b in tb) + 120)
        reg_bench = (380, 700, -380, 120, M.P["bench_z"] - 45, M.P["bench_z"] + 330)
        meshes = []
        for p in parts:
            b = bbox(p.shape)
            size = max(b[1] - b[0], b[3] - b[2], b[5] - b[4])
            for tag, reg, cap in (("tube", reg_tube, 600), ("bench", reg_bench, 2000)):
                if inter(b, reg) and (size < cap or p.name.startswith("Bench top")):
                    tol = 0.05 if ("thermocouple" in p.name.lower() or "PicoScope" in p.name) else 0.25
                    try:
                        V, F = tess(p.shape, tol, 0.3)
                    except Exception as e:  # noqa: BLE001
                        print("skip", p.name, e)
                        continue
                    meshes.append(dict(tag=tag, name=p.name, color=p.color, opacity=p.opacity, V=V, F=F, bbox=b))
        info["regions"] = dict(tube=reg_tube, bench=reg_bench, bench_z=M.P["bench_z"])
        with open(OUT / "ft1_meshes.pkl", "wb") as f:
            pickle.dump(meshes, f)
        print("meshes", len(meshes), {t: sum(m["tag"] == t for m in meshes) for t in ("tube", "bench")})
    (OUT / "prep_info.json").write_text(json.dumps(info, indent=1, default=str))
    keep = {st: dict(joints=info[st]["joints"], leads=info[st].get("leads", {}).get("info")) for st in ("FT-1", "FT-1V")}
    (MONDIR / "out").mkdir(exist_ok=True)
    (MONDIR / "out" / "joints-mon6-mon8.json").write_text(json.dumps(dict(
        note="Gaps (mm) at the PicoScope's and the patches' joints in the built states, OCC distances between the parts "
             "as placed (mon_clip.py prep, #363)", **keep), indent=1, default=str) + "\n")
    for st in ("FT-1", "FT-1V"):
        li = info[st].get("leads", {}).get("info")
        print(st, json.dumps(li)[:600])


# ------------------------------------------------------------------ rendering
def pv_mesh(V, F):
    import pyvista as pv
    faces = np.hstack([np.full((len(F), 1), 3, dtype=np.int64), F.astype(np.int64)]).ravel()
    return pv.PolyData(V.astype(np.float64), faces)


def cad_mesh(shape, tol=0.05):
    V, F = tess(shape, tol, 0.25)
    return pv_mesh(V, F)


def caption(img, title, lines, corner=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im, "RGBA")
    ft, fb, fs = ImageFont.truetype(FONTB, 24), ImageFont.truetype(FONT, 19), ImageFont.truetype(FONT, 15)
    d.rectangle([0, 0, W, 44], fill=(20, 22, 26, 215))
    d.text((16, 9), title, font=ft, fill=(240, 240, 240))
    if lines:
        h = 14 + 27 * len(lines)
        d.rectangle([0, H - h, W, H], fill=(20, 22, 26, 215))
        for i, ln in enumerate(lines):
            d.text((16, H - h + 8 + 27 * i), ln, font=fb, fill=(235, 235, 235))
    if corner:
        for i, (x, y, t) in enumerate(corner):
            d.text((x, y), t, font=fs, fill=(30, 30, 30))
    d.text((W - 300, 13), "#363 fidelity wave 2, child 7", font=fs, fill=(190, 190, 190))
    return np.asarray(im)


class Frames:
    def __init__(self):
        if FR.exists():
            shutil.rmtree(FR)
        FR.mkdir(parents=True)
        self.k = 0

    def put(self, img, n=1):
        from PIL import Image
        p = FR / f"f{self.k:05d}.png"
        Image.fromarray(img).save(p)
        self.k += 1
        for _ in range(n - 1):
            shutil.copy(p, FR / f"f{self.k:05d}.png")
            self.k += 1


def card(lines, sub=None):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (W, H), (24, 27, 32))
    d = ImageDraw.Draw(im)
    fb, f = ImageFont.truetype(FONTB, 36), ImageFont.truetype(FONT, 24)
    y = 200
    for i, ln in enumerate(lines):
        d.text((80, y), ln, font=fb if i == 0 else f, fill=(240, 240, 240) if i == 0 else (205, 210, 215))
        y += 60 if i == 0 else 38
    if sub:
        d.text((80, H - 80), sub, font=ImageFont.truetype(FONT, 17), fill=(150, 155, 160))
    return np.asarray(im)


def orbit_pos(center, dist, az_deg, el_deg):
    a, e = math.radians(az_deg), math.radians(el_deg)
    c = np.asarray(center, dtype=float)
    return tuple(c + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]))


def render():
    import pyvista as pv
    pv.global_theme.background = "white"
    MP = load("mp_new", MONDIR / "mon_parts.py")
    MO = load("mp_old", OUT / "old" / "mon_parts_old.py")
    info = json.loads((OUT / "prep_info.json").read_text())
    with open(OUT / "ft1_meshes.pkl", "rb") as f:
        meshes = pickle.load(f)
    fr = Frames()
    T = "PicoScope 4824A and the XE-3450-001 patch thermocouples"

    # 0. title
    fr.put(card(["Monitoring, fidelity wave 2 (#363, child 7)",
                 "PicoScope 4824A: stays C (Pico publishes no dimensions), from its to-scale",
                 "panel drawings and a solved photo, corner bumpers included",
                 "Labfacility XE-3450-001 patches: C to B, from the TC-57 data sheet (40 x 13 x 5)",
                 "their PFA leads (B, 1.0 mm) and IM-K-M miniature plugs (B), routed at R 5",
                 "in S2, FT-0, FT-1 (with its bed and piston variants) and FT-1V"],
                sub="CadQuery models in desktop-lpbf/fast-track/cad/vendor/monitoring (mon_parts.py, fit/)"), 4 * FPS)

    # 1. PicoScope, before and after, turntable
    old = cad_mesh(MO.picoscope_4824a(), 0.1)
    new = cad_mesh(MP.picoscope_4824a(), 0.03)
    p = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(W, H), border=False)
    for i, (m, col) in enumerate(((old, "#8a96a3"), (new, "#2b6cd2"))):
        p.subplot(0, i)
        p.add_mesh(m, color=col, smooth_shading=False, specular=0.2)
    n = 12 * FPS
    for k in range(n):
        az = -110 + 360 * k / n
        for i, m in enumerate((old, new)):
            p.subplot(0, i)
            c = np.array(m.center)
            p.camera.focal_point = tuple(c)
            p.camera.position = orbit_pos(c, 520, az, 28)
            p.camera.up = (0, 0, 1)
            p.camera.view_angle = 30
        p.render()
        img = p.screenshot(return_img=True)
        fr.put(caption(img, T, ["Left, before: 190 x 170 x 40 from Pico's spec page, BNCs on 18.5 (C).",
                                "Right, now: Pico's p. 17 drawings scaled by the 190; depths from a solved photo (0.53 px rms):",
                                "147.62 +- 0.67 between the frames, 168.6 over the corner bumpers (11.5 and 9.5 proud),",
                                "BNCs on 20.03 +- 0.07; the photo's silhouette IoU 0.987. Still C: measure it on arrival."]))
    p.close()

    # 2. On the bench: the MON10 box on the corner pads, the USB port and the Dell tower
    bench = [m for m in meshes if m["tag"] == "bench"]
    p = pv.Plotter(off_screen=True, window_size=(W, H))
    for m in bench:
        op = m["opacity"]
        if m["name"].startswith("Control cabinet") or m["name"].startswith("Cabinet stand") or "DIN rail" in m["name"] \
                or "contactor" in m["name"] or "SSR" in m["name"] or "HRP-600" in m["name"] or "End clamp" in m["name"] \
                or " cable" in m["name"] or "harness" in m["name"]:
            continue
        p.add_mesh(pv_mesh(m["V"], m["F"]), color=m["color"], opacity=op, smooth_shading=False)
    # the room a straight USB 3.0 B plug would need: about 35 from the face to where its cable can bend
    pico = next(m for m in bench if "PicoScope" in m["name"])
    pb = pico["bbox"]
    ux, uy, uz = MP.pico_usb_port()[0]
    px, py = MP.BENCH["pico"]
    zb = info["regions"]["bench_z"]
    wx, wy, wz = px + ux, py + uy, zb + uz
    keep = pv.Box(bounds=(wx - 8, wx + 8, wy, wy + 35, wz - 5.5, wz + 5.5))
    p.add_mesh(keep, color="#e02020", opacity=0.55)
    c0, c1 = np.array([px, py + 20, zb + 60]), np.array([wx, wy + 12, wz + 8])
    n = 9 * FPS
    for k in range(n):
        t = k / (n - 1)
        u = 0.5 - 0.5 * math.cos(math.pi * t)
        c = c0 + (c1 - c0) * u
        az = -60 + 60 * u                     # front-right to the right side (+x), looking along -x at the gap
        p.camera.focal_point = tuple(c)
        p.camera.position = orbit_pos(c, 700 - 380 * u, az, 30 - 22 * u)
        p.camera.up = (0, 0, 1)
        p.render()
        img = p.screenshot(return_img=True)
        fr.put(caption(img, T, ["On the bench (FT-1): the feet on the bench top, the MON10 box on the frames' corner",
                                "pads (it bears on about 1 mm of each frame). The Dell tower's bezel is 22.5 mm behind",
                                "the USB port; red: about 35 mm for a straight plug. Hand-off: a right-angle plug."]))
    p.close()

    # 3. The patches on FT-1's beam tube and window ring, with the leads and plugs
    keep = ("Beam tube", "Beam-tube lens collar", "Window", "Inner clamp", "Box door", "Surface thermocouples",
            "Cover-slide")
    tube = [m for m in meshes if m["tag"] == "tube" and m["name"].startswith(keep)]
    p = pv.Plotter(off_screen=True, window_size=(W, H))
    for m in tube:
        nm = m["name"]
        mon = "thermocouple" in nm.lower()
        op = 1.0 if mon else (0.25 if nm.startswith(("Box door", "Window, ")) else min(m["opacity"], 0.6))
        p.add_mesh(pv_mesh(m["V"], m["F"]), color=m["color"], opacity=op, smooth_shading=mon)
    on = info["FT-1"]["on"]
    rt = info["FT-1"]["leads"]["ring"]
    tb = info["FT-1"]["leads"]["tube"]
    c = np.array([(rt[0] + tb[0]) / 2 + 25, (rt[1] + tb[1]) / 2, (rt[2] + tb[2]) / 2])
    n = 11 * FPS
    for k in range(n):
        t = k / (n - 1)
        az = -150 + 200 * t
        p.camera.focal_point = tuple(c)
        p.camera.position = orbit_pos(c, 270, az, 24 + 12 * math.sin(math.pi * t))
        p.camera.up = (0, 0, 1)
        p.render()
        img = p.screenshot(return_img=True)
        li = info["FT-1"]["leads"]["info"]
        fr.put(caption(img, T, ["FT-1: one patch on the beam tube's center section, one on the window ring (red).",
                                "PFA twin-twist leads, 1.0 mm (RS), bent at R 5 and over, to two IM-K-M plugs (B)",
                                "on the surface the ring sits on: 100.9 and 87.9 mm of each 1 m lead are drawn."]))
    p.close()

    # 4. The patch, before and after, close up
    r = float(on[1]["r"])
    oldp = MO.patch_tc(r)
    oldp = oldp[0] if isinstance(oldp, tuple) else oldp
    newp = MP.patch_tc(r)[0]
    p = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(W, H), border=False)
    for i, sh in enumerate((oldp, newp)):
        p.subplot(0, i)
        p.add_mesh(cad_mesh(sh, 0.02), color="#d4553b", smooth_shading=True)
        cyl = pv.Cylinder(center=(0, 0, 0), direction=(0, 0, 1), radius=r - 0.05, height=40, resolution=120)
        p.add_mesh(cyl, color="#b9c0c7", opacity=0.35)
    n = 9 * FPS
    for k in range(n):
        az = -60 + 300 * k / n
        for i in range(2):
            p.subplot(0, i)
            c = np.array([r, 0, 0])
            p.camera.focal_point = tuple(c)
            p.camera.position = orbit_pos(c, 120, az, 25)
            p.camera.up = (0, 0, 1)
            p.camera.view_angle = 30
        p.render()
        img = p.screenshot(return_img=True)
        fr.put(caption(img, T, ["Left, before: 30 x 15 from the product page, a molding guessed from its photo (C).",
                                "Right, now: TC-57's 40 x 13 x 5 (B); the dome, the sleeve and the corners (R 3.5, 3.0) off its photo.",
                                "The TC-57's photo reads 14.3 +- 0.3 wide and its text says bare tails: measure one."]))
    p.close()

    # 5. end card
    fr.put(card(["Checks and hand-offs",
                 "ft_checks.py on S2, FT-0, FT-1 (4 beds) and FT-1V: 0 beam hits, no clash with these parts",
                 "Every joint closes at 0.0 mm; leads 73-101 mm at R 5 min, plugs 0.3 over the lid",
                 "Fits: fit/picoscope_4824a.py, fit/xe3450.py (sources.csv: URLs and sha256)",
                 "Hand-offs: the USB plug's room, the MON10 box's seat, the leads' 0.9 m spare",
                 "and their extension to the MCC 134 (ch0 the window, ch1 the beam tube)"]), 4 * FPS)

    ff = shutil.which("ffmpeg")
    if ff is None:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(FR / "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
                    str(OUT / "clip.mp4")], check=True)
    print("frames", fr.k, "->", OUT / "clip.mp4")


if __name__ == "__main__":
    {"prep": prep, "render": render}[sys.argv[1]]()
