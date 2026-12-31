"""Where to put the calipers on the machine's KF clamp: item 8 on the catalog cup's measuring sheet (item 5 on the
twist collar's sheet of Dec 24). One image for the person at the machine, in 3-D.

    xvfb-run -a python robot/kf_clamp_guide.py      # writes robot/out/img/kf_clamp_guide.png

Rendered from scene3d.py's model: byu-vcl's refined machine (repowder_ref.py), with its measured cone, KF flange and
side port; the KF joint's clamp as the folder's CAD draws it (a generic hinged KF-50 clamp, 90 mm across and 22 mm
wide, its wing nut turned away from the side port), and the stock cup. The machine's own clamp may look different,
which is why it's being measured. The rest of the machine is see-through.
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene3d as S  # noqa: E402

KF = S.P.JOINT
ZM = S.DZ                                   # the joint's mid-plane above the floor (244)
W = KF.clamp_w                              # 22, as the CAD draws it
R_OUT = KF.clamp_od / 2                     # 45
SP = S.P.CONE_SIDE_PORT


def main():
    parts = S.machine(cup=True)
    for p in parts:
        if p.key == "kf_clamp":                   # the part being measured: orange, as in the other guides
            p.meta = dict(p.meta, hi_color=S.HI)
    hide = ("walls", "wall_base", "walkway", "walkway_line", "tape670", "markA_line")
    # 1. where it is: the whole machine from a person standing a step in front of it, a little to the left
    v1 = S.render(parts, ((-520, -1750, 1300), (-90, 40, 560), (0, 0, 1)), highlight=("kf_clamp",),
                  solid=("floor", "mat", "markA", "rails", "feet"), hide=hide,
                  ghost=dict(stock_cup=0.22, stock_flange=0.3, cone=0.3, cone_flange=0.4, side_port=0.5,
                             couplings=0.35, hoses=0.35, ring=0.0, oring=0.0, cabinet=0.12, chamber=0.16),
                  size=(900, 1340), view_angle=44)
    # 2. the width at the hinge: calipers up and down on the band beside the hinge, clear of the side port
    pa = np.array([37.0, -16.0, 0.0])                  # on the band beside the hinge, in front of the side port
    a = pa + [0, 0, ZM - W / 2]
    b = pa + [0, 0, ZM + W / 2]
    cal_h = S.calipers(a, b, side=(1, 0, 0), up_=(0, -1, 0), jaw=40.0, scale=0.6)
    dim_h, mid_h = S.dim(S.polar(45.3, -8.0, ZM - W / 2), S.polar(45.3, -8.0, ZM + W / 2), S.polar(7.0, -8.0, 0),
                         r=0.5)
    cam2 = ((330.0, -175.0, ZM + 85), (26.0, -18.0, ZM - 2), (0, 0, 1))
    focus = ("kf_clamp",)
    gh2 = dict(stock_cup=0.05, stock_flange=0.25, cone=0.12, cone_flange=0.30, side_port=0.6, couplings=0.18,
               hoses=0.10, ring=0.0, oring=0.0, cabinet=0.0, chamber=0.0, handles=0.0, rails=0.0, feet=0.0)
    v2 = S.render(parts, cam2, highlight=focus, solid=("side_port",), hide=hide + ("floor", "mat", "markA"),
                  ghost=gh2, extras=S.cal_extras(cal_h) + [(dim_h, S.DIM_RED, 1.0)], size=(1300, 820),
                  view_angle=21)
    # 3. the width at the wing nut: the same, across the ears where the bolt goes through
    pw = np.array([-38.0, -15.0, 0.0])                 # on the band beside the ears, from the front
    a3 = pw + [0, 0, ZM - W / 2]
    b3 = pw + [0, 0, ZM + W / 2]
    cal_w = S.calipers(a3, b3, side=(-1, 0, 0), up_=(0, -1, 0), jaw=40.0, scale=0.6)
    dim_w, mid_w = S.dim(S.polar(45.3, 188.0, ZM - W / 2), S.polar(45.3, 188.0, ZM + W / 2), S.polar(7.0, 188.0, 0),
                         r=0.5)
    cam3 = ((-330.0, -175.0, ZM + 85), (-26.0, -18.0, ZM - 2), (0, 0, 1))
    v3 = S.render(parts, cam3, highlight=focus, solid=("side_port",), hide=hide + ("floor", "mat", "markA"),
                  ghost=gh2, extras=S.cal_extras(cal_w) + [(dim_w, S.DIM_RED, 1.0)], size=(1300, 820),
                  view_angle=21)

    fig = S.guide_figure("The KF clamp: item 8 (item 5 on the Dec 24 sheet)",
                         "The hinged ring, closed with a wing nut, that holds the cup to the bottom of the cone. Three "
                         "readings: its stamp, and its width up and down at the hinge and at the wing nut. If the cup "
                         "is off, the clamp is off too: measure it wherever the cup is kept.")
    r1, r2, r3 = [0.012, 0.045, 0.33, 0.80], [0.355, 0.475, 0.415, 0.37], [0.355, 0.045, 0.415, 0.37]
    S.panel_title(fig, r1, "1", "Where it is")
    S.panel_title(fig, r2, "2", "Width at the hinge")
    S.panel_title(fig, r3, "3", "Width at the wing nut")
    ax1, ax2, ax3 = fig.add_axes(r1), fig.add_axes(r2), fig.add_axes(r3)
    S.show(ax1, v1, crop=(0, 60, 900, 1340))
    S.show(ax2, v2)
    S.show(ax3, v3)
    R_, K_, O_ = S.RED_H, S.INK, S.ORANGE_H
    S.ring_mark(ax1, v1, (0, 0, ZM), r_px=34)
    S.callout(ax1, v1, S.polar(R_OUT + 30, 200, ZM), "the KF clamp:\nthis one", (40, 820), color=O_, fs=13,
              weight="bold")
    S.callout(ax1, v1, (0, -60, ZM + 110), "the cone", (40, 600), color=K_, fs=11)
    S.callout(ax1, v1, S.polar(60, 220, ZM - 150), "the cup (if it's on)", (40, 1050), color=K_, fs=11)
    S.callout(ax1, v1, (0, 0, 2), "Mark A", (600, 1230), color=R_, fs=11)
    S.callout(ax1, v1, (S.CH["x0"] + 80, S.CH["y0"], 900), "atomization chamber", (40, 260), color=K_, fs=11)
    # 2
    S.callout(ax2, v2, mid_h, "width at the hinge:\njaws on its top\nand bottom faces", (40, 120), color=R_, fs=12,
              weight="bold")
    S.callout(ax2, v2, S.polar(R_OUT + 3, 0, ZM - 4), "hinge", (1080, 560), color=K_, fs=11.5)
    S.callout(ax2, v2, S.polar(SP["r_end"] - 6, 0, S.FACE + SP["z_under"] + SP["od"] / 2 + 6), "side port: slide "
              "the jaws\nin beside it, not under it", (720, 80), color=K_, fs=11.5)
    S.callout(ax2, v2, (0, -30, S.FACE + 30), "cone (see-through)", (1000, 200), color=K_, fs=11)
    S.callout(ax2, v2, S.polar(60, -60, ZM - 60), "cup (see-through)", (60, 700), color=K_, fs=11)
    # 3
    S.callout(ax3, v3, mid_w, "width at the wing nut:\nthe widest part at that end", (840, 110), color=R_, fs=12,
              weight="bold")
    S.callout(ax3, v3, (-51.0, -22.0, ZM), "wing nut", (60, 300), color=K_, fs=11.5)
    S.callout(ax3, v3, S.polar(48, 180, ZM - 5), "ears and bolt", (60, 520), color=K_, fs=11.5)
    S.write_box(fig, [0.785, 0.045, 0.203, 0.80], [
        ("1  Stamp ________", dict(bold=True, size=13, color=R_)),
        ("Look all the way round: both halves, the hinge and the wing nut. Write exactly what's there (KF50, NW50, "
         "DN50, QF50, a maker, a part number) or \"none\", and photograph it.", {}),
        ("", {}),
        ("2  Width at the hinge", dict(bold=True, size=13, color=R_)),
        ("_________ mm", dict(size=13)),
        ("3  Width at the wing nut", dict(bold=True, size=13, color=R_)),
        ("_________ mm", dict(size=13)),
        ("Calipers, outside jaws, to 0.1 mm.", {}),
        ("", {}),
        ("\"Width\" is up and down, along the cone's axis, not across the ring.", dict(bold=True)),
        ("", {}),
        ("The cup is off, so the clamp may be stored with it. On the cone: in place, if the jaws fit.", {}),
        ("", {}),
        ("Don't open the clamp while the cup hangs on it: it holds the whole cup, about 6 kg.",
         dict(color=R_)),
        ("", {}),
        ("The design assumed 26.4 mm at most (McMaster's aluminum clamp).", dict(color=S.MUTED, size=10.8)),
        ("Film each reading with the jaws on the clamp.", dict(color=S.MUTED, size=10.8)),
    ])
    S.footer(fig, "robot/kf_clamp_guide.py with robot/scene3d.py. The cone, its flange and side port: measured "
                  "2026-12-04. The clamp: a generic KF-50 clamp, 90 x 22 mm, as cad/parts.py draws it. The stock cup: "
                  f"dims/README.md. The rest of the machine: see-through, byu-vcl's refined model ({S.RW.SHA[:7]}).")
    for v in (v1, v2, v3):
        S.close(v)
    S.save_guide(fig, "kf_clamp_guide.png")


if __name__ == "__main__":
    main()
