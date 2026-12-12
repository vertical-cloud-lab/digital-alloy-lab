"""Charts for the decision video, drawn with matplotlib at 1920 x 900 (the picture area under the title band).

Forms follow the dataviz skill: the slide's title states the message, so a chart has no title of its own; one series
gets one hue; where one row is the point it is drawn in the accent hue and the rest in gray (emphasis); ranges are
rounded bars from low to high with the two ends labeled; text is ink, never a series color; grid and axes are hairlines.
Marks are about twice a dashboard's size because the text is: the frame is read from across a room.
Every text size here is at least 24.5 pt (34 px on the frame); `theme.mpl_setup` sets the defaults.
"""
from __future__ import annotations

import io

from PIL import Image

import theme as T

plt = T.mpl_setup()

FS = T.pt(34)            # labels and ticks: 34 px = 24.5 pt
FS_BIG = T.pt(38)
SIZE = [T.PIC_W, T.PIC_H]  # the picture's size in px: the whole area under the title band, or less beside a panel


def _W():
    return SIZE[0]


def _H():
    return SIZE[1]


def _left():
    """The figure x where the slide's left margin falls (notes and legends start there)."""
    return T.MARGIN / _W()


class size:
    """with charts.size(w, h): draw the charts inside at w x h px (a chart beside a slide's side panel)."""

    def __init__(self, w=T.PIC_W, h=T.PIC_H):
        self.w, self.h = w, h

    def __enter__(self):
        self.old = list(SIZE)
        SIZE[:] = [self.w, self.h]

    def __exit__(self, *a):
        SIZE[:] = self.old


def _fig():
    fig = plt.figure(figsize=(_W() / 100, _H() / 100), dpi=100)
    return fig


def _png(fig) -> Image.Image:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=T.SURFACE)
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    assert im.size == (_W(), _H()), im.size
    return im


def _two_line_labels(ax, rows, px_main=38, px_sub=34, gap_px=22):
    """Row labels in two lines, drawn by hand: the row's name (ink, semibold if emphasized) and under it its sub
    (gray), right-aligned just left of the axes. Rows without a sub keep one line."""
    import matplotlib.transforms as mtrans
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([""] * len(rows))
    tr = mtrans.blended_transform_factory(ax.transAxes, ax.transData)
    dx = -gap_px / (ax.get_position().width * _W())
    for i, r in enumerate(rows):
        w = "semibold" if r.get("emph") else "regular"
        if r.get("sub"):
            ax.text(dx, i, _t(r["label"]), transform=tr, ha="right", va="bottom", fontsize=T.pt(px_main), color=T.INK,
                    fontweight=w)
            ax.text(dx, i + 0.04, _t(r["sub"]), transform=tr, ha="right", va="top", fontsize=T.pt(px_sub),
                    color=T.INK2)
        else:
            ax.text(dx, i, _t(r["label"]), transform=tr, ha="right", va="center", fontsize=T.pt(px_main),
                    color=T.INK, fontweight=w)


def _auto_left(labels, px, weight="regular"):
    """The axes' left edge (a figure fraction) that leaves room for the longest row label at px, from the margin."""
    w = max(T.font(px, weight).getlength(line) for lab in labels for line in str(lab).split("\n"))
    return (T.MARGIN + w + 30) / _W()


def _label_texts(rows):
    """The strings a row's label takes: its name and its sub (sized at 38 and 34 px)."""
    return [r["label"] for r in rows] + [r["sub"] for r in rows if r.get("sub")]


def _rows_axes(fig, n, left=0.30, right=0.94, top=0.93, bottom=0.16, pitch=150):
    """Axes for n rows: at most `pitch` px a row, so two rows don't spread over the whole picture."""
    h = top - bottom
    want = n * pitch / _H()
    if want < h:
        top = top - (h - want) * 0.35
        bottom = top - want
    ax = fig.add_axes([left, bottom, right - left, top - bottom])
    ax.set_ylim(n - 0.5, -0.5)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    return ax


def _rbar(ax, y, x0, x1, color, h=0.34, px=30):
    """A bar from x0 to x1 with rounded ends (a range, or a task on a calendar): a round-capped line `px` thick, inset
    by the cap's radius so the rounded ends stop at x0 and x1."""
    xr = ax.get_xlim()
    r = (px / 2) * (xr[1] - xr[0]) / (ax.get_position().width * _W())
    a_, b_ = x0 + r, x1 - r
    if b_ <= a_:
        ax.plot([(x0 + x1) / 2], [y], marker="o", ms=px * 72 / 100, color=color, mew=0, zorder=2)
        return
    ax.plot([a_, b_], [y, y], color=color, lw=px * 72 / 100, solid_capstyle="round", zorder=2)


def _bar0(ax, y, value, color, px=30):
    """A bar from the baseline: square at zero, rounded at the data end."""
    xr, yr = ax.get_xlim(), ax.get_ylim()
    r = (px / 2) * (xr[1] - xr[0]) / (ax.get_position().width * _W())
    h = px * abs(yr[1] - yr[0]) / (ax.get_position().height * _H())
    if value > 2 * r:
        ax.barh(y, value - r, height=h, color=color, zorder=2, lw=0)
        ax.plot([value - r * 1.02, value - r], [y, y], color=color, lw=px * 72 / 100, solid_capstyle="round", zorder=2)
    else:
        ax.barh(y, value, height=h, color=color, zorder=2, lw=0)


def _t(s):
    """Text for matplotlib: a dollar sign is a dollar sign, not math."""
    return str(s).replace("$", r"\$")


def range_bars(rows, xlabel="", xlim=None, fmt="${:,.0f}", ticks=None, tick_labels=None, marks=(), left=0.30,
               note=None, value_labels=True, label_gap=None, bands=(), bottom=None, top=0.93, pitch=150):
    """Horizontal low-high ranges, one row each.

    rows: dicts with label, low, high, and optionally emph (accent hue), sub (a second, gray line under the label),
    text (the label at the bar's end, instead of the formatted low-high).
    marks: (x, text) vertical reference lines (a limit, a target date).
    bands: (x0, x1, text) washed ranges behind the bars (a band the values are read against), named above the axes.
    """
    n = len(rows)
    if left == "auto":
        left = _auto_left(_label_texts(rows), 38, "semibold" if any(r.get("emph") for r in rows) else "regular")
    fig = _fig()
    ax = _rows_axes(fig, n, left=left, top=top, pitch=pitch,
                    bottom=bottom if bottom is not None else (0.22 if (note and xlabel) else 0.16))
    lo = min(r["low"] for r in rows)
    hi = max(r["high"] for r in rows)
    if xlim is None:
        span = hi - 0
        xlim = (0, hi + 0.32 * span)
    ax.set_xlim(*xlim)
    gap = label_gap if label_gap is not None else (xlim[1] - xlim[0]) * 0.012
    for i, r in enumerate(rows):
        color = T.ACCENT if r.get("emph") else T.MUTED
        _rbar(ax, i, r["low"], r["high"], color)
        if value_labels:
            txt = r.get("text") or (fmt.format(r["low"]) + " to " + fmt.format(r["high"]) if r["high"] != r["low"]
                                    else fmt.format(r["low"]))
            ax.text(r["high"] + gap, i, _t(txt), va="center", ha="left", fontsize=FS,
                    color=T.INK, fontweight="semibold" if r.get("emph") else "regular")
    if any(r.get("sub") for r in rows):
        _two_line_labels(ax, rows)
    else:
        ax.set_yticks(range(n))
        ax.set_yticklabels([_t(r["label"]) for r in rows], fontsize=FS_BIG, color=T.INK)
        for i, r in enumerate(rows):
            if r.get("emph"):
                ax.get_yticklabels()[i].set_fontweight("semibold")
    if ticks is not None:
        ax.set_xticks(ticks)
        if tick_labels is not None:
            ax.set_xticklabels([_t(x) for x in tick_labels])
    for x, text in marks:
        ax.axvline(x, color=T.INK, lw=2, zorder=3)
        ax.text(x, -0.62, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    for x0, x1, text, *color in bands:
        ax.axvspan(x0, x1, color=color[0] if color else T.GRID, zorder=0, lw=0)
        ax.text((x0 + x1) / 2, -0.62, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK,
                fontweight="semibold")
    ax.set_xlabel(_t(xlabel), labelpad=14)
    if note:
        fig.text(_left(), 0.035, _t(note), fontsize=FS, color=T.INK2, ha="left", va="bottom", linespacing=1.35)
    return _png(fig)


def bars(rows, xlabel="", fmt="{:,.0f}", xlim=None, marks=(), left=0.30, note=None, unit="", bottom=None, top=0.93,
         pitch=150, label_px=None, label_min_x=None):
    """Horizontal bars from zero, one hue; the emphasized row in the accent, the rest gray; the value at the tip
    (or right of `label_min_x`, so that no value is written across a reference line the bars are read against)."""
    n = len(rows)
    if left == "auto":
        left = _auto_left(_label_texts(rows), label_px or 38,
                          "semibold" if any(r.get("emph") for r in rows) else "regular")
    fig = _fig()
    ax = _rows_axes(fig, n, left=left, top=top, pitch=pitch,
                    bottom=bottom if bottom is not None else (0.22 if (note and xlabel) else 0.16))
    hi = max(r["value"] for r in rows)
    ax.set_xlim(*(xlim or (0, hi * 1.28)))
    gap = (ax.get_xlim()[1]) * 0.012
    for i, r in enumerate(rows):
        color = T.ACCENT if r.get("emph") else T.MUTED
        _bar0(ax, i, r["value"], color, px=30)
        ax.text(max(r["value"], label_min_x or 0) + gap, i, _t(r.get("text") or (fmt.format(r["value"]) + unit)),
                va="center", ha="left",
                fontsize=FS, color=T.INK, fontweight="semibold" if r.get("emph") else "regular")
    if any(r.get("sub") for r in rows):
        _two_line_labels(ax, rows, px_main=label_px or 38)
    else:
        ax.set_yticks(range(n))
        ax.set_yticklabels([_t(r["label"]) for r in rows], fontsize=T.pt(label_px) if label_px else FS_BIG,
                           color=T.INK)
        for i, r in enumerate(rows):
            if r.get("emph"):
                ax.get_yticklabels()[i].set_fontweight("semibold")
    for x, text in marks:
        ax.axvline(x, color=T.INK, lw=2, zorder=3)
        ax.text(x, -0.62, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    ax.set_xlabel(_t(xlabel), labelpad=14)
    if note:
        fig.text(_left(), 0.035, _t(note), fontsize=FS, color=T.INK2, ha="left", va="bottom", linespacing=1.35)
    return _png(fig)


def gantt(tasks, ticks, tick_labels, xlim, marks=(), left=0.33, legend=("on the critical path", "has slack"),
          note=None, shade=None):
    """Tasks on a calendar: the critical path in the accent hue, the rest gray; milestones as diamonds.

    tasks: dicts with label, start, end (x units = calendar days from the order), critical, milestone, and optionally
    late_end (drawn as a thin gray extension: where the task ends if approvals and deliveries run late).
    shade: (x0, x1, text) a washed band (holidays).
    """
    n = len(tasks)
    if left == "auto":
        left = _auto_left([t["label"] for t in tasks], 34, "semibold")
    fig = _fig()
    ax = _rows_axes(fig, n, left=left, top=0.86, bottom=0.14)
    ax.set_xlim(*xlim)
    if shade:
        for x0, x1, text in shade:
            ax.axvspan(x0, x1, color=T.WASH, zorder=0)
    for i, t in enumerate(tasks):
        color = T.ACCENT if t.get("critical") else T.MUTED
        if t.get("late_end") and t["late_end"] > t["end"]:
            ax.plot([t["end"], t["late_end"]], [i, i], color=T.MUTED, lw=3, solid_capstyle="round", zorder=1)
        if t.get("milestone"):
            ax.plot([t["end"]], [i], marker="D", ms=20, color=color, mec=T.SURFACE, mew=2.5, zorder=4)
            if t.get("text"):
                ax.text(t["end"] + (xlim[1] - xlim[0]) * 0.022, i, _t(t["text"]), va="center", ha="left", fontsize=FS,
                        color=T.INK, fontweight="semibold" if t.get("critical") else "regular")
        else:
            _rbar(ax, i, t["start"], max(t["end"], t["start"] + 0.35), color, px=30)
            if t.get("text"):
                x = (t.get("late_end") or t["end"]) + (xlim[1] - xlim[0]) * 0.012
                ax.text(x, i, _t(t["text"]), va="center", ha="left", fontsize=FS, color=T.INK)
    ax.set_yticks(range(n))
    ax.set_yticklabels([_t(t["label"]) for t in tasks], fontsize=FS, color=T.INK)
    for i, t in enumerate(tasks):
        if t.get("critical"):
            ax.get_yticklabels()[i].set_fontweight("semibold")
    ax.set_xticks(ticks)
    ax.set_xticklabels([_t(x) for x in tick_labels])
    for x, text in marks:
        ax.axvline(x, color=T.INK, lw=2.5, zorder=3)
        ax.text(x, -0.75, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    if legend:
        import matplotlib.lines as mlines
        import matplotlib.patches as mpatches
        h = [mlines.Line2D([], [], color=T.ACCENT, lw=14, solid_capstyle="round", label=legend[0]),
             mlines.Line2D([], [], color=T.MUTED, lw=14, solid_capstyle="round", label=legend[1])]
        if len(legend) > 2:
            h.append(mlines.Line2D([], [], color=T.MUTED, lw=3, solid_capstyle="round", label=legend[2]))
        if shade:
            h.append(mpatches.Patch(facecolor=T.WASH, edgecolor=T.AXIS, label=shade[0][2]))
        fig.legend(handles=h, loc="upper left", bbox_to_anchor=(_left() - 0.005, 1.0), ncol=len(h), fontsize=FS,
                   handlelength=1.2, columnspacing=1.8)
    if note:
        fig.text(_left(), 0.025, _t(note), fontsize=FS, color=T.INK2, ha="left", va="bottom")
    return _png(fig)


def window(curves, xlabel, ylabel, xlim, ylim, bands=(), vlines=(), points=(), note=None, legend_loc="upper left"):
    """A process window on the power-speed plane: shaded usable region, bounds as labeled lines, lasers as vertical
    lines, the starting set as a point.

    curves: dicts with x, y, label, color (optional), label_at (index) -> a line with its name written on it.
    bands: dicts with x, y0, y1, color, label -> a filled band (the usable window).
    vlines: (x, text) -> a laser's full power. points: (x, y, text).
    """
    fig = _fig()
    ax = fig.add_axes([0.11, 0.17, 0.83, 0.76])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.grid(True)
    ax.set_axisbelow(True)
    for b in bands:
        ax.fill_between(b["x"], b["y0"], b["y1"], color=b.get("color", T.BLUE_LIGHT), lw=0, zorder=1)
        if b.get("label"):
            ax.text(b["label_xy"][0], b["label_xy"][1], _t(b["label"]), fontsize=FS, color=T.INK, ha="center", va="center",
                    fontweight="semibold")
    for c in curves:
        ax.plot(c["x"], c["y"], color=c.get("color", T.INK2), lw=3, zorder=2, solid_capstyle="round")
        if c.get("label"):
            k = c.get("label_at", len(c["x"]) // 2)
            ax.annotate(_t(c["label"]), (c["x"][k], c["y"][k]), xytext=c.get("offset", (12, 12)),
                        textcoords="offset points", fontsize=FS, color=T.INK, ha=c.get("ha", "left"))
    for x, text in vlines:
        ax.axvline(x, color=T.INK, lw=2, zorder=3)
        ax.text(x, ylim[1] * 1.012, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    for x, y, text in points:
        ax.plot([x], [y], marker="o", ms=18, color=T.ACCENT, mec=T.SURFACE, mew=3, zorder=5)
        ax.annotate(_t(text), (x, y), xytext=(18, -6), textcoords="offset points", fontsize=FS, color=T.INK,
                    fontweight="semibold", va="center")
    ax.set_xlabel(_t(xlabel), labelpad=12)
    ax.set_ylabel(_t(ylabel), labelpad=14)
    if note:
        fig.text(0.11, 0.02, _t(note), fontsize=FS, color=T.INK2, ha="left", va="bottom")
    return _png(fig)


def stacked_bars(rows, series, xlim=None, ticks=None, tick_labels=None, left=0.27, note=None, colors=None,
                 xlabel=""):
    """Horizontal bars split into two to four kinds (categorical slots in fixed order, a 2 px surface gap between
    segments, a legend), each followed by a thin gray extension to a high estimate and the total written at its end.

    rows: dicts with label, parts (one value per series: the low estimate), high (the high total), text, emph.
    """
    import matplotlib.patches as mpatches
    colors = colors or [T.BLUE, T.ORANGE, T.AQUA, T.YELLOW]
    n = len(rows)
    if left == "auto":
        left = _auto_left(_label_texts(rows), 38, "semibold")
    fig = _fig()
    ax = _rows_axes(fig, n, left=left, top=0.86, bottom=0.15, pitch=118)
    hi = max(r.get("high") or sum(r["parts"]) for r in rows)
    xlim = xlim or (0, hi * 1.45)
    ax.set_xlim(*xlim)
    px = 34
    yr = ax.get_ylim()
    h = px * abs(yr[1] - yr[0]) / (ax.get_position().height * _H())
    gap = 2 * (xlim[1] - xlim[0]) / (ax.get_position().width * _W())        # 2 px in data units
    for i, r in enumerate(rows):
        x = 0.0
        for j, v in enumerate(r["parts"]):
            w = max(v - gap, 0)
            ax.barh(i, w, left=x, height=h, color=colors[j], lw=0, zorder=2)
            x += v
        total = x
        if r.get("high") and r["high"] > total:
            ax.plot([total + gap, r["high"]], [i, i], color=T.MUTED, lw=6, solid_capstyle="round", zorder=1)
        end = max(total, r.get("high") or 0)
        ax.text(end + (xlim[1] - xlim[0]) * 0.012, i, _t(r["text"]), va="center", ha="left", fontsize=FS, color=T.INK,
                fontweight="semibold" if r.get("emph") else "regular")
    if any(r.get("sub") for r in rows):
        _two_line_labels(ax, rows)
    else:
        ax.set_yticks(range(n))
        ax.set_yticklabels([_t(r["label"]) for r in rows], fontsize=FS_BIG, color=T.INK)
        for i, r in enumerate(rows):
            if r.get("emph"):
                ax.get_yticklabels()[i].set_fontweight("semibold")
    if ticks is not None:
        ax.set_xticks(ticks)
        if tick_labels is not None:
            ax.set_xticklabels([_t(x) for x in tick_labels])
    ax.set_xlabel(_t(xlabel), labelpad=12)
    hnd = [mpatches.Patch(color=colors[j], label=s) for j, s in enumerate(series)]
    hnd.append(mpatches.Patch(color=T.MUTED, label="up to the high estimate"))
    fig.legend(handles=hnd, loc="upper left", bbox_to_anchor=(_left() - 0.005, 1.0), ncol=len(hnd), fontsize=FS,
               handlelength=1.0, handleheight=0.8, columnspacing=1.6)
    if note:
        fig.text(_left(), 0.025, _t(note), fontsize=FS, color=T.INK2, ha="left", va="bottom")
    return _png(fig)


def power_ladder(rows, marks=(), xlim=(0, 560), xlabel="", note=None, left=0.17):
    """Where a laser's power falls on one line per alloy: too little power (lack of fusion), the usable window, the
    margin kept below keyholing, and keyholing. One hue: the usable window in the accent, the margin in its light
    step, the two failure zones in grays; every zone is named in ink under its bar.

    rows: dicts with label, lo, hi (the usable window, W), keyhole (W), and sub (a gray line under the label).
    marks: (x, text) vertical lines for the lasers' rated powers.
    """
    n = len(rows)
    fig = _fig()
    ax = fig.add_axes([left, 0.20, 0.97 - left, 0.60])
    ax.set_xlim(*xlim)
    ax.set_ylim(n - 0.45, -0.62)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    px = 46
    h = px * n * 1.07 / (ax.get_position().height * _H())
    gap = 2 * (xlim[1] - xlim[0]) / (ax.get_position().width * _W())
    for i, r in enumerate(rows):
        zones = [(xlim[0], r["lo"], T.GRID, "lack of fusion"),
                 (r["lo"], r["hi"], T.ACCENT, f"usable: {r['lo']:.0f}–{r['hi']:.0f} W"),
                 (r["hi"], r["keyhole"], T.BLUE_LIGHT, "margin"),
                 (r["keyhole"], xlim[1], T.MUTED, "keyholing")]
        aw = ax.get_position().width * _W()
        for x0, x1, color, name in zones:
            if x1 - x0 <= gap:
                continue
            ax.barh(i, x1 - x0 - gap, left=x0 + gap / 2, height=h, color=color, lw=0, zorder=2)
            wt = "semibold" if color == T.ACCENT else "regular"
            zone_px = (x1 - x0) / (xlim[1] - xlim[0]) * aw
            if T.font(34, wt).getlength(name) + 12 <= zone_px:            # the name fits under its zone
                ax.text((x0 + x1) / 2, i + h / 2 + 0.07, _t(name), ha="center", va="top", fontsize=FS, color=T.INK,
                        fontweight=wt, zorder=5, bbox=dict(facecolor=T.SURFACE, edgecolor="none", pad=3))
            elif color == T.ACCENT:                                          # the usable range goes above the bar
                ax.text((x0 + x1) / 2, i - h / 2 - 0.07, _t(name), ha="center", va="bottom", fontsize=FS,
                        color=T.INK, fontweight=wt, zorder=5, bbox=dict(facecolor=T.SURFACE, edgecolor="none", pad=3))
    ax.set_yticks(range(n))
    ax.set_yticklabels([_t(r["label"]) for r in rows], fontsize=FS_BIG, color=T.INK, fontweight="semibold")
    for x, text in marks:
        ax.axvline(x, color=T.INK, lw=2.5, zorder=3)
        ax.text(x, -0.66, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    ax.set_xlabel(_t(xlabel), labelpad=12)
    if note:
        fig.text(_left(), 0.025, _t(note), fontsize=FS, color=T.INK2, ha="left", va="bottom")
    return _png(fig)


def grouped_bars(groups, series, values, ylabel="", fmt="{:,.0f}", colors=None, ylim=None, note=None, marks=(),
                 bottom=0.16):
    """Columns for a few groups x two or three series (categorical slots in fixed order, a legend, a value on each cap
    only when there are at most 8 columns)."""
    import numpy as np
    colors = colors or [T.BLUE, T.ORANGE, T.AQUA, T.YELLOW]
    fig = _fig()
    ax = fig.add_axes([0.10, bottom, 0.86, 0.86 - bottom])
    ng, ns = len(groups), len(series)
    w = 0.8 / ns
    x = np.arange(ng)
    for j, s in enumerate(series):
        xs = x - 0.4 + w * (j + 0.5)
        ax.bar(xs, values[j], width=w * 0.86, color=colors[j], label=s, zorder=2)
        if ng * ns <= 8:
            for xi, v in zip(xs, values[j]):
                ax.text(xi, v, _t(fmt.format(v)), ha="center", va="bottom", fontsize=FS, color=T.INK)
    ax.set_xticks(x)
    ax.set_xticklabels([_t(g) for g in groups], fontsize=FS_BIG, color=T.INK)
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    if ylim:
        ax.set_ylim(*ylim)
    for yv, text in marks:
        ax.axhline(yv, color=T.INK, lw=2, zorder=3)
        ax.text(ng - 0.52, yv, _t(text), ha="right", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    ax.set_ylabel(_t(ylabel), labelpad=14)
    fig.legend(loc="upper left", bbox_to_anchor=(0.095, 1.0), ncol=ns, fontsize=FS, handlelength=1.0,
               columnspacing=1.8)
    if note:
        fig.text(0.10, 0.02, _t(note), fontsize=FS, color=T.INK2, ha="left", va="bottom", linespacing=1.35)
    return _png(fig)


if __name__ == "__main__":                       # a look at each form with made-up numbers
    import os
    os.makedirs("/tmp/dv/test", exist_ok=True)
    range_bars([{"label": "FT-0", "low": 23.5, "high": 40.5}, {"label": "FT-1 (three-bar bed)", "low": 36.5, "high": 61.0, "emph": True},
                {"label": "FT-1V", "low": 43.0, "high": 65.5}, {"label": "Full machine (PR 266)", "low": 70.5, "high": 154.0}],
               xlabel="Parts and shop time, thousand dollars", fmt="${:,.1f}k").save("/tmp/dv/test/c_range.png")
    bars([{"label": "Machined in the shop", "value": 165}, {"label": "Flat parts", "value": 76, "emph": True}],
         xlabel="Shop hours to FT-1's first coupons (expected)", unit=" h").save("/tmp/dv/test/c_bars.png")
    gantt([{"label": "LSO registration and SOP", "start": 0, "end": 4, "late_end": 24, "critical": True},
           {"label": "Flat parts in hand", "start": 0, "end": 3},
           {"label": "S1 optics bench checks", "start": 4, "end": 8, "critical": True},
           {"label": "S2 full power into the dump", "start": 8, "end": 9, "critical": True},
           {"label": "FT-0 first tracks", "start": 9, "end": 14, "critical": True},
           {"label": "FT-1 powder layers", "start": 14, "end": 21, "critical": True},
           {"label": "First coupons", "start": 23, "end": 23, "milestone": True, "critical": True, "text": "Jan 6"}],
          ticks=[0, 7, 14, 21, 28], tick_labels=["Dec 14", "Dec 21", "Dec 28", "Jan 4", "Jan 11"], xlim=(-0.5, 33),
          marks=[(21, "3 weeks")], shade=[(10, 12, "holiday"), (17, 19, "holiday")]).save("/tmp/dv/test/c_gantt.png")
    print("ok")


# ------------------------------------------------------------------------------------------------ labels above bars
# For rows with long names (a configuration's letter, machine, laser and parts route), each row's name goes on its
# own line above its bar, and the bars use the whole width of the picture. v3 (PR 414).
BAR_DY = 0.17                 # the bar's center, below the row's middle (data units of one row)
EST_BG = "#fdecc4"            # the wash behind an "estimate" tag (as slides.EST_BG)


def _above_axes(fig, n, pitch=112, top=0.90, bottom=None, right=0.96):
    """Axes for n rows of (name line, bar), from the slide's left margin, `pitch` px a row."""
    h = n * pitch / _H()
    if bottom is None:
        bottom = top - h
    ax = fig.add_axes([_left(), bottom, right - _left(), top - bottom])
    ax.set_ylim(n - 0.5, -0.5)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_yticks([])
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    return ax


def _names_above(ax, rows, px=36, px_sub=34, boxed=True):
    """Each row's name (ink; semibold where emphasized) and its sub (gray), on one line at the top of its row."""
    import matplotlib.transforms as mtrans
    tr = mtrans.blended_transform_factory(ax.transAxes, ax.transData)
    aw = ax.get_position().width * _W()
    for i, r in enumerate(rows):
        w = "semibold" if r.get("emph") else "regular"
        bb = dict(facecolor=T.SURFACE, edgecolor="none", pad=1.5) if boxed else None  # a line passes behind it
        ax.text(0, i - 0.47, _t(r["label"]), transform=tr, ha="left", va="top", fontsize=T.pt(px), color=T.INK,
                fontweight=w, bbox=bb, zorder=6)
        x = (T.font(px, w).getlength(r["label"]) + 18) / aw
        if r.get("sub"):
            ax.text(x, i - 0.47 + (px - px_sub) * 0.6 / 112, _t("· " + r["sub"]), transform=tr, ha="left", va="top",
                    fontsize=T.pt(px_sub), color=T.INK2, bbox=bb, zorder=6)
            x += (T.font(px_sub, "regular").getlength("· " + r["sub"]) + 26) / aw
        if r.get("est"):                         # the slides' yellow "estimate" tag, after the name
            ax.text(x, i - 0.47 + (px - px_sub) * 0.6 / 112, "estimate", transform=tr, ha="left", va="top",
                    fontsize=T.pt(px_sub), color=T.INK, fontweight="medium", zorder=6,
                    bbox=dict(facecolor=EST_BG, edgecolor="none", boxstyle="round,pad=0.28"))


def ranges_above(rows, xlim, ticks=None, tick_labels=None, marks=(), xlabel="", pitch=112, top=0.90, bottom=None,
                 fmt="{:,.0f}", bands=()):
    """Low-high ranges with each row's name above its bar (rows: label, sub, low, high, text, emph, est).
    bands: (x0, x1, text, color) washed ranges behind the bars, named above the axes."""
    n = len(rows)
    fig = _fig()
    ax = _above_axes(fig, n, pitch=pitch, top=top, bottom=bottom)
    ax.set_xlim(*xlim)
    for x0, x1, text, *color in bands:
        ax.axvspan(x0, x1, color=color[0] if color else T.GRID, zorder=0, lw=0)
        ax.text((x0 + x1) / 2, -0.55, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK,
                fontweight="semibold")
    gap = (xlim[1] - xlim[0]) * 0.012
    for i, r in enumerate(rows):
        color = T.ACCENT if r.get("emph") else T.MUTED
        _rbar(ax, i + BAR_DY, r["low"], r["high"], color, px=28)
        txt = r.get("text") or f"{fmt.format(r['low'])} to {fmt.format(r['high'])}"
        ax.text(r["high"] + gap, i + BAR_DY, _t(txt), va="center", ha="left", fontsize=FS, color=T.INK,
                fontweight="semibold" if r.get("emph") else "regular")
    _names_above(ax, rows, boxed=not bands)
    if ticks is not None:
        ax.set_xticks(ticks)
        if tick_labels is not None:
            ax.set_xticklabels([_t(x) for x in tick_labels])
    for x, text in marks:
        ax.axvline(x, color=T.INK, lw=2, zorder=3)
        ax.text(x, -0.55, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    if xlabel:
        ax.set_xlabel(_t(xlabel), labelpad=12)
    return _png(fig)


def bars_above(rows, xlim, ticks=None, marks=(), xlabel="", pitch=112, top=0.90, bottom=None, label_min_x=None,
               tick_labels=None):
    """Bars from zero with each row's name above its bar (rows: label, sub, value, text, emph)."""
    n = len(rows)
    fig = _fig()
    ax = _above_axes(fig, n, pitch=pitch, top=top, bottom=bottom)
    ax.set_xlim(*xlim)
    gap = (xlim[1] - xlim[0]) * 0.012
    for i, r in enumerate(rows):
        color = T.ACCENT if r.get("emph") else T.MUTED
        _bar0(ax, i + BAR_DY, r["value"], color, px=28)
        ax.text(max(r["value"], label_min_x or 0) + gap, i + BAR_DY, _t(r["text"]), va="center", ha="left",
                fontsize=FS, color=T.INK, fontweight="semibold" if r.get("emph") else "regular")
    _names_above(ax, rows)
    if ticks is not None:
        ax.set_xticks(ticks)
        if tick_labels is not None:
            ax.set_xticklabels([_t(x) for x in tick_labels])
    for x, text in marks:
        ax.axvline(x, color=T.INK, lw=2, zorder=3)
        ax.text(x, -0.55, _t(text), ha="center", va="bottom", fontsize=FS, color=T.INK, fontweight="semibold")
    if xlabel:
        ax.set_xlabel(_t(xlabel), labelpad=12)
    return _png(fig)


def stacked_above(rows, series, xlim, ticks=None, tick_labels=None, colors=None, xlabel="", pitch=112, top=0.84,
                  bottom=None, legend=True):
    """Bars split into kinds (the low estimate) and a thin gray run to the high estimate, each row's name above its
    bar; a legend across the top (rows: label, sub, parts, high, text, emph)."""
    import matplotlib.patches as mpatches
    colors = colors or [T.BLUE, T.ORANGE, T.AQUA, T.YELLOW]
    n = len(rows)
    fig = _fig()
    ax = _above_axes(fig, n, pitch=pitch, top=top, bottom=bottom)
    ax.set_xlim(*xlim)
    yr = ax.get_ylim()
    h = 28 * abs(yr[1] - yr[0]) / (ax.get_position().height * _H())
    g2 = 2 * (xlim[1] - xlim[0]) / (ax.get_position().width * _W())
    for i, r in enumerate(rows):
        x = 0.0
        for j, v in enumerate(r["parts"]):
            ax.barh(i + BAR_DY, max(v - g2, 0), left=x, height=h, color=colors[j], lw=0, zorder=2)
            x += v
        if r.get("high") and r["high"] > x:
            ax.plot([x + g2, r["high"]], [i + BAR_DY] * 2, color=T.MUTED, lw=6, solid_capstyle="round", zorder=1)
        end = max(x, r.get("high") or 0)
        ax.text(end + (xlim[1] - xlim[0]) * 0.012, i + BAR_DY, _t(r["text"]), va="center", ha="left", fontsize=FS,
                color=T.INK, fontweight="semibold" if r.get("emph") else "regular")
    _names_above(ax, rows)
    if ticks is not None:
        ax.set_xticks(ticks)
        if tick_labels is not None:
            ax.set_xticklabels([_t(x) for x in tick_labels])
    if xlabel:
        ax.set_xlabel(_t(xlabel), labelpad=12)
    if legend:
        hnd = [mpatches.Patch(color=colors[j], label=s) for j, s in enumerate(series)]
        hnd.append(mpatches.Patch(color=T.MUTED, label="to the high end"))
        fig.legend(handles=hnd, loc="upper left", bbox_to_anchor=(_left() - 0.008, 1.0), ncol=len(hnd), fontsize=FS,
                   handlelength=0.9, handleheight=0.8, columnspacing=1.1, handletextpad=0.5)
    return _png(fig)
