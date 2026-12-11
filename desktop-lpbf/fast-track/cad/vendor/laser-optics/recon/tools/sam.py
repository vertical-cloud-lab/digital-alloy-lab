"""SAM 2.1 (small, CPU) masks from point/box prompts, kept in /tmp; overlay for checking; quadrilateral fit.
    from sam import Seg; s = Seg(img); m = s.mask(pos=[(x,y)], neg=[(x,y)], box=(x0,y0,x1,y1))"""
import numpy as np, cv2, torch
from PIL import Image
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
torch.set_num_threads(2)
_PRED = None
def predictor():
    global _PRED
    if _PRED is None:
        model = build_sam2("configs/sam2.1/sam2.1_hiera_s.yaml", "/tmp/sam2ckpt/sam2.1_hiera_small.pt", device="cpu")
        _PRED = SAM2ImagePredictor(model)
    return _PRED
class Seg:
    def __init__(self, img):
        self.path = img
        self.im = np.array(Image.open(img).convert("RGB"))
        self.p = predictor()
        with torch.inference_mode():
            self.p.set_image(self.im)
    def mask(self, pos=(), neg=(), box=None, multi=False):
        pts = list(pos) + list(neg)
        lab = [1] * len(pos) + [0] * len(neg)
        kw = {}
        if pts:
            kw["point_coords"] = np.array(pts, float); kw["point_labels"] = np.array(lab)
        if box is not None:
            kw["box"] = np.array(box, float)
        with torch.inference_mode():
            m, sc, _ = self.p.predict(multimask_output=multi, **kw)
        i = int(np.argmax(sc))
        return m[i].astype(bool), float(sc[i])
def overlay(img, masks, out, colors=None):
    im = np.array(Image.open(img).convert("RGB")).astype(float)
    cols = colors or [(255,0,0),(0,255,0),(0,0,255),(255,255,0),(255,0,255),(0,255,255),(255,128,0),(128,0,255)]
    for k, m in enumerate(masks):
        c = np.array(cols[k % len(cols)], float)
        im[m] = 0.55 * im[m] + 0.45 * c
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        tmp = im.astype(np.uint8).copy()
        cv2.drawContours(tmp, cs, -1, tuple(int(v) for v in c), 1)
        im = tmp.astype(float)
    Image.fromarray(im.astype(np.uint8)).save(out)
def quad(m):
    """Fit a quadrilateral to a mask's outer contour: 4 lines fitted (least squares) to the contour points nearest each
    side of a simplified polygon; returns the 4 corners (float) in order."""
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    peri = cv2.arcLength(c.astype(np.float32), True)
    for eps in np.linspace(0.01, 0.08, 30):
        ap = cv2.approxPolyDP(c.astype(np.float32), eps * peri, True)[:, 0, :]
        if len(ap) == 4:
            break
    if len(ap) != 4:
        return None
    lines = []
    for k in range(4):
        a, b = ap[k], ap[(k + 1) % 4]
        d = b - a; L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]])
        t = (c - a) @ u; dist = np.abs((c - a) @ n)
        sel = c[(t > 0.1 * L) & (t < 0.9 * L) & (dist < 6)]
        if len(sel) < 5:
            sel = np.array([a, b])
        mu = sel.mean(0); _, _, vt = np.linalg.svd(sel - mu); dirv = vt[0]
        lines.append((mu, dirv))
    corners = []
    for k in range(4):
        (p1, d1), (p2, d2) = lines[k - 1], lines[k]
        A = np.array([d1, -d2]).T
        s = np.linalg.solve(A, p2 - p1)
        corners.append(p1 + s[0] * d1)
    return np.array(corners)
