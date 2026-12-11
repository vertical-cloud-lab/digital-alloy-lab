"""L1b's front panel (YLR-200-SM-EOS, eBay photo 1HMAAeSw~wZoiRya, 1600 x 1065): its labels, printed marks and LEDs,
placed by a homography from L1's measured screw pattern (#363, child 1).

The photo looks down on the panel from above (the top cover shows), so a plain scale from the body's width won't do.
L1b's 8 panel screws (picked by hand on 8x crops, +-1 px) are taken at L1's measured positions (front_screws.py:
y +-67.3 and +-193.9, z 9.4 and 251.5): both are IPG's 6U EOS chassis. The homography's residual on the 8 screws tests
that: each row's spacing ratio (two degrees of freedom) is free to disagree with L1's.

Flat features (the stickers and the printed marks) are mapped by the homography alone. The labels are found as their
black frames (V < 60, 75 and 90; the spread is part of the +-), each frame's outline mapped onto the panel and fitted
there with the smallest enclosing rectangle (triangle) through the outermost dark pixels' centers, then grown by half a
pixel to the frame's edge and by the cream margin, which is measured where two labels meet: the cream band between
their frames, split evenly (on the free sides it blurs into the gray panel). The printed marks are the bounding boxes of their dark pixels.

The LEDs stand proud, so they need the camera: f from the panel's vertical vanishing point (the homography's) and the
top cover's side edges' vanishing point (orthogonal directions, the principal point at the image center), then the
pose from the homography, and each LED's ray met 4 mm out (2 mm for the sensitivity).

    python recon/l1b_front.py      (the photo from fetch_sources.py in /tmp/lo-sources)
"""
import json
import pathlib

import cv2
import numpy as np

IMG = "/tmp/lo-sources/L1b_1HMAAeSw~wZoiRya.jpg"
SCREWS_PX = [(199, 416), (596, 416), (1013, 414), (1408, 408), (312, 978), (637, 980), (988, 979), (1316, 979)]
SCREWS_Y, SCREWS_Z = (193.9, 67.3, -67.3, -193.9), (251.5, 9.4)       # L1's (front_screws.py); image left is +y
ROI = (247, 545, 430, 840)                                              # the warning stack (x0, y0, x1, y1)
BANDS = [((330, 636), (330, 660)), ((340, 704), (340, 724)), ((350, 765), (350, 785))]   # scans across the joints
MARK_BOXES = {"YLR-200-SM": (1185, 468, 1385, 506), "IPG LASER": (220, 478, 378, 515)}
LED_BOXES = {"LASER READY": (690, 584, 720, 612), "EMISSION": (692, 620, 722, 648), "FAULT": (695, 655, 725, 684)}
EDGES = {"left": ((135, 368), (500, 25)), "right": ((1475, 360), (1225, 25))}     # the top cover's side edges (rough)


def dlt(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[-x, -y, -1, 0, 0, 0, u * x, u * y, u], [0, 0, 0, -x, -y, -1, v * x, v * y, v]]
    H = np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3)
    return H / H[2, 2]


def ap(H, p):
    q = np.c_[np.asarray(p, float), np.ones(len(p))] @ H.T
    return q[:, :2] / q[:, 2:]


def edge_line(gx, p0, p1):
    pts = []
    for y in range(60, 345, 3):
        x0 = p0[0] + (y - p0[1]) / (p1[1] - p0[1]) * (p1[0] - p0[0])
        xs = np.arange(int(x0 - 30), int(x0 + 30))
        row = gx[y, xs]
        i = int(np.argmax(row))
        if 0 < i < len(xs) - 1:
            a, b, c = row[i - 1], row[i], row[i + 1]
            pts.append((xs[i] + 0.5 * (a - c) / (a - 2 * b + c), y))
    P = np.array(pts)
    rng, best = np.random.default_rng(0), None
    for _ in range(400):                                                  # RANSAC, 1.5 px
        i, j = rng.choice(len(P), 2, replace=False)
        a = (P[j, 0] - P[i, 0]) / (P[j, 1] - P[i, 1])
        inl = abs(P[:, 0] - (a * P[:, 1] + P[i, 0] - a * P[i, 1])) < 1.5
        best = inl if best is None or inl.sum() > best.sum() else best
    Q = P[best]
    a, b = np.linalg.lstsq(np.c_[Q[:, 1], np.ones(len(Q))], Q[:, 0], rcond=None)[0]
    return a, b, float((Q[:, 0] - a * Q[:, 1] - b).std()), int(best.sum()), len(P)


def camera(H, f, cx, cy):
    K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1.0]])
    M = np.linalg.inv(K) @ H
    M = M * 2.0 / (np.linalg.norm(M[:, 0]) + np.linalg.norm(M[:, 1]))
    M = -M if M[2, 2] < 0 else M
    R = np.c_[M[:, 0], M[:, 1], np.cross(M[:, 0], M[:, 1])]
    U, _, Vt = np.linalg.svd(R)
    R = U @ Vt
    return K, R, -R.T @ M[:, 2]


def hit(K, R, C, uv, n):
    """the ray through pixel uv met n mm in front of the panel (the panel's frame: y, z, into the chassis)"""
    d = R.T @ np.linalg.inv(K) @ np.array([uv[0], uv[1], 1.0])
    return (C + (-n - C[2]) / d[2] * d)[:2]


def main():
    im = cv2.imread(IMG)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(float)
    S, V = hsv[..., 1], hsv[..., 2]
    YZ = [(y, z) for z in SCREWS_Z for y in SCREWS_Y]
    H = dlt(YZ, SCREWS_PX)
    Hi = np.linalg.inv(H)
    r_px = ap(H, YZ) - np.array(SCREWS_PX, float)
    r_mm = ap(Hi, SCREWS_PX) - np.array(YZ)
    out = dict(screws=dict(rms_px=round(float(np.sqrt((r_px ** 2).sum(1).mean())), 2),
                           rms_mm=round(float(np.sqrt((r_mm ** 2).sum(1).mean())), 2),
                           max_mm=round(float(np.abs(r_mm).max()), 2),
                           row_ratio=[round((p[2][0] - p[1][0]) / ((p[1][0] - p[0][0] + p[3][0] - p[2][0]) / 2), 3)
                                      for p in (SCREWS_PX[:4], SCREWS_PX[4:])],
                           l1_ratio=round(134.6 / 126.6, 3)))
    # the cream margin: half the band between two frames (V >= 100 between V < 75 runs), in mm along z
    bands = []
    for (u0, v0), (_, v1) in BANDS:
        col = V[v0:v1, u0]
        dark = np.where(col < 75)[0]
        gap = np.where(np.diff(dark) > 1)[0][0]
        a, b = v0 + dark[gap] + 0.5, v0 + dark[gap + 1] - 0.5             # the frames' edges, half a pixel out
        za, zb = ap(Hi, [(u0, a), (u0, b)])[:, 1]
        bands.append(round(float(za - zb), 2))
    m = float(np.mean(bands)) / 2
    yz0 = ap(Hi, [(330, 690), (331, 691)])                                # the stack's scale, mm per px
    half = float(np.hypot(*(yz0[1] - yz0[0]))) / np.sqrt(2) / 2
    out["margin"] = dict(bands_mm=bands, margin_mm=round(m, 2), half_px_mm=round(half, 2))
    # the labels: black frames at three thresholds, then grown by the margin
    labs, rot = {}, []
    for thr in (60, 75, 90):
        mk = np.zeros(V.shape, np.uint8)
        x0, y0, x1, y1 = ROI
        mk[y0:y1, x0:x1] = (V[y0:y1, x0:x1] < thr)
        n, lab, st, _ = cv2.connectedComponentsWithStats(mk, 8)
        comps = sorted([i for i in range(1, n) if st[i][4] >= 400 and st[i][2] >= 60], key=lambda i: st[i][1])
        for k, i in enumerate(comps):
            cnt, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            c = max(cnt, key=cv2.contourArea).reshape(-1, 2).astype(float)  # the outermost dark pixels' centers,
            P = ap(Hi, c).astype(np.float32)                                # on the panel; the edge is half a px out
            name = ["triangle", "warning 1", "warning 2", "warning 3"][k]
            if k == 0:                         # the smallest enclosing triangle; grown by d: side + 2 sqrt3 d, height + 3 d
                T = cv2.minEnclosingTriangle(P.reshape(-1, 1, 2))[1].reshape(-1, 2)
                w0, h0 = float(np.ptp(T[:, 0])), float(np.ptp(T[:, 1]))
                yc, zc = (T[:, 0].min() + T[:, 0].max()) / 2, (T[:, 1].min() + T[:, 1].max()) / 2 + (half + m) / 2
                w, h = w0 + 2 * np.sqrt(3) * half, h0 + 3 * half
                W, Hh, p = w0 + 2 * np.sqrt(3) * (half + m), h0 + 3 * (half + m), ap(H, T).round(1)
            else:                              # the smallest enclosing rectangle on the panel; grown by d: + 2 d
                (yc, zc), (w0, h0), ang = cv2.minAreaRect(P)
                if w0 < h0:
                    w0, h0, ang = h0, w0, ang - 90
                w, h = w0 + 2 * half, h0 + 2 * half
                W, Hh, p = w0 + 2 * (half + m), h0 + 2 * (half + m), ap(H, cv2.boxPoints(((yc, zc), (w, h), ang))).round(1)
                rot.append(round(float((ang + 45) % 90 - 45), 1))
            labs.setdefault(name, []).append((float(yc), float(zc), float(W), float(Hh), w, h, p.tolist()))
    out["labels"] = {}
    for name, rows in labs.items():
        A = np.array([r[:6] for r in rows])
        mid = A[1]                                                        # V < 75
        out["labels"][name] = dict(center=[round(mid[0], 1), round(mid[1], 1)], outer=[round(mid[2], 1), round(mid[3], 1)],
                                   frame=[round(mid[4], 1), round(mid[5], 1)],
                                   spread=[round(float(np.ptp(A[:, j])), 1) for j in range(4)], px=rows[1][6])
    out["labels_rotation_deg"] = rot
    # the printed marks: the bounding box of their dark pixels (V < panel - 40), opened 2 x 2
    out["marks"] = {}
    for name, (x0, y0, x1, y1) in MARK_BOXES.items():
        sub = V[y0:y1, x0:x1]
        pan = np.median(sub)
        mk = cv2.morphologyEx((sub < pan - 40).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        ys, xs = np.nonzero(mk)
        u0, u1, v0, v1 = x0 + xs.min() - 0.5, x0 + xs.max() + 0.5, y0 + ys.min() - 0.5, y0 + ys.max() + 0.5
        q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        P = ap(Hi, q)
        out["marks"][name] = dict(center=[round(float(P[:, 0].mean()), 1), round(float(P[:, 1].mean()), 1)],
                                  size=[round(float(np.ptp(P[:, 0])), 1), round(float(np.ptp(P[:, 1])), 1)],
                                  px=[list(map(float, c)) for c in q])
    # the camera: f from two orthogonal vanishing points
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(float), (0, 0), 1.2)
    gx = sum(cv2.Sobel(g[..., k], cv2.CV_64F, 1, 0, ksize=3) ** 2 for k in range(3)) ** 0.5
    lines = {k: edge_line(gx, *v) for k, v in EDGES.items()}
    (a1, b1), (a2, b2) = lines["left"][:2], lines["right"][:2]
    yv = (b2 - b1) / (a1 - a2)
    vx = np.array([a1 * yv + b1, yv])                                    # the depth direction's vanishing point
    vz = H[:2, 1] / H[2, 1]                                              # the panel's vertical
    cx = float((vx[0] + vz[0]) / 2)                                      # on the line through both (+-15 px)
    cams = {}
    for cy in (432.5, 532.5, 632.5):
        f = float(np.sqrt(-np.dot(vx - (cx, cy), vz - (cx, cy))))
        cams[cy] = (f, *camera(H, f, cx, cy))
    out["camera"] = dict(edges={k: dict(rms_px=round(v[2], 2), inliers=f"{v[3]}/{v[4]}") for k, v in lines.items()},
                         vp_depth=vx.round(1).tolist(), vp_vertical=vz.round(1).tolist(), cx=round(cx, 1),
                         f={str(k): round(v[0]) for k, v in cams.items()},
                         tilt_deg=round(float(np.degrees(np.arccos(abs(cams[532.5][2][2, 2])))), 1),
                         center_mm=cams[532.5][3].round(0).tolist())
    # the LEDs: the dark lens' centroid (V < 70), met 4 mm out (2 mm and the cy range for the +-)
    out["leds"] = {}
    for name, (x0, y0, x1, y1) in LED_BOXES.items():
        sub = V[y0:y1, x0:x1]
        ys, xs = np.nonzero(sub < 70)
        uv = (x0 + xs.mean(), y0 + ys.mean())
        _, K, R, C = cams[532.5]
        p4 = hit(K, R, C, uv, 4.0)
        alt = [hit(K, R, C, uv, 2.0)] + [hit(*cams[cy][1:], uv, 4.0) for cy in (432.5, 632.5)]
        out["leds"][name] = dict(px=[round(uv[0], 1), round(uv[1], 1)], yz=p4.round(1).tolist(),
                                 flat=ap(Hi, [uv])[0].round(1).tolist(),
                                 spread=[round(float(max(abs(a - p4)[j] for a in alt)), 1) for j in range(2)])
    pathlib.Path("/tmp/recon/work").mkdir(parents=True, exist_ok=True)
    pathlib.Path("/tmp/recon/work/l1b_front.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    main()
