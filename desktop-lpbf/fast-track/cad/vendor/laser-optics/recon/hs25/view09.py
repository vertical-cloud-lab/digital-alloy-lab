"""Photo 09 as a third, held-out view. It shows the input stack past the head, from the head's far end: the block's +y face
(its pentagon, with the chamfer and the 4 side holes) and the input plate's outer face with the port. None of its
pixels went into stackfit2.py's fit (photos 06 and 08), so steps 1-3 test that fit on it. Afterwards stackfit3.py put
its 6 block and plate corners (S1-S6) into the fit, which lo_parts.py now uses: step 4 measures that model.

1. Its camera is calibrated on the housing alone: 7 corners, each the meeting of two edge lines that OpenCV's LSD found
   (their pixels below), with the principal point at the image's center and a loose prior on f (2700 +- 250 px, from
   cameras 06 and 08). The housing's frame has rounded edges, so the corners on creases (Kd, Kg) and on the right
   silhouette (Kc, Kf, picked by eye) carry less weight.
2. The fitted stack (lo_parts.input_stack()) is projected through that camera and compared with 10 features picked in
   the photo: 5 corners of the block's +y face, its 4 side holes and the plate's far corner.
3. A camera fitted to the housing and the stack together, the stack held at the model, checks that the two agree.
4. With --iou: SAM 2.1's mask of the visible stack against the model's (lo_parts.input_stack(): since stackfit3.py,
   not held out) stack silhouette less the housing's (the housing stands in front of the stack here), through the
   housing-only camera; the housing's own pixels are left out. The 2-view model, held out, gave 0.930.

Writes CAL/view09.json (and CAL/iou_09.png with --iou: an overlay on the seller's photo, so it stays in /tmp)."""
import json
import sys

import cv2
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from camfit import project  # noqa: E402
from common import CAL, X0, YIN, ZIN, photo  # noqa: E402

Y0, Y1, Z1, XF = -79.88, 60.12, 180.0, 149.75
SEG = {   # LSD segments (x0, y0, x1, y1) in photo 09 (1000 x 1000)
    27: (448.89, 138.16, 543.36, 99.95),     # housing: entrance / +y edge (outer)
    36: (544.82, 99.98, 601.93, 139.84),     # housing: bottom / +y edge (outer, against the lens)
    7: (941.00, 375.08, 712.91, 215.94),     # the same edge, further on
    0: (928.95, 737.02, 497.45, 991.61),     # housing: far / -y edge (outer)
    13: (454.90, 942.60, 331.19, 820.04),    # housing: top / -y edge (outer), in three pieces
    37: (295.09, 783.66, 248.81, 737.44),
    41: (220.38, 708.38, 177.22, 666.48),
    24: (117.25, 609.34, 107.63, 494.42),    # housing: entrance / top edge (outer)
    5: (486.68, 655.62, 479.34, 965.62),     # housing: top / far crease
    1: (487.09, 647.74, 133.44, 331.52),     # housing: top / +y crease
    6: (269.67, 442.64, 490.96, 639.00),
    33: (114.19, 100.14, 187.01, 72.22),     # block's +y face: its a1 edge
    17: (133.11, 94.39, 256.80, 193.22),     # its b1 edge (under the plate)
    21: (240.80, 74.67, 366.83, 84.88),      # its chamfer
    10: (257.00, 194.70, 444.87, 120.63),    # its a0 edge
    15: (122.76, 269.48, 111.79, 103.05),    # plate: its a1 end, on the outer face
    12: (114.85, 102.54, 255.04, 215.10),    # plate: its +y edge on the outer face
}
RIGHT = [(977.5, 405.0), (950.0, 570.0), (925.0, 740.0)]   # housing: far / bottom edge, by eye on a contrast-boosted crop


def hline(pts):
    pts = np.asarray(pts, float)
    c = pts.mean(0)
    d = np.linalg.svd(pts - c)[2][0]
    n = np.array([-d[1], d[0]])
    return np.r_[n, -n @ c]


def seg_line(*ids):
    return hline([SEG[i][:2] for i in ids] + [SEG[i][2:] for i in ids])


def meet(a, b):
    v = np.cross(a, b)
    return v[:2] / v[2]


def H(a, b, c):
    """A stack point (a out from the entrance face, b along +z, c along +y, from the input axis) in the head's frame."""
    return (X0 - a, YIN + c, ZIN + b)


HOUSING = {   # (head point, pixel, weight)
    "Kb (x0, y1, 0)": ((X0, Y1, 0.0), meet(seg_line(27), seg_line(36, 7)), 1.0),
    "Ke (xf, y0, 180)": ((XF, Y0, Z1), meet(seg_line(0), seg_line(13, 37, 41)), 1.0),
    "Ka (x0, y1, 180)": ((X0, Y1, Z1), meet(seg_line(27), seg_line(24)), 0.7),
    "Kg (x0, y0, 180)": ((X0, Y0, Z1), meet(seg_line(24), seg_line(13, 37, 41)), 0.7),
    "Kd (xf, y1, 180)": ((XF, Y1, Z1), meet(seg_line(5), seg_line(1, 6)), 0.5),
    "Kc (xf, y1, 0)": ((XF, Y1, 0.0), meet(seg_line(36, 7), hline(RIGHT)), 0.3),
    "Kf (xf, y0, 0)": ((XF, Y0, 0.0), meet(seg_line(0), hline(RIGHT)), 0.3),
}
A0, A1, B0, B1, C1, CH = 68.9, 152.1, -40.0, 43.4, 44.3, 58.8    # the 2-view fit (stackfit2.py), as held out
STACK = {     # (head point, pixel); holes by eye on a 2.4x crop, S3 on the chamfer's line where the b0 edge leaves it
    "S1 block (a1, b1)": (H(A1, B1, C1), meet(seg_line(33), seg_line(17))),
    "S2 block (a1, b0 + ch)": (H(A1, B0 + CH, C1), meet(seg_line(33), seg_line(21))),
    "S3 block (a1 - ch, b0)": (H(A1 - CH, B0, C1), np.array([401.0, 87.7])),
    "S4 block (a0, b0)": (H(A0, B0, C1), np.array(SEG[10][2:])),
    "S5 block (a0, b1)": (H(A0, B1, C1), meet(seg_line(10), seg_line(17))),
    "S6 plate (a1, c 41.7, b 49.5)": (H(A1, 49.5, 41.7), meet(seg_line(15), seg_line(12))),
    "side hole (142.7, 33.1)": (H(142.7, 33.1, C1), np.array([167.5, 96.3])),
    "side hole (94.8, -5.7)": (H(94.8, -5.7, C1), np.array([330.0, 119.2])),
    "side hole (79.8, -30.4)": (H(79.8, -30.4, C1), np.array([409.2, 115.0])),
    "side hole (79.7, 33.8)": (H(79.7, 33.8, C1), np.array([265.4, 173.3])),
}


def fit(X, u, w, prior=(2700.0, 250.0)):
    X, u, w = np.asarray(X, float), np.asarray(u, float), np.asarray(w, float)
    best = None
    for f0 in (2000.0, 2700.0, 3400.0):
        K = np.array([[f0, 0, 500], [0, f0, 500], [0, 0, 1]])
        ok, rv, tv = cv2.solvePnP(X, u, K, None, flags=cv2.SOLVEPNP_SQPNP)
        p0 = np.r_[f0, 500, 500, rv.ravel(), tv.ravel()]

        def res(p):
            q = p.copy()
            q[1], q[2] = 500, 500
            return np.r_[((project(q, X)[0] - u) * w[:, None]).ravel(), (q[0] - prior[0]) / prior[1] * 2.0]
        sol = least_squares(res, p0, x_scale="jac")
        if best is None or sol.cost < best.cost:
            best = sol
    p = best.x.copy()
    p[1], p[2] = 500, 500
    return p


def rms(e):
    return float(np.sqrt(np.mean(np.square(e))))


if __name__ == "__main__":
    CAL.mkdir(parents=True, exist_ok=True)
    Xh = np.array([v[0] for v in HOUSING.values()])
    uh = np.array([v[1] for v in HOUSING.values()])
    wh = np.array([v[2] for v in HOUSING.values()])
    Xs = np.array([v[0] for v in STACK.values()])
    us = np.array([v[1] for v in STACK.values()])
    cam = fit(Xh, uh, wh)
    eh = np.linalg.norm(project(cam, Xh)[0] - uh, axis=1)
    es = np.linalg.norm(project(cam, Xs)[0] - us, axis=1)
    camj = fit(np.r_[Xh, Xs], np.r_[uh, us], np.r_[wh, np.ones(len(Xs))])
    ej = np.linalg.norm(project(camj, np.r_[Xh, Xs])[0] - np.r_[uh, us], axis=1)
    out = dict(
        camera_housing_only=dict(f_px=round(cam[0], 1), distance_mm=round(float(np.linalg.norm(cam[6:9])), 1),
                                 rms_px=round(rms(eh), 2), rms_weighted_points_px=round(rms(eh[wh > 0.6]), 2),
                                 per_corner_px={k: round(float(e), 2) for k, e in zip(HOUSING, eh)}),
        stack_held_out=dict(rms_px=round(rms(es), 2), max_px=round(float(es.max()), 2),
                            px_per_mm=round(cam[0] / float(np.linalg.norm(cam[6:9])), 2),
                            rms_mm=round(rms(es) / (cam[0] / float(np.linalg.norm(cam[6:9]))), 2),
                            per_point_px={k: round(float(e), 2) for k, e in zip(STACK, es)}),
        joint=dict(f_px=round(camj[0], 1), housing_rms_px=round(rms(ej[:len(Xh)]), 2),
                   stack_rms_px=round(rms(ej[len(Xh):]), 2)),
        picks={k: [round(float(x), 1) for x in v[1]] for k, v in {**HOUSING, **STACK}.items()})
    np.save(CAL / "cam09.npy", cam)
    if "--iou" in sys.argv:
        import torch  # noqa: PLC0415
        from iou import LP, SAM_CKPT, raster  # noqa: PLC0415
        from sam2.build_sam import build_sam2  # noqa: PLC0415
        from sam2.sam2_image_predictor import SAM2ImagePredictor  # noqa: PLC0415
        h, st = LP.hurryscan25(), LP.input_stack()
        im = cv2.imread(str(photo("09")))
        Hh, Ww = im.shape[:2]
        M = np.zeros((Hh, Ww), np.uint8)
        for k in ("base", "turret", "cell", "block", "mount", "plate", "rail"):
            M |= raster(st[k], cam, (Ww, Hh))
        HB = raster(h["body"], cam, (Ww, Hh))
        Mv = M & (1 - HB)
        ys, xs = np.nonzero(Mv)
        pred = SAM2ImagePredictor(build_sam2("configs/sam2.1/sam2.1_hiera_s.yaml", str(SAM_CKPT), device="cpu"))
        pred.set_image(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
        POS = [(300, 100), (200, 85), (400, 105), (130, 150), (115, 220), (170, 120)]
        NEG = [(50, 40), (700, 30), (300, 420), (800, 200), (600, 140), (40, 400)]
        with torch.inference_mode():
            masks, scores, _ = pred.predict(point_coords=np.array(POS + NEG, float),
                                            point_labels=np.array([1] * len(POS) + [0] * len(NEG)),
                                            box=np.array([xs.min() - 20, ys.min() - 20, xs.max() + 20, ys.max() + 20]),
                                            multimask_output=True)
        k = int(np.argmax(scores))
        S = (masks[k] > 0).astype(np.uint8)
        keep = 1 - HB
        out["iou"] = dict(iou=round(int((Mv & S & keep).sum()) / max(int(((Mv | S) & keep).sum()), 1), 3),
                          sam_score=round(float(scores[k]), 3), model_px=int(Mv.sum()), sam_px=int((S & keep).sum()))
        vis = im.copy()
        vis[(Mv == 1) & (S == 1)] = (0.5 * vis[(Mv == 1) & (S == 1)] + [0, 120, 0]).astype(np.uint8)
        vis[(Mv == 1) & (S == 0)] = (0.5 * vis[(Mv == 1) & (S == 0)] + [0, 0, 120]).astype(np.uint8)
        vis[(Mv == 0) & (S == 1) & (HB == 0)] = (0.5 * vis[(Mv == 0) & (S == 1) & (HB == 0)] + [120, 0, 0]).astype(
            np.uint8)
        cv2.imwrite(str(CAL / "iou_09.png"), vis)
    (CAL / "view09.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "picks"}, indent=1))
