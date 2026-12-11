"""Labfacility XE-3450-001 patch thermocouple (MON6): what mon_parts.PATCH and PLUG draw, read from the makers' files
(#363, child 7).

    python -m vendor.monitoring.fit.xe3450        # from desktop-lpbf/fast-track/cad -> fit/out/fit_xe3450.json
    (the files below in /tmp/ft-vcad/monitoring/labfacility/; none is committed)

Sources:
  5425_XE-3450-001.pdf (Labfacility's data sheet TC-57, Jan-24, as DigiKey serves it): p. 2 "Length 40mm x Width
      13mm x Height 5mm", and a top-view photo of the patch (image xref 19, 579 x 424 px) with its lead's sleeve.
      Scaled by the 40: the red patch's long side (a minimum-area rectangle on the red pixels).
  2646663.pdf (Labfacility's drawing FAR007/0313, the miniature in-line plug): 20.15 x 16.60 x 8.00, the flat pins
      7.90 apart; the pins' length and section are scaled off its schematic (about 10.1 x 3.2 x 0.9).
  rs_0900766b816701e7.pdf (RS's data sheet for the same 1/0.2 mm PFA twin-twist type K lead): 1.0 mm overall.
Frames: the photo's pixels; the patch's own: s along its length from the white tab's end (0) to the sleeve's end
(40), w across. Uncertainties 1 sigma: an edge +-1 px on the red mask, +-1.5 px for the edges read by eye on a 3x
crop (the dome's, the tab's), the scale's own (two edges over 203.7 px) added.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

import cv2
import numpy as np
import pymupdf as fitz

HERE = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path("/tmp/ft-vcad/monitoring/labfacility")
OUT = HERE / "out" / "fit_xe3450.json"
DIAG = pathlib.Path("/tmp/work/fit2")                     # diagnostic overlay (not in the repo)
FILES = dict(   # the sha256 is what was read (RS's site refuses scripts: its sheet was read in a browser)
    tc57=("5425_XE-3450-001.pdf", "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5784/5425_XE-3450-001.pdf",
          "b18a5c0148cb0efb7783150c1c92519f03f3446fe29335b2a5c2874fbc4cae53"),
    plug=("2646663.pdf", "https://www.farnell.com/datasheets/2646663.pdf",
          "20262f03b55a00adafea457e3818c3e3a44490e4a1817b4b30767e5e6afe56f8"),
    rs_lead=("rs_0900766b816701e7.pdf", "https://docs.rs-online.com/6840/0900766b816701e7.pdf",
             "b77f524289f25042f6403b111c289a2c62fb4f6f0f712c413d5791b657a9ee00"))
# Read by eye on a 3x crop of the photo (px): the dome's ends and sides, the sleeve's, the white tab's far end
EYE = dict(dome_x=(180.0, 279.3), dome_y=(336.0, 376.0), sleeve_x=(281.7, 340.0), sleeve_y=(348.3, 364.3), tab_x0=31.7)
# (the sleeve is also segmented: gray < 170; the dome's edge is a soft shading change, left to the eye)
EYE_SD = 1.5


def photo():
    d = fitz.open(SRC / FILES["tc57"][0])
    pix = fitz.Pixmap(d, 19)
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3][..., ::-1].copy()


def red_patch(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = (((h < 12) | (h > 170)) & (s > 90) & (v > 60)).astype(np.uint8)
    m[:290] = 0                                                    # the data sheet's red header graphics
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    k = 1 + int(np.argmax(st[1:, 4]))
    m = (lab == k).astype(np.uint8)
    ff = np.pad(m, 1); cv2.floodFill(ff, None, (0, 0), 2)
    return ff[1:-1, 1:-1] != 2


def sleeve_mask(bgr, x1, cy):
    """The black sleeve past the patch's end: pixels darker than half-way between it (gray 80-100) and the paper
    (250), in a band, opened with a 13 px tall kernel so the thin light leads beyond it drop out."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    m = np.zeros(g.shape, np.uint8)
    y0, y1, xa = int(cy - 20), int(cy + 20), int(x1) - 2
    m[y0:y1, xa:xa + 110] = (g[y0:y1, xa:xa + 110] < 170)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((13, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    return (lab == 1 + int(np.argmax(st[1:, 4]))) if n > 1 else m.astype(bool)


def outline(s0, s1, w, r0=0.0, r1=0.0, n=24):
    """A rectangle s0..s1 x -w/2..w/2 with its corners at s0 rounded to r0 and at s1 to r1, as (s, t) points."""
    pts = []
    for (sc, tc, r, a0) in ((s1 - r1, -w / 2 + r1, r1, -90.0), (s1 - r1, w / 2 - r1, r1, 0.0),
                            (s0 + r0, w / 2 - r0, r0, 90.0), (s0 + r0, -w / 2 + r0, r0, 180.0)):
        for k in range(n + 1):
            a = np.radians(a0 + 90.0 * k / n)
            pts.append((sc + r * np.cos(a), tc + r * np.sin(a)))
    return pts


def model_mask(shape, to_px, W, PATCH, corner=None):
    """mon_parts' patch seen from above, flat: the pad L x W (its corners rounded as PATCH["corner"]: at the tab's
    end, at the sleeve's), the sleeve (its diameter wide) from 1 inside the end to its length past it, on the center
    line."""
    L, (sd, sl) = PATCH["L"], PATCH["sleeve"]
    r0, r1 = PATCH.get("corner", (0.0, 0.0)) if corner is None else corner
    m = np.zeros(shape, np.uint8)
    for s0, s1, w, rr in ((0.0, L, W, (r0, r1)), (L - 1.0, L + sl, sd, (0.0, 0.0))):
        poly = np.array([to_px(s, t) for s, t in outline(s0, s1, w, *rr)])
        cv2.fillConvexPoly(m, np.round(poly * 16).astype(np.int32), 1, cv2.LINE_8, 4)
    return m.astype(bool)


def corners(ref, to_px, W, PATCH, tol=0.0005):
    """The pad's corner radii at each end: the IoU of the outline against the photo's (W the photo's width), over a
    grid; the best, and the range within tol of it at each end with the other end at its best."""
    grid = np.arange(0.0, 5.01, 0.25)
    iou = lambda c: float((ref & (m := model_mask(ref.shape, to_px, W, PATCH, c))).sum() / (ref | m).sum())
    tab = np.array([[iou((a, b)) for b in grid] for a in grid])
    i, j = np.unravel_index(np.argmax(tab), tab.shape)
    rng = lambda row: [float(grid[k]) for k in np.nonzero(row >= tab[i, j] - tol)[0][[0, -1]]]
    return dict(tab_end=float(grid[i]), sleeve_end=float(grid[j]), iou=round(float(tab[i, j]), 4),
                iou_square=round(float(tab[0, 0]), 4), range_tab_end=rng(tab[:, j]), range_sleeve_end=rng(tab[i, :]),
                tol=tol, grid=[float(grid[0]), float(grid[-1]), 0.25])


def main():
    sys.path.insert(0, str(HERE.parent))
    import mon_parts
    PATCH, PLUG = mon_parts.PATCH, mon_parts.PLUG
    srcs = {k: dict(file=f, url=u, sha256=hashlib.sha256((SRC / f).read_bytes()).hexdigest()) for k, (f, u, _) in FILES.items()}
    assert all(srcs[k]["sha256"] == FILES[k][2] for k in FILES), "a source file differs from the one read"
    texts = {k: "\n".join(p.get_text() for p in fitz.open(SRC / FILES[k][0])) for k in FILES}
    bgr = photo()
    red = red_patch(bgr)
    ys, xs = np.nonzero(red)
    (cx, cy), (a, b), ang = cv2.minAreaRect(np.c_[xs, ys].astype(np.float32))
    Lpx, Wpx = max(a, b), min(a, b)
    mm = 40.0 / Lpx
    rel = np.sqrt(2) / Lpx                                          # the scale's own: two edges at +-1 px
    th = np.radians(ang if a >= b else ang + 90.0)                  # the long axis' direction in the image
    u, v = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
    if u[0] < 0:
        u = -u
    x0 = np.array([cx, cy]) - u * Lpx / 2                           # s = 0: the white tab's end (left)
    to_px = lambda s, t: x0 + u * s / mm + v * t / mm
    sd = lambda px, sig_px=EYE_SD: round(float(np.hypot(sig_px * mm, px * mm * rel)), 2)
    L = lambda px: round(float(px * mm), 2)
    s_of = lambda x: (x - x0[0]) / u[0]                             # along the length (the axis is level to 0.7 deg)
    dome = dict(length=(L(EYE["dome_x"][1] - EYE["dome_x"][0]), sd(EYE["dome_x"][1] - EYE["dome_x"][0], EYE_SD * 1.41)),
                width=(L(EYE["dome_y"][1] - EYE["dome_y"][0]), sd(EYE["dome_y"][1] - EYE["dome_y"][0], EYE_SD * 1.41)),
                s0=(L(s_of(EYE["dome_x"][0])), sd(s_of(EYE["dome_x"][0]), np.hypot(EYE_SD, 1))),
                s1=(L(s_of(EYE["dome_x"][1])), sd(s_of(EYE["dome_x"][1]), np.hypot(EYE_SD, 1))))
    x1 = x0[0] + u[0] * Lpx                                         # s = 40, the sleeve's end of the patch
    slv = sleeve_mask(bgr, x1, cy)
    sy, sx = np.nonzero(slv)
    cols = np.arange(int(x1) + 8, sx.max() - 7)
    dpx = float(np.median([slv[:, c].sum() for c in cols]))
    sleeve = dict(length_past_end=(L(sx.max() + 0.5 - x1), sd(sx.max() + 0.5 - x1, np.sqrt(2))),
                  diameter=(L(dpx), sd(dpx, np.sqrt(2))),
                  center_offset=(L(float(np.mean([np.nonzero(slv[:, c])[0].mean() for c in cols])) - cy), sd(1.0, 1.0)),
                  by_eye=dict(length_past_end=L(EYE["sleeve_x"][1] - x1), diameter=L(EYE["sleeve_y"][1] - EYE["sleeve_y"][0])))
    tab = dict(past_end=(L(x0[0] - EYE["tab_x0"]), sd(x0[0] - EYE["tab_x0"], np.hypot(EYE_SD, 1))))
    width = (L(Wpx), sd(Wpx, np.sqrt(2)))
    ref = red | slv
    corner = corners(ref, to_px, width[0], PATCH)
    half = lambda rg: max(0.25, (rg[1] - rg[0]) / 2)                # the grid's step at least
    res_iou = {}
    for W in (PATCH["W"], width[0]):
        m = model_mask(red.shape, to_px, W, PATCH)
        res_iou[f"W={W}"] = round(float((ref & m).sum() / (ref | m).sum()), 4)
        o = bgr // 2 + 127
        o[ref & ~m], o[m & ~ref] = (0, 0, 255), (255, 0, 0)         # red: the photo only; blue: the model only
        DIAG.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(DIAG / f"iou_xe3450_W{W}.png"), cv2.resize(o, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
    quote = lambda k, key: next((ln.strip() for ln in texts[k].splitlines() if key in ln), None)
    out = dict(
        part="Labfacility XE-3450-001 (MON6)", sources=srcs,
        tc57=dict(text=quote("tc57", "Length 40"), photo_xref=19, photo_px=list(bgr.shape[1::-1]),
                  red_rect_px=dict(center=[round(cx, 2), round(cy, 2)], length=round(Lpx, 2), width=round(Wpx, 2),
                                   angle_deg=round(ang, 2)),
                  mm_per_px=(round(mm, 5), round(mm * rel, 5)), width=width, dome=dome, sleeve=sleeve, white_tab=tab,
                  eye_px=EYE, eye_sd_px=EYE_SD,
                  note="The photo's patch is 14.3 wide against the text's 13; mon_parts draws the text's 13. Its corners "
                       "are rounded as `corners` fits them; the dome's (mon_parts' dome_r) are read by eye."),
        iou_top_view=res_iou, corners=corner,
        plug=dict(drawing="FAR007/0313", found_in_text="FAR007" in texts["plug"], L=20.15, W=16.60, T=8.00,
                  pin_pitch=7.90, pin_scaled=(10.1, 3.2, 0.9), drawn=PLUG),
        lead=dict(rs_quote=[quote("rs_lead", "Overall diameter"), quote("rs_lead", "1.0mm"), quote("rs_lead", "1/0.2")],
                  overall=1.0, drawn=PATCH["lead"]),
        drawn=[dict(key=k, drawn=dv, measured=m, sd=s_, differs=bool(abs(dv - m) > s_)) for k, dv, (m, s_) in (
            ("W", PATCH["W"], width), ("dome[0] length", PATCH["dome"][0], dome["length"]),
            ("dome[1] width", PATCH["dome"][1], dome["width"]), ("dome_x[0]", PATCH["dome_x"][0], dome["s0"]),
            ("dome_x[1]", PATCH["dome_x"][1], dome["s1"]), ("sleeve[0] diameter", PATCH["sleeve"][0], sleeve["diameter"]),
            ("sleeve[1] length", PATCH["sleeve"][1], sleeve["length_past_end"]),
            ("corner[0] at the tab's end", PATCH["corner"][0], (corner["tab_end"], half(corner["range_tab_end"]))),
            ("corner[1] at the sleeve's end", PATCH["corner"][1], (corner["sleeve_end"], half(corner["range_sleeve_end"]))))])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=lambda o: o.item() if isinstance(o, np.generic) else str(o)) + "\n")
    print(json.dumps(dict(scale=out["tc57"]["mm_per_px"], width=width, dome=dome, sleeve=sleeve, tab=tab, iou=res_iou,
                          corners=corner,
                          lead=out["lead"]["rs_quote"], tc57=out["tc57"]["text"], drawn=out["drawn"]), indent=1,
                     default=lambda o: o.item() if isinstance(o, np.generic) else str(o)))


if __name__ == "__main__":
    main()
