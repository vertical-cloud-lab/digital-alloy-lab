"""Assembly sheets for the shop drawings (cad/drawings.py): shaded views of the machine with a balloon on every part that can be
seen, keyed to a parts list. A made part's balloon carries its drawing number (DLP-nnn without the prefix); a bought part's
carries B and its row in the BOM list below, which gives its BOM line and vendor part number. Fasteners are left out (the
fastener list in fasteners.md has them).

Each view is rendered twice with the same camera: once shaded (render_low.Scene) and once with every part a flat color of its
own, so the balloon's leader ends on a pixel where that part is the one in front.

    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/venv/bin/python desktop-lpbf/cad/drawings_assembly.py   (after drawings.py)
    ASM_ONLY=A3,A5 ... draws only those sheets.
Writes desktop-lpbf/drawings/assembly/A<n>-<view>.pdf, adds the sheets to the front of drawing-set.pdf, and
assembly/balloons.csv.
"""
from __future__ import annotations

import csv
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import textwrap

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import pyvista as pv  # noqa: E402

import lpbf_low as M  # noqa: E402
import render_low as R  # noqa: E402
from drawings import us  # noqa: E402

SHEET_W, SHEET_H, BORDER, COL_X, TB_H = 431.8, 279.4, 8.0, 280.0, 50.0
PX_MM = 8.0                                         # render resolution on the sheet
TODAY = "2026-12-09"                              # as cad/drawings.py
MIN_PX_MADE, MIN_PX_BOUGHT = 60, 900                # visible pixels a part needs before it gets a balloon
MAX_BALLOONS = 92


def fastener(p):
    return "fastener" in (p.tags or ()) or p.name.startswith(("Floor-plate screws", "Lid screws"))


def top_z(parts, key):
    return max(p.shape.BoundingBox().zmax for p in parts if p.name.startswith(key))


GUARD = lambda p: any(k in p.name for k in R.SECTION_HIDE)                               # noqa: E731
LOW = ("Chamber legs", "Optics bridge posts", "Base plate, process module")           # in the way of every view from below


def process_only(p):
    return getattr(p, "module", "process") == "process"


VIEWS = [  # (sheet, title, module, brush, visible(p, ctx), state, (azimuth, elevation) of the camera)
    ("A1", "Machine, from the front left (guard hidden)", "M50", True, lambda p, c: not GUARD(p), {}, (-38.0, 24.0)),
    ("A2", "Process module, chamber open: lid, window, optics and bridge off, door open (from the front right, above)", "M50", True,
     lambda p, c: process_only(p) and not GUARD(p) and p.shape.BoundingBox().zmin < c["lid_z0"] - 0.5
     and not p.name.startswith(("Chamber lid", "Optics bridge posts")), {"door": 95.0}, (28.0, 52.0)),
    ("A3", "Process module from below: the build module, the overflow bin and its cam shafts (legs, bridge posts, base plate and guard "
     "hidden)", "M50", True, lambda p, c: process_only(p) and not GUARD(p) and not p.name.startswith(LOW), {}, (32.0, -24.0)),
    ("A4", "Machine, from the back right (guard hidden)", "M50", True, lambda p, c: not GUARD(p), {}, (142.0, 22.0)),
    ("A5", "S25 module in the process module, from below (legs, bridge posts, base plate and guard hidden)", "S25", False,
     lambda p, c: process_only(p) and not GUARD(p) and not p.name.startswith(LOW), {}, (-30.0, -24.0)),
    ("A6", "L75 module in the process module, from below (legs, bridge posts, base plate and guard hidden)", "L75", False,
     lambda p, c: process_only(p) and not GUARD(p) and not p.name.startswith(LOW), {}, (-30.0, -24.0)),
]


def grab(pl, tries=4):
    """Render pl's window and read it back. On a plotter that was never shown, screenshot() reads back the last frame
    without rendering, so render explicitly; retry if pyvista finds the window not current (it happened once in three runs)."""
    for k in range(tries):
        try:
            pl.render_window.MakeCurrent()
            pl.render_window.Render()
            return pl.screenshot(return_img=True)
        except pv.plotting.errors.RenderWindowUnavailable:
            if k == tries - 1:
                raise


class IdPass:
    """Pixel -> part index (or -1) for the scene's current camera, from a second plotter with every part a flat color of its own.
    One plotter per view, kept open until the shaded shot is taken (closing a plotter first loses the scene's GL context)."""

    def __init__(self, sc, size, visible_idx):
        self.sc = sc
        old = pv.global_theme.multi_samples
        pv.global_theme.multi_samples = 0
        self.pl = pv.Plotter(off_screen=True, window_size=size)
        pv.global_theme.multi_samples = old
        self.pl.set_background("black")
        for i in visible_idx:
            a = sc.actors[i][0]
            k = i + 1
            col = ((k & 255) / 255.0, ((k >> 8) & 255) / 255.0, ((k >> 16) & 255) / 255.0)
            act = self.pl.add_mesh(a.mapper.dataset, color=col, lighting=False, smooth_shading=False)
            act.user_matrix = a.user_matrix
        self.pl.disable_anti_aliasing()

    def __call__(self):
        cam = self.sc.pl.camera
        c = self.pl.camera
        c.position, c.focal_point, c.up = cam.position, cam.focal_point, cam.up
        c.view_angle = cam.view_angle
        c.clipping_range = cam.clipping_range
        # render explicitly: on a plotter that was never shown, screenshot() reads back the last frame without re-rendering,
        # so every pass after the first would see the first camera
        img = grab(self.pl).astype(np.int64)
        return img[..., 0] + (img[..., 1] << 8) + (img[..., 2] << 16) - 1

    def close(self):
        self.pl.close()


def fit_camera(sc, size, idp, fill=0.92, passes=3):
    """Pan and zoom so what is shown fills the frame (perspective: a few passes). The measured extent is clipped at the
    frame's edge, so while anything touches an edge it zooms out first, and it checks again at the end."""
    W, H = size
    cam = sc.pl.camera

    def extent():
        ids = idp()
        ys, xs = np.nonzero(ids >= 0)
        if not len(xs):
            return None
        return xs.min(), xs.max(), ys.min(), ys.max()

    def touches(e):
        return e[0] <= 1 or e[2] <= 1 or e[1] >= W - 2 or e[3] >= H - 2

    for _ in range(10):
        e = extent()
        if e is None:
            return
        if not touches(e):
            break
        cam.zoom(0.7)
        sc.pl.reset_camera_clipping_range()
    for _ in range(passes):
        e = extent()
        if e is None:
            return
        x0, x1, y0, y1 = e
        bw, bh = x1 - x0 + 1, y1 - y0 + 1
        cxp, cyp = (x1 + x0) / 2, (y1 + y0) / 2
        pos, foc, up = (np.array(v, float) for v in (cam.position, cam.focal_point, cam.up))
        d = np.linalg.norm(pos - foc)
        vd = (foc - pos) / d
        right = np.cross(vd, up)
        right /= np.linalg.norm(right)
        upv = np.cross(right, vd)
        wpp = 2 * d * math.tan(math.radians(cam.view_angle) / 2) / H
        shift = (cxp - W / 2) * wpp * right - (cyp - H / 2) * wpp * upv
        cam.position, cam.focal_point = tuple(pos + shift), tuple(foc + shift)
        cam.zoom(min(fill * min(W / bw, H / bh), 1.0 / 0.7 if touches(e) else 99.0))
        sc.pl.reset_camera_clipping_range()
    for _ in range(6):
        e = extent()
        if e is None or not touches(e):
            break
        cam.zoom(0.93)
        sc.pl.reset_camera_clipping_range()
    if os.environ.get("ASM_DEBUG"):
        print("  fit: extent", extent(), "of", (W, H), flush=True)


def anchors(ids, n_parts):
    """{part index: (row, col, visible pixels)}: the most interior visible pixel of each part."""
    from scipy import ndimage
    out = {}
    counts = np.bincount(ids[ids >= 0].ravel(), minlength=n_parts)
    for i in np.nonzero(counts)[0]:
        if counts[i] < 30:
            continue
        mask = ids == i
        lab, nl = ndimage.label(mask)
        if nl > 1:                                           # the largest visible piece
            sizes = ndimage.sum(mask, lab, range(1, nl + 1))
            mask = lab == (1 + int(np.argmax(sizes)))
        dt = ndimage.distance_transform_edt(mask)
        r, c = np.unravel_index(int(np.argmax(dt)), dt.shape)
        out[int(i)] = (int(r), int(c), int(counts[i]))
    return out


def place_balloons(pts, box, pitch_min=7.0):
    """Balloon centers on a ring round the image, in the same angular order as their anchors, so leaders do not cross much.
    pts: [(x, y)] anchors in sheet mm; box: (x0, y0, x1, y1) of the ring."""
    n = len(pts)
    if n == 0:
        return []
    x0, y0, x1, y1 = box
    per = 2 * ((x1 - x0) + (y1 - y0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def at(s):
        s %= per
        w, h = x1 - x0, y1 - y0
        if s < w:
            return (x0 + s, y0)
        s -= w
        if s < h:
            return (x1, y0 + s)
        s -= h
        if s < w:
            return (x1 - s, y1)
        return (x0, y1 - (s - w))

    order = sorted(range(n), key=lambda i: math.atan2(pts[i][1] - cy, pts[i][0] - cx))
    step = per / n
    best = None
    for k in range(60):
        off = k * step / 60
        slots = [at(off + j * step) for j in range(n)]
        slots.sort(key=lambda q: math.atan2(q[1] - cy, q[0] - cx))
        for shift in range(-2, 3):
            tot = sum(math.dist(pts[order[j]], slots[(j + shift) % n]) for j in range(n))
            if best is None or tot < best[0]:
                best = (tot, [(order[j], slots[(j + shift) % n]) for j in range(n)])
    res = [None] * n
    for i, q in best[1]:
        res[i] = q
    return res


def sheet(pdf_pages, set_pages, title, number, img, balloons, rows, commit, note):
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    fig = plt.figure(figsize=(SHEET_W / 25.4, SHEET_H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, SHEET_W)
    ax.set_ylim(0, SHEET_H)
    ax.set_aspect("equal")
    ax.axis("off")
    k = 72 / 25.4

    def T(x, y, s, size=2.0, **kw):
        ax.text(x, y, us(s), fontsize=size * k, family="DejaVu Sans", **kw)

    ax.add_patch(mpatches.Rectangle((BORDER, BORDER), SHEET_W - 2 * BORDER, SHEET_H - 2 * BORDER, fill=False, lw=0.9))
    ax.plot([COL_X, COL_X], [BORDER, SHEET_H - BORDER], color="k", lw=0.5)
    ix0, iy0, ix1, iy1 = img["box"]
    ax.imshow(img["rgb"], extent=(ix0, ix1, iy0, iy1), interpolation="none", zorder=1)
    for (axx, axy), (bx, by), lab, made in balloons:
        ax.plot([axx, bx], [axy, by], color="0.15", lw=0.25, zorder=3)
        ax.add_patch(mpatches.Circle((axx, axy), 0.45, color="0.1", zorder=4))
        ax.add_patch(mpatches.Circle((bx, by), 3.0, facecolor="white", edgecolor="tab:blue" if made else "0.35", lw=0.5, zorder=5))
        T(bx, by, lab, 1.75 if len(lab) <= 3 else 1.45, ha="center", va="center", zorder=6, color="tab:blue" if made else "0.2",
          weight="bold" if made else "normal")
    # parts list
    y = SHEET_H - BORDER - 4.0
    x = COL_X + 3.0
    T(x, y, "PARTS LIST (blue: made, with its drawing; gray: bought, with its BOM line and vendor part number)", 1.9, va="top",
      weight="bold")
    y -= 3.0
    T(x, y, "Quantities are per machine with all three build modules (S25, M50, L75).", 1.6, va="top")
    y -= 3.2
    cap = int((y - (BORDER + TB_H + 3)) / 1.95)
    two_lines = sum(min(2, len(textwrap.wrap(r, 118))) for r in rows) <= cap     # else one line an entry, shortened
    for r in rows:
        lines = textwrap.wrap(r, 118)[:2] if two_lines else [textwrap.shorten(r, 118, placeholder=" ...")]
        for j, line in enumerate(lines):
            T(x + (0 if j == 0 else 7.0), y, line, 1.45, va="top")
            y -= 1.95
        if y < BORDER + TB_H + 3:
            T(x, y, "(list continues: see balloons.csv)", 1.45, va="top", color="firebrick")
            break
    ax.plot([COL_X, SHEET_W - BORDER], [BORDER + TB_H, BORDER + TB_H], color="k", lw=0.6)
    ty = BORDER + TB_H - 4.0
    for line in textwrap.wrap(title, 70)[:3]:
        T(COL_X + 3, ty, line, 2.4, weight="bold", va="top")
        ty -= 3.4
    for lab, val in (("DRAWING", f"{number}   ASSEMBLY"), ("MACHINE", note),
                     ("SOURCE", f"cad/drawings_assembly.py from cad/lpbf_low.py at {commit}, {TODAY}"),
                     ("STATUS", "GENERATED, NOT CHECKED. Views not to scale. Balloons on visible parts only")):
        T(COL_X + 3, ty, lab, 1.5, color="0.35", va="top")
        for line in textwrap.wrap(val, 84)[:2]:
            T(COL_X + 30, ty, line, 1.65, va="top", color="firebrick" if lab == "STATUS" else "k", weight="bold" if lab != "MACHINE" else "normal")
            ty -= 2.2
        ty -= 0.5
    pdf_pages.savefig(fig)
    if set_pages is not None:
        set_pages.savefig(fig)
    plt.close(fig)


def main(out=None, commit=None):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.backends.backend_pdf import PdfPages
    out = pathlib.Path(out or (REPO / "desktop-lpbf" / "drawings"))
    commit = commit or subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    idx = json.loads((out / "index.json").read_text())["sheets"]
    by_name = {}                                             # part name -> [drawing numbers] (a part of several solids has several)
    for row in idx:
        by_name.setdefault(row["part"], []).append(row["number"])
        for a in (row.get("also") or "").split(" | "):
            if a:
                nm = re.sub(r", \d+ off(, opposite hand)?$", "", a)
                nm = re.sub(r" \((left|right|front|back|lower|upper)( (left|right|front|back|lower|upper))*( [a-z])?\)$", "", nm)
                by_name.setdefault(nm, []).append(row["number"])
    (out / "assembly").mkdir(parents=True, exist_ok=True)
    for old in (out / "assembly").glob("A*.pdf"):
        old.unlink()
    W, H = int((COL_X - BORDER - 36.0) * PX_MM), int((SHEET_H - 2 * BORDER - 36.0) * PX_MM)
    box = (BORDER + 18.0, BORDER + 18.0, COL_X - 18.0, SHEET_H - BORDER - 18.0)
    ring = (BORDER + 8.0, BORDER + 8.0, COL_X - 8.0, SHEET_H - BORDER - 8.0)
    bought_no = {}
    csv_rows = []
    built = {}
    pages = []
    only = [v for v in __import__("os").environ.get("ASM_ONLY", "").split(",") if v]
    for sheet_no, title, mod, brush, vis, state, (az, el) in [v for v in VIEWS if not only or v[0] in only]:
        key = (mod, brush)
        if key not in built:
            built[key] = M.build(include_tray=False, module=mod, fasteners=False, monitoring=True, brush=brush)
        parts = built[key]
        ctx = dict(lid_z0=M.P["lid_z0"] if hasattr(M, "P") and "lid_z0" in M.P else top_z(parts, "Process chamber body"))
        sc = R.Scene(parts, (W, H))
        sc.set(visible=lambda p: vis(p, ctx), state=state)
        vis_idx = [i for i, (a, e, s, p) in sc.actors.items() if a.GetVisibility()]
        bounds = np.array([a.GetBounds() for i, (a, e, s, p) in sc.actors.items() if i in vis_idx])
        b = (bounds[:, 0].min(), bounds[:, 1].max(), bounds[:, 2].min(), bounds[:, 3].max(), bounds[:, 4].min(), bounds[:, 5].max())
        f = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2)
        sc.cam(R.orbit(f, 1500.0, az, el), f, view_angle=24.0)
        sc.pl.reset_camera(bounds=b)
        idp = IdPass(sc, (W, H), vis_idx)
        fit_camera(sc, (W, H), idp)
        ids = idp()
        rgb = grab(sc.pl)
        idp.close()
        anc = anchors(ids, len(parts))
        cand = []
        for i, (r, c, n) in anc.items():
            p = sc.actors[i][3]
            if fastener(p):
                continue
            num = by_name.get(p.name)
            made = num is not None
            if n < (MIN_PX_MADE if made else MIN_PX_BOUGHT):
                continue
            cand.append((0 if made else 1, -n, i, r, c, num))
        cand.sort()
        cand = cand[:MAX_BALLOONS]
        pts, labs = [], []
        for made0, negn, i, r, c, num in cand:
            p = sc.actors[i][3]
            xs = box[0] + (c + 0.5) / W * (box[2] - box[0])
            ys = box[3] - (r + 0.5) / H * (box[3] - box[1])
            pts.append((xs, ys))
            if num:
                lab = num[0].replace("DLP-", "").lstrip("0") + ("+" if len(num) > 1 else "")
                labs.append((lab, True, num, p))
            else:
                if p.name not in bought_no:
                    bought_no[p.name] = len(bought_no) + 1
                labs.append((f"B{bought_no[p.name]}", False, None, p))
        slots = place_balloons(pts, ring)
        balloons = [(pts[j], slots[j], labs[j][0], labs[j][1]) for j in range(len(pts))]
        rows = []
        seen = set()
        for lab, made, num, p in sorted(labs, key=lambda t: (not t[1], int(re.sub(r"\D", "", t[0]) or 0))):
            if lab in seen:
                continue
            seen.add(lab)
            if made:
                row = next(r for r in idx if r["number"] == num[0])
                nums = num[0] if len(num) == 1 else f"{num[0]} to {num[-1]}"
                ttl = row["title"] if len(num) == 1 else re.sub(r",\s*(left|right|front|back|lower|upper)( (left|right|front|back|lower|upper))*( [a-z])?$", "", row["title"]) + f" ({len(num)} drawings)"
                own = re.sub(r"\s*[(:].*$", "", p.name).strip()
                if not row["title"].startswith(own):        # e.g. the M50's rod, drawn on the L75's identical rod's sheet
                    ttl = f"{own} (drawn as {ttl})"
                rows.append(f"{lab:>4}  {nums}  {ttl} (qty {row['qty']}; {row['material'].split(' (')[0]})")
            else:
                pn = f"; {p.mcm}" if p.mcm else ""
                rows.append(f"{lab:>4}  BOM {p.bom or '-'}{pn}  {re.sub(r'\s+', ' ', p.name)[:150]}")
            csv_rows.append(dict(sheet=sheet_no, balloon=lab, drawing=" ".join(num) if num else "", bom=p.bom or "", vendor_pn=p.mcm or "", part=p.name))
        name = f"{sheet_no}-{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:40]}"
        pages.append((out / "assembly" / f"{name}.pdf", title, sheet_no, dict(rgb=rgb, box=box), balloons, rows,
                      f"{mod} module, with the monitoring hardware" + (" and the brush cartridge" if brush else "")))
        sc.pl.close()
        print(f"{sheet_no}: {len(balloons)} balloons ({sum(1 for b_ in balloons if b_[3])} made), {len(vis_idx)} parts shown", flush=True)
    set_path = out / "drawing-set.pdf"
    for path, title, no, img, balloons, rows, note in pages:
        with PdfPages(path) as pp:
            sheet(pp, None, title, no, img, balloons, rows, commit, note)
    stale = out / "assembly" / "assembly-sheets.pdf"           # written by earlier versions; drawing-set.pdf has them
    if stale.exists():
        stale.unlink()
    with open(out / "assembly" / "balloons.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["sheet", "balloon", "drawing", "bom", "vendor_pn", "part"])
        w.writeheader()
        w.writerows(csv_rows)
    # the assembly sheets go to the front of the drawing set, in place of any assembly sheets already there
    try:
        import pymupdf
        if set_path.exists():
            doc = pymupdf.open()
            for path, *_ in pages:
                doc.insert_pdf(pymupdf.open(path))
            parts_doc = pymupdf.open(set_path)
            start = 0
            while start < len(parts_doc) and "PARTS LIST (blue: made" in parts_doc[start].get_text():
                start += 1
            doc.insert_pdf(parts_doc, from_page=start)
            doc.save(str(set_path) + ".tmp", garbage=4, deflate=True, clean=True)   # garbage=4 merges the fonts the sheets share
            pathlib.Path(str(set_path) + ".tmp").replace(set_path)
    except ImportError:
        print("pymupdf not installed: drawing-set.pdf left without the assembly sheets")


if __name__ == "__main__":
    main(*(sys.argv[1:3]))
