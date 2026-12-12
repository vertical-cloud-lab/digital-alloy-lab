"""How the hurrySCAN 25's housing is put together (#407): SCANLAB's sheets give its outline and the holes in two faces,
not its construction. Photos 06 and 08, rectified onto the drawn -y, +y and top faces through the calibrated cameras
(results.json "cameras"), show three bare aluminum plates (the entrance plate, the bottom plate and the far-end plate)
and a satin stainless cover bent round the top and both sides between them. This measures where each plate's band ends
and the cover begins: along a profile across each seam, the warmth r - b of the pixels (the cover is warm, the plates
neutral) crosses halfway between its median on the plate and on the cover. Several bands of rows per seam, both photos
where both see it; the labels on the -y face and the push-ins on the top are kept out of the bands.

    python frame.py              # prints the seams; --write puts them in results.json under "frame"
    python frame.py --save DIR   # also writes the rectified faces as PNG (scratch only: photos are not committed)

Photos: ../../fetch_sources.py's downloads (common.photo()). Head frame (x, y, z), mm, as lo_parts.hurryscan25().
"""
import argparse
import json
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import photo  # noqa: E402

RES = HERE / "results.json"
X0, L, Y0, Y1, H = -57.15, 206.9, -79.88, 60.12, 180.0
X1 = X0 + L
S = 4.0                                     # px per mm in the rectified faces


def camera(view):
    c = json.loads(RES.read_text())["cameras"][view]
    R, _ = cv2.Rodrigues(np.asarray(c["rotation_rodrigues"], float))
    return c["f_px"], np.asarray(c["principal_point_px"], float), R, np.asarray(c["translation_mm"], float)


def project(view, X):
    f, pp, R, t = camera(view)
    Xc = X @ R.T + t
    return np.c_[f * Xc[:, 0] / Xc[:, 2] + pp[0], f * Xc[:, 1] / Xc[:, 2] + pp[1]]


# a face: (photo, (u, w) -> head point, u range, w range); u runs left to right, w bottom to top in the PNG
FACES = {
    "minus_y_06": ("06", lambda u, w: np.c_[u, np.full_like(u, Y0), w], (X0 - 10, X1 + 10), (-10.0, H + 10)),
    "plus_y_08": ("08", lambda u, w: np.c_[u, np.full_like(u, Y1), w], (X0 - 10, X1 + 10), (-10.0, H + 10)),
    "top_08": ("08", lambda u, w: np.c_[u, w, np.full_like(u, H)], (X0 - 10, X1 + 10), (Y0 - 10, Y1 + 10)),
}


def rectify(name):
    view, fn, (u0, u1), (w0, w1) = FACES[name]
    img = np.asarray(Image.open(photo(view)).convert("RGB"), np.float32)
    us, ws = np.arange(u0, u1, 1 / S), np.arange(w1, w0, -1 / S)
    U, W = np.meshgrid(us, ws)
    p = project(view, fn(U.ravel(), W.ravel())).astype(np.float32)
    out = cv2.remap(img, p[:, 0].reshape(U.shape), p[:, 1].reshape(U.shape), cv2.INTER_LINEAR,
                    borderValue=(255, 0, 255))
    return out, us, ws


def seam(face, along, band, plate_side, near, half=9.0):
    """One seam crossing: the warmth profile along u ("u") or w ("w"), averaged over the band (lo, hi) of the other
    coordinate, near the expected edge; plate_side -1 or +1 says on which side of the edge the plate is."""
    img, us, ws = face
    warm = img[..., 0] - img[..., 2]
    if along == "u":
        rows = (ws >= band[0]) & (ws <= band[1])
        prof, xs = np.median(warm[rows], 0), us
    else:
        cols = (us >= band[0]) & (us <= band[1])
        prof, xs = np.median(warm[:, cols], 1), ws
    sel = (xs > near - half) & (xs < near + half)
    xs, prof = xs[sel], prof[sel]
    if along == "w":
        xs, prof = xs[::-1], prof[::-1]
    plate = np.median(prof[(xs - near) * plate_side > 3.0])
    cover = np.median(prof[(xs - near) * plate_side < -3.0])
    mid = 0.5 * (plate + cover)
    s = np.sign(prof - mid)
    k = np.where(s[:-1] != s[1:])[0]
    if not len(k) or cover - plate < 10.0:
        return None
    k = k[np.argmin(abs(xs[k] - near))]
    x = xs[k] + (mid - prof[k]) * (xs[k + 1] - xs[k]) / (prof[k + 1] - prof[k])
    return float(x), float(plate), float(cover)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--save")
    a = ap.parse_args()
    F = {k: rectify(k) for k in FACES}
    if a.save:
        for k, (img, _, _) in F.items():
            Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(pathlib.Path(a.save) / f"hs25-{k}.png")
    # (seam, face, profile along, bands of the other coordinate, the plate's side, the expected edge)
    jobs = [
        ("entrance plate's inner edge, x", "minus_y_06", "u", [(15, 40), (145, 172)], -1, -37.0),
        ("entrance plate's inner edge, x", "plus_y_08", "u", [(15, 40), (60, 80), (100, 120), (145, 172)], -1, -37.0),
        ("entrance plate's inner edge, x", "top_08", "u", [(-70, -50), (-40, -20)], -1, -37.0),
        ("far-end plate's inner edge, x", "minus_y_06", "u", [(15, 40), (60, 80), (100, 120), (145, 172)], 1, 143.0),
        ("far-end plate's inner edge, x", "plus_y_08", "u", [(15, 40), (60, 80), (100, 120), (145, 172)], 1, 143.0),
        ("far-end plate's inner edge, x", "top_08", "u", [(-70, -50), (-40, -20), (0, 30)], 1, 143.0),
        ("bottom plate's top edge, z", "minus_y_06", "w", [(-20, 0), (40, 60), (80, 100), (110, 130)], -1, 11.0),
        ("bottom plate's top edge, z", "plus_y_08", "w", [(-20, 0), (20, 40), (60, 80), (100, 120)], -1, 11.0),
    ]
    rows, out = [], {}
    for what, face, along, bands, side, near in jobs:
        for b in bands:
            r = seam(F[face], along, b, side, near)
            if r is None:
                continue
            rows.append((what, face, b, r))
            out.setdefault(what, []).append(r[0])
            print(f"{what:32s} {face:11s} band {b}: {r[0]:7.2f}  (warmth plate {r[1]:5.1f}, cover {r[2]:5.1f})")
    res = {}
    for what, v in out.items():
        v = np.array(v)
        res[what] = dict(mean=round(float(v.mean()), 2), sd=round(float(v.std(ddof=1)), 2), n=len(v))
        print(f"{what}: {v.mean():.2f} +- {v.std(ddof=1):.2f} (n {len(v)})")
    e = res["entrance plate's inner edge, x"]["mean"] - X0
    f = X1 - res["far-end plate's inner edge, x"]["mean"]
    b = res["bottom plate's top edge, z"]["mean"]
    print(f"plates: entrance {e:.1f}, far end {f:.1f}, bottom {b:.1f} thick")
    if a.write:
        R = json.loads(RES.read_text())
        R["frame"] = dict(
            about="#407: the housing's construction from photos 06 and 08 rectified onto the drawn faces (frame.py): "
                  "three bare aluminum plates and a satin stainless cover bent round the top and both sides; each "
                  "seam where the warmth r - b crosses halfway between plate and cover",
            seams=res, plates_mm=dict(entrance=round(e, 1), bottom=round(b, 1), far_end=round(f, 1)),
            model=dict(entrance=20.1, bottom=10.6, far_end=7.6, seam=0.6, bend=3.0),
            note="the cover's top bends (about R 3) and the seams' width (about 0.6, a dark line in every photo) are "
                 "by eye; the cover's sheet thickness can't be seen and is not drawn (the housing is drawn full)")
        RES.write_text(json.dumps(R, indent=1) + "\n")


if __name__ == "__main__":
    main()
