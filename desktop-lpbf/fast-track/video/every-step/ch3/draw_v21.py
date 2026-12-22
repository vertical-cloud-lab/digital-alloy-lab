"""Chapter 3's v2.1 cards (issue 476): drawn pictures for what v4's model doesn't draw yet.

    python desktop-lpbf/fast-track/video/every-step/ch3/draw_v21.py

Writes, into ch3/assets/:
- dump-stack.png:   the Kentek dump and its -12 mm lens, side view, with the spot on the target (shop/duck/out/dump_lens.txt)
- dump-hookup.png:  the dump's tap-water line, faucet to drain, with the push-to-connect joint inside the box
- head-tilt.png:    the head level, on a shim, and turned 1.5 degrees about the bed (review section 2, tilt_cells.json)
- mk05-discs.png:   the substrate disc as drawn and as the model will likely make it (review section 3)
- shallow-d40.png:  relabeled in place: "rod gland (MK-07)" becomes MK-07 as v4 draws it (skipped; port plate S)

Every number on a card carries its tag color: source green, model blue, estimate amber, gap red. The numbers are the
ones the builder also cites; they are typed here from the files named in each card's footer.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from PIL import Image, ImageDraw, ImageFont                    # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"
BG, FG, DIM, ACC = "#0d1117", "#e6edf3", "#8b949e", "#338ced"
TAG = {"source": "#3fb950", "model": "#58a6ff", "estimate": "#d29922", "gap": "#f85149"}
PANEL = "#161b22"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": FG, "axes.edgecolor": DIM})


def fig():
    f = plt.figure(figsize=(13, 8.8), dpi=100, facecolor=BG)
    ax = f.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1300)
    ax.set_ylim(880, 0)
    ax.axis("off")
    ax.set_facecolor(BG)
    return f, ax


def head(ax, title, sub):
    ax.text(28, 46, title, fontsize=24, weight="bold", color=FG, va="center")
    ax.text(28, 86, sub, fontsize=15, color=DIM, va="center")


def foot(ax, text):
    ax.text(28, 858, text, fontsize=12.5, color=DIM, va="center")
    x = 1272
    for k in ("gap", "estimate", "model", "source"):
        ax.text(x, 830, k, fontsize=12.5, color=TAG[k], ha="right", va="center", weight="bold")
        x -= 14 + 8.2 * len(k) + 18


def lab(ax, x, y, text, tag, size=14, ha="left", w="normal"):
    ax.text(x, y, text, fontsize=size, color=TAG[tag], ha=ha, va="center", weight=w)


def box(ax, x, y, w, h, text, tag=None, size=13, fc=PANEL, ec=None, tc=FG):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8", fc=fc,
                                ec=ec or (TAG[tag] if tag else DIM), lw=2))
    ax.text(x + w / 2, y + h / 2, text, fontsize=size, color=tc, ha="center", va="center", linespacing=1.25)


def save(f, name):
    f.savefig(OUT / name, dpi=100, facecolor=BG)
    plt.close(f)


# ------------------------------------------------------------------------------------------------ dump-stack.png
def dump_stack():
    f, ax = fig()
    head(ax, "S2's dump: the Kentek under a −12 mm lens, side view",
         "Lens about 120 mm above the focal plane, target 140 mm below the lens (137 or more); not drawn in v4")
    # z scale: focal plane z 0 at y 640, 2.6 px per mm; x center 330
    z0, s, cx = 640, 2.6, 330
    def Y(z):
        return z0 - z * s
    ax.plot([90, 600], [Y(0), Y(0)], color=DIM, lw=1, ls=(0, (4, 4)))
    ax.text(96, Y(0) - 12, "focal plane, z 0", fontsize=12, color=DIM)
    # cover-slide holder's lower lip
    ax.add_patch(Rectangle((110, Y(131)), 150, Y(125.5) - Y(131), fc="#30363d", ec=DIM))
    ax.add_patch(Rectangle((400, Y(131)), 150, Y(125.5) - Y(131), fc="#30363d", ec=DIM))
    lab(ax, 560, Y(128), "cover-slide holder,", "source", 12.5)
    lab(ax, 560, Y(128) + 18, "lower lip z 125.5", "source", 12.5)
    # converging beam from the f-theta lens, to the lens at h 120 (2.36 mm there; drawn wider)
    top = Y(168)
    ax.add_patch(Polygon([[cx - 22, top], [cx + 22, top], [cx + 6, Y(120)], [cx - 6, Y(120)]], fc="#f8514933",
                         ec="none"))
    ax.text(cx + 30, top + 10, "beam from the head, through the window", fontsize=12, color=DIM)
    # the lens, tilted 2 degrees
    ax.add_patch(Polygon([[cx - 26, Y(120) - 6], [cx + 26, Y(120) - 4], [cx + 26, Y(120) + 6],
                          [cx - 26, Y(120) + 4]], fc=ACC, ec=FG, lw=1))
    lab(ax, 24, Y(120) + 40, "−12 mm lens (Edmund #21-027,", "source", 12.5)
    lab(ax, 24, Y(120) + 58, "Ø6, clear aperture 5.4)", "source", 12.5)
    lab(ax, 24, Y(120) + 84, "h ≈ 120 mm, tilted 2°,", "model", 12.5)
    lab(ax, 24, Y(120) + 102, "centered ±0.5 mm on", "model", 12.5)
    lab(ax, 24, Y(120) + 120, "the guide beam", "model", 12.5)
    ax.plot([200, cx - 28], [Y(120) + 40, Y(120)], color=DIM, lw=1)
    # diverging cone to the target at L 140 below the lens -> z -20
    zt = 120 - 140
    half = 26.6 / 2 * s
    ax.add_patch(Polygon([[cx - 6, Y(120)], [cx + 6, Y(120)], [cx + half, Y(zt)], [cx - half, Y(zt)]],
                         fc="#f8514926", ec="#f85149", lw=1))
    # the Kentek
    kw = 50.8 * s
    ax.add_patch(Rectangle((cx - kw / 2 - 60, Y(zt)), kw + 120, 70, fc="#30363d", ec=FG, lw=1.5))
    ax.add_patch(Rectangle((cx - kw / 2, Y(zt) - 3), kw, 6, fc="#6e7681", ec=FG, lw=1))
    ax.text(cx, Y(zt) + 38, "Kentek TRAP-IT ABD-2CNP", fontsize=13, color=FG, ha="center", va="center")
    lab(ax, cx - kw / 2 - 60, Y(zt) + 90, "2 in. target, 1 kW, under 150 W/cm²", "source", 12.5)
    lab(ax, cx - kw / 2 - 60, Y(zt) + 110, "stand (MK-31) and lens holder: not drawn", "gap", 12.5)
    # dimensions
    ax.annotate("", xy=(cx + 150, Y(120)), xytext=(cx + 150, Y(zt)),
                arrowprops=dict(arrowstyle="<->", color=TAG["model"], lw=1.5))
    lab(ax, cx + 158, (Y(120) + Y(zt)) / 2 - 10, "140 mm drawn", "model", 12.5)
    lab(ax, cx + 158, (Y(120) + Y(zt)) / 2 + 10, "(137 or more)", "model", 12.5)
    lab(ax, cx - half - 8, Y(zt) - 18, "spot 26.6 mm", "model", 12.5, ha="right")
    # right: target distance table
    x0, y0 = 760, 150
    ax.add_patch(FancyBboxPatch((x0, y0), 510, 380, boxstyle="round,pad=0,rounding_size=10", fc=PANEL, ec=DIM))
    ax.text(x0 + 20, y0 + 30, "At 400 W, lens at h 120 (model)", fontsize=15, weight="bold", color=FG, va="center")
    ax.text(x0 + 20, y0 + 64, "Target below the lens", fontsize=12.5, color=DIM, va="center")
    ax.text(x0 + 245, y0 + 64, "Spot", fontsize=12.5, color=DIM, va="center")
    ax.text(x0 + 370, y0 + 64, "Peak, W/cm²", fontsize=12.5, color=DIM, va="center")
    rows = [(100, 19.7, 263), (120, 23.1, 190), (134, 25.6, 156), (137, 26.1, 150), (140, 26.6, 144)]
    for i, (L, d, p) in enumerate(rows):
        y = y0 + 102 + i * 40
        c = TAG["gap"] if p > 150 else TAG["model"]
        ax.text(x0 + 20, y, f"{L} mm", fontsize=15, color=c, va="center")
        ax.text(x0 + 245, y, f"{d} mm", fontsize=15, color=c, va="center")
        ax.text(x0 + 370, y, f"{p}", fontsize=15, color=c, va="center", weight="bold" if L == 140 else "normal")
    ax.text(x0 + 20, y0 + 312, "Red: over the Kentek's 150 W/cm².", fontsize=12.5, color=TAG["gap"], va="center")
    ax.text(x0 + 20, y0 + 342, "Ø26.1 mm needs 137.2 mm or more.", fontsize=12.5, color=TAG["model"], va="center")
    # lens rim
    y1 = 560
    ax.add_patch(FancyBboxPatch((x0, y1), 510, 220, boxstyle="round,pad=0,rounding_size=10", fc=PANEL, ec=DIM))
    ax.text(x0 + 20, y1 + 30, "Power on the lens's rim at 400 W (model)", fontsize=15, weight="bold", color=FG,
            va="center")
    for i, (t, v) in enumerate([("centered", "0.01 W"), ("0.5 mm off", "0.09 W"), ("1.0 mm off", "1.4 W")]):
        ax.text(x0 + 20, y1 + 72 + i * 32, t, fontsize=14, color=FG, va="center")
        ax.text(x0 + 245, y1 + 72 + i * 32, v, fontsize=14, color=TAG["model"], va="center")
    ax.text(x0 + 20, y1 + 172, "With a 7.5 mm collimator, 3.8 W centered:", fontsize=12.5, color=TAG["model"],
            va="center")
    ax.text(x0 + 20, y1 + 196, "the plan needs the 5 mm one.", fontsize=12.5, color=TAG["model"], va="center")
    foot(ax, "shop/duck/out/dump_lens.txt, review §6 (model); Kentek and Edmund sheets (source)")
    save(f, "dump-stack.png")


# ------------------------------------------------------------------------------------------------ dump-hookup.png
def dump_hookup():
    f, ax = fig()
    head(ax, "S2's dump on tap water: faucet to drain",
         "Loop R takes the dump off the chiller; the Jan 4 list buys the tap kit, tees, flowmeter and switch")
    # outside the box: top row, left to right
    y = 180
    items = [("sink faucet,\nCB 154", "source"), ("vacuum\nbreaker", "source"), ("regulator\nset to 20 psi", "source"),
             ("ball valve", "source"), ("tee and\nthermocouple", "source"), ("flowmeter\nFT-110", "source"),
             ("flow switch\nabout 3 L/min", "estimate")]
    w, gapx, x = 150, 22, 30
    xs = []
    for t, tg in items:
        box(ax, x, y, w, 78, t, tg, 13)
        xs.append(x)
        x += w + gapx
    for a in xs[:-1]:
        ax.annotate("", xy=(a + w + gapx - 2, y + 39), xytext=(a + w + 2, y + 39),
                    arrowprops=dict(arrowstyle="-|>", color=FG, lw=1.5))
    lab(ax, 30, y - 26, "Outside the box: 3/8 in. vinyl hose", "source", 14, w="bold")
    # down into the gland, the wall
    wall_y = 330
    ax.add_patch(Rectangle((20, wall_y), 1260, 16, fc="#30363d", ec=DIM))
    ax.text(30, wall_y - 14, "the box's right wall", fontsize=12.5, color=DIM)
    gx = xs[-1] + w / 2
    ax.annotate("", xy=(gx, wall_y - 4), xytext=(gx, y + 80), arrowprops=dict(arrowstyle="-|>", color=FG, lw=1.5))
    box(ax, gx - 115, wall_y - 18, 230, 52, "M25 gland, grips 13-18 mm", "source", 12.5, fc="#21262d")
    lab(ax, gx - 470, wall_y + 70, "The gland takes the Ø15.9 Push-Lok hose,", "source", 13)
    lab(ax, gx - 470, wall_y + 92, "not the Kentek's Ø10 tube: so the", "model", 13)
    lab(ax, gx - 470, wall_y + 114, "push-to-connect joint sits inside the box.", "model", 13)
    # inside: bottom row, right to left
    y2 = 520
    items2 = [("Push-Lok barb\n126HBL-6-4", "source"), ("push-to-connect\nMS10M-14N-B", "source"),
              ("10 mm tube", "source"), ("Kentek\nABD-2CNP", "source"), ("10 mm tube,\nback out", "source"),
              ("second gland,\nsecond tee", "source"), ("drain", "source")]
    x = xs[-1]
    xs2 = []
    for t, tg in items2:
        box(ax, x, y2, w, 78, t, tg, 13)
        xs2.append(x)
        x -= w + gapx
    ax.annotate("", xy=(gx, y2 - 4), xytext=(gx, wall_y + 36), arrowprops=dict(arrowstyle="-|>", color=FG, lw=1.5))
    for a in xs2[:-1]:
        ax.annotate("", xy=(a - gapx + 2, y2 + 39), xytext=(a - 2, y2 + 39),
                    arrowprops=dict(arrowstyle="-|>", color=FG, lw=1.5))
    lab(ax, 30, y2 + 112, "Inside the box, then back out through the second gland (the glands sit 115 mm apart)",
        "source", 13)
    # numbers
    y3 = 690
    ax.add_patch(FancyBboxPatch((30, y3), 1240, 112, boxstyle="round,pad=0,rounding_size=10", fc=PANEL, ec=DIM))
    lab(ax, 50, y3 + 26, "Kentek: 50 psi at most; 2.84 L/min above 200 W, 0.95 up to 200 W", "source", 14)
    lab(ax, 50, y3 + 56, "0.55-0.83 bar drop at 2.84 L/min; water warms about 2.0 K at 400 W", "model", 14)
    lab(ax, 50, y3 + 86, "The switch, set at about 3 L/min, goes to a spare input of C3's 16-input board",
        "estimate", 14)
    lab(ax, 760, y3 + 56, "about 28 L of water a 10 min check", "model", 14)
    foot(ax, "review §5 (loop R), jan4.csv rows L9, L11, A33, A34 and the tap kit; parts.csv E8 (source)")
    save(f, "dump-hookup.png")


# ------------------------------------------------------------------------------------------------ head-tilt.png
def head_tilt():
    f, ax = fig()
    head(ax, "The head's 1.5° tilt about the bed: a planned part",
         "Back reflection into the laser's core at 400 W, by how the head sits (simulated); the mount isn't drawn")
    panels = [("Level (v4 draws this)", 0, 0, ["4.3 W, Ø40 bed", "4.1 W, T3 blanks"], "model"),
              ("A shim alone, 1°", 1, -18, ["3.0 W", "turns about its seat:", "lens axis 6 mm nearer the plate"],
               "model"),
              ("1.5° about the bed (planned)", 2, 0, ["0.93 W, Ø40 bed", "0.89 W, T3 blanks"], "model")]
    for title, k, dx, notes, tg in panels:
        x0 = 40 + k * 420
        ax.add_patch(FancyBboxPatch((x0, 130), 390, 470, boxstyle="round,pad=0,rounding_size=10", fc=PANEL,
                                    ec=ACC if k == 2 else DIM, lw=2))
        ax.text(x0 + 195, 160, title, fontsize=15, weight="bold", color=FG, ha="center", va="center")
        # plate and nozzle
        ax.add_patch(Rectangle((x0 + 70, 520), 250, 14, fc="#6e7681", ec=FG))
        ax.text(x0 + 195, 552, "plate", fontsize=12, color=DIM, ha="center")
        # head body, rotated about the bed point (x0+195, 520) for k=2, about its seat for k=1
        import math
        ang = {0: 0.0, 1: 1.0, 2: 1.5}[k] * 6        # exaggerated 6x so it shows
        if k == 1:
            px, py = x0 + 195 + dx, 250                   # seat
        else:
            px, py = x0 + 195, 520                        # bed
        def rot(x, y):
            a = math.radians(ang)
            return (px + (x - px) * math.cos(a) - (y - py) * math.sin(a),
                    py + (x - px) * math.sin(a) + (y - py) * math.cos(a))
        hx = x0 + 195 + dx
        body = [rot(hx - 60, 220), rot(hx + 60, 220), rot(hx + 60, 330), rot(hx - 60, 330)]
        ax.add_patch(Polygon(body, fc="#30363d", ec=FG, lw=1.5))
        lens = [rot(hx - 34, 330), rot(hx + 34, 330), rot(hx + 34, 352), rot(hx - 34, 352)]
        ax.add_patch(Polygon(lens, fc=ACC, ec=FG))
        a0, a1 = rot(hx, 352), rot(hx, 520)
        ax.plot([a0[0], a1[0]], [a0[1], a1[1]], color="#f85149", lw=1.5, ls=(0, (6, 4)))
        for i, n in enumerate(notes):
            ax.text(x0 + 195, 430 + i * 26, n, fontsize=13.5, color=TAG[tg], ha="center", va="center",
                    bbox=dict(fc=PANEL, ec="none", pad=1.5))
    lab(ax, 1270, 618, "(angles drawn 6× larger)", "model", 11.5, ha="right")
    rows = [("The mount slots 9 mm toward −y (6 mm at 1°); the collar clears the nose's 7.8 mm move", "model"),
            ("Sign check with the guide beam: a card on the plate and one 50 mm up, offset grows 0.87 mm at 1°",
             "source"),
            ("Until it's fitted: single tracks and pads 30 mm or more from the lens axis (0.9 W or less)", "model"),
            ("Not drawn: the tilted mount; the wrong sign returns 10-12 W at 1°", "gap")]
    for i, (t, tg) in enumerate(rows):
        lab(ax, 40, 652 + i * 38, "• " + t, tg, 14.5)
    foot(ax, "review §2 and shop/duck/out/tilt_cells.json (model); fast-track README §3.2 item 6 (source)")
    save(f, "head-tilt.png")


# ------------------------------------------------------------------------------------------------ mk05-discs.png
def mk05_discs():
    f, ax = fig()
    head(ax, "The substrate discs (MK-05): drawn, and as they may come",
         "Xometry makes from the model unless a note says otherwise; ten were bought Dec 18 with MK-03 and MK-04")
    for k, (ttl, dia, csk, top, tg) in enumerate([
            ("The drawing", "Ø39.80, 0/−0.025", "3 holes, countersunk Ø4.4", "top: glass-bead blasted", "source"),
            ("The model (likely)", "39.60 across", "3 plain Ø2.4 holes", "top: machined", "model")]):
        x0 = 40 + k * 630
        ax.add_patch(FancyBboxPatch((x0, 130), 590, 440, boxstyle="round,pad=0,rounding_size=10", fc=PANEL, ec=DIM))
        ax.text(x0 + 295, 162, ttl, fontsize=17, weight="bold", color=FG, ha="center", va="center")
        cx, cy, r = x0 + 200, 360, 150
        ax.add_patch(plt.Circle((cx, cy), r, fc="#6e7681" if k else "#8b949e", ec=FG, lw=2))
        import math
        for a in (90, 210, 330):
            hx = cx + 0.67 * r * math.cos(math.radians(a))
            hy = cy - 0.67 * r * math.sin(math.radians(a))
            if k == 0:
                ax.add_patch(plt.Circle((hx, hy), 17, fc="#30363d", ec=FG, lw=1))
            ax.add_patch(plt.Circle((hx, hy), 9, fc=BG, ec=FG, lw=1))
        lab(ax, x0 + 370, 300, dia, tg, 14)
        lab(ax, x0 + 370, 340, csk, tg, 13)
        lab(ax, x0 + 370, 380, top, tg, 13)
    lab(ax, 40, 610, "In MK-03's Ø40.000-40.025 bore: 0.200-0.250 mm play as drawn, 0.387-0.438 mm from the model",
        "model", 14.5)
    lab(ax, 40, 650, "Plain holes leave the M2 flat heads about 1.2 mm proud: countersink all 30 holes first, about 1 h",
        "estimate", 14.5)
    lab(ax, 40, 690, "Either diameter fits the bore; check MK-03 and MK-04 (0.20-0.25 mm play) when they land",
        "model", 14.5)
    lab(ax, 40, 730, "No blast cabinet is on any list: the 50 W first shot wants a blasted top", "gap", 14.5)
    foot(ax, "review §3 (MK-03, MK-04, MK-05); bought.csv row L8 + bed (source)")
    save(f, "mk05-discs.png")


# ------------------------------------------------------------------------------------------------ shallow-d40.png
OLD_LABEL = "rod gland (MK-07)"
NEW_LABEL = "MK-07 as v4 draws it (skipped)"            # render_stills.py has the same label and sub now
NEW_SUB = "MK-03 well, Ø39.8 plate stack, rod; MK-07 skipped: port plate S (not drawn) replaces it"


def relabel_shallow(path: Path = OUT / "shallow-d40.png"):
    """Redraw render_stills.py's call-out and sub line on the existing still (pyvista isn't on every machine), in its
    own fonts and box style. Does nothing if the still already has the new call-out."""
    im = Image.open(path).convert("RGB")
    W, H = im.size
    d = ImageDraw.Draw(im)
    fl = ImageFont.truetype("DejaVuSans.ttf", 28)
    lx, ly = 1000, 680
    tw = d.textlength(NEW_LABEL, font=fl)
    bx = int(min(max(lx - tw / 2 - 12, 12), W - tw - 36))
    if im.getpixel((bx + 4, ly)) == (22, 27, 34) and im.getpixel((bx, ly)) == (230, 237, 243):
        return                                              # already relabeled
    # the new box is wider than the old one and covers it; the old leader still ends under it
    d.rounded_rectangle([bx, ly - 22, bx + tw + 24, ly + 22], radius=8, fill="#161b22", outline="#e6edf3", width=2)
    d.text((bx + 12, ly - 17), NEW_LABEL, font=fl, fill="#e6edf3")
    # the sub line: blend each column between the band's rows above and below the old text, then write the new one
    px = im.load()
    y0, y1 = 58, 106
    for x in range(W):
        a, b = px[x, y0 - 1], px[x, y1 + 1]
        for y in range(y0, y1 + 1):
            t = (y - y0) / (y1 - y0)
            px[x, y] = tuple(min(a[i], b[i]) for i in range(3))
    d.text((28, 66), NEW_SUB, font=fl, fill="#8b949e")
    im.save(path, optimize=True)


def main():
    OUT.mkdir(exist_ok=True)
    dump_stack()
    dump_hookup()
    head_tilt()
    mk05_discs()
    relabel_shallow()


if __name__ == "__main__":
    main()
