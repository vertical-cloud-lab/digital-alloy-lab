#!/usr/bin/env python3
"""Draw the quick-start pictures for the atomizer viewport cameras (issue 147).

  plug_in_map.png         what plugs in where on each unit's Raspberry Pi 5
  status_2026-12-21.png   how far each camera is from operational, on 21 Dec 2026

The board outline and port positions come from Raspberry Pi's mechanical drawing of the Pi 5
(https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf) and are approximate.
CAM/DISP 1 is the MIPI connector nearer the HDMI ports and CAM/DISP 0 the one nearer the Ethernet
jack, as printed on the board. On 21 Dec the front unit's HQ Camera was on CAM/DISP 0 (its sensor
sits on the I2C bus and CSI receiver that the Pi's device tree names i2c_csi_dsi0 and csi0).

Run: python make_figures.py   (needs matplotlib)
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle, Wedge  # noqa: E402

OUT = Path(__file__).resolve().parent

# Light-mode colors from the dataviz skill's reference palette.
INK, INK2 = "#191919", "#666666"
GRID, BASE = "#e7e7e7", "#c2c2c2"
SCREEN, CAMERA, POWER = "#257de0", "#f47230", "#00b894"  # categorical slots 1, 2, 3
GOOD, WARN = "#0aac23", "#fbb315"  # status: done, partly
BOARD_FILL, BOARD_EDGE = "#e4eee6", "#9fb8a5"
PART_FILL, PART_EDGE = "#f7f7f7", "#9a9a9a"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "text.color": INK})


# --------------------------------------------------------------------------- the board
GPIO_X0, GPIO_PITCH = 8.37, 2.54  # x of pins 1 and 2, then 2.54 mm per pair
GPIO_Y_ODD, GPIO_Y_EVEN = 51.23, 53.77  # pin 1 row (inner), pin 2 row (board edge)

PORTS = {  # name: (x0, y0, x1, y1) in mm, board's bottom-left corner at (0, 0)
    "usbc": (6.7, -1.3, 15.7, 6.3),
    "hdmi0": (22.6, -1.0, 29.0, 6.0),
    "hdmi1": (36.0, -1.0, 42.4, 6.0),
    "cam1": (47.2, 0.7, 50.3, 16.0),
    "cam0": (53.5, 0.7, 56.4, 16.0),
    "eth": (66.7, 1.9, 88.0, 18.2),
    "usb3": (70.9, 22.0, 88.0, 36.2),
    "usb2": (70.9, 40.2, 88.0, 54.5),
}


def gpio_pin(n):
    """Centre of 40-pin header pin n (1-40)."""
    i = (n - 1) // 2
    return GPIO_X0 + GPIO_PITCH * i, (GPIO_Y_ODD if n % 2 else GPIO_Y_EVEN)


def draw_pi(ax, highlight):
    """Pi 5 seen from above, GPIO header at the top. highlight: {port: color}."""
    ax.add_patch(FancyBboxPatch((0, 0), 85, 56, boxstyle="round,pad=0,rounding_size=3",
                                fc=BOARD_FILL, ec=BOARD_EDGE, lw=1.5, zorder=1))
    for x, y in [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]:
        ax.add_patch(Circle((x, y), 1.4, fc="white", ec=BOARD_EDGE, lw=1, zorder=2))
    # chips, faint, so it reads as a board
    for x0, y0, x1, y1 in [(24.6, 14.3, 41.6, 31.3), (25.9, 34.0, 40.5, 44.1),
                           (52.5, 28.9, 64.3, 41.0), (7.3, 35.7, 17.8, 49.0)]:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#d3ddd5", ec="#bccabf", lw=1, zorder=2))
    # GPIO header
    ax.add_patch(Rectangle((7.1, 49.9), 50.8, 5.1, fc="#3a3a3a", ec="#3a3a3a", zorder=2))
    for n in range(1, 41):
        x, y = gpio_pin(n)
        ax.add_patch(Rectangle((x - 0.45, y - 0.45), 0.9, 0.9, fc="#d9c27a", ec="none", zorder=3))
    ax.text(32.5, 47.6, "40-pin header (pin 1 bottom left, pin 2 above it)", ha="center", va="top",
            fontsize=10.5, color=INK2, zorder=4)
    # PoE header
    ax.add_patch(Rectangle((59.1, 7.0), 4.9, 4.9, fc="#3a3a3a", ec="none", zorder=2))
    for name, (x0, y0, x1, y1) in PORTS.items():
        c = highlight.get(name)
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=PART_FILL if c is None else "white",
                               ec=PART_EDGE if c is None else c, lw=1.2 if c is None else 3.2, zorder=5))
    small = dict(fontsize=11.5, color=INK2, zorder=6)
    ax.text(79.4, 47.4, "USB 2", ha="center", va="center", **small)
    ax.text(79.4, 29.1, "USB 3", ha="center", va="center", **small)
    ax.text(77.4, 10.0, "Ethernet", ha="center", va="center", **small)
    ax.text(11.2, 8.0, "USB-C\npower", ha="center", va="bottom", fontsize=11.5, zorder=6,
            color=INK if "usbc" in highlight else INK2)
    ax.text(25.8, 7.5, "HDMI0", ha="center", va="bottom", **small)
    ax.text(39.2, 7.5, "HDMI1", ha="center", va="bottom", fontsize=11.5, zorder=6,
            color=INK if "hdmi1" in highlight else INK2, weight="bold" if "hdmi1" in highlight else "normal")
    for name, x, ha in [("cam1", 46.5, "right"), ("cam0", 57.1, "left")]:
        ax.text(x, 8.6, "CAM/DISP " + name[-1], rotation=90, ha=ha, va="center", fontsize=11.5,
                zorder=6, color=INK if name in highlight else INK2,
                weight="bold" if name in highlight else "normal")


def elbow(ax, start, mid_y, end, color, dashed=False, lw=3.2):
    """Line from a port straight down (or up) to mid_y, across, then to the label."""
    (x0, y0), (x1, y1) = start, end
    ax.plot([x0, x0, x1, x1], [y0, mid_y, mid_y, y1], color=color, lw=lw, zorder=4,
            linestyle=(0, (4, 2.5)) if dashed else "-", solid_capstyle="round",
            dash_capstyle="round")


def label(ax, x, top, width, title, body, color, tag=None, tag_color=None):
    """Label box centered on x with its top at `top`: a colored bar (what kind of cable), text in ink."""
    n = body.count("\n") + 1
    height = 10.4 + 3.35 * n
    left = x - width / 2
    ax.add_patch(FancyBboxPatch((left, top - height), width, height,
                                boxstyle="round,pad=0,rounding_size=1.5", fc="white", ec=BASE,
                                lw=1.2, zorder=7))
    ax.add_patch(Rectangle((left, top - height), 1.6, height, fc=color, ec="none", zorder=8))
    ax.text(left + 3.6, top - 2.0, title, ha="left", va="top", fontsize=16.5, weight="bold", zorder=9)
    ax.text(left + 3.6, top - 7.6, body, ha="left", va="top", fontsize=14, linespacing=1.35, zorder=9)
    if tag:
        ax.text(left + width - 2.0, top - height + 2.0, tag, ha="right", va="bottom", fontsize=13.5,
                weight="bold", color=INK if tag_color == WARN else "white", zorder=10,
                bbox=dict(boxstyle="round,pad=0.3,rounding_size=0.6", fc=tag_color, ec="none"))
    return top - height


def warning_icon(ax, x, y, s):
    ax.add_patch(Polygon([(x, y + s), (x - s * 0.58, y), (x + s * 0.58, y)], closed=True,
                         fc=WARN, ec="none", zorder=5))
    ax.text(x, y + s * 0.36, "!", ha="center", va="center", fontsize=19, weight="bold", zorder=6)


def plug_in_map():
    W, S = 16.0, 0.08  # figure width (in) and inches per unit (mm on the board)
    X0, X1 = -40, 160
    parts = [("head", 0.0, 41.0), ("front", -42.0, 80.0), ("lefttop", -47.0, 86.0)]
    H = sum((y1 - y0) * S for _, y0, y1 in parts)
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.patch.set_facecolor("white")
    axes, top = {}, H
    for name, y0, y1 in parts:
        h = (y1 - y0) * S
        ax = fig.add_axes([0, (top - h) / H, 1, h / H])
        ax.set_xlim(X0, X1)
        ax.set_ylim(y0, y1)
        ax.axis("off")
        axes[name], top = ax, top - h

    # ---- header: title, the one rule, the cable, the key
    hd = axes["head"]
    hd.text(-36, 39.0, "What plugs in where", fontsize=29, weight="bold", va="top")
    hd.text(-36, 32.4, "Each unit is one Raspberry Pi 5, seen here from above.", fontsize=16.5,
            color=INK2, va="top")
    warning_icon(hd, -31.5, 15.4, 8.0)
    hd.text(-24.5, 25.8, "Unplug the Pi's power before plugging in\nor unplugging any ribbon cable.",
            fontsize=17.5, weight="bold", va="top", linespacing=1.3)
    hd.text(-24.5, 16.2, "Cameras are only found when the Pi starts.", fontsize=15.5, va="top")
    cx, cy = 86.0, 20.0
    hd.add_patch(Polygon([(cx, cy - 4.0), (cx + 9, cy - 4.0), (cx + 13, cy - 2.9), (cx + 46, cy - 2.9),
                          (cx + 46, cy + 2.9), (cx + 13, cy + 2.9), (cx + 9, cy + 4.0), (cx, cy + 4.0)],
                         closed=True, fc="#efe6cf", ec="#b9a77b", lw=1.2, zorder=2))
    hd.add_patch(Rectangle((cx, cy - 4.0), 3.2, 8.0, fc="#c9a227", ec="none", zorder=3))
    hd.add_patch(Rectangle((cx + 42.8, cy - 2.9), 3.2, 5.8, fc="#c9a227", ec="none", zorder=3))
    hd.text(cx + 23, cy + 6.4, "Standard–Mini camera cable, one per camera", ha="center", va="bottom",
            fontsize=15, weight="bold")
    hd.text(cx + 1.6, cy - 5.8, "wide end:\nthe camera", ha="center", va="top", fontsize=13.5)
    hd.text(cx + 44.4, cy - 5.8, "narrow end:\nthe Pi 5", ha="center", va="top", fontsize=13.5)
    hd.text(cx + 23, cy - 5.8, "200, 300 or 500 mm.\nThe one in the camera's\nbox doesn't fit a Pi 5.",
            ha="center", va="top", fontsize=12.5, color=INK2)
    ky = 2.8
    for i, (c, name, dashed) in enumerate([(CAMERA, "camera", False), (SCREEN, "screen", False),
                                           (POWER, "power", False), (CAMERA, "still to plug in", True)]):
        x = -36 + i * 34
        hd.plot([x, x + 8], [ky, ky], color=c, lw=3.2, linestyle=(0, (4, 2.5)) if dashed else "-",
                solid_capstyle="round", dash_capstyle="round")
        hd.text(x + 10.5, ky, name, va="center", fontsize=15)
    hd.plot([X0 + 4, X1 - 4], [0.3, 0.3], color=GRID, lw=1.5)

    # ---- the front unit (the HMI Pi)
    a1 = axes["front"]
    a1.text(-36, 77.5, "Front port unit", fontsize=23, weight="bold", va="top")
    a1.text(-36, 70.8, "The HMI Pi (labeled 6ktj). It's on the network and its screen works.\n"
                       "Only the Camera Module 3 Wide is still to plug in.",
            fontsize=15.5, color=INK2, va="top", linespacing=1.4)
    draw_pi(a1, {"usbc": POWER, "hdmi1": SCREEN, "cam1": CAMERA, "cam0": CAMERA, "usb2": POWER})
    elbow(a1, (11.2, -1.3), -7, (-15, -14), POWER)
    label(a1, -15, -14, 44, "27 W USB-C supply", "5 V, 5 A. A phone\ncharger isn't enough.", POWER)
    elbow(a1, (39.2, -1.0), -7, (36, -14), SCREEN)
    label(a1, 36, -14, 46, "5 in HDMI screen", "HDMI1: the micro-HDMI\nfurther from the USB-C.\n"
                                               "Leave it as it is.", SCREEN)
    elbow(a1, (48.8, 0.7), -10, (86, -14), CAMERA, dashed=True)
    label(a1, 86, -14, 46, "Camera Module 3 Wide", "CAM/DISP 1: the slot\nnearer the HDMI ports.",
          CAMERA, tag="to do", tag_color=WARN)
    elbow(a1, (55.0, 0.7), -5, (134, -14), CAMERA)
    label(a1, 134, -14, 46, "HQ Camera (M12)", "CAM/DISP 0: the slot\nnearer the Ethernet.\n"
                                               "In now (checked 21 Dec).", CAMERA, tag="in", tag_color=GOOD)
    a1.plot([88.0, 100], [47.4, 47.4], color=POWER, lw=3.2, zorder=4, solid_capstyle="round")
    label(a1, 128, 56, 56, "Screen's USB lead", "5 V for the screen, from\nany USB port on the Pi.", POWER)
    a1.plot([88.3, 99], [10.0, 10.0], color=BASE, lw=1.5, zorder=4)
    a1.text(100.5, 14.6, "Network: the Pi rejoins the\nlab's tailnet by itself, over\n"
                         "its Wi-Fi or a cable here.", fontsize=13.5, color=INK2, va="top", linespacing=1.35)

    # ---- the left and top units
    a2 = axes["lefttop"]
    a2.text(-36, 83.5, "Left door and top lid units", fontsize=23, weight="bold", va="top")
    a2.text(-36, 76.8, "The same on both. Their Pis aren't chosen yet: Sterling adds each new\n"
                       "Pi to the tailnet. Don't copy another Pi's memory card.",
            fontsize=15.5, color=INK2, va="top", linespacing=1.4)
    draw_pi(a2, {"usbc": POWER, "cam1": SCREEN, "cam0": CAMERA})
    x2, y2 = gpio_pin(2)
    x6, y6 = gpio_pin(6)
    a2.plot([x2, x2, 96], [y2, 62.4, 62.4], color="#d43c3c", lw=3.0, zorder=6, solid_capstyle="round")
    a2.plot([x6, x6, 96], [y6, 59.2, 59.2], color="#202020", lw=3.0, zorder=6, solid_capstyle="round")
    a2.add_patch(Circle((x2, y2), 0.95, fc="#d43c3c", ec="white", lw=1, zorder=7))
    a2.add_patch(Circle((x6, y6), 0.95, fc="#202020", ec="white", lw=1, zorder=7))
    label(a2, 126, 70, 60, "Left unit only: screen power", "red wire to pin 2 (5 V)\n"
                                                           "black wire to pin 6 (ground)", POWER)
    elbow(a2, (11.2, -1.3), -7, (-15, -14), POWER)
    label(a2, -15, -14, 44, "27 W USB-C supply", "One for each Pi.", POWER)
    elbow(a2, (48.8, 0.7), -10, (50, -14), SCREEN)
    label(a2, 50, -14, 62, "Screen: CAM/DISP 1", "Left: Touch Display 2 (5 in);\n"
                                                  "its Pi 5 cable is in its box.\n"
                                                  "Top: 2.8 in DSI screen; Claude\n"
                                                  "adds a settings line for it.", SCREEN)
    elbow(a2, (55.0, 0.7), -5, (125, -14), CAMERA)
    label(a2, 125, -14, 62, "Camera: CAM/DISP 0", "Left: Camera Module 3 Wide\n"
                                                   "Top: HQ Camera + 16 mm lens", CAMERA)
    a2.text(-36, -45.0, "Board drawn from Raspberry Pi's mechanical drawing of the Pi 5; positions are "
                        "approximate. The port names are printed on the board.", fontsize=12, color=INK2)

    fig.savefig(OUT / "plug_in_map.png", dpi=100, facecolor="white")
    plt.close(fig)


# --------------------------------------------------------------------------- status grid
DONE, PART, TODO, NA = "done", "partly", "not yet", "n/a"

UNITS = [  # column title, what it watches
    ("Front port", "the plate, and where\nthe stream lands"),
    ("Left door", "side view: stream on\nplate or sonotrode?"),
    ("Top lid", "the melt in the\ncrucible"),
    ("HMI + furnace", "their readings and\nerrors (#151 plan)"),
]

STAGES = [  # row title, then one (state, note) per unit
    ("Parts in hand", [
        (PART, "screen, HQ, lens in;\nWide: no arrival posted"),
        (TODO, "no arrival posted:\nWide, Touch Display 2"),
        (TODO, "no arrival posted:\nHQ, 16 mm, 2.8 in"),
        (TODO, "parts list drawn\nNov 28; none bought")]),
    ("Pi on the tailnet", [
        (DONE, "the HMI Pi (1 GB;\n4 GB one to swap in)"),
        (TODO, "not chosen"),
        (TODO, "not chosen"),
        (TODO, "HMI Pi is taken; panel\nPi off since Nov 9")]),
    ("Cameras plugged in", [
        (PART, "HQ in CAM/DISP 0;\nWide still to go in"),
        (TODO, ""), (TODO, ""), (TODO, "")]),
    ("Screen shows them", [
        (PART, "screen works;\nviewer not installed"),
        (TODO, ""), (TODO, ""),
        (NA, "no screen of its own")]),
    ("Streams to YouTube", [
        (TODO, "not written yet"), (TODO, ""), (TODO, ""), (TODO, "")]),
    ("Mount fitted", [
        (TODO, "drawn; measure the\nmachine first"),
        (TODO, "drawn, not printed"),
        (TODO, "drawn, not printed"),
        (TODO, "drawn, not bought")]),
    ("Aimed and focused", [
        (TODO, "HQ needs a holder\ntilted ~24° down"),
        (TODO, ""), (TODO, ""), (TODO, "")]),
    ("Works in a real run", [
        (TODO, ""), (TODO, ""), (TODO, ""),
        (TODO, "numbers readable\nfrom the video")]),
]


def status_icon(ax, x, y, state, r=0.2):
    """Status mark for an axes whose y runs downward."""
    if state == DONE:
        ax.add_patch(Circle((x, y), r, fc=GOOD, ec="none", zorder=3))
        ax.plot([x - r * 0.48, x - r * 0.1, x + r * 0.5], [y + r * 0.02, y + r * 0.4, y - r * 0.4],
                color="white", lw=2.8, zorder=4, solid_capstyle="round", solid_joinstyle="round")
    elif state == PART:
        ax.add_patch(Circle((x, y), r, fc="white", ec=WARN, lw=2.6, zorder=3))
        ax.add_patch(Wedge((x, y), r, 90, 270, fc=WARN, ec="none", zorder=4))
    elif state == TODO:
        ax.add_patch(Circle((x, y), r, fc="white", ec=BASE, lw=2.4, zorder=3))
    else:
        ax.plot([x - r * 0.7, x + r * 0.7], [y, y], color=BASE, lw=2.8, zorder=3)


def status_grid():
    n_rows, n_cols = len(STAGES), len(UNITS)
    lab_w, col_w, row_h, head_h = 3.55, 3.05, 0.84, 1.3
    top, foot = 1.72, 2.25
    W = lab_w + n_cols * col_w + 0.25
    H = top + head_h + n_rows * row_h + foot
    fig = plt.figure(figsize=(W, H), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")

    ax.text(0.3, 0.28, "How far each camera is from operational", fontsize=27, weight="bold", va="top")
    ax.text(0.3, 0.86, "As of 21 Dec 2026. A unit is ready when its whole column is ticked.",
            fontsize=16.5, color=INK2, va="top")
    kx = 0.3
    for state, name in [(DONE, "done"), (PART, "partly"), (TODO, "not yet"), (NA, "doesn't apply")]:
        status_icon(ax, kx + 0.17, 1.45, state, r=0.15)
        ax.text(kx + 0.42, 1.45, name, va="center", fontsize=15)
        kx += 0.62 + 0.13 * len(name) + 0.35

    y0 = top
    for j, (name, watches) in enumerate(UNITS):
        x = lab_w + j * col_w
        ax.text(x + 0.18, y0 + 0.12, name, fontsize=17.5, weight="bold", va="top")
        ax.text(x + 0.18, y0 + 0.52, "watches " + watches, fontsize=13.5, color=INK2, va="top",
                linespacing=1.3)
    ax.plot([0.3, W - 0.25], [y0 + head_h, y0 + head_h], color=BASE, lw=1.5)
    for i, (stage, cells) in enumerate(STAGES):
        y = y0 + head_h + i * row_h
        if i:
            ax.plot([0.3, W - 0.25], [y, y], color=GRID, lw=1.2)
        ax.text(0.3, y + row_h / 2, f"{i + 1}  {stage}", fontsize=16, va="center", weight="bold")
        for j, (state, note) in enumerate(cells):
            x = lab_w + j * col_w
            status_icon(ax, x + 0.36, y + row_h / 2, state)
            if note:
                ax.text(x + 0.68, y + row_h / 2, note, fontsize=14, va="center",
                        color=INK if state != NA else INK2, linespacing=1.25)
    yb = y0 + head_h + n_rows * row_h
    ax.plot([0.3, W - 0.25], [yb, yb], color=BASE, lw=1.5)
    ax.text(0.3, yb + 0.26, "Then a sign-off test (Claude's suggestion; Sterling to confirm)", fontsize=16,
            weight="bold", va="top")
    ax.text(0.3, yb + 0.72,
            "•  power on: every screen shows its cameras within a minute, with no keyboard\n"
            "•  every camera is live on YouTube, and comes back by itself after the plug is pulled\n"
            "•  take a unit off and put it back: the picture matches its saved reference\n"
            "•  during a run: plate and landing point on the front and left screens, the melt on the top\n"
            "    one, the HMI's numbers readable; no faces or passwords in any frame",
            fontsize=14, va="top", linespacing=1.45)
    fig.savefig(OUT / "status_2026-12-21.png", dpi=100, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plug_in_map()
    status_grid()
    print("wrote", OUT / "plug_in_map.png", "and", OUT / "status_2026-12-21.png")
