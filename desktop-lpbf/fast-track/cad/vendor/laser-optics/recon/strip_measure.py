"""On the strip pose (strip_pose2.py): the chassis' top and bottom edges on the strip plane (check against the 266 mm
height), the strip features' heights, and the process cable's diameter where it leaves the gland."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
cam = json.load(open("/tmp/recon/work/strip_cam2.json")); cam["rvec"] = np.array(cam["rvec"]); cam["t"] = np.array(cam["t"])
R, _ = cv2.Rodrigues(cam["rvec"])
def on_plane(uv, x0=0.0):
    P, s = CM.hit_plane(cam, uv, np.array([1.0, 0, 0]), x0); return P
def line_pts(seg, n=5):
    a, b = np.array(seg[:2]), np.array(seg[2:]); return [a + (b - a) * k / (n - 1) for k in range(n)]
top = [on_plane(p) for p in line_pts([656.9, 119.5, 731.9, 122.8])]          # LSD 140: the rear frame's top edge
bot = [on_plane(p) for p in line_pts([783.5, 745.3, 616.9, 805.6])]          # LSD 83: the strip's bottom edge
zt = np.mean([p[2] for p in top]); zb = np.mean([p[2] for p in bot])
print("top edge z %.1f (y %.0f..%.0f); bottom edge z %.1f (y %.0f..%.0f); height %.1f (chassis 266)" %
      (zt, top[0][1], top[-1][1], zb, bot[0][1], bot[-1][1], zt - zb))
print("  z spread along each: top %.1f, bottom %.1f" % (np.ptp([p[2] for p in top]), np.ptp([p[2] for p in bot])))
z_de9 = -zb
print("DE-9 center %.1f above the strip's bottom edge, %.1f below its top (266 - %.1f = %.1f)" % (z_de9, zt, zt, 266 - zt))
# feature centers (mask centroids on the plane; the protruding parts bias these by a few mm)
for k in ("m12_interlock", "m12_reset", "bnc", "de9", "da15", "iec"):
    m = np.load(f"/tmp/recon/masks_strip_{k}.npy"); ys, xs = np.nonzero(m)
    P = on_plane((xs.mean(), ys.mean()))
    print("%-14s y %6.1f  z above bottom %6.1f" % (k, P[1], P[2] - zb))
g = json.load(open("/tmp/recon/work/gland_fit.json"))["M16"]
print("gland base center: y %.1f, z above bottom %.1f (fit)" % (g["y_g"], g["z_g"] - zb))
json.dump(dict(z_top=zt, z_bot=zb, z_de9_above_bottom=z_de9), open("/tmp/recon/work/strip_heights.json", "w"))
# cable: width of the yellow cable mask, column by column just past the gland's collar, against the scale there
cm = np.load("/tmp/recon/masks_strip_cable_out.npy")
yaw = np.radians(g["yaw"]); pitch = np.radians(g["pitch"])
a = np.array([np.cos(pitch) * np.cos(yaw), np.cos(pitch) * np.sin(yaw), np.sin(pitch)])
end = np.array([0.0, g["y_g"], g["z_g"]]) + 78.0 * a * 0.949          # the collar's end (C - D = 78, x the fitted 0.949)
cab = []
for s_ in (0, 10, 20, 30):
    P = end + s_ * a
    Xc = R @ P + cam["t"]; Z = Xc[2]
    uv, _ = CM.project(cam["f"], cam["rvec"], cam["t"], P[None], cam["cx"], cam["cy"]); u, v = uv[0]
    # the cable's projected axis direction
    uv2, _ = CM.project(cam["f"], cam["rvec"], cam["t"], (P + a)[None], cam["cx"], cam["cy"]); du = uv2[0] - uv[0]; du /= np.linalg.norm(du)
    nrm = np.array([-du[1], du[0]])
    # sample along the normal through (u, v): mask run length
    ts = np.arange(-40, 40, 0.25); pts = np.array([u, v]) + ts[:, None] * nrm
    inside = [cm[int(round(q[1])), int(round(q[0]))] if 0 <= q[0] < 1200 and 0 <= q[1] < 900 else False for q in pts]
    inside = np.array(inside)
    w_px = inside.sum() * 0.25
    # the apparent diameter of a cylinder at depth Z: d * f / Z (side-on); the axis' tilt to the view ray widens nothing
    d_mm = w_px * Z / cam["f"]
    print("cable %2d mm past the collar: at (%.0f, %.0f), depth %.0f mm, width %.1f px -> %.2f mm" % (s_, u, v, Z, w_px, d_mm))
    if w_px > 0:
        cab.append(dict(past_collar_mm=s_, depth_mm=round(float(Z), 1), width_px=w_px, d_mm=round(float(d_mm), 2),
                        d_pm_1px_mm=round(float(Z / cam["f"]), 2)))
json.dump(dict(json.load(open("/tmp/recon/work/strip_heights.json")), cable=cab), open("/tmp/recon/work/strip_heights.json", "w"), indent=1)
