"""The process cable's diameter from the coil lying on L1's top face (front photo VysAAeSwqxRq7o61, front camera of
front_pose3.py): yellow runs down image columns across the coil's front strands; each run's width times the depth of
the strand's axis (on the plane z = 266 + r) over f."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
im = cv2.imread("/tmp/lo-sources/L1_VysAAeSwqxRq7o61.jpg").astype(int)
cam = json.load(open("/tmp/recon/work/front_cam3.json")); cam["rvec"] = np.array(cam["rvec"]); cam["t"] = np.array(cam["t"])
R, _ = cv2.Rodrigues(cam["rvec"])
b, g, r = im[..., 0], im[..., 1], im[..., 2]
yellow = (r > 150) & (g > 120) & (b < 0.55 * g)
rows = []
for u in range(560, 760, 8):
    col = yellow[240:320, u]
    # runs
    runs, start = [], None
    for k, v in enumerate(col):
        if v and start is None: start = k
        if (not v or k == len(col) - 1) and start is not None:
            end = k if not v else k + 1; runs.append((240 + start, 240 + end)); start = None
    if not runs: continue
    a, e = runs[-1]                                       # the front-most (lowest) strand
    vmid = (a + e) / 2
    P, s = CM.hit_plane(cam, (u, vmid), np.array([0, 0, 1.0]), 266.0 + 2.85)
    Z = (R @ P + cam["t"])[2]
    w = e - a
    rows.append((u, a, e, w, round(Z), w * Z / cam["f"]))
for row in rows: print(row[:5], "-> %.2f mm" % row[5])
d = np.array([x[5] for x in rows])
print("strand width: median %.2f mm, IQR %.2f-%.2f, n %d" % (np.median(d), *np.percentile(d, [25, 75]), len(d)))
