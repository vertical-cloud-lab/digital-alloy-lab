"""The input mirror's kinematic mount on the block's chamfer. Photo 06's pixels are cut with planes parallel to the
chamfer (its plane is a - b = K, K = a1 - b0 - ch from the adopted fit, common.fitted()) at 0, 5 and 8 mm out, giving (up the slope from the
chamfer's bottom edge, c): the plate's corners, its oval window and the hardware. The two knurled thumbscrews' heads,
seen in both views, are triangulated (tri.py), which also settles which head is which (photo 04's 4-up leaves the
mount's c direction open; the swapped pairing reprojects 42-46 px off). The spring and pivot screws are cut at their
heads' height off the chamfer (13 and 7 mm)."""
import math
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from bp import ray  # noqa: E402
from common import fitted  # noqa: E402
from tri import X0, YIN, ZIN, tri  # noqa: E402


def on_chamfer(view, uv, off, a1, b0, ch):
    """(up the slope, c, a, b) of a pixel's ray cut with the plane off mm out of the chamfer face."""
    K = a1 - b0 - ch
    C, d = ray(view, uv)
    Kp = K + off * np.sqrt(2)
    s = (X0 - C[0] - C[2] + ZIN - Kp) / (d[0] + d[2])
    X = C + s * d
    a, b, c = X0 - X[0], X[2] - ZIN, X[1] - YIN
    an, bn = a - off / np.sqrt(2), b + off / np.sqrt(2)
    s_up = (an - (a1 - ch)) * np.sqrt(2)
    return np.array([s_up, c, a, b])


if __name__ == "__main__":
    F = fitted()
    a0, a1, b0, b1, c0, c1, ch = (F[k] for k in ("a0", "a1", "b0", "b1", "c0", "c1", "ch"))
    print("chamfer K %.1f, slope length %.1f, c %.1f..%.1f" % (a1 - b0 - ch, ch * np.sqrt(2), c0, c1))
    picks = (("top-right", (590, 75)), ("bottom-right", (482, 240)), ("bottom-left", (340, 190)),
             ("window top", (455, 90)), ("window bottom", (420, 190)), ("thumb A", (417.5, 47.5)),
             ("thumb B", (510, 70)), ("spring 1", (452.5, 60)), ("spring 2", (410, 82.5)), ("spring 3", (380, 140)),
             ("screw 545,112", (545, 112.5)), ("screw 490,205", (490, 205)), ("screw 355,162", (355, 162.5)),
             ("set 365,175", (365, 175)))
    for off in (0, 5, 8):
        print("offset", off)
        for name, uv in picks:
            s_up, c, a, b = on_chamfer("06", uv, off, a1, b0, ch)
            print(f"   {name:14s} up {s_up:6.1f}  c {c:6.1f}")
    # thumbscrew heads in both views; the chamfer frame as lo_parts.STACK rounds it (to 0.1 mm)
    ra1, rch, rb0 = round(a1, 1), round(ch, 1), round(b0, 1)
    r2 = math.sqrt(2)

    def to_mount(abc):
        a, b, c = abc
        da, db = a - (ra1 - rch), b - rb0
        return (da + db) / r2, c, (da - db) / r2
    for name, o in (("thumb A", {"06": (417, 47), "08": (590.6, 47)}), ("thumb B", {"06": (510, 70), "08": (506, 19)}),
                    ("thumb A alt", {"06": (417, 47), "08": (506, 19)}),
                    ("thumb B alt", {"06": (510, 70), "08": (590.6, 47)})):
        abc, sd, e = tri(o)
        up, c, n = to_mount(abc)
        print(f"{name:12s} a b c {abc[0]:.1f} {abc[1]:.1f} {abc[2]:.1f} +- {sd[0]:.1f} {sd[1]:.1f} {sd[2]:.1f}  "
              f"reproj {np.round(e, 1)}  -> up {up:.1f} c {c:.1f} n {n:.1f}")
    # spring and pivot screws at their heads' height off the chamfer (the rounded fit, as above)
    for name, uv, n in (("spring (452.5,60)", (452.5, 60), 13), ("spring (410,82.5)", (410, 82.5), 13),
                        ("spring (380,140)", (380, 140), 13), ("screw (355,165)", (355, 165), 7),
                        ("set (365,175)", (365, 175), 7), ("screw (570,85)", (570, 85), 7),
                        ("screw (545,112)", (545, 112.5), 7), ("screw (490,205)", (490, 205), 7)):
        s_up, c, _, _ = on_chamfer("06", uv, n, a1, b0, ch)
        print(name, "up, c =", (round(s_up, 1), round(c, 1)))
