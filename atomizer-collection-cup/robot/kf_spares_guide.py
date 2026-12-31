"""The spare KF parts, in 3-D: what a KF-50 blank, centering ring and clamp look like, where the calipers go on
each, and which reading means KF-50. Item 5 on the current measuring sheet (item 18 on the Dec 24 one).

    xvfb-run -a python robot/kf_spares_guide.py     # writes robot/out/img/kf_spares_guide.png

kf_clamp_guide.py does the same for the clamp on the cone (item 8 now, item 5 on Dec 24). The lab has spare KF
blanks, clamps and centering rings "in the cabinet" (issue 646, Dec 23 status); which cabinet isn't recorded, and
they aren't yet confirmed as KF-50. If they are, a standard-bore ring replaces the catalog cup's BOM line K8
(catalog/BOM.md), a blank is what item 9 levels on, and a clamp is a spare for the machine. The parts are to scale
from params.py's KF50 (Lesker, McMaster and A&N drawings, bom/vendor_dims.json) and KF40, through cad/parts.py.
"""

import dataclasses
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene3d as S  # noqa: E402

K = S.P.KF50
# params.py's KF40 has no recess; give it one so its blank builds (it is drawn only to compare its size)
K40 = dataclasses.replace(S.P.KF40, recess_d=40.0, recess_depth=1.5)
BENCH = (0.86, 0.85, 0.82)


def _blank(kf, name, x=0.0, y=0.0):
    """A blank lying face up on the bench (z = 0), centered at (x, y)."""
    import parts as PT
    m = S.cached(f"guide_blank_{name}", lambda: PT.kf_blank(kf, kf.lip))
    return m.translate((x, y, 0.0), inplace=False)


def _clamp(kf, x=0.0, y=0.0, z_mid=None, hinge=0.0):
    import parts as PT
    z_mid = kf.lip + kf.ring_thk / 2 if z_mid is None else z_mid
    m = S.cached(f"guide_clamp_{kf.name}_{z_mid:.2f}_{hinge:.0f}", lambda: PT.kf_clamp(kf, z_mid, hinge_angle=hinge))
    return m.translate((x, y, 0.0), inplace=False)


def main():
    R_, K_, G_, B_ = S.RED_H, S.INK, S.GREEN_H, S.BLUE_H
    zr = K.ring_thk / 2 + K.recess_depth
    # 1. the three KF-50 parts side by side, and a smaller blank for comparison
    ring1, oring1 = S.ring_meshes(K, zr, free=True)
    xs = dict(blank=-118.0, ring=-22.0, clamp=86.0, small=188.0)
    p1 = [S.Part("bench", "bench", S.box(-175, 240, -75, 70, -5, 0), BENCH, meta=dict(flat=True)),
          S.Part("blank", "KF-50 blank", _blank(K, "KF50", xs["blank"]), S.HI),
          S.Part("ring", "centering ring", ring1.translate((xs["ring"], 0, 0), inplace=False), S.HI),
          S.Part("oring", "O-ring", oring1.translate((xs["ring"], 0, 0), inplace=False), S.FKM),
          S.Part("clamp", "KF-50 clamp", _clamp(K, xs["clamp"], z_mid=K.clamp_w / 2, hinge=90.0), S.HI),
          S.Part("small", "KF-40 blank", _blank(K40, "KF40", xs["small"]), S.STEEL)]
    cam1 = ((30.0, -330.0, 250.0), (34.0, 6.0, 6.0), (0, 0, 1))
    v1 = S.render(p1, cam1, highlight=("blank", "ring", "clamp"), solid=("bench", "oring", "small"),
                  size=(1300, 845), view_angle=34)

    # 2. a blank: the big jaws across its rim
    rf = K.flange_od / 2
    zf = K.lip - 1.2                                     # on the rim, just under the face
    cal2 = S.calipers((-rf, 0.0, zf), (rf, 0.0, zf), side=(0, 0, 1), up_=(0, -1, 0), scale=0.6,
                      jaw=0.6 * 40.0 + 20.0)
    dim2, mid2 = S.dim((-rf, 0.0, K.lip), (rf, 0.0, K.lip), (0, 0, 8.0), r=0.38)
    p2 = [S.Part("bench", "bench", S.box(-95, 120, -95, 60, -5, 0), BENCH, meta=dict(flat=True)),
          S.Part("blank", "KF-50 blank", _blank(K, "KF50"), S.HI)]
    cam2 = ((40.0, -250.0, 205.0), (18.0, -16.0, 0.0), (0, 0, 1))
    v2 = S.render(p2, cam2, highlight=("blank",), solid=("bench",),
                  extras=S.cal_extras(cal2) + [(dim2, S.DIM_RED, 1.0)], size=(1100, 760), view_angle=29)

    # 3. a ring: the small top jaws across its bore (the ring cut in half), and across the O-ring
    ring3, oring3 = S.ring_meshes(K, zr, cut="half", free=True)
    rb = K.ring_id / 2
    cal3 = S.calipers((-rb, 0.0, zr), (rb, 0.0, zr), side=(0, -1, 0), up_=(0, 0, -1), outside=False, scale=0.55)
    dim3, mid3 = S.dim((-rb, -0.5, zr - 2.6), (rb, -0.5, zr - 2.6), (0, 0, 0), r=0.32)
    ro = K.ring_od / 2 + K.oring_cs
    dim3o, mid3o = S.dim((-ro, 1.0, zr), (ro, 1.0, zr), (0, 0, -zr + 0.6), r=0.32)
    p3 = [S.Part("bench", "bench", S.box(-75, 75, -55, 60, -5, 0), BENCH, meta=dict(flat=True)),
          S.Part("ring", "centering ring", ring3, S.HI), S.Part("oring", "O-ring", oring3, S.FKM)]
    cam3 = ((20.0, -215.0, 52.0), (8.0, 4.0, 9.0), (0, 0, 1))
    v3 = S.render(p3, cam3, highlight=("ring",), solid=("bench", "oring"),
                  extras=S.cal_extras(cal3) + [(dim3, S.DIM_RED, 1.0), (dim3o, S.BLUE_DIM, 1.0)],
                  size=(1100, 760), view_angle=24)

    # 4. a clamp: its stamp, or close it round a KF-50 blank's rim
    zc = K.lip + K.ring_thk / 2
    p4 = [S.Part("bench", "bench", S.box(-95, 95, -80, 80, -5, 0), BENCH, meta=dict(flat=True)),
          S.Part("blank", "KF-50 blank", _blank(K, "KF50"), S.STEEL),
          S.Part("clamp", "KF-50 clamp", _clamp(K, z_mid=zc, hinge=0.0), S.HI)]
    cam4 = ((-60.0, -240.0, 190.0), (-4.0, -6.0, 6.0), (0, 0, 1))
    v4 = S.render(p4, cam4, highlight=("clamp",), solid=("bench", "blank"), size=(1100, 760), view_angle=30)

    fig = S.guide_figure("Spare KF parts: item 5 (item 18 on the Dec 24 sheet)",
                         "Are the spare blanks, centering rings and clamps KF-50? For each kind, write how many, the "
                         "stamp and the reading below. Where they are: \"in the cabinet\" (Dec 23), but which cabinet "
                         "isn't recorded. Ask Gage, and write down where they were.")
    r1, r2 = [0.012, 0.475, 0.37, 0.37], [0.395, 0.475, 0.378, 0.37]
    r3, r4 = [0.012, 0.045, 0.37, 0.37], [0.395, 0.045, 0.378, 0.37]
    S.panel_title(fig, r1, "1", "What they look like (KF-50, to scale)")
    S.panel_title(fig, r2, "2", "A blank: across its rim")
    S.panel_title(fig, r3, "3", "A ring: its bore")
    S.panel_title(fig, r4, "4", "A clamp: its stamp")
    axs = [fig.add_axes(r) for r in (r1, r2, r3, r4)]
    for ax, v in zip(axs, (v1, v2, v3, v4)):
        S.show(ax, v)
    a1, a2, a3, a4 = axs
    # 1: two rows of labels, so none covers a part or another label
    S.callout(a1, v1, (xs["blank"] - 10, -25, K.lip), "KF-50 blank:\n75 across", (20, 70), color=K_, fs=11.5)
    S.callout(a1, v1, (xs["clamp"] + 10, -38, K.clamp_w), "clamp: hinged,\nwith a wing nut", (560, 70), color=K_,
              fs=11.5)
    S.callout(a1, v1, (xs["ring"], -28, zr + 2), "centering ring:\nmetal ring in an O-ring", (150, 790), color=K_,
              fs=11.5)
    S.callout(a1, v1, (xs["small"], -22, K40.lip), "KF-40 blank, 55 across:\ntoo small", (1290, 790),
              color=S.MUTED, fs=11, ha="right")
    # 2
    S.callout(a2, v2, mid2, "the big jaws across the rim:\n75 is KF-50", (20, 90), color=R_, fs=12, weight="bold")
    S.callout(a2, v2, (0.0, 20.0, K.lip), "the sealing face (up)", (760, 300), color=K_, fs=11)
    # 3
    S.callout(a3, v3, mid3, "bore: the small top jaws\nspread across the hole", (20, 80), color=R_, fs=12,
              weight="bold")
    S.callout(a3, v3, mid3o, "across the O-ring, if you can:\nabout 64 is KF-50", (1080, 690), color=B_, fs=11,
              ha="right")
    S.callout(a3, v3, (K.ring_od / 2 + 2.6, 0.0, zr + 1.0), "ring cut in half\nto show the jaws", (1080, 470),
              color=K_, fs=10.5, tcolor=S.MUTED, ha="right")
    # 4
    S.ring_mark(a4, v4, S.polar(K.clamp_od / 2, -100, zc), r_px=46, color=S.RED_H)
    S.callout(a4, v4, S.polar(K.clamp_od / 2 + 2, -125, zc), "the stamp: on the band\n(50 is KF-50)", (20, 680),
              color=R_, fs=12, weight="bold")
    S.callout(a4, v4, S.polar(K.clamp_od / 2 + 14, 180, zc), "no stamp? close it round\na KF-50 blank's rim: a "
              "smaller\nclamp can't close", (20, 90), color=K_, fs=11)
    S.callout(a4, v4, S.polar(K.clamp_od / 2 + 4, 0, zc), "hinge", (1060, 420), color=K_, fs=11, ha="right")
    S.write_box(fig, [0.785, 0.045, 0.203, 0.80], [
        ("Calipers, to 0.1 mm.", {}),
        ("Where they are", dict(bold=True, color=R_)),
        ("______________________", {}),
        ("Blanks", dict(bold=True, color=R_)),
        ("how many ___  stamp ______", {}),
        ("OD ________ mm", {}),
        ("Rings", dict(bold=True, color=R_)),
        ("how many ___  stamp ______", {}),
        ("bore ________ mm", {}),
        ("O-ring across ______ mm", dict(color=B_)),
        ("Clamps", dict(bold=True, color=R_)),
        ("how many ___  stamp ______", {}),
        ("closes round a blank?  yes / no", {}),
        ("", {}),
        ("Blank 75 (74.9 to 75.9): KF-50. Ring bore 49.4 to 50.0: standard, and it replaces the cup's BOM line K8; "
         "under 48.9: reduced, not for the cup.", dict(color=G_, size=11)),
        ("KF50 = NW50 = QF50 = DN50.", dict(size=11)),
        ("", {}),
        ("For example \"ring x2, no stamp: O-ring 64, bore 49.6\". Photograph each reading with the calipers on "
         "it.", dict(color=S.MUTED, size=10.5)),
    ])
    S.footer(fig, "robot/kf_spares_guide.py with robot/scene3d.py. To scale: params.py's KF50 (Lesker, McMaster and "
                  "A&N drawings) and KF40, through cad/parts.py. Red: what the sheet asks for; blue: a cross-check. "
                  "The clamp on the cone is item 8 (kf_clamp_guide.png); the ring in the joint, item 4 "
                  "(centering_ring_guide.png).")
    for v in (v1, v2, v3, v4):
        S.close(v)
    S.save_guide(fig, "kf_spares_guide.png")


if __name__ == "__main__":
    main()
