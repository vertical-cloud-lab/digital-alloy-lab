"""Features on the stack's faces, each from one calibrated view with the face's plane known from stackfit2.py: the rail's
top where it meets the plate's +c edge (photo 08, solved for a), the plate's outer bottom-left corner (photo 08, cut
with the plate's outer face b = 49.53), and the tapped holes in the block's sides (photo 08 on the c1 face, c = 44.3;
photo 06 on the c0 face, c = -42.0)."""
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from bp import on_plane_b, ray  # noqa: E402
from sv import solve  # noqa: E402
from tri import X0, YIN, ZIN  # noqa: E402


def on_c(view, uv, c):
    C, d = ray(view, uv)
    y = YIN + c
    s = (y - C[1]) / d[1]
    X = C + s * d
    return np.round([X0 - X[0], X[2] - ZIN, c], 1)


if __name__ == "__main__":
    for uv in ((513, 365), (515, 368), (513, 362)):
        a, sd, e = solve("08", uv, lambda t: (t[0], 43.4, 41.7), [25])
        print("rail top at the plate's +c edge", uv, "a %.1f +- %.1f, %.1f px" % (a[0], sd[0], e))
    for uv in ((376.5, 445), (378, 452)):
        print("plate outer bottom-left", uv, np.round(on_plane_b("08", uv, 49.53), 1))
    for uv in ((537, 105), (610, 202), (655, 225), (533, 257)):
        print("c1 face hole", uv, on_c("08", uv, 44.3))
    for uv in ((495, 297), (627.5, 169)):
        print("c0 face hole (06)", uv, on_c("06", uv, -42.0))
