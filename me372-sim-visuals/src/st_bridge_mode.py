"""st_bridge_mode: optics bridge mode 1, first layout vs as built (committed FEA renders, warped).

Committed (PR 294, 555a01d, desktop-lpbf/analysis/out/fea/fea.json case "6", fea.md):
  optics bridge + 4 posts, 6061-T6, gravity + 6.9 kg of optics as rigid masses, post feet fixed,
  CalculiX 2.21 C3D10, modal step (SPOOLES), hmax 10 mm.
  first layout (15 mm plate, 40x40x4 posts), 64,271 nodes: f1 = 73.66 Hz -> FAIL
  as built in lpbf_low.py, 133,809 nodes:                   f1 = 128 Hz   -> pass
  criterion: first mode > 100 Hz (60 Hz minimum) so building and VLM vibration don't excite the galvo.
The pictures are the committed mode-1 renders c6a/c6b_bridge_mode1.png with their header,
colour bar and undeformed wireframe removed. The oscillation is schematic: each render is
warped horizontally by (s - 1) * D * w(x, y), s = cos(wt), where w is a smooth weight
(0 at the post feet, 1 on the plate, linear along each post) and D the render's own
plate offset in px; s = 0.25 + 0.75 cos(wt) runs from the committed render (s = 1) to
half of its mirror (s = -0.5), to keep the warp small. Amplitude is arbitrary; the two panels cycle 4 : 7 per loop (~ 74 : 128 Hz).
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from PIL import Image


def box_mean(a, n):
    """n x n box mean (numpy only)."""
    pad = np.pad(a, n // 2 + 1, mode="edge")
    c = pad.cumsum(0).cumsum(1)
    out = c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]
    return out[:a.shape[0], :a.shape[1]] / n / n


def tps(pts, vals):
    """Thin-plate-spline interpolant through (x, y) -> v (numpy only)."""
    def U(r):
        return np.where(r > 0, r * r * np.log(np.maximum(r, 1e-12)), 0.0)
    n = len(pts)
    K = U(np.hypot(*(pts[:, None, :] - pts[None, :, :]).transpose(2, 0, 1)))
    P = np.c_[np.ones(n), pts]
    A = np.zeros((n + 3, n + 3)); A[:n, :n] = K; A[:n, n:] = P; A[n:, :n] = P.T
    sol = np.linalg.solve(A, np.r_[vals, np.zeros(3)])
    wts, a = sol[:n], sol[n:]

    def f(q):
        out = np.empty(len(q))
        for j in range(0, len(q), 40000):
            qq = q[j:j + 40000]
            r = np.hypot(qq[:, None, 0] - pts[None, :, 0], qq[:, None, 1] - pts[None, :, 1])
            out[j:j + 40000] = U(r) @ wts + a[0] + qq @ a[1:]
        return out
    return f

SRC = "/tmp/src/pr294/desktop-lpbf/analysis/out/fea/"
R0, R1, C0, C1 = 100, 800, 140, 1120            # crop (rows, cols) of the 1200x820 renders

# control points (x, y) in render px: feet -> 0, plate/post tops -> 1
PANELS = [
    dict(png="c6a_bridge_mode1.png", D=-50.0, cyc=4, f="74 Hz", lab="first layout", col=BAD,
         feet=[(445, 775), (295, 628), (760, 505), (950, 615)],
         tops=[(370, 330), (215, 245), (735, 265), (945, 220)],
         plate=[(170, 210), (340, 320), (630, 240), (690, 265), (980, 200), (740, 125),
                (480, 170), (900, 230), (420, 250), (200, 230), (370, 330), (735, 265), (945, 220)]),
    dict(png="c6b_bridge_mode1.png", D=-65.0, cyc=7, f="128 Hz", lab="as built", col=GOOD,
         feet=[(480, 768), (330, 625), (762, 507), (935, 612)],
         tops=[(375, 345), (205, 260), (720, 315), (930, 240)],
         plate=[(165, 235), (345, 335), (620, 250), (680, 300), (970, 215), (725, 140),
                (470, 180), (900, 250), (420, 260), (200, 255), (375, 345), (725, 310), (930, 240)]),
]


def prep(p):
    im = np.asarray(Image.open(SRC + p["png"]).convert("RGB")).astype(float) / 255.0
    im[:, 1015:] = 1.0                                   # colour bar and its labels
    im[:60] = 1.0                                        # header text
    mx, mn = im.max(axis=2), im.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    white = (mn > 0.92).astype(float)
    near_bg = box_mean(white, 9) > 0.35
    wire = (sat < 0.15) & (mx < 0.97) & near_bg        # thin grey wireframe on the background
    im[wire] = 1.0
    pts, vals = [], []
    for x, y in p["feet"]:
        for dx, dy in ((0, 0), (-25, 0), (25, 0), (0, 25)):
            pts.append((x + dx, y + dy)); vals.append(0.0)
    for x, y in p["plate"]:
        pts.append((x, y)); vals.append(1.0)
    for (xf, yf), (xt, yt) in zip(p["feet"], p["tops"]):   # linear along posts (matches the renders' bent posts best)
        for xi in (0.2, 0.4, 0.6, 0.8):
            pts.append((xf + xi * (xt - xf), yf + xi * (yt - yf))); vals.append(xi)
    rbf = tps(np.array(pts, float), np.array(vals))
    yy, xx = np.mgrid[R0:R1, C0:C1]
    w = rbf(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
    w = np.clip(w, 0, 1)
    p.update(im=im, w=w, yy=yy.astype(float), xx=xx.astype(float))


for p in PANELS:
    prep(p)


def frame(p, s):
    xs = p["xx"] - (s - 1.0) * p["D"] * p["w"]
    x0 = np.floor(xs).astype(int); fr = (xs - x0)[..., None]
    rows = p["yy"].astype(int)
    W = p["im"].shape[1]
    ok0 = ((x0 >= 0) & (x0 < W))[..., None]; ok1 = ((x0 + 1 >= 0) & (x0 + 1 < W))[..., None]
    a = np.where(ok0, p["im"][rows, np.clip(x0, 0, W - 1)], 1.0)
    b = np.where(ok1, p["im"][rows, np.clip(x0 + 1, 0, W - 1)], 1.0)
    return np.clip(a * (1 - fr) + b * fr, 0, 1)


NF = 192                                              # 8 s at 24 fps
fig = new_fig()
for k, p in enumerate(PANELS):
    ax = fig.add_axes([0.5 * k, 0.0, 0.5, 0.70]); ax.axis("off")
    p["art"] = ax.imshow(frame(p, 1.0), interpolation="lanczos")
    xc = 0.25 + 0.5 * k
    fig.text(xc - 0.012, 0.745, p["f"], ha="right", va="baseline", fontsize=66,
             fontweight="bold", color=p["col"])
    fig.text(xc + 0.012, 0.745, p["lab"], ha="left", va="baseline", fontsize=42, color="#1d1d1f")
fig.text(0.5, 0.05, "target > 100 Hz", ha="center", va="baseline", fontsize=42, color=NEUTRAL)


def update(i):
    for p in PANELS:
        p["art"].set_data(frame(p, 0.25 + 0.75 * np.cos(2 * np.pi * p["cyc"] * i / NF)))
    return [p["art"] for p in PANELS]


if __name__ == "__main__":
    update(0)
    fig.savefig("/tmp/st_bridge_mode_check.png", dpi=DPI)
    update(NF // 8)
    fig.savefig("/tmp/st_bridge_mode_check2.png", dpi=DPI)
    update(14)
    fig.savefig("/tmp/st_bridge_mode_check3.png", dpi=DPI); print("posters /tmp/st_bridge_mode_check*.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF, blit=True)
    save_clip(anim, "st_bridge_mode")
