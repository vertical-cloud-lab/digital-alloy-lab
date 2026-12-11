"""Line segments (OpenCV LSD) longer than Lmin, drawn with their ids for picking. python lsd.py IMG OUT Lmin [x0 y0 x1 y1]"""
import sys, json, numpy as np, cv2
img, out, Lmin = sys.argv[1], sys.argv[2], float(sys.argv[3])
roi = list(map(int, sys.argv[4:8])) if len(sys.argv) > 7 else None
g = cv2.imread(img, cv2.IMREAD_GRAYSCALE)
lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_ADV)
segs = np.asarray(lsd.detect(g)[0]).reshape(-1, 4)
L = np.hypot(segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1])
keep = segs[L >= Lmin]
if roi:
    cx = (keep[:, 0] + keep[:, 2]) / 2; cy = (keep[:, 1] + keep[:, 3]) / 2
    keep = keep[(cx > roi[0]) & (cx < roi[2]) & (cy > roi[1]) & (cy < roi[3])]
im = cv2.imread(img)
rng = np.random.default_rng(1)
for i, s in enumerate(keep):
    c = tuple(int(v) for v in rng.integers(60, 255, 3))
    cv2.line(im, (int(s[0]), int(s[1])), (int(s[2]), int(s[3])), c, 2)
    cv2.putText(im, str(i), (int((s[0] + s[2]) / 2) + 3, int((s[1] + s[3]) / 2) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, c, 1)
cv2.imwrite(out, im)
json.dump(keep.round(2).tolist(), open(out.replace(".png", ".json"), "w"))
print(len(keep), "segments")
