"""Figures for the thermal model (issue 551): the board's temperature map, the parts against their ratings, and the
housings compared. Reads out/thermal.json and out/fields_44C.npz (run board_thermal.py first).

    python3 plots.py          # img/*.png and img/video/*.png (1920 x 1080, no text under 24 pt)
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "si"))
sys.path.insert(0, str(SC / "kicad"))
import design as D  # noqa: E402
import vizstyle as vz  # noqa: E402

OUT, IMG = HERE / "out", HERE / "img"
R = json.load(open(OUT / "thermal.json"))
F = np.load(OUT / "fields_44C.npz")
WORST = ("1590D_shelf", "max")
LIKELY = ("1590D_panel", "typical")
SHOW = ["U22", "U1", "PS2", "U20", "A1", "U30", "C1"]
SHORT = {"1590D_panel": "1590D on the back panel", "1590D_shelf": "1590D on a shelf",
         "1590D_painted_shelf": "1590D painted, on a shelf", "plastic_din": "Plastic DIN housing",
         "open_panel": "Open board on standoffs"}


def fs(video, small=False):
    if video:
        return 24 if small else 26
    return 8.5 if small else 10


def board_map(video=False):
    key = f"{WORST[0]}__{WORST[1]}"
    f = F[key]
    res = R["results"][WORST[0]][WORST[1]]["44C"]
    fig = vz.figure(video, w=8.6, h=5.6)
    ax = fig.add_axes([0.06, 0.10, 0.74, 0.78] if video else [0.07, 0.10, 0.74, 0.80])
    ax.grid(False)
    im = ax.imshow(f, cmap=vz.SEQ_ORANGE, extent=[0, D.BOARD_W, D.BOARD_H, 0], interpolation="nearest",
                   vmin=np.floor(np.nanmin(f)), vmax=np.ceil(np.nanmax(f)))
    hw = D.BAR_HW
    for y in (D.BAR_H - hw, D.BAR_H + hw):
        ax.plot([0, D.BAR_X["B3"] + hw], [y, y], color=vz.AXIS, lw=0.8)
    for x in D.BAR_X.values():
        for xx in (x - hw, x + hw):
            ax.plot([xx, xx], [D.BAR_H - hw if xx > 0 else 0, D.BOARD_H], color=vz.AXIS, lw=0.8)
    for name, (x, y) in {"LOGIC": (60, 44), "HEAD": (36, 97), "LASER": (93, 97), "FIELD": (128, 97)}.items():
        ax.text(x, y, name, ha="center", va="bottom", color=vz.INK2, fontsize=fs(video, True))
    parts = R["results"][WORST[0]][WORST[1]]["44C"]["parts"]
    bs = json.load(open(SC / "design" / "board_spec.json"))
    pos = {p["ref"]: p for p in bs["parts"]}
    offs = {"U22": (6, 10), "U1": (-30, -9), "PS2": (8, -16), "U20": (-28, -16), "A1": (-44, 4), "U30": (6, 10),
            "C1": (-14, 9)}
    for ref in SHOW:
        if ref not in parts or ref not in pos:
            continue
        p, r = pos[ref], parts[ref]
        ax.plot([p["x"]], [p["y"]], marker="o", ms=5 if not video else 9, mfc="none", mec=vz.INK, mew=1.2)
        lab = f"{ref} {r['T_C']:.0f} °C" + (" (TJ)" if r["kind"] == "junction" else "")
        dx, dy = offs.get(ref, (5, 5))
        ax.annotate(lab, (p["x"], p["y"]), (p["x"] + dx, p["y"] + dy), color=vz.INK, fontsize=fs(video, True),
                    arrowprops=dict(arrowstyle="-", color=vz.INK2, lw=0.8), ha="left", va="center")
    ax.set_xlim(0, D.BOARD_W)
    ax.set_ylim(D.BOARD_H, 0)
    ax.set_xlabel("x, mm (connector edge at the bottom)")
    ax.set_ylabel("y, mm")
    ax.set_title(f"Board temperature at 44 °C cabinet air: {SHORT[WORST[0]]}, max load {R['power']['max']:.1f} W "
                 "(simulated)", loc="left", fontsize=fs(video) + (2 if video else 1))
    cax = fig.add_axes([0.83, 0.10, 0.022, 0.78] if video else [0.84, 0.10, 0.025, 0.80])
    cb = fig.colorbar(im, cax=cax)
    cb.outline.set_edgecolor(vz.AXIS)
    cb.set_label("Board temperature, °C", color=vz.INK2)
    fig.text(0.06 if video else 0.07, 0.015,
             f"Board mean {res['T_board_mean_C']:.0f} °C, box wall {res['T_wall_C']:.0f} °C. Junctions (TJ) "
             "add P x psi_JB to the board under the part.", color=vz.INK2, fontsize=fs(video, True))
    return vz.save(fig, IMG, "board_temperature_44C", video)


def margins(video=False):
    a = R["results"][LIKELY[0]][LIKELY[1]]["44C"]["parts"]
    b = R["results"][WORST[0]][WORST[1]]["44C"]["parts"]
    rows = [k for k in b if b[k]["kind"] in ("junction", "ambient")]
    rows.sort(key=lambda k: b[k]["margin_K"], reverse=True)
    fig = vz.figure(video, w=8.6, h=6.2)
    ax = fig.add_axes([0.34, 0.11, 0.62, 0.76] if video else [0.36, 0.10, 0.60, 0.80])
    y = np.arange(len(rows))
    for i, k in enumerate(rows):
        ax.plot([a[k]["T_C"], b[k]["T_C"]], [i, i], color=vz.AXIS, lw=1.2 if not video else 2.0, zorder=1)
        ax.plot([b[k]["limit_C"]], [i], marker="|", ms=14 if not video else 26, mew=2.2 if not video else 4,
                color=vz.CRITICAL, zorder=3)
    ax.scatter([a[k]["T_C"] for k in rows], y, s=40 if not video else 160, color=vz.SERIES[0], zorder=4,
               edgecolor="white", linewidth=1.0,
               label=f"typical load ({R['power']['typical']:.1f} W), {SHORT[LIKELY[0]]}")
    ax.scatter([b[k]["T_C"] for k in rows], y, s=40 if not video else 160, color=vz.SERIES[1], zorder=4,
               edgecolor="white", linewidth=1.0, label=f"max load ({R['power']['max']:.1f} W), {SHORT[WORST[0]]}")
    ax.plot([], [], marker="|", ls="none", color=vz.CRITICAL, ms=12 if not video else 22, mew=2.2,
            label="rating: TJ max or ambient max (data sheet)")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{k}  {b[k]['what']}" + ("  (TJ)" if b[k]["kind"] == "junction" else "") for k in rows])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(40, 160)
    ax.set_xlabel("°C at 44 °C cabinet air (simulated)")
    ax.legend(loc="lower right", fontsize=fs(video, True))
    fig.suptitle("Each part against its rating", x=0.02 if video else 0.02, ha="left",
                 fontsize=fs(video) + (4 if video else 2), color=vz.INK)
    return vz.save(fig, IMG, "parts_vs_ratings_44C", video)


def housings(video=False):
    keys = ["open_panel", "plastic_din", "1590D_panel", "1590D_painted_shelf", "1590D_shelf"]
    fig = vz.figure(video, w=8.0, h=4.2)
    ax = fig.add_axes([0.30, 0.16, 0.64, 0.70] if video else [0.30, 0.14, 0.64, 0.72])
    y = np.arange(len(keys))
    t = [R["results"][k]["typical"]["44C"]["T_board_max_C"] for k in keys]
    m = [R["results"][k]["max"]["44C"]["T_board_max_C"] for k in keys]
    for i in range(len(keys)):
        ax.plot([t[i], m[i]], [i, i], color=vz.AXIS, lw=1.2 if not video else 2.0, zorder=1)
        ax.text(m[i] + 0.8, i, f"{m[i]:.0f}", va="center", color=vz.INK, fontsize=fs(video, True))
        ax.text(t[i] - 0.8, i, f"{t[i]:.0f}", va="center", ha="right", color=vz.INK, fontsize=fs(video, True))
    ax.scatter(t, y, s=40 if not video else 160, color=vz.SERIES[0], zorder=3, edgecolor="white",
               label=f"typical load, {R['power']['typical']:.1f} W")
    ax.scatter(m, y, s=40 if not video else 160, color=vz.SERIES[1], zorder=3, edgecolor="white",
               label=f"max load, {R['power']['max']:.1f} W")
    ax.set_yticks(y)
    ax.set_yticklabels([SHORT[k] for k in keys])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(50, 90)
    ax.set_xlabel("Hottest point on the board, °C, at 44 °C cabinet air (simulated)")
    ax.legend(loc="lower right", fontsize=fs(video, True))
    fig.suptitle("The housing and its mounting", x=0.02, ha="left", fontsize=fs(video) + (4 if video else 2),
                 color=vz.INK)
    return vz.save(fig, IMG, "housings_44C", video)


if __name__ == "__main__":
    for v in (False, True):
        for fn in (board_map, margins, housings):
            print(fn(v))
