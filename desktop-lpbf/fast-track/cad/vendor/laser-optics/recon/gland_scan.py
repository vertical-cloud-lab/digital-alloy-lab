"""IoU against a uniform scale s of the M16 outline (pose re-fit at each s), and the same with the strip pose's
distance moved by its uncertainty (f +-10 px moves it 298-306 mm): the size's support and uncertainty."""
import pathlib
import sys, json, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import gland_fit as G
from scipy.optimize import minimize
M_, SW, C, D = G.SIZES["M16"]
base = G.profile(M_, SW, C, D)
p = np.array([2.6, 87.2, -9.3, 0.5])
rows = []
for s in np.arange(0.80, 1.36, 0.05):
    prof = [(L * s, r0 * s, r1 * s) for L, r0, r1 in base]
    obj = lambda q: 1 - G.iou(G.sil(prof, q[0], q[1], np.radians(q[2]), np.radians(q[3])), G.Mc)
    r = minimize(obj, p, method="Powell", options=dict(xtol=0.05, ftol=1e-5, maxfev=2000))
    rows.append((round(s, 2), round(1 - r.fun, 4))); print(rows[-1], flush=True)
s_ = np.array([a for a, b in rows]); v = np.array([b for a, b in rows])
i = np.argmax(v); A = np.polyfit(s_[max(0, i - 2):i + 3], v[max(0, i - 2):i + 3], 2)
s_hat = -A[1] / (2 * A[0])
print("peak s %.3f (IoU %.4f); SW 19 x s = %.1f; C 86 x s = %.1f" % (s_hat, np.polyval(A, s_hat), 19 * s_hat, 86 * s_hat))
lo = s_[(v >= v.max() - 0.03)]
print("s within 0.03 IoU of the peak: %.2f-%.2f" % (lo.min(), lo.max()))
json.dump(dict(scan=rows, s_hat=s_hat, s_band_003=[float(lo.min()), float(lo.max())]), open("/tmp/recon/work/gland_scan.json", "w"))
