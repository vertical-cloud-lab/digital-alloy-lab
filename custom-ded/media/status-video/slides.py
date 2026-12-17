"""One 1920 x 1080 picture a scene for the copper DED status video (issue 524): charts drawn from onscreen.py, the
study's committed figures (melt-pool, campaign twin, Pareto fronts), its CAD renders, and question cards. For the
animation's scenes it draws the frame the clip plays in (title band, white surround). Scene order, titles and
narration are in scenes.py.

    /tmp/venv312/bin/python slides.py            # $CUV_SCRATCH/slides/<scene id>.png (default /tmp/cuv) and contact.png

Look, as in the desktop LPBF's $35,000 video: Inter; titles 64 px, everything else at least 48 px (the helpers refuse
smaller; the committed figures are shown at their saved size or larger). Colors: the dataviz skill's
reference palette on white, checked with its validate_palette.js (--pairs all: worst CVD dE 12.6, normal-vision
floor 23.0). The DED is blue #257de0 and the LPBF orange #f47230, as in the study's own twin figure. Orange and aqua
are under 3:1 on white, so every mark in a series color carries a text label in ink, and text is never in a series
color. Renders and animation frames are labeled as such.
"""
from __future__ import annotations

import os
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageChops, ImageDraw, ImageFont  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import onscreen as O  # noqa: E402
import scenes as SC  # noqa: E402

SCR = pathlib.Path(os.environ.get("CUV_SCRATCH", "/tmp/cuv"))
OUTDIR = SCR / "slides"
W, H = 1920, 1080
TOP = 170                       # title area; the picture area is below it
MARGIN = 96
TITLE_PX, BODY_PX = 64, 48
INK, INK2, GRID, AXIS, MUTED, WASH = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#b4b4b4", "#f4f6f8"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
DED, LPBF = BLUE, ORANGE
FONT_DIR = pathlib.Path("/usr/share/fonts/opentype/inter")
FONTS = {"regular": "Inter-Regular.otf", "medium": "Inter-Medium.otf", "semibold": "Inter-SemiBold.otf",
         "bold": "Inter-Bold.otf"}
PX_PER_PT = 100 / 72
TEXT_LOG = []                   # every text size drawn, checked at the end
CLIP_BOX = (151, TOP, 1618, 910)   # where compose.py puts the animation: x, y, w, h (16:9 under the title)


def font(px, weight="regular"):
    return ImageFont.truetype(str(FONT_DIR / FONTS[weight]), int(px))


def pt(px):
    return px / PX_PER_PT


def text(d, xy, s, px=BODY_PX, weight="regular", fill=INK, anchor="la"):
    assert px >= BODY_PX, (s, px)
    TEXT_LOG.append(px)
    d.text(xy, s, font=font(px, weight), fill=fill, anchor=anchor)


def wrap(s, px, width, weight="regular"):
    f = font(px, weight)
    lines, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def para(d, xy, s, width, px=BODY_PX, weight="regular", fill=INK, lead=1.3):
    x, y = xy
    for line in wrap(s, px, width, weight):
        text(d, (x, y), line, px, weight, fill)
        y += int(px * lead)
    return y


def canvas(title, tag=None):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    room = W - 2 * MARGIN - (font(BODY_PX, "medium").getlength(tag) + 48 if tag else 0)
    if title:
        TEXT_LOG.append(TITLE_PX)
        assert font(TITLE_PX, "semibold").getlength(title) <= room, f"title too long: {title}"
        d.text((MARGIN, 88), title, font=font(TITLE_PX, "semibold"), fill=INK, anchor="lm")
    if tag:
        text(d, (W - MARGIN, 88), tag, weight="medium", fill=INK2, anchor="rm")
    return im, d


def money(v):
    """Round to the nearest $500 above $1,000 (the repo's rule for prose and the video)."""
    if abs(v) > 1000:
        v = round(v / 500) * 500
    return f"${v:,.0f}"


def mpl():
    for f in FONTS.values():
        fm.fontManager.addfont(str(FONT_DIR / f))
    plt.rcParams.update({
        "font.family": "Inter", "font.size": pt(BODY_PX), "text.color": INK, "axes.edgecolor": AXIS,
        "axes.labelcolor": INK2, "axes.labelsize": pt(BODY_PX), "axes.linewidth": 1.2,
        "axes.spines.top": False, "axes.spines.right": False, "xtick.color": INK2, "ytick.color": INK2,
        "xtick.labelsize": pt(BODY_PX), "ytick.labelsize": pt(BODY_PX), "xtick.major.size": 0,
        "ytick.major.size": 0, "xtick.major.pad": 12, "ytick.major.pad": 16, "grid.color": GRID,
        "grid.linewidth": 1.2, "figure.dpi": 100, "savefig.dpi": 100, "figure.facecolor": "white",
        "axes.facecolor": "white"})


def paste_fig(im, fig, xy=(0, TOP)):
    p = OUTDIR / "_fig.png"
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    im.paste(Image.open(p).convert("RGB"), xy)


def trim(img, pad=16):
    """Crop a render to its content (white background)."""
    bg = Image.new("RGB", img.size, (255, 255, 255))
    box = ImageChops.difference(img, bg).convert("L").point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        return img
    x0, y0, x1, y1 = box
    return img.crop((max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad)))


def fit(r, w, h):
    s = min(w / r.width, h / r.height)
    return r.resize((int(r.width * s), int(r.height * s)), Image.LANCZOS)


def asset(path):
    return Image.open(ROOT / path).convert("RGB")


def tile(d, box, big, caption, accent=None):
    """A stat tile: wash background, a big number in ink, a caption in ink2, an optional accent rule in a series
    color on the left (identity only; the text is in ink)."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=16, fill=WASH)
    if accent:
        d.rounded_rectangle((x0, y0, x0 + 10, y1), radius=4, fill=accent)
    TEXT_LOG.append(88)
    d.text((x0 + 44, y0 + 36), big, font=font(88, "bold"), fill=INK, anchor="la")
    para(d, (x0 + 44, y0 + 150), caption, x1 - x0 - 88, fill=INK2, lead=1.25)


# ---- the pictures ------------------------------------------------------------------------------------------------
def v_title_card(s):
    im, d = canvas(None)
    poster = fit(asset("custom-ded/media/poster.png"), 940, 529)
    px0, py0 = W - MARGIN - poster.width, 250
    im.paste(poster, (px0, py0))
    text(d, (px0, py0 + poster.height + 22), "Still from the animation (CAD, not a photo)", fill=INK2)
    TEXT_LOG.append(84)
    y = 236
    for line in ["Copper DED or", "aluminum LPBF", "first?"]:
        d.text((MARGIN, y), line, font=font(84, "bold"), fill=INK, anchor="la")
        y += 104
    y += 30
    text(d, (MARGIN, y), f"Issue {O.val('issue')} · PR {O.val('pr')}", weight="semibold")
    y += 84
    y = para(d, (MARGIN, y), "A one-day design study.", px0 - MARGIN - 60, fill=INK2)
    y = para(d, (MARGIN, y), "Nothing bought, built or quoted.", px0 - MARGIN - 60, fill=INK2)
    para(d, (MARGIN, y), "Not yet reviewed by the LSO, EHS or Facilities.", px0 - MARGIN - 60, fill=INK2)
    return im


def v_answer(s):
    im, d = canvas(s["title"])
    TEXT_LOG.append(96)
    d.text((MARGIN, 205), "Don't switch. Build both.", font=font(96, "bold"), fill=INK, anchor="la")
    rows = [(LPBF, "1", "Aluminum LPBF first, as decided"), (DED, "2", "Copper DED second")]
    y = 345
    for col, n, label in rows:
        d.rounded_rectangle((MARGIN, y, MARGIN + 14, y + 80), radius=4, fill=col)
        TEXT_LOG.append(68)
        d.text((MARGIN + 50, y + 40), n, font=font(68, "bold"), fill=INK, anchor="lm")
        d.text((MARGIN + 115, y + 40), label, font=font(68, "semibold"), fill=INK, anchor="lm")
        y += 106
    y += 34
    text(d, (MARGIN, y), "Start the DED's slow steps now:", weight="semibold")
    y = para(d, (MARGIN, y + 66), "the new circuit, a trial at Mines and Utah, the back-reflection study and the CAD "
                                  "children.", W - 2 * MARGIN, fill=INK2)
    y += 34
    text(d, (MARGIN, y), "Start building it", weight="semibold")
    y = para(d, (MARGIN, y + 66), "when the LPBF prints its first bars or the ONR YIP is funded, whichever comes first.",
             W - 2 * MARGIN, fill=INK2)
    assert y <= H - 40, y
    return im


def range_rows(ax, rows, xmax, fmt):
    """Horizontal low-expected-high rows: a 12 px rounded range bar in the series color (35 % opacity), a dot at
    the expected value with a white ring. The numbers sit in a column right of the plot, in ink: the expected value
    (semibold) over its range (ink2). rows: (label, color, low, exp, high, value_label, range_label)."""
    n = len(rows)
    for i, (label, col, lo, ex, hi, vlab, rlab) in enumerate(rows):
        y = n - 1 - i
        if lo is not None:
            ax.plot([lo, hi], [y, y], color=col, lw=12, solid_capstyle="round", alpha=0.35, zorder=2)
        ax.plot([ex], [y], "o", ms=26, color=col, mec="white", mew=3, zorder=3)
        tr = ax.get_yaxis_transform()
        ax.text(1.04, y + (0.13 if rlab else 0), esc(vlab), transform=tr, ha="left", va="center",
                fontsize=pt(BODY_PX), fontweight="semibold", color=INK, clip_on=False)
        if rlab:
            ax.text(1.04, y - 0.25, esc(rlab), transform=tr, ha="left", va="center", fontsize=pt(BODY_PX),
                    color=INK2, clip_on=False)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(0, xmax)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(fmt))


def esc(s):
    """matplotlib reads a pair of dollar signs as math; escape them."""
    return s.replace("$", r"\$")


def v_weeks(s):
    im, d = canvas(s["title"])
    rows = []
    for key, label, col in [("lpbf_weeks", "Al LPBF", LPBF), ("ded_weeks_1", f"DED, {O.val('ir800_w')} W pick", DED),
                            ("ded_weeks_cuded1", "CuDED-1", DED), ("ded_weeks_2", f"{O.val('ir800_w')} W pick, 2 students", DED)]:
        lo, ex, hi = O.val(key)
        rows.append((label, col, lo, ex, hi, f"{ex:.1f} weeks", f"{lo:.1f}–{hi:.1f}"))
    fig = plt.figure(figsize=(W / 100, 7.0), dpi=100)
    ax = fig.add_axes([0.31, 0.215, 0.44, 0.76])
    range_rows(ax, rows, 40, lambda v, _: f"{v:.0f}")
    ax.set_xlabel("Working weeks from the order to the first part")
    paste_fig(im, fig, (0, TOP))
    para(d, (MARGIN, TOP + 712), f"LPBF: sub-size E8 bars. DED: first dense wall, one student at "
                                 f"{O.val('student_hours')}\u00a0h\u00a0a\u00a0week unless noted, approvals after the build "
                                 "(slower by construction).", W - 2 * MARGIN, fill=INK2)
    return im


def v_notready(s):
    im, d = canvas(s["title"])
    a, b = O.val("bom_est")
    c, e = O.val("cad_env")
    v, amp = O.val("circuit")
    w0, w1 = O.val("ded_weeks_readme")
    gx, gy, tw, th, gap = MARGIN, TOP + 20, (W - 2 * MARGIN - 40) // 2, 400, 40
    tiles = [(f"{w0}–{w1} weeks", f"to the first dense wall, one student at {O.val('student_hours')}\u00a0h\u00a0a\u00a0week "
                                  f"(about {O.val('ded_two_approx')} with two)"),
             (f"{a} of {b}", "BOM lines are still estimates"),
             (f"{c} of {e}", "machine parts are still envelopes in the CAD"),
             (f"{v}, {amp}", "new circuit for the 1 kW laser, or an interlocked panel on the atomizer's transformer")]
    for i, (big, cap) in enumerate(tiles):
        x = gx + (i % 2) * (tw + gap)
        y = gy + (i // 2) * (th + gap)
        tile(d, (x, y, x + tw, y + th), big, cap, accent=DED)
    return im


def v_clip(s):
    im, d = canvas(s["title"], tag="Animation, illustrative")
    x, y, w, h = CLIP_BOX
    d.rectangle((x, y, x + w - 1, y + h - 1), fill="#e9ebee")   # under the clip; hidden once it plays
    return im


def v_cad(s):
    im, d = canvas(s["title"], tag="Renders")
    left = fit(trim(asset("custom-ded/cad/out/render-machine.png")), 820, 560)
    right = fit(trim(asset("custom-ded/cad/out/variant-rack/render-rack.png")), 820, 560)
    cx = [MARGIN + 410, W - MARGIN - 410]
    for img, c in zip([left, right], cx):
        im.paste(img, (c - img.width // 2, TOP + 10 + (560 - img.height) // 2))
    y = TOP + 590
    fw, fd = O.val("rack_footprint")
    c0, c1 = O.val("rack_cost")
    lines = [[("Baseline", "semibold", INK), (f"{O.val('height_base'):,} mm tall, about {O.val('mass')} kg", "regular", INK2),
              (f"fiber bend about {O.val('bend_base')} mm with the", "regular", INK2),
              ("real laser's connectors (estimates)", "regular", INK2)],
             [("Laser and controls in a 19-inch rack", "semibold", INK),
              (f"{O.val('height_rack'):,} mm tall, {O.val('rack_clash')} clashes, {O.val('bend_rack')} mm bend",
               "regular", INK2),
              (f"{fw:,} × {fd} mm of floor with the rack", "regular", INK2),
              (f"adds about {money(c0)}–{money(c1)[1:]} (estimates)", "regular", INK2)]]
    for c, col in zip(cx, lines):
        for i, (s_, wgt, fill) in enumerate(col):
            assert font(BODY_PX, wgt).getlength(s_) <= 2 * min(c - MARGIN + 40, W - MARGIN - c + 40), s_
            text(d, (c, y + i * 62), s_, weight=wgt, fill=fill, anchor="ma")
    assert y + 4 * 62 <= H - 20, y
    return im


def v_cost(s):
    im, d = canvas(s["title"])
    rows = []
    for key, label, col in [("cost_lpbf", "Al LPBF, all-in", LPBF), ("cost_ded", "CuDED-1, all-in", DED),
                            ("cost_bom", "CuDED-1, audited BOM", DED)]:
        lo, ex, hi = O.val(key)
        rows.append((label, col, lo / 1000, ex / 1000, hi / 1000, money(ex), f"{money(lo)}–{money(hi)[1:]}"))
    fig = plt.figure(figsize=(W / 100, 6.0), dpi=100)
    ax = fig.add_axes([0.31, 0.25, 0.43, 0.71])
    range_rows(ax, rows, 180, lambda v, _: f"\\${v:.0f}k")
    ax.set_xticks([0, 50, 100, 150])
    ax.set_xlabel("Cost: low, expected (dot) and high")
    paste_fig(im, fig, (0, TOP))
    lo, hi = O.val("not_carried")
    y = para(d, (MARGIN, TOP + 616), "Not built alike: the LPBF's all-in counts labor but not facility work; "
                                     "CuDED-1's counts facility work and approvals but not labor.", W - 2 * MARGIN,
             fill=INK2)
    para(d, (MARGIN, y + 14), f"Not in the BOM yet: return photodiode, tilt mount, rack, freight and duty, about "
                              f"{money(lo)}–{money(hi)[1:]} (estimate).", W - 2 * MARGIN, fill=INK2)
    return im


# The melt-pool figure's cells (pixels in the committed PNG, 1340 x 602): columns IR..PTA, rows Pure Cu..Al 6061
MP_LEFT, MP_RIGHT, MP_COLW = (178, 685), (787, 1294), None
MP_TOP, MP_BOT = 67, 492


def v_meltpool(s):
    im, d = canvas(s["title"], tag="Model")
    fig_img = asset("custom-ded/sim/meltpool/figures/min_power_summary.png")
    scale = min((W - 2 * MARGIN + 40) / fig_img.width, (H - TOP - 90) / fig_img.height)
    big = fig_img.resize((int(fig_img.width * scale), int(fig_img.height * scale)), Image.LANCZOS)
    ox, oy = (W - big.width) // 2, TOP + 6
    im.paste(big, (ox, oy))
    row_h = (MP_BOT - MP_TOP) / 7
    for x0, x1 in (MP_LEFT, MP_RIGHT):
        col_w = (x1 - x0) / 5
        bx0, bx1 = x0, x0 + col_w
        by0, by1 = MP_TOP + 2 * row_h, MP_TOP + 5 * row_h          # CuNi 90/10, CuNi 70/30, NAB
        d.rounded_rectangle((ox + bx0 * scale - 4, oy + by0 * scale - 4, ox + bx1 * scale + 4, oy + by1 * scale + 4),
                            radius=8, outline=ORANGE, width=7)
    para(d, (MARGIN, oy + big.height + 6), "Boxed: IR for CuNi and NAB. 1 kW covers their walls.",
         W - 2 * MARGIN, fill=INK)
    return im


def v_safety(s):
    im, d = canvas(s["title"])
    head = fit(trim(asset("custom-ded/cad/out/render-head.png"), pad=0), 470, 640)
    hx = W - MARGIN - head.width
    im.paste(head, (hx, TOP + 30))
    text(d, (hx + head.width // 2, TOP + 30 + head.height + 16), "Render: the head", fill=INK2, anchor="ma")
    a, b = O.val("hazard_m")
    w0, w1 = O.val("backrefl_w")
    t0, t1 = O.val("tilt")
    f0, f1 = O.val("fume")
    tw = hx - MARGIN - 50
    c0, c1 = O.val("fiber_core")
    tiles = [(f"{a}–{b} m", "Beam and copper mirror stay above the eye limit: a Class 1 enclosure."),
             (f"{w0}–{w1} W", f"back toward a {c0} µm core (CuDED-1's {c1} µm not run yet). Asks for a "
                              f"{t0}–{t1}° tilt and a return photodiode."),
             (f"{f0}–{f1:g} %", "of the nickel fume must be caught at the source.")]
    y = TOP + 16
    for big, cap in tiles:
        hgt = 150 + 62 * len(wrap(cap, BODY_PX, tw - 88))
        tile(d, (MARGIN, y, MARGIN + tw, y + hgt), big, cap, accent=DED)
        y += hgt + 20
    assert y - 20 <= H - 24, f"safety tiles run to {y - 20}"
    return im


def v_twin(s):
    im, d = canvas(s["title"], tag="Model")
    fig_img = asset("custom-ded/compare/img/twin.png")
    big = fit(fig_img, W, H - TOP - 196)
    ox = (W - big.width) // 2
    im.paste(big, (ox, TOP - 4))
    one, both = O.val("twin_hours_both")
    y = para(d, (MARGIN, TOP - 4 + big.height + 4), f"People: {one}\u00a0h\u00a0a\u00a0week for one machine, {both} for "
                                                     f"both; {O.val('twin_feeders')} DED feeders. It counts a DED pad and "
                                                     "an LPBF coupon the same, though they answer different questions. A "
                                                     f"blended feed lifts the LPBF to {O.val('blended')} a year.",
             W - 2 * MARGIN, fill=INK2, lead=1.2)
    assert y <= H - 8, y
    return im


def v_feeders(s):
    im, d = canvas(s["title"])
    (r3lo, r3hi), r4, r5 = O.val("reach")
    fig = plt.figure(figsize=(W / 100, 6.3), dpi=100)
    ax = fig.add_axes([0.25, 0.22, 0.70, 0.72])
    ys = [2, 1, 0]
    vals = [(r3lo + r3hi) / 2, r4, r5]
    cols = [DED, MUTED, MUTED]
    labels = ["3 (CuDED-1)", "best 4", "5"]
    texts = [f"{r3lo}–{r3hi} %", f"{r4} %", f"{r5} %"]
    for y, v, c, t in zip(ys, vals, cols, texts):
        ax.barh(y, v, height=0.56, color=c, edgecolor="white", linewidth=2, zorder=2)
        ax.text(v + 1.5, y, t, va="center", ha="left", fontsize=pt(BODY_PX), fontweight="semibold", color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 112)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f} %"))
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Share of the Cu-Ni-Al-Fe-Mn box the feeders reach")
    ax.set_ylabel("Feeders", labelpad=20)
    paste_fig(im, fig, (0, TOP))
    para(d, (MARGIN, TOP + 660), f"Two more disc feeders: about {money(O.val('two_more'))}, plus a fifth channel "
                                 f"(the design stops at {O.val('stops_at_four')}).", W - 2 * MARGIN, fill=INK2)
    return im


def v_pareto(s):
    im, d = canvas(s["title"], tag="Model")
    fig_img = asset("custom-ded/fast-track/img/cost_vs_weeks_fronts.png")
    big = fig_img if fig_img.height <= H - TOP - 120 else fit(fig_img, W, H - TOP - 120)
    ox = (W - big.width) // 2
    im.paste(big, (ox, TOP - 20))
    y = TOP - 20 + big.height + 4
    colw = (W - 2 * MARGIN) / 3
    picks = [("Pulsed MIG, booth", "mig"), ("TIG, cold Cu wire", "tig"), (f"{O.val('ir800_w')} W IR, powder", "ir800")]
    for i, (name, key) in enumerate(picks):
        cost, wk = O.val(key)
        x = MARGIN + i * colw
        text(d, (x, y), name, weight="semibold")
        text(d, (x, y + 60), f"{money(cost)}, {wk:g} weeks", fill=INK2)
        assert font(BODY_PX, "semibold").getlength(name) < colw - 24 and font(BODY_PX).getlength(
            f"{money(cost)}, {wk:g} weeks") < colw - 24, name
    return im


def v_donow(s):
    im, d = canvas(s["title"])
    v, amp = O.val("circuit")
    p1, p2, p3, p49 = O.val("pings")
    items = [(f"Ask Facilities for the new {v}, {amp} circuit and the price of the interlocked panel", f"ping {p1}"),
             ("Trial at Mines and Utah: the lab's NAB powder and a bought CuNi lot, before buying", f"ping {p2}"),
             ("Back-reflection study for CuDED-1", f"ping {p3}"),
             ("Six CAD reconstruction children, one subsystem each", f"pings {p49}")]
    y = TOP + 40
    for t, p in items:
        d.rounded_rectangle((MARGIN, y + 6, MARGIN + 14, y + 6 + 54), radius=4, fill=DED)
        y2 = para(d, (MARGIN + 50, y), t, W - 2 * MARGIN - 50 - 300)
        text(d, (W - MARGIN, y), p, weight="semibold", fill=INK2, anchor="ra")
        y = max(y2, y + 62) + 44
    text(d, (MARGIN, H - 110), "Each one is already an open GitHub issue: links in the description.", fill=INK2)
    return im


def v_movers(s):
    im, d = canvas(s["title"])
    groups = [("Would put the DED first:", ["First-year throughput is the only goal",
                                             "No usable aluminum powder, and no blended feed"]),
              ("Would start it in parallel:", ["The ONR Young Investigator proposal is funded, with a third "
                                                "student",
                                                f"The LPBF slips past its {O.val('slip')}-week top"])]
    y = TOP + 20
    colw = 1010
    for head, items in groups:
        text(d, (MARGIN, y), head, weight="semibold")
        y += 76
        for t in items:
            d.rounded_rectangle((MARGIN, y + 6, MARGIN + 14, y + 60), radius=4, fill=DED)
            y = para(d, (MARGIN + 50, y), t, colw - 50) + 22
        y += 40
    lo1, v1, hi1 = O.val("year1_ded_first")
    lo2, v2, hi2 = O.val("year1_lpbf_first")
    fig = plt.figure(figsize=(7.0, 6.4), dpi=100)
    ax = fig.add_axes([0.20, 0.30, 0.75, 0.62])
    ax.bar([0, 1], [v1, v2], width=0.56, color=MUTED, edgecolor="white", linewidth=2, zorder=2)
    ax.errorbar([0, 1], [v1, v2], yerr=[[v1 - lo1, v2 - lo2], [hi1 - v1, hi2 - v2]], fmt="none", ecolor=INK,
                elinewidth=2.5, capsize=10, capthick=2.5, zorder=3)
    for x, v in zip([0, 1], [v1, v2]):
        ax.text(x + 0.31, v, f"{v}", ha="left", va="center", fontsize=pt(BODY_PX), fontweight="semibold", color=INK)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["DED\nfirst", "LPBF\nfirst"])
    ax.set_xlim(-0.5, 1.75)
    ax.set_ylim(0, 400)
    ax.set_yticks([0, 100, 200, 300, 400])
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    p = OUTDIR / "_fig.png"
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    im.paste(Image.open(p).convert("RGB"), (W - MARGIN - 700, TOP + 10))
    para(d, (W - MARGIN - 650, TOP + 650), "First-year compositions, both machines (twin). Whiskers: 10th–90th "
                                           "percentile.", 650, fill=INK2, lead=1.2)
    text(d, (MARGIN, H - 110), "A new circuit alone doesn't change the order.", fill=INK2)
    return im


def v_qcard(s):
    im, d = canvas(None)
    n = s["title"]
    TEXT_LOG.append(220)
    d.text((MARGIN, 330), n, font=font(220, "bold"), fill=BLUE, anchor="ls")
    text(d, (MARGIN + 330, 300), s["who"], weight="semibold", fill=INK2, anchor="ls")
    lines = wrap(s["q"], 80, W - 2 * MARGIN, "semibold")
    assert len(lines) <= 5, (n, len(lines))
    for i, line in enumerate(lines):
        TEXT_LOG.append(80)
        d.text((MARGIN, 480 + i * 104), line, font=font(80, "semibold"), fill=INK, anchor="ls")
    text(d, (MARGIN, H - 120), f"Reply in a comment that starts with {n}", fill=INK2)
    return im


SHORT = {"q1": "LPBF first, DED second: do you agree?",
         "q2": "Must the first DED print pure copper?",
         "q3": "Fund a new 40\u00a0A circuit, or the atomizer's panel (room for 1.5\u00a0kW)?",
         "q4": "Room for five feeders, as suggested, or three?",
         "q5": "What should the Mines and Utah trial settle first?",
         "q6": "Seen copper back reflection hurt a laser or a head?",
         "q7": "Which DED subsystem would you own? Buy or build?"}


def v_close(s):
    im, d = canvas(s["title"])
    qs = [x for x in SC.SCENES if x["visual"] == "qcard"]
    y = TOP + 16
    for x in qs:
        text(d, (MARGIN, y), x["title"], weight="bold")
        line = SHORT[x["id"]]
        assert font(BODY_PX).getlength(line) <= W - 2 * MARGIN - 120, line
        text(d, (MARGIN + 120, y), line)
        y += 92
    text(d, (MARGIN, H - 110), "Reply with the question's number. Sources: linked in the description.", fill=INK2)
    return im


VISUALS = {k[2:]: v for k, v in globals().items() if k.startswith("v_")}


def main(only=None):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    mpl()
    made = []
    for s in SC.SCENES:
        if only and s["id"] not in only:
            continue
        im = VISUALS[s["visual"]](s)
        p = OUTDIR / f"{s['id']}.png"
        im.save(p)
        made.append(p)
        print("wrote", p)
    assert min(TEXT_LOG) >= BODY_PX, min(TEXT_LOG)
    if not only:
        thumbs = [Image.open(p).resize((480, 270)) for p in made]
        cols = 4
        sheet = Image.new("RGB", (cols * 480 + (cols - 1) * 8, ((len(thumbs) + cols - 1) // cols) * 278), "#999999")
        for i, t in enumerate(thumbs):
            sheet.paste(t, ((i % cols) * 488, (i // cols) * 278))
        sheet.save(OUTDIR / "contact.png")
        print("contact sheet", OUTDIR / "contact.png")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
