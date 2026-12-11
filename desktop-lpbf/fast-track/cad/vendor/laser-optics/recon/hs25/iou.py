"""Silhouette IoU per view: SAM 2.1 (hiera small, CPU) masks of the input stack in photos 06 and 08 against the model's
silhouette (lo_parts.input_stack()), projected through each calibrated camera. Pixels where the housing or the stack's
lowest 30 mm (a < 30: the base plate, the turret's foot and the rail, in front of the housing in both views) project
are left out, since SAM can't separate them from the housing. Of SAM's three masks for the prompts, the one SAM scores
highest is used; sam_score is that score (SAM's own estimate of its mask's IoU), not an IoU against the model.
Writes CAL/iou.json and CAL/iou_<view>.png (an overlay for checking: green both, red model only, blue SAM only, gray
left out; it shows the seller's photo, so it stays in /tmp). Needs CadQuery, PyTorch, SAM 2 and the checkpoint."""
import json
import sys

import cadquery as cq
import cv2
import numpy as np
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from camfit import project  # noqa: E402
from common import CAL, LO, SAM_CKPT, photo  # noqa: E402

sys.path.insert(0, str(LO))
import lo_parts as LP  # noqa: E402


def raster(shape, cam, size):
    m = np.zeros(size[::-1], np.uint8)
    verts, tris = shape.tessellate(0.3, 0.3)
    V = np.array([[v.x, v.y, v.z] for v in verts])
    if len(V) == 0:
        return m
    u, Xc = project(cam, V)
    for t in tris:
        if (Xc[list(t), 2] <= 0).any():
            continue
        cv2.fillPoly(m, [np.int32(np.round(u[list(t)]))], 1)
    return m


def clip_a(shape, lo, hi):
    """Keep the part of a shape with a (= -57.15 - x) between lo and hi."""
    x0 = -LP.HS["obj_x"]
    return shape.intersect(cq.Solid.makeBox(hi - lo, 600, 600, cq.Vector(x0 - hi, -300, -300)))


if __name__ == "__main__":
    h = LP.hurryscan25()
    st = LP.input_stack()
    parts = [st[k] for k in ("base", "turret", "cell", "block", "mount", "plate", "rail")]
    top = [clip_a(p, 30.0, 400.0) for p in parts]
    low = [clip_a(p, -10.0, 30.0) for p in parts]
    model = build_sam2("configs/sam2.1/sam2.1_hiera_s.yaml", str(SAM_CKPT), device="cpu")
    pred = SAM2ImagePredictor(model)
    res = {}
    POS = {"06": [(560, 200), (450, 280), (420, 150), (630, 250), (470, 380)],
           "08": [(440, 120), (600, 200), (430, 300), (540, 330)]}
    NEG = {"06": [(150, 150), (800, 300), (300, 700), (700, 700)], "08": [(150, 200), (800, 200), (500, 700), (850, 450)]}
    for v in ("06", "08"):
        cam = np.load(CAL / f"cam{v}.npy")
        im = cv2.imread(str(photo(v)))
        H, W = im.shape[:2]
        M = np.zeros((H, W), np.uint8)
        for p in top:
            M |= raster(p, cam, (W, H))
        DC = raster(h["body"], cam, (W, H))
        for p in low:
            DC |= raster(p, cam, (W, H))
        DC = DC & (1 - M)
        ys, xs = np.nonzero(M)
        box = np.array([xs.min() - 20, ys.min() - 20, xs.max() + 20, ys.max() + 20])
        pred.set_image(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
        pts = np.array(POS[v] + NEG[v], float)
        lab = np.array([1] * len(POS[v]) + [0] * len(NEG[v]))
        with torch.inference_mode():
            masks, scores, _ = pred.predict(point_coords=pts, point_labels=lab, box=box, multimask_output=True)
        best = None
        for mk, sc in zip(masks, scores):
            S = (mk > 0).astype(np.uint8)
            keep = 1 - DC
            inter = int((M & S & keep).sum())
            uni = int(((M | S) & keep).sum())
            iou = inter / max(uni, 1)
            if best is None or sc > best[1]:
                best = (iou, float(sc), S)
        iou, sc, S = best
        res[v] = dict(iou=round(iou, 3), sam_score=round(sc, 3), model_px=int((M & (1 - DC)).sum()),
                      sam_px=int((S & (1 - DC)).sum()))
        vis = im.copy()
        vis[(M == 1) & (S == 1)] = (0.5 * vis[(M == 1) & (S == 1)] + [0, 120, 0]).astype(np.uint8)
        vis[(M == 1) & (S == 0)] = (0.5 * vis[(M == 1) & (S == 0)] + [0, 0, 120]).astype(np.uint8)
        vis[(M == 0) & (S == 1) & (DC == 0)] = (0.5 * vis[(M == 0) & (S == 1) & (DC == 0)] + [120, 0, 0]).astype(np.uint8)
        vis[DC == 1] = (0.6 * vis[DC == 1] + [60, 60, 60]).astype(np.uint8)
        cv2.imwrite(str(CAL / f"iou_{v}.png"), vis)
        print(v, res[v], flush=True)
    json.dump(res, open(CAL / "iou.json", "w"), indent=1)
