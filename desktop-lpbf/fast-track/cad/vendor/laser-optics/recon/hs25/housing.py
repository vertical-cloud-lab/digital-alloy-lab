"""What the drawing leaves out on the housing, back-projected onto its faces through the calibrated cameras: the SCANLAB
type plate and the SCAN check sticker on the -y face (photo 06, y = -79.88), the push-ins on the top face (photo 08,
z = 180) and the socket names next to the DB-25 and DE-9 on the entrance face (photo 08, x = -57.15). Head frame (x, y,
z), mm. The D-sub centers are printed as a check only: the drawing places them (drawing.py); the shells stand about 8 mm
proud of the face, so their back-projected centers land about 5 mm off."""
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from bp import ray  # noqa: E402


def on(view, uv, axis, val):
    C, d = ray(view, uv)
    s = (val - C[axis]) / d[axis]
    return C + s * d


if __name__ == "__main__":
    for name, pts in (("type plate", [(669.3, 490), (752.7, 460.7), (746.7, 583.3), (668.3, 612.7)]),
                      ("SCAN check", [(600.7, 520), (667.3, 495), (667.3, 580), (603.3, 601.7)])):
        X = np.array([on("06", p, 1, -79.88) for p in pts])
        xs, zs = X[:, 0], X[:, 2]
        print(name, "corners (x, z):", np.round(X[:, [0, 2]], 1).tolist())
        print("   x %.1f..%.1f (%.1f), z %.1f..%.1f (%.1f), center (%.1f, %.1f)"
              % (xs.min(), xs.max(), xs.max() - xs.min(), zs.min(), zs.max(), zs.max() - zs.min(), xs.mean(), zs.mean()))
    print("push-ins on the top face z=180 (x, y):")
    for uv in ((300, 532), (345, 562)):
        print("  ", uv, np.round(on("08", uv, 2, 180.0)[:2], 1))
    print("entrance face x=-57.15 (y, z):")
    for name, uv in (("DIGITAL_IN left", (373, 518)), ("DIGITAL_IN right", (431, 506)), ("POWER IN left", (471, 487)),
                     ("POWER IN right", (518, 474)), ("DB-25 center", (388, 494)), ("DE-9 center", (483, 465)),
                     ("DIGITAL_IN top edge mid", (402, 507)), ("DIGITAL_IN bottom edge mid", (402, 516))):
        print("  ", name, np.round(on("08", uv, 0, -57.15)[1:], 1))
