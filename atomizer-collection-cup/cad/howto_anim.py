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

    def show(self, key, offset=(0, 0, 0), rotz=0.0, about=(0.0, 0.0), opacity=None, color=None, mat=None):
        act = self.a.get(key)
        if act is None:
            return
        if opacity is not None and opacity <= 0.01:
            act.SetVisibility(False)
            return
        act.SetVisibility(True)
        act.user_matrix = tmat(offset, rotz, about) if mat is None else mat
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


def inset(img, path, xy, width, caption):
    """Paste a photo (scaled to `width`) at xy with a one-line caption under it."""
    ph = Image.open(path).convert("RGB")
    ph = ph.resize((width, int(ph.height * width / ph.width)), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    x, y = xy
    d.rectangle([x - 3, y - 3, x + ph.width + 2, y + ph.height + 20], fill=(255, 255, 255), outline=(120, 120, 120))
    img.paste(ph, (x, y))
    d.text((x + 2, y + ph.height + 2), caption, font=font(12), fill=(60, 60, 60))
    return img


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

    def __init__(self, title, lines, links, total_note="", compact=False):
        self.title, self.lines, self.links, self.total_note = title, lines, links, total_note
        self.compact = compact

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
            rh = 23 if self.compact else 38
            if lid in active:
                d.rectangle([4, y - 3, WP - 4, y + rh - 2], fill=(255, 238, 190))
            tick = lid in done
            d.rectangle([12, y + 2, 24, y + 14], outline=(90, 90, 90), width=1,
                        fill=(70, 150, 80) if tick else None)
            nm = textwrap.shorten(f"{name}" + (f" x{qty}" if qty not in ("", "1") else ""), 44 if self.compact else 40,
                                  placeholder="...")
            d.text((32, y), nm, font=font(13, "bold" if lid in active else "sans"), fill=(25, 25, 25))
            price = money(ext) or r.get("status", "")
            pw = d.textlength(price, font=font(13))
            d.text((WP - 12 - pw, y), price, font=font(13), fill=(25, 25, 25))
            if not self.compact:
                d.text((32, y + 17), textwrap.shorten(src, 50, placeholder="..."), font=font(11), fill=(95, 95, 95))
            y += rh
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
                           "Glass tube: cracked,\na piece out of the top rim", BAD, (230, 70)))
        if sec and t > 0.5:
            labels.append(((-(s_["valve_bore"] / 2 - 0.5), 0, (z["valve_top"] + z["valve_bot"]) / 2 + lift),
                           "Valve seat (EPDM), right under\nthe inlet: burnt to a white crust", BAD, (-120, -150)))
        if sec and t > 0.62:
            labels.append(((ro - rw / 2, 0, z["glass_top"] + 1 + lift), "Top glass seal (EPDM):\nburnt",
                           BAD, (250, -75)))
        if sec and t > 0.74:
            labels.append(((-(ro - rw / 2), 0, z["glass_bot"] - 1 + lift), "Bottom glass seal (EPDM):\nburnt",
                           BAD, (-150, -75)))
        img = st.shot(cam, labels=labels)
        header(img, 1, "What burned and cracked on Nov 13",
               ("Hot shot piled up under the valve: it burned the EPDM valve seat and both glass seals and cracked "
                "the glass. The steel parts are reusable.") if not sec else
               "Cut in half to show the seals: the seat and both glass seals are what has to be replaced, "
               "with the glass.", "stock cup: AMAZEMET; sizes from photos (dims/), +/-10 %")
        inset(img, HERE / "img" / "photo_nov17_valve_seat.jpg", (12, 500), 180, "Nov 17: the valve seat")
        inset(img, HERE / "img" / "photo_nov17_glass_plate.jpg", (W3D - 262, 525), 250,
              "Nov 17: glass and bottom plate")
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
        if 0.3 < t < 0.52:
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
        stp = 90 * (1 - seg(t, 0.34, 0.44))                   # top seal onto the glass's top rim
        gl = 160 * (1 - seg(t, 0.22, 0.34))                   # new glass down into the bottom seal
        gside = 0.0
        k_g = seg(t, 0.44, 0.50)                              # guard back over and down
        o_guard = (guard_home[0] * (1 - k_g), guard_home[1] * (1 - k_g),
                   guard_home[2] + (150 - guard_home[2]) * seg(t, 0.42, 0.45) - 150 * seg(t, 0.49, 0.54))
        rot = 180 * seg(t, 0.52, 0.60)                        # splash plate turned
        tx = top_home[0] * (1 - seg(t, 0.62, 0.70))           # top assembly up, over and down
        tz = top_home[2] + (170 - top_home[2]) * seg(t, 0.58, 0.62) - 170 * seg(t, 0.69, 0.78)
        nuts = seg(t, 0.78, 0.86)
        o_top = (tx, 0, tz)
        add3 = stock_pose(o_top=o_top, o_guard=o_guard, splash_rot=rot,
                          o_acorn=(0, 0, 60 * (1 - nuts)), acorn_op=nuts)
        st.show("new valve seat", add3(o_top))
        st.show("new bottom glass seal", add3((0, 0, sb)))
        if t > 0.3:
            st.show("new top glass seal", add3((0, 0, stp)))
        st.show("new glass", add3((gside, -230 * (1 - seg(t, 0.12, 0.24)), gl)))
        order = [0, 2, 1, 3]
        labels = []
        if t < 0.2:
            r = links.get("R2", {})
            labels.append(((P.STOCK["glass_od"] / 2 + 4, -10, z["bplate_top"] + sb + lift),
                           "New glass seals x2\n" + (r.get("vendor", "") + " " + r.get("part_number", "")).strip(),
                           NEW, (170, -40)))
        elif t < 0.34:
            r = links.get("R1", {})
            labels.append(((gside - 50, -230 * (1 - seg(t, 0.12, 0.24)), (z["glass_top"] + z["glass_bot"]) / 2 + gl + lift),
                           "New glass: spare from the kit,\nor " + (r.get("vendor", "") + " " +
                                                                    r.get("part_number", "")).strip(), NEW,
                           (-140, -120)))
        elif 0.5 < t < 0.64:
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
        sub = ("New bottom seal into its groove: clean, dry, seated all round" if t < 0.16 else
               "New glass into the bottom seal, centred: glass must not touch metal anywhere" if t < 0.34 else
               "New top seal on the glass's top rim" if t < 0.44 else
               "Guard back on" if t < 0.52 else
               "Splash plate turned 180° from where it was on Nov 13" if t < 0.60 else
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
               "Rate-of-rise: pump down, valve the pump off, log 5 min against the baseline (a Nov 13-size leak "
               "climbs 25-30 mbar/min); then soap the joints at +150 mbar")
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


# ------------------------------------------------------------------------------------------- make B'
MAKE_LINES = ["B'1", "B3", "B4", "B5", "B6", "B24", "B25", "B26", "B27", "B13", "B7", "B8", "B9", "B10", "B11",
              "B12", "B14", "B15", "B16", "B17", "B18", "B14b", "B15b", "B22", "B23"]


def rot_y(deg, offset=(0, 0, 0)):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    m = np.eye(4)
    m[:3, :3] = [[c, 0, s_], [0, 1, 0], [-s_, 0, c]]
    m[:3, 3] = offset
    return m


def make(n_scale=1.0, stills=False):
    import build_gif as BG
    import mill_cam as MC
    from thermal_report import ALARM
    links = load_links()
    pt, z = BG.b_parts()
    kf = P.JOINT
    st = Stage()
    bench(st, centre=(250, 0), size=(1250, 560))
    cols = {"puck": HOT, "liner": (0.70, 0.72, 0.76), "band_top": DARK, "band_bot": DARK, "tc_top": PT.BRASS_TC,
            "tc_bot": PT.BRASS_TC, "gasket3": (0.96, 0.96, 0.94), "oring": PT.FKM, "ring": DARK, "opr": DARK,
            "w2b": HOT, "w3": HOT, "fixture": (0.80, 0.82, 0.86), "fixture_stock": (0.80, 0.82, 0.86),
            "cap3": DARK, "shield": (0.90, 0.90, 0.92)}
    M = {}
    for k, shape in pt.items():
        m = mesh(shape)
        if m is None:
            continue
        M[k] = m
        st.add(k, m, cols.get(k, STEEL if not k.startswith("stock_") else (0.66, 0.68, 0.72)))
        st.add(k + "|sec", half(m), cols.get(k, STEEL if not k.startswith("stock_") else (0.66, 0.68, 0.72)))
    # the parts with no model in b_parts(): KF blank and its clamp, the meter
    import cadquery as cq
    extra = {"kf_blank": (PT.kf_blank(kf, 0.0), STEEL), "kf_clamp_b": (PT.kf_clamp(kf, 0.0), STEEL),
             "meter": (cq.Workplane("XY").box(48, 100, 48).val().translate((0, 0, 24)), (0.15, 0.15, 0.17))}
    for k, (shape, c) in extra.items():
        M[k] = mesh(shape)
        st.add(k, M[k], c)
    for i, (n, s_, c, m_) in enumerate(PT.cone_section()):
        st.add(f"cone {i}", mesh(s_), c)
        st.add(f"cone {i}|sec", half(mesh(s_)), c)
    for od in (0, 30, 60, 90, 110):
        m = mesh(PT.kf_clamp(kf, 0.0, open_deg=od))
        st.add(f"kf clamp {od}", m, STEEL)
        st.add(f"kf clamp {od}|sec", half(m), STEEL)
    floor = pv.Plane(center=(0, -200, P.Z_FLOOR), direction=(0, 0, 1), i_size=560, j_size=400)
    st.add("floor", floor, (0.80, 0.81, 0.83))

    panel = Panel("Make B': parts and prices", MAKE_LINES, links,
                  "Exact links: BOM.md and bom/parts_links.csv. Prices before shipping and tax.", compact=True)
    frames, chapters = [], []

    def frame(view, active=(), done=()):
        frames.append(compose(view, panel.draw(active, done)))

    def hold(n):
        frames.extend([frames[-1]] * n)

    def mark(title):
        chapters.append((len(frames), title))

    def on_bench(k, x, y, dz=0.0):
        b = M[k].bounds
        return (x - (b[0] + b[1]) / 2, y - (b[2] + b[3]) / 2, -b[4] + dz)

    LYING = {"stock_tube", "stock_liner"}

    def place(k, x, y, dz=0.0):
        """Show k on the bench at (x, y); 12 in tube stock lies flat along x."""
        if k in LYING:
            b = M[k].bounds                                     # standing: z from 0 to L, radius r
            r = (b[1] - b[0]) / 2
            L = b[5] - b[4]
            st.show(k, mat=rot_y(90, (x - L / 2, y, r + dz)))
            return (x, y, 2 * r + dz)
        off = on_bench(k, x, y, dz)
        st.show(k, off)
        b = M[k].bounds
        return ((b[0] + b[1]) / 2 + off[0], (b[2] + b[3]) / 2 + off[1], b[5] + off[2])

    def src(lid):
        r = links.get(lid, {})
        t = " ".join(x for x in (r.get("vendor", ""), r.get("part_number", "")) if x)
        pr = money(r.get("ext_usd", ""))
        return (t + ("  " + pr if pr else "")).strip()

    # ---- 1. order
    mark("1 Order")
    order = [("stock_tube", "B3", "3 in x 0.065 316 tube, 12 in", 40, 190),
             ("stock_liner", "B5", "2-3/4 in 304 tube, 12 in", 400, 190),
             ("stock_bar_adapter", "B'1", "4 in 316 bar, 2-1/2 in long", -60, 40),
             ("stock_bar_disc", "B4", "3-1/4 in 316 bar, 1-1/2 in", 90, 40),
             ("stock_bar_puck", "B6", "3 in 304 bar, 1-1/2 in", 230, 40),
             ("fixture_stock", "B18", "6061 flat bar (weld fixture)", 420, 40),
             ("stock_ferrule", "B24", "3 in weld ferrule, 316L", -60, -110),
             ("clamp3", "B25", "3 in tri-clamp", 60, -110),
             ("gasket3", "B26", "3 in PTFE gaskets", 170, -110),
             ("cap3", "B27", "3 in end cap", 280, -110),
             ("opr", "B7", "KF-50 over-pressure ring", 390, -110),
             ("ring", "B8", "KF-50 centring ring", 390, -110),
             ("tc_top", "B11", "Type K thermocouples x2", 500, -110),
             ("meter", "B14", "2-channel alarm meter", 600, -110)]
    per = max(int(3 * n_scale), 2)
    shown = []
    for idx, (k, lid, label, x, y) in enumerate(order):
        for f in range(per):
            t = (f + 1) / per
            st.hide_all()
            st.show("bench")
            for k2, lid2, _, x2, y2 in shown:
                place(k2, x2, y2)
                if k2 == "ring":
                    st.show("oring", on_bench("ring", x2, y2))
            anchor = place(k, x, y, 90 * (1 - ease(t)))
            if k == "ring":
                st.show("oring", on_bench("ring", x, y, 90 * (1 - ease(t))))
            dx = 150 if x < 300 else -150
            labels = [(anchor, f"{label}\n{src(lid)}", NEW, (dx, -100 if y > 0 else -80))]
            img = st.shot([(250 + 600, -1500, 950), (250, 40, 40), (0, 0, 1)], parallel=330, labels=labels)
            header(img, 1, "Order: bar, tube and catalogue parts",
                   "Every line links to its catalogue page in BOM.md; prices checked through the lab's network on "
                   "2026-12-05")
            frame(img, active=(lid,), done=tuple(s_[1] for s_ in shown))
        shown.append((k, lid, label, x, y))
    rest = [l for l in MAKE_LINES if l not in {s_[1] for s_ in shown}]
    img = st.shot([(250 + 600, -1500, 950), (250, 40, 40), (0, 0, 1)], parallel=330)
    header(img, 1, "Order: bar, tube and catalogue parts",
           "Plus the small parts: KF blank and clamp for the soap test, band clamps, buzzer, TIG rod, Snoop, the test "
           "rig, wiring, lanyard")
    for _ in range(max(int(6 * n_scale), 3)):
        frame(img, active=tuple(rest), done=tuple(s_[1] for s_ in shown))
    hold(4)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/make_1.png")
    done_all = tuple(MAKE_LINES)

    # ---- 2. machine
    mark("2 Machine")
    lb = M["liner"].bounds
    pairs = [("stock_bar_adapter", "upper", -60, "lathe: the adapter\n(4 in bar, 59 min)"),
             ("stock_tube", "tube", 70, "saw + face: pot tube\n%.1f mm" % (z["z_tt"] - z["z_cap"])),
             ("stock_bar_disc", "disc", 190, "lathe: end cap,\nR6 inside corner"),
             ("stock_bar_puck", "puck", 300, "lathe: catch puck"),
             ("stock_liner", "liner", 410, "saw + face: liner\n%.1f mm" % (lb[5] - lb[4])),
             ("fixture_stock", "fixture", 560, "mill: V-block\nweld fixture")]
    n2 = int(26 * n_scale)
    for f in range(n2):
        t = f / max(n2 - 1, 1)
        st.hide_all()
        st.show("bench")
        labels = []
        for a_, b_, x, lab in pairs:
            if t < 0.55:
                st.show(a_, on_bench(a_, x, 0), opacity=1.0 - 0.85 * seg(t, 0.0, 0.55))
            st.show(b_, on_bench(b_, x, 0), opacity=seg(t, 0.25, 0.65))
            bb = M[b_].bounds
            o = on_bench(b_, x, 0)
            if t > 0.6:
                labels.append((((bb[0] + bb[1]) / 2 + o[0], (bb[2] + bb[3]) / 2 + o[1] - 30, bb[4] + o[2] + 5), lab,
                               (0.15, 0.35, 0.75), (0, 95)))
        img = st.shot([(250 + 500, -1400, 700), (250, 0, 40), (0, 0, 1)], parallel=300, labels=labels)
        header(img, 2, "Machine: four lathe parts and one milled fixture",
               "Programs in cam/gcode/, each checked by a stock-removal simulation (lathe) or CAMotics (mill)")
        frame(img, done=done_all)
    hold(5)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/make_2.png")

    # ---- 3. weld the pot: ferrule + tube in the V-block (W2b), then the end cap (W3)
    mark("3 Weld the pot")
    ax_h = MC.axis_height()
    ref = z["z_tt"] - 2.0
    n3 = int(28 * n_scale)
    for f in range(n3):
        t = f / max(n3 - 1, 1)
        st.hide_all()
        st.show("fixture")
        lift_ = 120 * (1 - seg(t, 0.0, 0.35))
        for k in ("ferB", "tube"):
            st.show(k, mat=rot_y(-90, (ref, 0, ax_h + lift_)))
        if t > 0.45:
            st.show("w2b", mat=rot_y(-90, (ref, 0, ax_h)), opacity=seg(t, 0.45, 0.75))
        labels = []
        if t > 0.5:
            bb = M["w2b"].bounds
            labels.append(((-2.0, -40, ax_h + 25), "W2b: TIG, argon back-purge,\ncopper chill ring on the flange",
                           HOT, (-150, -120)))
        img = st.shot([(-420 + 40, -760, 520), (70, 0, 40), (0, 0, 1)], parallel=150, labels=labels)
        header(img, 3, "Weld the pot: ferrule + tube in the V-block",
               "Tack three times, then weld; ER316L rod (B16)")
        frame(img, done=done_all)
    n3b = int(16 * n_scale)
    for f in range(n3b):
        t = f / max(n3b - 1, 1)
        st.hide_all()
        for k in ("ferB", "tube", "w2b"):
            st.show(k + "|sec")
        st.show("disc|sec", (0, 0, -80 * (1 - seg(t, 0.0, 0.5))))
        if t > 0.55:
            st.show("w3|sec", opacity=seg(t, 0.55, 0.85))
        img = st.shot([(260, -900, -80), (0, 0, -140), (0, 0, 1)], parallel=165)
        header(img, 3, "Weld the pot: the end cap on (W3)",
               "Section view. W3 sits 20 mm up the cap, clear of the R6 inside corner; the adapter has no welds")
        frame(img, done=done_all)
    hold(4)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/make_3.png")

    # ---- 4. tests
    mark("4 Test")
    n4 = int(14 * n_scale)
    for f in range(n4):
        t = f / max(n4 - 1, 1)
        st.hide_all()
        st.show("pot|sec")
        st.show("gasket3|sec")
        st.show("cap3|sec", (0, 0, 60 * (1 - seg(t, 0.0, 0.5))))
        if t > 0.55:
            st.show("clamp3|sec")
        img = st.shot([(260, -900, -80), (0, 0, -120), (0, 0, 1)], parallel=165)
        header(img, 4, "Test the pot: hydro proof at 1.2 bar, then soap at +0.3 bar",
               "Cap with a 1/4 NPT port (B13) on the tri-clamp, gauge, relief valve and ball valve (B14b). The "
               "assembled cup gets a soap test with a KF blank on top (B9, B10)")
        frame(img, active=("B13", "B14b", "B9", "B10"), done=done_all)
    hold(3)

    # ---- 5. fit out
    mark("5 Fit out the pot")
    n5 = int(18 * n_scale)
    for f in range(n5):
        t = f / max(n5 - 1, 1)
        st.hide_all()
        st.show("pot|sec")
        st.show("puck|sec", (0, 0, 300 * (1 - seg(t, 0.0, 0.35))))
        st.show("liner|sec", (0, 0, 320 * (1 - seg(t, 0.3, 0.65))))
        if t > 0.65:
            st.show("band_bot", opacity=seg(t, 0.65, 0.9))
            st.show("tc_bot", opacity=seg(t, 0.65, 0.9))
        img = st.shot([(260, -900, -80), (0, 0, -140), (0, 0, 1)], parallel=170)
        header(img, 5, "Fit out the pot: catch puck, liner, bottom thermocouple",
               f"The puck and liner pass the pot's 72.9 mm opening. Alarms: top {ALARM['TC_TOP']:.0f} C, bottom "
               f"{ALARM['TC_BOTTOM']:.0f} C, on the 2-channel meter and buzzer")
        frame(img, active=("B6", "B5", "B11", "B12", "B14", "B15"), done=done_all)
    hold(3)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/make_5.png")

    # ---- 6. install
    mark("6 Install under the cone")
    up_keys = ["upper", "band_top", "tc_top"]
    cup_keys = ["pot", "puck", "liner", "band_bot", "tc_bot"]
    z_shield = kf.ring_thk / 2 + P.CONE_OUTLET_LEN + P.CONE_H - 4.0
    n_cone = len(PT.cone_section())
    cam6 = [(420, -1100, 90), (0, -60, -60), (0, 0, 1)]
    n6 = int(40 * n_scale)
    for f in range(n6):
        t = f / max(n6 - 1, 1)
        st.hide_all()
        for i in range(n_cone):
            st.show(f"cone {i}|sec")
        st.show("shield|sec", (0, 0, z_shield + 200 * (1 - seg(t, 0.0, 0.2))))
        for k in up_keys:
            st.show(k + "|sec", (0, 0, -40 * (1 - seg(t, 0.2, 0.4))))
        if t > 0.4:
            for k in ("ring", "oring", "opr"):
                st.show(k + "|sec")
        od = 110 if t < 0.5 else 110 * (1 - seg(t, 0.5, 0.6))
        od = min((0, 30, 60, 90, 110), key=lambda v: abs(v - od))
        st.show(f"kf clamp {od}|sec", (170 * (1 - seg(t, 0.42, 0.5)), 0, 0))
        if t > 0.6:
            for k in cup_keys:
                st.show(k + "|sec", (0, 0, -60 * (1 - seg(t, 0.62, 0.86))))
        if t > 0.88:
            st.show("gasket3|sec")
            st.show("clamp3|sec")
        st.show("floor")
        sub = ("AMAZEMET's shields in the cone's mouth (always; more than one for copper alloys)" if t < 0.2 else
               "Once: KF clamp off, lift the adapter on, centring ring + over-pressure ring, clamp finger-tight"
               if t < 0.6 else "Every run: the pot goes on with a PTFE gasket and the 3 in tri-clamp; plug in its "
               "thermocouple")
        img = st.shot(cam6, parallel=275)
        header(img, 6, "Install under the cone (240 mm to the floor)", sub)
        frame(img, active=("B7", "B8") if 0.2 < t < 0.6 else ("B25", "B26") if t > 0.6 else (), done=done_all)
    hold(6)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/make_6.png")

    # ---- 7. after a run: the pot off, the adapter stays
    mark("7 After a run")
    n7 = int(26 * n_scale)
    for f in range(n7):
        t = f / max(n7 - 1, 1)
        st.hide_all()
        for i in range(n_cone):
            st.show(f"cone {i}|sec")
        for k in up_keys + ["ring", "oring", "opr"]:
            st.show(k + "|sec")
        st.show("kf clamp 0|sec")
        if t < 0.15:
            st.show("clamp3|sec", opacity=1 - seg(t, 0.0, 0.15))
        s_ = 260 * seg(t, 0.3, 0.7)
        off = (0, -s_, -BG.POT_DROP * seg(t, 0.15, 0.3))
        for k in cup_keys + ["gasket3"]:
            st.show(k + "|sec", off)
        if t > 0.75:
            st.show("cap3|sec", (off[0], off[1], off[2] + 60 * (1 - seg(t, 0.75, 0.95))))
        st.show("floor")
        sub = ("Open the tri-clamp, lower the pot 5 mm and slide it out; the adapter stays on the cone" if t < 0.75
               else "Cap the pot to carry it under argon; let it cool below 60 C before opening")
        img = st.shot(cam6, parallel=275)
        header(img, 7, "After each run: the pot comes off", sub)
        frame(img, active=("B27",) if t > 0.75 else (), done=done_all)
    hold(12)
    if stills:
        Image.fromarray(frames[-1]).save("/tmp/anim/make_7.png")
    st.pl.close()
    return frames, chapters


# ------------------------------------------------------------------------------------------- where to measure
def dim(d, a, b, label, col=(0.10, 0.35, 0.80), off=(0, 0), end_ticks=True):
    """Dimension line between projected points a and b, with arrowheads and a label at its middle (+off)."""
    rgb = tuple(int(255 * c) for c in col)
    d.line([a, b], fill=rgb, width=2)
    for p, q in ((a, b), (b, a)):
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        for s_ in (-0.45, 0.45):
            d.line([p, (p[0] + 11 * math.cos(ang + s_), p[1] + 11 * math.sin(ang + s_))], fill=rgb, width=2)
    mx, my = (a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1]
    f = font(15, "bold")
    w = d.textlength(label, font=f) + 10
    d.rectangle([mx - w / 2, my - 11, mx + w / 2, my + 11], fill=(255, 255, 255), outline=rgb, width=2)
    d.text((mx - w / 2 + 5, my - 9), label, font=f, fill=rgb)


def guide():
    """cad/img/measure_guide.png: where the dimensions still needed are, on the cone joint and the stock cup."""
    import cadquery as cq
    kf = P.JOINT
    # ---- left: the cone's outlet, the KF clamp and centring ring, and the pot's way out (B')
    st = Stage()
    for i, (n, s_, c, m) in enumerate(PT.cone_section()):
        st.add(f"cone {i}", half(mesh(s_)), c)
    ring, oring = PT.kf_centring_ring(kf, 0.0)
    st.add("ring", half(mesh(ring)), DARK)
    st.add("oring", half(mesh(oring)), PT.FKM)
    st.add("clamp", half(mesh(PT.kf_clamp(kf, 0.0))), STEEL)
    for k in list(st.a):
        st.show(k)
    cam = [(250, -900, 90), (0, 0, 8), (0, 0, 1)]
    img = st.shot(cam, parallel=64)
    d = ImageDraw.Draw(img)
    pr = st.project
    rw = kf.clamp_w / 2
    xo = kf.clamp_od / 2 + 4
    a, b = pr([(-xo, 0, -rw), (-xo, 0, rw)])
    dim(d, a, b, "M1  clamp width", off=(-95, 0))
    ri = kf.ring_id / 2
    a, b = pr([(-ri, 0, 0.0), (ri, 0, 0.0)])
    dim(d, a, b, "M2  centring-ring bore", off=(0, 60))
    sp = P.CONE_SIDE_PORT
    zp = kf.ring_thk / 2 + sp["z_under"] + sp["od"] / 2
    ang = math.radians(sp["angle_deg"])
    rp = sp["r_end"] - 4
    (px, py), = pr([(rp * math.cos(ang), max(rp * math.sin(ang), 1.0), zp)])
    callout(d, (px, py), (px + 120, py - 70), "side port, 12.4 ± 3 mm\nabove the sealing face", (0.3, 0.3, 0.3))
    header(img, "A", "The cone's joint (for B')",
           "M1: the KF clamp's width and the size stamped on it: the clamp must fit under the side port. "
           "M2: the bore of the centring ring on the cone now (standard 49.4-50; a photo suggests ~44)")
    for i, t in enumerate(textwrap.wrap("M3: room to slide the pot out toward the operator: about 160 mm clear in "
                                        "front of the cone, from 26 to 236 mm above the floor. Check where the "
                                        "cooling-water hoses run.", 100)):
        d.text((16, H - 48 + 18 * i), t, font=font(14), fill=(30, 30, 30))
    left = img
    st.pl.close()
    # ---- right: the stock cup, cut in half
    st = Stage()
    cup, z, zc = stock_groups()
    for name, (shape, col) in cup.items():
        if name in ("glass, cracked",):
            continue
        st.add(name, half(mesh(shape)), col, 0.5 if "glass tube" in name else 1.0)
    for k in list(st.a):
        st.show(k)
    s_ = P.STOCK
    ro, rw_ = s_["glass_od"] / 2, s_["glass_wall"]
    cam = [(320, -1000, 60), (0, 0, -120), (0, 0, 1)]
    img = st.shot(cam, parallel=150)
    d = ImageDraw.Draw(img)
    pr = st.project
    zg = (z["glass_top"] + z["glass_bot"]) / 2
    a, b = pr([(-ro, 0, zg), (ro, 0, zg)])
    dim(d, a, b, "M4  glass OD and wall", off=(0, -24))
    a, b = pr([(ro + 30, 0, z["glass_bot"]), (ro + 30, 0, z["glass_top"])])
    dim(d, a, b, "M5  glass length", off=(95, 0))
    g_out, g_in = ro + 1.5, ro - rw_ - 1.5
    a, b = pr([(-g_out, 0, z["bplate_top"] + 0.5), (-g_in, 0, z["bplate_top"] + 0.5)])
    dim(d, a, b, "M6  groove ID / OD / depth (both plates)", off=(-40, 40))
    vb = s_["valve_bore"] / 2
    a, b = pr([(-vb + 3.0, 0, zc), (vb - 3.0, 0, zc)])
    dim(d, a, b, "M7  valve seat ID / OD / height, size marking", off=(0, -60))
    a, b = pr([(0, 0, z["valve_bot"] - 12.0), (vb - 1.0, 0, z["valve_bot"] - 12.0)])
    dim(d, a, b, "M8  splash plate: mark its direction", off=(170, 18))
    header(img, "B", "The stock cup, to order generic glass and seals",
           "Only needed if the spares kit and AMAZEMET's parts aren't used. Calipers on the old parts, or on a new seal "
           "from the kit")
    right = img
    st.pl.close()
    out = Image.new("RGB", (2 * W3D, H), (255, 255, 255))
    out.paste(left, (0, 0))
    out.paste(right, (W3D, 0))
    ImageDraw.Draw(out).line([(W3D, 0), (W3D, H)], fill=(190, 190, 190), width=2)
    IMG.mkdir(exist_ok=True)
    out.save(IMG / "measure_guide.png")
    print("measure_guide.png")


# ------------------------------------------------------------------------------------------- output
def save(frames, name, gif_scale=0.75, dt=0.11):
    """GIF (scaled, one shared 160-colour palette, no dithering, so Pillow only stores what changes between frames)
    and a full-size MP4."""
    IMG.mkdir(exist_ok=True)
    small = []
    for f in frames:
        im = Image.fromarray(f)
        if gif_scale != 1.0:
            im = im.resize((int(im.width * gif_scale), int(im.height * gif_scale)), Image.LANCZOS)
        small.append(im)
    # palette from a strip of frames across the whole animation
    picks = small[:: max(len(small) // 12, 1)]
    strip = Image.new("RGB", (picks[0].width, picks[0].height * len(picks)))
    for i, im in enumerate(picks):
        strip.paste(im, (0, i * picks[0].height))
    pal = strip.quantize(colors=160, method=Image.Quantize.MEDIANCUT)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in small]
    q[0].save(IMG / f"{name}.gif", save_all=True, append_images=q[1:], duration=int(dt * 1000), loop=0,
              optimize=False, disposal=1)
    try:
        imageio.mimsave(IMG / f"{name}.mp4", frames, fps=round(1 / dt), codec="libx264", quality=7,
                        macro_block_size=8)
    except Exception as ex:  # noqa: BLE001
        print("mp4 skipped:", ex)
    print(name, len(frames), "frames", f"{(IMG / f'{name}.gif').stat().st_size / 1e6:.1f} MB gif", flush=True)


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
    if what == "guide":
        guide()
    if what in ("make", "both"):
        fr, ch = make(n_scale, stills)
        save(fr, "make_bprime")
        print("chapters:", ch)


if __name__ == "__main__":
    main(sys.argv[1:])
