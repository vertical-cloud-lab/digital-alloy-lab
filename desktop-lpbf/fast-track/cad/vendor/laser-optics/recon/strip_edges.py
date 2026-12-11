"""Where the strip's vertical edges fall along the strip (local y from the DE-9's center line), on the strip pose."""
import pathlib
import sys, json, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
cam = json.load(open("/tmp/recon/work/strip_cam2.json")); cam["rvec"] = np.array(cam["rvec"]); cam["t"] = np.array(cam["t"])
for nm, seg in (("LSD 118 (x 591)", [592.5, 649.4, 591.0, 313.1]), ("LSD 102 (x 615)", [616.0, 123.1, 614.0, 648.1]),
                ("LSD 101 (x 621)", [623.6, 183.1, 618.8, 784.4])):
    ys = []
    for k in range(5):
        p = np.array(seg[:2]) + (np.array(seg[2:]) - np.array(seg[:2])) * k / 4
        P, _ = CM.hit_plane(cam, p, np.array([1.0, 0, 0]), 0.0); ys.append(P[1])
    print("%-18s y %.1f (spread %.1f)" % (nm, np.mean(ys), np.ptp(ys)))
