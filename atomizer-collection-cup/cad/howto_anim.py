"""Step-by-step animations for #269, with each step's parts, catalogue part numbers and prices beside the 3D view.

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/howto_anim.py repair      # ~3 min
    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/howto_anim.py make        # ~5 min
    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/howto_anim.py both [n_scale] [--stills]

writes cad/img/repair_stock.{gif,mp4} and cad/img/make_bprime.{gif,mp4} (--stills: one PNG per chapter in /tmp/anim).

repair  The AMAZEMET glass cup as it came off after Nov 13, taken apart on the bench; the cracked glass, both glass
        seals and the valve seat replaced; the splash plate turned 180 degrees (Gage, 2026-11-19); back on the cone
        with the shields in and a new centring ring, then a rate-of-rise test.
make    B' from bar stock and catalogue parts through machining, welding the pot, the hydro and soap tests and
        fitting out, to installed on the cone; then the pot coming off after a run while the adapter stays.

Every part is the CadQuery model in parts.py (the stock cup, the cone) or build_gif.b_parts() (B'). The stock cup's
sizes are photo estimates (dims/README.md, about +/-10 %), so the repair animation shows the steps, not exact sizes.
The parts panels read bom/parts_links.csv (lookups through the lab Pi on 2026-12-05; see bom/README.md).
"""

import csv
import math
import sys
import textwrap
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p in (HERE, ROOT, ROOT / "cam", ROOT / "analysis"):
    sys.path.insert(0, str(p))
import params as P  # noqa: E402
import parts as PT  # noqa: E402
import viz  # noqa: E402

IMG = HERE / "img"
CHIP_DEG = 25.0                       # where the piece is missing from the glass's top rim
W3D, H, WP = 880, 720, 400            # 3D view, height, parts panel
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
STEEL, DARK, HOT = PT.STEEL, PT.STEEL_DK, PT.STEEL_HOT
CRUST = (0.91, 0.90, 0.85)            # what the burnt EPDM left: a white, mud-cracked crust
BAD = (0.80, 0.14, 0.10)              # callouts for damaged parts
NEW = (0.10, 0.50, 0.20)              # callouts for new parts
GLASS_OLD = (0.78, 0.68, 0.50)        # the brown film on the cracked glass
BENCH = (0.92, 0.91, 0.88)
_FONTS = {}


def font(size, kind="sans"):
    key = (size, kind)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype({"sans": FONT, "bold": BOLD, "mono": MONO}[kind], size)
    return _FONTS[key]


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def seg(t, a, b):
    """Eased progress of t through the window [a, b] (0 before, 1 after)."""
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def mesh(shape, tol=0.35):
    return viz.to_mesh(shape, tol)


def half(m, normal=(0, 1, 0)):
    """Section of an axisymmetric part: keep the half behind the y = 0 plane (the camera looks from -y)."""
    try:
        c = m.clip_closed_surface(normal=normal, origin=(0, 0.01, 0))
        if c.n_points:
            return c
    except Exception:  # noqa: BLE001
        pass
    return m.clip(normal=normal, origin=(0, 0, 0), invert=False)


def tmat(offset=(0, 0, 0), rotz=0.0, about=(0.0, 0.0)):
    """4x4: rotate rotz degrees about the vertical axis through `about` (x, y), then translate by offset."""
    c, s = math.cos(math.radians(rotz)), math.sin(math.radians(rotz))
    ax, ay = about
    m = np.eye(4)
    m[:2, :2] = [[c, -s], [s, c]]
    m[0, 3] = ax - c * ax + s * ay + offset[0]
    m[1, 3] = ay - s * ax - c * ay + offset[1]
    m[2, 3] = offset[2]
    return m


# ------------------------------------------------------------------------------------------- the parts lists
def load_links():
    """bom/parts_links.csv -> {line id: row}. Columns: line, list, item, vendor, part_number, qty, unit_usd, ext_usd,
    url, status, note."""
    p = ROOT / "bom" / "parts_links.csv"
    rows = {}
    if p.exists():
        for r in csv.DictReader(open(p)):
            rows[r["line"]] = r
    return rows


def money(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return ""
    return f"${v:,.2f}"


# ------------------------------------------------------------------------------------------- the stage
class Stage:
    """One off-screen plotter per animation. Parts are added once and moved with their user matrices."""

    def __init__(self):
        pv.global_theme.allow_empty_mesh = True
        pl = pv.Plotter(off_screen=True, window_size=(W3D, H))
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        pl.enable_depth_peeling(10)
        pl.remove_all_lights()
        pl.enable_lightkit()
        self.pl = pl
        self.a = {}
        self.base = {}

    def add(self, key, m, color, opacity=1.0, visible=True):
        if m is None:
            return
        act = self.pl.add_mesh(m, color=color, smooth_shading=True, split_sharp_edges=True, specular=0.35,
                               specular_power=15, opacity=opacity)
        act.SetVisibility(visible)
        self.a[key] = act
        self.base[key] = dict(color=color, opacity=opacity)

    def hide_all(self):
        for act in self.a.values():
            act.SetVisibility(False)

    def show(self, key, offset=(0, 0, 0), rotz=0.0, about=(0.0, 0.0), opacity=None, color=None):
        act = self.a.get(key)
        if act is None:
            return
        if opacity is not None and opacity <= 0.01:
            act.SetVisibility(False)
            return
        act.SetVisibility(True)
        act.user_matrix = tmat(offset, rotz, about)
        b = self.base[key]
        act.prop.opacity = b["opacity"] if opacity is None else opacity * b["opacity"]
        act.prop.color = b["color"] if color is None else color

    def project(self, pts):
        ren = self.pl.renderer
        out = []
        for p in pts:
            ren.SetWorldPoint(float(p[0]), float(p[1]), float(p[2]), 1.0)
            ren.WorldToDisplay()
            x, y, _ = ren.GetDisplayPoint()
            out.append((x, H - y))
        return out

    def shot(self, cam, parallel=None, labels=()):
        """Render; labels: (world point, text, colour, (dx, dy)) drawn as callouts with leader lines."""
        pl = self.pl
        pl.camera_position = cam
        if parallel:
            pl.camera.parallel_projection = True
            pl.camera.parallel_scale = parallel
        else:
            pl.camera.parallel_projection = False
        pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True))
        if labels:
            pts = self.project([lab[0] for lab in labels])
            d = ImageDraw.Draw(img)
            for (p, text, col, (dx, dy)), (x, y) in zip(labels, pts):
                callout(d, (x, y), (x + dx, y + dy), text, col)
        return img


def callout(d, anchor, at, text, col):
    rgb = tuple(int(255 * c) for c in col)
    f = font(14)
    lines = text.split("\n")
    w = max(d.textlength(t, font=f) for t in lines) + 12
    h = 18 * len(lines) + 6
    x, y = at
    x0 = x if at[0] >= anchor[0] else x - w
    y0 = y - h / 2
    x0 = min(max(x0, 4), W3D - w - 4)
    y0 = min(max(y0, 70), H - h - 30)
    ex = x0 if at[0] >= anchor[0] else x0 + w
    d.line([anchor, (ex, y0 + h / 2)], fill=rgb, width=2)
    d.ellipse([anchor[0] - 4, anchor[1] - 4, anchor[0] + 4, anchor[1] + 4], fill=rgb)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(255, 255, 255), outline=rgb, width=2)
    for i, t in enumerate(lines):
        d.text((x0 + 6, y0 + 3 + 18 * i), t, font=f, fill=(25, 25, 25))


def header(img, chapter, title, sub, foot=""):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W3D, 62], fill=(255, 255, 255))
    d.text((14, 8), f"{chapter}  {title}", font=font(22, "bold"), fill=(20, 20, 20))
    lines = textwrap.wrap(sub, 96)[:2]
    if len(lines) > 1:
        d.rectangle([0, 58, W3D, 82], fill=(255, 255, 255))
    for i, t in enumerate(lines):
        d.text((16, 38 + 21 * i), t, font=font(14), fill=(60, 60, 60))
    if foot:
        d.text((14, H - 22), foot, font=font(12), fill=(110, 110, 110))
    return img


class Panel:
    """The parts list on the right: one row per line, ticked once fitted; the current step's lines highlighted."""

    def __init__(self, title, lines, links, total_note=""):
        self.title, self.lines, self.links, self.total_note = title, lines, links, total_note

    def draw(self, active=(), done=(), note=""):
        im = Image.new("RGB", (WP, H), (246, 246, 243))
        d = ImageDraw.Draw(im)
        d.line([(0, 0), (0, H)], fill=(200, 200, 195), width=2)
        d.text((14, 10), self.title, font=font(18, "bold"), fill=(20, 20, 20))
        y = 40
        total = 0.0
        unpriced = 0
        for lid in self.lines:
            r = self.links.get(lid, {})
            name = r.get("item", lid)
            src = " ".join(x for x in (r.get("vendor", ""), r.get("part_number", "")) if x)
            qty = r.get("qty", "")
            ext = r.get("ext_usd", "")
            try:
                total += float(ext)
            except (TypeError, ValueError):
                unpriced += 1
            if lid in active:
                d.rectangle([4, y - 3, WP - 4, y + 36], fill=(255, 238, 190))
            tick = lid in done
            d.rectangle([12, y + 2, 24, y + 14], outline=(90, 90, 90), width=1,
                        fill=(70, 150, 80) if tick else None)
            nm = textwrap.shorten(f"{name}" + (f" x{qty}" if qty not in ("", "1") else ""), 40, placeholder="...")
            d.text((32, y), nm, font=font(13, "bold" if lid in active else "sans"), fill=(25, 25, 25))
            price = money(ext) or r.get("status", "")
            pw = d.textlength(price, font=font(13))
            d.text((WP - 12 - pw, y), price, font=font(13), fill=(25, 25, 25))
            d.text((32, y + 17), textwrap.shorten(src, 50, placeholder="..."), font=font(11), fill=(95, 95, 95))
            y += 38
        d.line([(12, y), (WP - 12, y)], fill=(150, 150, 150), width=1)
        d.text((14, y + 6), "Total, priced lines", font=font(14, "bold"), fill=(20, 20, 20))
        tw = d.textlength(money(total), font=font(14, "bold"))
        d.text((WP - 12 - tw, y + 6), money(total), font=font(14, "bold"), fill=(20, 20, 20))
        foot = self.total_note
        if note:
            foot = note + ("\n" + foot if foot else "")
        yy = y + 30
        for para in foot.split("\n"):
            for t in textwrap.wrap(para, 56):
                d.text((14, yy), t, font=font(11), fill=(80, 80, 80))
                yy += 15
        return im


def compose(view, panel):
    out = Image.new("RGB", (W3D + WP, H), (255, 255, 255))
    out.paste(view, (0, 0))
    out.paste(panel, (W3D, 0))
    return np.asarray(out)


def bench(stage, key="bench", z=0.0, size=(620, 420), centre=(0, 0)):
    plane = pv.Plane(center=(centre[0], centre[1], z - 0.2), direction=(0, 0, 1), i_size=size[0], j_size=size[1])
    stage.add(key, plane, BENCH)


# ------------------------------------------------------------------------------------------- repair: the parts
def stock_groups():
    """The stock cup split into what comes apart: name -> (cq shape, colour)."""
    import cadquery as cq
    cup = {n.replace("stock: ", ""): (s, c) for n, s, c, m in PT.stock_cup()}
    z = PT._stock_z()
    s = P.STOCK
    # the valve body in two halves, split at the seat's mid-plane
    body = cup.pop("butterfly valve body (DN65)")[0]
    zc = (z["valve_top"] + z["valve_bot"]) / 2
    big = 400.0
    up = cq.Workplane("XY").box(big, big, big).val().translate((0, 0, zc + big / 2))
    dn = cq.Workplane("XY").box(big, big, big).val().translate((0, 0, zc - big / 2))
    cup["valve body, upper half"] = (body.intersect(up), STEEL)
    cup["valve body, lower half"] = (body.intersect(dn), STEEL)
    # the damaged glass: the piece broken out of the top rim (dims/img/04) and two cracks running down from it
    ro = s["glass_od"] / 2
    a = math.radians(CHIP_DEG)
    chip = cq.Workplane("XY").sphere(62.0).val().translate((1.25 * ro * math.cos(a), 1.25 * ro * math.sin(a),
                                                            z["glass_top"] + 30.0))
    cup["glass, cracked"] = (cup["glass tube (borosilicate)"][0].cut(chip), GLASS_OLD)
    return cup, z, zc


def crack_lines(z, lift):
    s = P.STOCK
    ro = s["glass_od"] / 2 + 0.6
    out = []
    for a0, sweep, depth in ((CHIP_DEG - 24.0, -12.0, 46.0), (CHIP_DEG + 22.0, 10.0, 38.0)):
        pts = []
        for k in np.linspace(0, 1, 9):
            ang = math.radians(a0 + sweep * k + 3.0 * math.sin(9 * k))
            pts.append((ro * math.cos(ang), ro * math.sin(ang), z["glass_top"] - 18.0 - depth * k + lift))
        out.append(pv.Spline(np.array(pts), 40).tube(radius=0.7))
    return out


# ------------------------------------------------------------------------------------------- repair: the frames
def repair(n_scale=1.0, stills=False):
    links = load_links()
    cup, z, zc = stock_groups()
    lift = -min(sh.BoundingBox().zmin for sh, c in cup.values())     # stand the cup on the bench (z = 0)
    st = Stage()
    bench(st, centre=(60, 0), size=(760, 460))
    damaged = {"glass, cracked", "top glass seal", "bottom glass seal", "valve seat ring (EPDM)"}
    for name, (shape, col) in cup.items():
        if name == "glass tube (borosilicate)":
            continue
        colour = CRUST if name in damaged and "glass," not in name else col
        op = 0.55 if "glass" in name and "seal" not in name else 1.0
        m = mesh(shape)
        st.add(name, m, colour, op)
        st.add(name + "|sec", half(m), colour, op)
    for i, m in enumerate(crack_lines(z, 0.0)):
        st.add(f"crack {i}", m, BAD)
    # the new parts
    st.add("new glass", mesh(cup["glass tube (borosilicate)"][0]), PT.GLASS, 0.45)
    for k in ("top glass seal", "bottom glass seal"):
        st.add("new " + k, mesh(cup[k][0]), PT.EPDM)
    st.add("new valve seat", mesh(cup["valve seat ring (EPDM)"][0]), PT.EPDM)
    # the machine, for the last chapter
    for i, (n, s_, c, m) in enumerate(PT.cone_section()):
        st.add(f"cone {i}", mesh(s_), c)
    ring, oring = PT.kf_centring_ring(P.JOINT, 0.0)
    st.add("kf ring", mesh(ring), DARK)
    st.add("kf oring", mesh(oring), PT.FKM)
    for od in (0, 30, 60, 90, 110):
        st.add(f"kf clamp {od}", mesh(PT.kf_clamp(P.JOINT, 0.0, open_deg=od)), STEEL)
    shield_r = P.CONE_TOP_D / 2 - 6.0
    st.add("shield", mesh(PT.tube(shield_r, 0.0, 0, 1.5)), (0.90, 0.90, 0.92))
    z_shield = P.JOINT.ring_thk / 2 + P.CONE_OUTLET_LEN + P.CONE_H - 4.0

    groups = {
        "top": ["KF flange and neck", "conical reducer", "valve body, upper half", "valve body, lower half",
                "valve disc (open, edge-on)", "valve lever", "lever knob", "splash plate", "top plate"]
        + [f"valve bolt {i}" for i in range(4)] + [f"valve acorn nut {i}" for i in range(4)],
        "rods": [f"tie rod {i}" for i in range(4)] + [f"nut {i}" for i in range(4)] + ["bottom plate"],
        "acorns": [f"acorn nut {i}" for i in range(4)],
    }
    panel = Panel("Repair the stock cup: parts", ["R1", "R2", "R3", "R5", "R6"], links,
                  "Glass and seals: the spares kit first (training video 9, 36:58). Sizes to check before buying "
                  "are listed in BOM.md.")
    frames, chapters = [], []

    def frame(view, active=(), done=(), note=""):
        frames.append(compose(view, panel.draw(active, done, note)))

    def hold(n):
        frames.extend([frames[-1]] * n)

    def mark(title):
        chapters.append((len(frames), title))

    def low(keys):
        return min(cup[k][0].BoundingBox().zmin for k in keys if k in cup) + lift

    # where the parts are set down on the bench while the cup is apart (bench-relative offsets)
    top_home = (-290.0, 0.0, -low(groups["top"]))
    guard_home = (250.0, 150.0, -(z["bplate_top"] + lift))
    glass_home = (250.0, -70.0, -(z["glass_bot"] + lift))
    cam_bench = [(-10 + 0.35 * 1500, -1500, 110 + 0.45 * 1500), (-10, 0, 110), (0, 0, 1)]

    def stock_pose(o_top=(0, 0, 0), o_guard=(0, 0, 0), o_acorn=(0, 0, 0), o_seat=(0, 0, 0), o_vup=(0, 0, 0),
                   splash_rot=0.0, acorn_op=1.0, base=(0, 0, 0), sec=False):
        """Place the stock cup's groups; offsets are relative to the assembled cup standing on the bench, + base.
        sec: show the half-section meshes (cut on the y = 0 plane)."""
        x = "|sec" if sec else ""

        def add3(o):
            return (o[0] + base[0], o[1] + base[1], o[2] + base[2] + lift)
        for k in groups["rods"]:
            st.show(k + x, add3((0, 0, 0)))
        for k in groups["top"]:
            o = o_top
            if k in ("valve body, upper half", "KF flange and neck", "conical reducer") or k.startswith("valve "):
                o = tuple(a_ + b_ for a_, b_ in zip(o_top, o_vup))
            if k in ("valve disc (open, edge-on)", "valve lever", "lever knob"):
                o = tuple(a_ + b_ for a_, b_ in zip(o_top, o_seat))
            if k == "valve body, lower half":
                o = o_top
            st.show(k + x, add3(o), rotz=splash_rot if k == "splash plate" else 0.0)
        for k in groups["acorns"]:
            st.show(k + x, add3(o_acorn), opacity=acorn_op)
        st.show("perforated guard" + x, add3(o_guard))
        return add3

    # ---- 1. what was damaged
    mark("1 What burned and cracked")
    n1 = int(34 * n_scale)
    s_ = P.STOCK
    ro, rw = s_["glass_od"] / 2, s_["glass_wall"]
    a_ch = math.radians(CHIP_DEG)
    for f in range(n1):
        t = f / max(n1 - 1, 1)
        sec = t >= 0.42
        x = "|sec" if sec else ""
        st.hide_all()
        st.show("bench")
        add3 = stock_pose(sec=sec)
        for k in ("glass, cracked", "top glass seal", "bottom glass seal", "valve seat ring (EPDM)"):
            st.show(k + x, add3((0, 0, 0)))
        for i in range(2):
            st.show(f"crack {i}", add3((0, 0, 0)))
        phi = math.radians(-118 + 34 * ease(t / 0.42)) if not sec else math.radians(-84 - 6 * ease((t - 0.42) / 0.58))
        cam = [(10 + 820 * math.cos(phi), 820 * math.sin(phi), 430), (10, 0, 118), (0, 0, 1)]
        labels = []
        if t > 0.08:
            labels.append(((ro * math.cos(a_ch), ro * math.sin(a_ch), z["glass_top"] - 22 + lift),
                           "Glass tube: cracked,\na piece out of the top rim", BAD, (230, -40)))
        if sec and t > 0.5:
            labels.append(((-(s_["valve_bore"] / 2 - 0.5), 0, (z["valve_top"] + z["valve_bot"]) / 2 + lift),
                           "Valve seat (EPDM), right under\nthe inlet: burnt to a white crust", BAD, (-120, -150)))
        if sec and t > 0.62:
            labels.append(((ro - rw / 2, 0, z["glass_top"] + 1 + lift), "Top glass seal (EPDM):\nburnt",
                           BAD, (250, -10)))
        if sec and t > 0.74:
            labels.append(((-(ro - rw / 2), 0, z["glass_bot"] - 1 + lift), "Bottom glass seal (EPDM):\nburnt",
                           BAD, (-200, 60)))
        img = st.shot(cam, labels=labels)
        header(img, 1, "What burned and cracked on Nov 13",
               ("Hot shot piled up under the valve: it burned the EPDM valve seat and both glass seals and cracked "
                "the glass. The steel parts are reusable.") if not sec else
               "Cut in half to show the seals: the seat and both glass seals are what has to be replaced, "
               "with the glass.", "stock cup: AMAZEMET; sizes from photos (dims/), +/-10 %")
        frame(img, active=("R1", "R2", "R3"))
    hold(10)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/repair_1.png")

    # ---- 2. take it apart
    mark("2 Take it apart")
    n2 = int(50 * n_scale)
    for f in range(n2):
        t = f / max(n2 - 1, 1)
        st.hide_all()
        st.show("bench")
        a_up = seg(t, 0.0, 0.12)                                          # acorn nuts off
        o_top = (top_home[0] * seg(t, 0.30, 0.42), 0,
                 170 * seg(t, 0.12, 0.30) - (170 - top_home[2]) * seg(t, 0.40, 0.48))
        o_guard = (guard_home[0] * seg(t, 0.54, 0.62), guard_home[1] * seg(t, 0.54, 0.62),
                   150 * seg(t, 0.46, 0.55) - (150 - guard_home[2]) * seg(t, 0.60, 0.66))
        og = (glass_home[0] * seg(t, 0.70, 0.78), glass_home[1] * seg(t, 0.70, 0.78),
              140 * seg(t, 0.62, 0.71) - (140 - glass_home[2]) * seg(t, 0.76, 0.82))
        add3 = stock_pose(o_top=o_top, o_guard=o_guard, o_acorn=(0, 0, 60 * a_up), acorn_op=1 - seg(t, 0.08, 0.14))
        st.show("glass, cracked", add3(og))
        for i in range(2):
            st.show(f"crack {i}", add3(og))
        fade = 1 - seg(t, 0.90, 1.0)
        st.show("top glass seal", add3((o_top[0], 0, o_top[2] - 35 * seg(t, 0.82, 0.9))), opacity=fade)
        st.show("bottom glass seal", add3((0, 0, 45 * seg(t, 0.82, 0.9))), opacity=fade)
        st.show("valve seat ring (EPDM)", add3(o_top))
        sub = ("Undo the four acorn nuts on the tie rods" if t < 0.13 else
               "Lift the top plate, valve and reducer off the tie rods in one piece; set it down" if t < 0.46 else
               "Lift off the perforated guard" if t < 0.62 else
               "Lift out the cracked glass (gloves: sharp edges and the white residue)" if t < 0.82 else
               "Pick the burnt seals out of both grooves; clean the grooves without scratching them")
        labels = []
        if 0.66 < t:
            labels.append(((glass_home[0], glass_home[1] - ro, z["glass_top"] + og[2] + lift - 30),
                           "Cracked glass: scrap", BAD, (60, 70)))
        if 0.82 < t:
            labels.append(((ro - 2, -10, z["bplate_top"] + 45 * seg(t, 0.82, 0.9) + lift), "Burnt seals: scrap",
                           BAD, (110, 90)))
        img = st.shot(cam_bench, parallel=285, labels=labels)
        header(img, 2, "Take it apart", sub)
        frame(img, active=("R1", "R2") if t > 0.62 else ())
    hold(5)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/repair_2.png")

    # ---- 3. the valve seat: split the body, swap the seat
    mark("3 Replace the valve seat")
    n3 = int(40 * n_scale)
    for f in range(n3):
        t = f / max(n3 - 1, 1)
        st.hide_all()
        st.show("bench")
        bolts_out = seg(t, 0.0, 0.18)
        vup = 90 * seg(t, 0.15, 0.32)
        seat_up = 45 * seg(t, 0.28, 0.42)
        old_side = -220 * seg(t, 0.40, 0.55)
        new_in = 1 - seg(t, 0.52, 0.70)
        down = seg(t, 0.72, 0.9)
        vup_now = vup * (1 - down)
        seat_now = seat_up * (1 - down)
        add3 = stock_pose(o_top=top_home, o_vup=(0, 0, vup_now), o_seat=(0, 0, seat_now),
                          o_guard=guard_home, o_acorn=(0, 0, 400), acorn_op=0.0)
        for i in range(4):
            off = (top_home[0], 0, top_home[2] + vup_now + 70 * bolts_out * (1 - down))
            st.show(f"valve bolt {i}", add3((off[0], 0, off[2])), opacity=1 - 0.85 * bolts_out * (1 - down))
            st.show(f"valve acorn nut {i}", add3((off[0], 0, off[2] + 20 * bolts_out * (1 - down))),
                    opacity=1 - 0.85 * bolts_out * (1 - down))
        o_old = (top_home[0] + old_side, -60 * seg(t, 0.40, 0.55), top_home[2] + seat_now)
        st.show("valve seat ring (EPDM)", add3(o_old), opacity=1 - seg(t, 0.5, 0.62))
        o_new = (top_home[0] - 220 * new_in, -60 * new_in, top_home[2] + seat_now)
        if t > 0.5:
            st.show("new valve seat", add3(o_new))
        sub = ("Undo the four bolts that hold the valve body's two halves together" if t < 0.18 else
               "Lift the upper half: the disc and stem come out with the seat" if t < 0.42 else
               "Work the burnt seat off the disc and stem" if t < 0.55 else
               "Fit the new seat over the disc and stem (soapy water helps), line up the stem holes" if t < 0.72 else
               "Close the halves and tighten the four bolts evenly; turn the lever: it must move freely and seal")
        labels = []
        if 0.3 < t < 0.6:
            labels.append(((top_home[0] + old_side - 30, -60 * seg(t, 0.4, 0.55), zc + top_home[2] + seat_now + lift),
                           "Burnt seat: scrap", BAD, (-60, -80)))
        if t > 0.58:
            p = (o_new[0] - 30, o_new[1], zc + o_new[2] + lift)
            r = links.get("R3", {})
            labels.append((p, "New valve seat\n" + (r.get("vendor", "") + " " + r.get("part_number", "")).strip(),
                           NEW, (-120, -110)))
        fz = zc + lift + top_home[2] + 25
        img = st.shot([(top_home[0] + 260, -620, fz + 360), (top_home[0], 0, fz), (0, 0, 1)], labels=labels)
        header(img, 3, "Replace the valve seat", sub)
        frame(img, active=("R3",), done=("R3",) if t > 0.9 else ())
    hold(5)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/repair_3.png")

    # ---- 4. new seals and glass, reassemble, the splash plate turned 180 degrees, cross-pattern tightening
    mark("4 New seals and glass, reassemble")
    n4 = int(60 * n_scale)
    for f in range(n4):
        t = f / max(n4 - 1, 1)
        st.hide_all()
        st.show("bench")
        sb = 80 * (1 - seg(t, 0.0, 0.14))                     # bottom seal into its groove
        stp = -80 * (1 - seg(t, 0.06, 0.2))                   # top seal into the top plate's groove (upside down)
        gl = 160 * (1 - seg(t, 0.22, 0.34))                   # new glass down into the bottom seal
        gside = -230 * (1 - seg(t, 0.14, 0.24))
        k_g = seg(t, 0.36, 0.42)                              # guard back over and down
        o_guard = (guard_home[0] * (1 - k_g), guard_home[1] * (1 - k_g),
                   guard_home[2] + (150 - guard_home[2]) * seg(t, 0.34, 0.37) - 150 * seg(t, 0.41, 0.46))
        rot = 180 * seg(t, 0.46, 0.56)                        # splash plate turned
        tx = top_home[0] * (1 - seg(t, 0.60, 0.68))           # top assembly up, over and down
        tz = top_home[2] + (170 - top_home[2]) * seg(t, 0.56, 0.60) - 170 * seg(t, 0.67, 0.78)
        nuts = seg(t, 0.78, 0.86)
        o_top = (tx, 0, tz)
        add3 = stock_pose(o_top=o_top, o_guard=o_guard, splash_rot=rot,
                          o_acorn=(0, 0, 60 * (1 - nuts)), acorn_op=nuts)
        st.show("new valve seat", add3(o_top))
        st.show("new bottom glass seal", add3((0, 0, sb)))
        st.show("new top glass seal", add3((tx, 0, tz + stp)))
        st.show("new glass", add3((gside, -120 * (1 - seg(t, 0.14, 0.24)), gl)))
        order = [0, 2, 1, 3]
        labels = []
        if t < 0.2:
            r = links.get("R2", {})
            labels.append(((P.STOCK["glass_od"] / 2 + 4, -10, z["bplate_top"] + sb + lift),
                           "New glass seals x2\n" + (r.get("vendor", "") + " " + r.get("part_number", "")).strip(),
                           NEW, (170, -40)))
        elif t < 0.34:
            r = links.get("R1", {})
            labels.append(((gside - 50, -120 * (1 - seg(t, 0.14, 0.24)), (z["glass_top"] + z["glass_bot"]) / 2 + gl + lift),
                           "New glass: spare from the kit,\nor " + (r.get("vendor", "") + " " +
                                                                    r.get("part_number", "")).strip(), NEW,
                           (-140, -120)))
        elif t < 0.62:
            rs = P.STOCK["valve_bore"] / 2
            labels.append(((tx + rs * 0.7, 0, z["valve_bot"] - 2 + tz + lift), "Splash plate turned 180°\n(Gage, Nov 19)",
                           (0.15, 0.35, 0.75), (-200, -40)))
        if t > 0.86:
            k = min(int((t - 0.86) / 0.14 * 4.999), 4)
            for j in range(k):
                i = order[j]
                a_ = math.radians(45 + 90 * i)
                bc = P.STOCK["tie_rod_bc"] / 2
                labels.append(((bc * math.cos(a_), bc * math.sin(a_), z["valve_bot"] + 18 + lift), str(j + 1),
                               (0.15, 0.35, 0.75), (0, -50)))
        sub = ("New seals into the grooves: clean, dry, seated all round" if t < 0.16 else
               "New glass into the bottom seal, centred: glass must not touch metal anywhere" if t < 0.34 else
               "Guard back on" if t < 0.46 else
               "Splash plate turned 180° from where it was on Nov 13" if t < 0.58 else
               "Top assembly down over the tie rods, onto the glass" if t < 0.78 else
               "Acorn nuts on; tighten in a cross pattern (1-2-3-4), a quarter turn at a time, until the "
               "seals just compress")
        img = st.shot(cam_bench, parallel=285, labels=labels)
        header(img, 4, "New seals and glass; put it back together", sub)
        frame(img, active=("R1", "R2") if t < 0.4 else (), done=("R3",) + (("R1", "R2") if t > 0.46 else ()))
    hold(6)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/repair_4.png")

    # ---- 5. back on the machine: shields, new centring ring, clamp, then the rate-of-rise test
    mark("5 Install and leak-test")
    n5 = int(44 * n_scale)
    drop = -lift                                    # back to the machine frame (z = 0 at the joint)
    for f in range(n5):
        t = f / max(n5 - 1, 1)
        st.hide_all()
        for i in range(len(PT.cone_section())):
            st.show(f"cone {i}")
        st.show("shield", (0, 0, z_shield + 220 * (1 - seg(t, 0.0, 0.2))))
        st.show("kf ring", (0, 0, -40 * (1 - seg(t, 0.2, 0.32))))
        st.show("kf oring", (0, 0, -40 * (1 - seg(t, 0.2, 0.32))))
        rise = -90 * (1 - seg(t, 0.3, 0.55))
        add3 = stock_pose(o_top=(0, 0, 0), o_acorn=(0, 0, 0), base=(0, 0, drop + rise))
        st.show("new valve seat", add3((0, 0, 0)))
        st.show("new bottom glass seal", add3((0, 0, 0)))
        st.show("new top glass seal", add3((0, 0, 0)))
        st.show("new glass", add3((0, 0, 0)))
        od = 110 if t < 0.55 else int(round(110 * (1 - seg(t, 0.55, 0.7)) / 30.0)) * 30
        od = min((0, 30, 60, 90, 110), key=lambda v: abs(v - od))
        st.show(f"kf clamp {od}", (0, 0, 0))
        sub = ("AMAZEMET's shields in the cone's mouth: one for aluminium, more for copper alloys" if t < 0.2 else
               "New KF-50 centring ring on the cone's flange" if t < 0.32 else
               "Lift the cup and clamp at the same time (two people); clamp finger-tight" if t < 0.72 else
               "Rate-of-rise: pump down, valve the pump off, log 5 min. Tight: about 1 mbar/min; the Nov 13 leak "
               "would be 25-30. Then soap the joints at +150 mbar")
        labels = []
        if 0.2 < t < 0.4:
            r = links.get("R5", {})
            labels.append(((P.JOINT.flange_od / 2, -5, 0), "New centring ring\n" +
                           (r.get("vendor", "") + " " + r.get("part_number", "")).strip(), NEW, (160, 40)))
        if t < 0.2:
            labels.append(((P.CONE_TOP_D / 2 - 30, -40, z_shield + 220 * (1 - seg(t, 0.0, 0.2))),
                           "Cone shields (in the lab)", NEW, (150, -30)))
        img = st.shot([(420, -1100, 160), (0, -60, -30), (0, 0, 1)], parallel=300, labels=labels)
        header(img, 5, "Back on the cone, then leak-test", sub)
        frame(img, active=("R5", "R6") if t < 0.5 else (), done=("R1", "R2", "R3") + (("R5", "R6") if t > 0.5 else ()))
    hold(14)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/repair_5.png")
    st.pl.close()
    return frames, chapters


# ------------------------------------------------------------------------------------------- output
def save(frames, name, gif_scale=0.75, dt=0.11):
    IMG.mkdir(exist_ok=True)
    small = []
    for f in frames:
        im = Image.fromarray(f)
        if gif_scale != 1.0:
            im = im.resize((int(im.width * gif_scale), int(im.height * gif_scale)), Image.LANCZOS)
        small.append(np.asarray(im))
    imageio.mimsave(IMG / f"{name}.gif", small, duration=dt, loop=0)
    try:
        imageio.mimsave(IMG / f"{name}.mp4", frames, fps=round(1 / dt), codec="libx264", quality=7,
                        macro_block_size=8)
    except Exception as ex:  # noqa: BLE001
        print("mp4 skipped:", ex)
    print(name, len(frames), "frames", flush=True)


def main(argv):
    what = argv[0] if argv else "both"
    n_scale = float(argv[1]) if len(argv) > 1 and not argv[1].startswith("--") else 1.0
    stills = "--stills" in argv
    if stills:
        Path("/tmp/anim").mkdir(exist_ok=True)
    if what in ("repair", "both"):
        fr, ch = repair(n_scale, stills)
        save(fr, "repair_stock")
        print("chapters:", ch)
    if what in ("make", "both"):
        fr, ch = make(n_scale, stills)
        save(fr, "make_bprime")
        print("chapters:", ch)


if __name__ == "__main__":
    main(sys.argv[1:])
