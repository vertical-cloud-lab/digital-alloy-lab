"""The CubXL as it stands, with the corrosion screen's planned parts drawn in as translucent ghosts.

Writes cubxl-ar.jpg (2400 x 1500, no text) and anchors.json (pixel positions of everything worth a
label, origin top-left of cubxl-ar.jpg) next to this script.

How it works:
1. Crop Ben's straight-on photo of the CubXL (2026-09-22) to 2400 x 1500, shelf out, controller in.
2. Match a camera to the photo. The deck is a clear plate of pill slots on a 25 mm (X) x 45 mm (Y)
   grid. Through each slot the bench shows as a dark crescent whose lowest point is the slot's near
   end at the deck top, (x, y - 12.5, 0). The script finds those crescents, assigns them to slots
   from four seed slots, and solves focal length and pose with cv2.calibrateCamera (one view,
   principal point fixed at the image center, square pixels, no distortion).
3. Put the slot grid in the CubOS deck frame of Ben's 2026-10-02 calibration: slot centers at
   X = 12.5 + 25 n, Y = 45 m (deck_keys.py), with photo column 16 = X 287.5 (Ben's tip rack 1, whose
   keys sit on that column) and the front row at Y 45. The head then back-projects to X 355, Y 278,
   the corner of the working volume, where a homed machine sits.
4. Render the planned parts from the alloy-corrosion CAD (commit 77e5022) at their planned deck
   positions with pyvista from that camera, hide what real objects stand in front of, and
   composite them as ghosts: light cyan-white fill at about 45 % with a brighter outline.

    xvfb-run -a python -I make_ar.py --photo ben-0922.jpg --cad /tmp/dal77/alloy-corrosion
    # get the CAD with: git archive 77e5022 alloy-corrosion | tar -x -C /tmp/dal77

For a newer photo, see README.md: new seed slots (--seeds), new crop (--crop), new real-object
anchors and occluder outlines (REAL_ANCHORS, VIAL_CLUSTER below), and check the solve's printout.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
OUT_W, OUT_H = 2400, 1500

# ------------------------------------------------------------------ the photo (Ben, 2026-09-22, 4032 x 3024)
CROP = (0, 480, 3920, 2450)  # x0, y0, w, h in photo pixels: shelf out, controller box in, a strip of bench in front
# four slots, local (column from the left, row from the front) -> photo pixel of the slot's near end
SEEDS = {(0, 0): (1476, 2339), (17, 0): (3336, 2352), (0, 4): (1601, 2039), (9, 4): (2378, 2042)}
DECK_POLY = [(1380, 2390), (1640, 1745), (3330, 1745), (3480, 2390)]  # where to look for slots
COL0, ROW0 = -5, 1  # photo column c is slot n = c + COL0 (X = 12.5 + 25 n); photo row r is m = r + ROW0 (Y = 45 m)
# the real vials and the black holder on the deck: outline in the photo, and their distance from the camera
VIAL_CLUSTER = [(2455, 1790), (2575, 1785), (2580, 1850), (2725, 1855), (2728, 1915), (2712, 1960), (2712, 2350),
                (2590, 2352), (2575, 2200), (2455, 2205)]
VIAL_XYZ = (155.0, 60.0, 40.0)  # a point on the front vials, CubOS mm: anything farther is behind them
# real things to label, photo pixels: point, bbox (x0, y0, x1, y1)
REAL_ANCHORS = {
    "e_stop": {"what": "red E-stop button on the Genmitsu controller box", "pt": (678, 2030), "bbox": (632, 1990, 724, 2072)},
    "controller": {"what": "Genmitsu controller box (Resume, Pause, Reset, E-stop)", "pt": (420, 2080), "bbox": (0, 1775, 905, 2430)},
    "vial_caps": {"what": "magnetic vial caps on 20 mL vials (two black, one white)", "pt": (2648, 1985), "bbox": (2560, 1850, 2735, 2075)},
    "head": {"what": "tool head: controller boards on the tool plate, Z carriage, electromagnet", "pt": (2930, 860), "bbox": (2600, 545, 3290, 1490)},
    "electromagnet": {"what": "the capper's electromagnet (it lifts the caps)", "pt": (3188, 1380), "bbox": (3140, 1290, 3235, 1470)},
    "pipette": {"what": "white body with the pink tip, right of the head", "pt": (3395, 1000), "bbox": (3290, 615, 3505, 1545)},
    "deck": {"what": "clear slotted deck", "pt": (1880, 2160), "bbox": (1360, 1740, 3480, 2420)},
    "tip_rack_1": {"what": "Ben's tip rack 1, on the deck now (empty)", "pt": (3110, 2040), "bbox": (2965, 1800, 3245, 2275)},
}

# ------------------------------------------------------------------ the plan (CubOS deck frame, mm)
# deck_cu.py, plot_deck_layout.py and bom/cad/cad_build_parts.py at 77e5022
STATION_X, STATION_Y, FACE_Z = [185.0, 210.0, 235.0, 260.0], 240.0, 22.0
TUBE_X, TUBE_Y = [176.0 + 12.0 * k for k in range(8)], [36.0, 54.0]
RACK2_A1, RACK2_A2, TIP_PITCH = (266.75, 89.0), (258.25, 89.0), 8.5
HOLDER_X, HOLDER_Y = 318.0, [35.0 + 33.0 * k for k in range(9)]
STOCKS = {"spare": 35.0, "1 M HNO3": 68.0, "seawater (ASW)": 101.0, "ASW + 10 mg/L S": 134.0, "ASW + 0.1 mg/L S": 167.0,
          "DI water": 200.0}
VIAL_R, VIAL_RIM, VIAL_CAP_TOP = 13.75, 56.0, 71.0
RACK1 = (276.6, 75.0, 297.6, 213.0, 66.0)  # Ben's tip rack 1, real: A1 (291.332, 89), 21 x 138 x 66, row A 14 mm from its front
MAGNET_PX = (3188.0, 1466.0)  # photo pixel of the electromagnet's bottom face center
ID_STEP = 12  # ghost part i renders as red = 12 i in the id pass
HEAD_Y = 278.0  # the head's Y (back of the working volume); the magnet face is then at about (355, 278, 149)


def args():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--photo", required=True, help="Ben's 2026-09-22 photo (JPEG, 4032 x 3024)")
    ap.add_argument("--cad", required=True, help="alloy-corrosion folder from commit 77e5022")
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--seeds", help="JSON {\"c,r\": [x, y]} of four seed slots, to replace SEEDS")
    ap.add_argument("--crop", help="x0,y0,w,h in photo pixels, to replace CROP (w/h should be 1.6)")
    ap.add_argument("--debug", help="also write this JPEG: the output with the slot grid and the anchors drawn in")
    return ap.parse_args()


# ------------------------------------------------------------------ 1-2. the camera
def find_crescents(img):
    """Dark crescents (the bench seen through each slot): bottom-center pixel of each blob."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    mask = np.zeros_like(g)
    cv2.fillPoly(mask, [np.int32(DECK_POLY)], 255)
    m = ((g < 70) & (mask > 0)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    pts = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 40 < a < 4000 and w > 1.3 * h and w < 90:
            ys, xs = np.nonzero(lab[y:y + h, x:x + w] == i)
            cx = xs.mean() + x
            near = np.abs(xs + x - cx) < max(3, w * 0.15)
            pts.append((cx, (ys[near].max() if near.any() else h - 1) + y))
    return np.float32(pts)


def near_end(c, r):
    """CubOS (X, Y, 0) of the near end of the slot in photo column c, row r (pills 25 mm long along Y)."""
    return (12.5 + 25.0 * (c + COL0), 45.0 * (r + ROW0) - 12.5, 0.0)


def solve_camera(img, seeds):
    blobs = find_crescents(img)
    src = np.float32([near_end(*k)[:2] for k in seeds])
    H, _ = cv2.findHomography(src, np.float32(list(seeds.values())))
    match = {}
    for c in range(-1, 19):
        for r in range(-1, 12):
            p = cv2.perspectiveTransform(np.float32([[near_end(c, r)[:2]]]), H)[0, 0]
            d = np.linalg.norm(blobs - p, axis=1)
            if len(d) and d.min() < 8:
                match[(c, r)] = blobs[int(d.argmin())]
    src = np.float32([near_end(*k)[:2] for k in match])
    dst = np.float32(list(match.values()))
    _, inl = cv2.findHomography(src, dst, cv2.RANSAC, 3.0)
    keep = [k for k, ok in zip(match, inl.ravel()) if ok]
    obj = np.float32([near_end(*k) for k in keep])
    imgp = np.float32([match[k] for k in keep])
    h, w = img.shape[:2]
    K0 = np.array([[3000.0, 0, w / 2], [0, 3000.0, h / 2], [0, 0, 1]])
    flags = (cv2.CALIB_USE_INTRINSIC_GUESS | cv2.CALIB_FIX_PRINCIPAL_POINT | cv2.CALIB_FIX_ASPECT_RATIO
             | cv2.CALIB_ZERO_TANGENT_DIST | cv2.CALIB_FIX_K1 | cv2.CALIB_FIX_K2 | cv2.CALIB_FIX_K3)
    rms, K, _, rv, tv = cv2.calibrateCamera([obj], [imgp], (w, h), K0, np.zeros(5), flags=flags)
    rv, tv = rv[0].ravel(), tv[0].ravel()
    pr, _ = cv2.projectPoints(obj, rv, tv, K, None)
    err = np.linalg.norm(pr[:, 0] - imgp, axis=1)
    R, _ = cv2.Rodrigues(rv)
    cam = {"K": K, "R": R, "t": tv, "rvec": rv, "C": -R.T @ tv, "n": len(keep), "rms": float(np.sqrt((err ** 2).mean())),
           "max": float(err.max()), "rows": sorted({k[1] for k in keep}), "cols": sorted({k[0] for k in keep})}
    print(f"camera: {cam['n']} slots, f {K[0, 0]:.1f} px, reprojection rms {cam['rms']:.2f} px, max {cam['max']:.2f} px "
          f"(photo pixels); camera at {np.round(cam['C'], 1)} mm")
    return cam


def project(cam, pts):
    q, _ = cv2.projectPoints(np.float64(pts).reshape(-1, 3), cam["rvec"], cam["t"], cam["K"], None)
    return q.reshape(-1, 2)


def back_project(cam, px, y_plane):
    d = cam["R"].T @ np.linalg.inv(cam["K"]) @ np.array([px[0], px[1], 1.0])
    s = (y_plane - cam["C"][1]) / d[1]
    return cam["C"] + s * d


# ------------------------------------------------------------------ 3. the ghost parts
def revolve(profile_rz, res=32):
    pts = np.array([[r, 0.0, z] for r, z in profile_rz])
    poly = pv.PolyData(pts, faces=np.hstack([[len(pts)], np.arange(len(pts))]))
    return poly.extrude_rotate(resolution=res, angle=360.0, capping=False, rotation_axis=(0, 0, 1)).triangulate().clean()


def stl(cad, rel):
    return pv.read(str(Path(cad) / rel)).triangulate().clean()


def build_ghosts(cad, cap_at):
    """Planned parts, in the CubOS deck frame. Each value: list of meshes (one ghost part)."""
    cu = "copper/cad/"
    g = {}
    tray = [stl(cad, cu + "coupon_tray.stl")]
    for i, sx in enumerate(STATION_X):
        tray.append(stl(cad, cu + ("ptfe_blank.stl" if i == 3 else "coupon_20x20x6.stl")).translate((sx, STATION_Y, FACE_Z)))
        tray.append(stl(cad, cu + "well_lid.stl").translate((sx, STATION_Y, FACE_Z)))
    g["coupon_tray"] = tray
    cap = [stl(cad, cu + f) for f in ("electrode_cap.stl", "steel_disc.stl", "ag_agcl_ref.stl", "pt_coil.stl", "cap_pogo_pins.stl")]
    g["electrode_cap"] = [m.translate(cap_at) for m in cap]
    tube = revolve([(0.0, 0.0), (1.2, 0.0), (3.6, 12.0), (3.9, 30.0), (4.8, 30.0), (4.8, 32.0), (4.2, 32.0), (3.9, 31.0)], 28)
    g["tube_rack"] = [stl(cad, "bom/cad/tube_rack_2x8.stl")] + [tube.translate((x, y, 0.0)) for y in TUBE_Y for x in TUBE_X]
    tip = revolve([(0.0, 0.0), (0.45, 0.0), (2.6, 30.0), (2.9, 37.0), (3.3, 39.0), (2.6, 39.0)], 20)
    tips = [tip.translate((ax, RACK2_A1[1] + TIP_PITCH * k, 66.0 - 39.0)) for k in range(15) for ax in (RACK2_A1[0], RACK2_A2[0])]
    g["tip_rack"] = [stl(cad, "bom/cad/tip_rack_2x15.stl")] + tips
    # Ben's 9-position 20 mL holder (its STEP stayed in byu-vcl): drawn as its 33.4 x 297.4 x 35 mm block
    holder = pv.Box(bounds=(HOLDER_X - 16.7, HOLDER_X + 16.7, HOLDER_Y[0] - 16.7, HOLDER_Y[-1] + 16.7, 0.0, 35.0)).triangulate()
    vial = revolve([(0.0, 1.0), (VIAL_R, 1.0), (VIAL_R, VIAL_RIM - 4.0), (12.0, VIAL_RIM - 2.0), (12.0, VIAL_RIM)], 48)
    vcap = revolve([(0.0, VIAL_RIM - 3.0), (14.0, VIAL_RIM - 3.0), (14.0, VIAL_CAP_TOP), (0.0, VIAL_CAP_TOP)], 48)
    g["stock_holder"] = [holder]
    for name, y in STOCKS.items():
        key = "seawater_vial" if name.startswith("seawater") else f"vial:{name}"
        g[key] = [vial.translate((HOLDER_X, y, 0.0)), vcap.translate((HOLDER_X, y, 0.0))]
    cups = stl(cad, "bom/cad/cup_block_3.stl")
    g["rinse_cups"] = [cups]
    return g


# ------------------------------------------------------------------ 4. render and composite
def plotter(cam, w, h, aa=True):
    pl = pv.Plotter(off_screen=True, window_size=(w, h))
    if not aa:  # exact colors for the id pass: no multisampling, no FXAA
        pl.ren_win.SetMultiSamples(0)
        pl.disable_anti_aliasing()
    pl.set_background("black")
    c = pl.camera
    fwd = cam["R"].T @ np.array([0.0, 0.0, 1.0])
    up = -(cam["R"].T @ np.array([0.0, 1.0, 0.0]))
    c.position = tuple(cam["C"])
    c.focal_point = tuple(cam["C"] + 1000.0 * fwd)
    c.up = tuple(up)
    c.view_angle = math.degrees(2 * math.atan(h / 2 / cam["K"][1, 1]))
    return pl


def render_pass(cam, w, h, ghosts, mode):
    pl = plotter(cam, w, h, aa=mode != "id")
    allm = [m for ms in ghosts.values() for m in ms]
    if mode == "fill":
        pl.remove_all_lights()
        pl.add_light(pv.Light(position=(-400, -900, 900), focal_point=(200, 200, 0), intensity=0.75))
        pl.add_light(pv.Light(position=(700, -300, 500), focal_point=(200, 200, 0), intensity=0.35))
        for m in allm:
            pl.add_mesh(m, color="#e8fbff", ambient=0.55, diffuse=0.55, specular=0.05, smooth_shading=False)
    elif mode == "id":
        for i, (k, ms) in enumerate(ghosts.items(), start=1):
            for m in ms:
                pl.add_mesh(m, color=(ID_STEP * i / 255.0, 0, 0), lighting=False)
    elif mode == "edges":  # creases of the block-like parts; small round parts get only their outlines
        import vtk
        vtk.vtkMapper.SetResolveCoincidentTopologyToPolygonOffset()
        for k, ms in ghosts.items():
            for j, m in enumerate(ms):
                pl.add_mesh(m, color="black", lighting=False)
                if j > 0 and k in ("tube_rack", "tip_rack"):
                    continue  # tubes and tips
                e = m.extract_feature_edges(feature_angle=50, boundary_edges=True, non_manifold_edges=False, manifold_edges=False)
                if e.n_cells:
                    pl.add_mesh(e, color="white", line_width=2.5, lighting=False)
    elif mode == "occluder":  # the real tip rack 1, so ghosts behind it are hidden
        x0, y0, x1, y1, z1 = RACK1
        pl.add_mesh(pv.Box(bounds=(x0, x1, y0, y1, 0.0, z1)), color="white", lighting=False)
    pl.render()
    img = pl.screenshot(return_img=True)
    depth = -pl.get_image_depth(fill_value=np.nan)  # distance along the view axis, mm
    pl.close()
    return img, depth


def composite(photo, cam, ghosts):
    h, w = photo.shape[:2]
    fill, d_ghost = render_pass(cam, w, h, ghosts, "fill")
    ids, _ = render_pass(cam, w, h, ghosts, "id")
    edges, _ = render_pass(cam, w, h, ghosts, "edges")
    _, d_rack = render_pass(cam, w, h, ghosts, "occluder")
    inside = np.isfinite(d_ghost)
    # hidden: behind Ben's tip rack, or behind the real vials (their outline in the photo)
    hidden = np.isfinite(d_rack) & inside & (d_ghost > d_rack + 0.5)
    vmask = np.zeros((h, w), np.uint8)
    cv2.fillPoly(vmask, [np.int32(VIAL_CLUSTER)], 1)
    vdist = float((cam["R"] @ np.array(VIAL_XYZ) + cam["t"])[2])
    hidden |= (vmask > 0) & inside & (d_ghost > vdist)
    vis = inside & ~hidden
    weight = vis.astype(np.float32)
    # outlines: part boundaries and depth steps (2D), plus creases (3D feature edges)
    idc = np.rint(ids[..., 0].astype(np.float32) / ID_STEP).astype(np.int16)  # ghost part index, 0 = none
    k3 = np.ones((3, 3), np.uint8)
    bound = (cv2.dilate(idc.astype(np.uint8), k3) != cv2.erode(idc.astype(np.uint8), k3))
    dd = np.nan_to_num(d_ghost, nan=1e5).astype(np.float32)
    step = (cv2.dilate(dd, k3) - cv2.erode(dd, k3)) > 6.0
    crease = edges[..., :3].mean(axis=2) > 60
    line = (bound | step | crease).astype(np.float32)
    line = cv2.GaussianBlur(line, (0, 0), 0.8)
    vis_soft = cv2.GaussianBlur(weight, (0, 0), 0.7)
    line *= cv2.dilate(weight, k3)  # no outline where the ghost is hidden
    shade = fill[..., :3].astype(np.float32) / 255.0 * np.array([0.93, 1.0, 1.0])  # a cyan cast sets ghosts apart from white prints
    out = photo.astype(np.float32) / 255.0  # RGB
    a_fill = 0.5 * vis_soft
    out = out * (1 - a_fill[..., None]) + shade * a_fill[..., None]
    halo = cv2.GaussianBlur(line, (0, 0), 2.2) * 0.22  # a faint dark-teal halo keeps the outline legible on light walls
    out = out * (1 - halo[..., None]) + np.array([0.05, 0.2, 0.25]) * halo[..., None]
    a_line = np.clip(line * 0.95, 0, 1)
    out = out * (1 - a_line[..., None]) + np.array([0.86, 0.99, 1.0]) * a_line[..., None]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8), vis, idc


# ------------------------------------------------------------------ 5. anchors
def to_out(pt, crop):
    x0, y0, cw, ch = crop
    s = OUT_W / cw
    return [round((pt[0] - x0) * s, 1), round((pt[1] - y0) * s, 1)]


def main():
    a = args()
    crop = tuple(int(v) for v in a.crop.split(",")) if a.crop else CROP
    seeds = {tuple(map(int, k.split(","))): tuple(v) for k, v in json.load(open(a.seeds)).items()} if a.seeds else SEEDS
    bgr = cv2.imread(a.photo)
    cam = solve_camera(bgr, seeds)
    mag = back_project(cam, MAGNET_PX, HEAD_Y)
    cap_at = (mag[0], mag[1], mag[2] - 16.0)  # the cap's steel disc top (cap frame z 16) on the magnet face
    print(f"magnet face at {np.round(mag, 1)} mm; electrode cap frame origin at {np.round(cap_at, 1)}")
    ghosts = build_ghosts(a.cad, cap_at)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    comp, vis, idc = composite(rgb, cam, ghosts)
    x0, y0, cw, ch = crop
    s = OUT_W / cw
    small = cv2.resize(comp[y0:y0 + ch, x0:x0 + cw], (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
    out = Path(a.out)
    cv2.imwrite(str(out / "cubxl-ar.jpg"), cv2.cvtColor(small, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    # anchors: ghosts from their visible pixels, real things from REAL_ANCHORS
    anchors = {}
    for i, (k, ms) in enumerate(ghosts.items(), start=1):
        m = cv2.erode(((idc == i) & vis).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        c3 = np.mean([mm.center for mm in ms], axis=0)
        p = project(cam, c3)[0]
        if not m[int(np.clip(p[1], 0, m.shape[0] - 1)), int(np.clip(p[0], 0, m.shape[1] - 1))]:
            p = (float(np.median(xs)), float(np.median(ys)))
        anchors[k] = {"ghost": True, "pt": to_out(p, crop),
                      "bbox": to_out((xs.min(), ys.min()), crop) + to_out((xs.max(), ys.max()), crop)}
    for k, v in REAL_ANCHORS.items():
        anchors[k] = {"ghost": False, "what": v["what"], "pt": to_out(v["pt"], crop),
                      "bbox": to_out(v["bbox"][:2], crop) + to_out(v["bbox"][2:], crop)}
    spots = {}
    for i, sx in enumerate(STATION_X):  # the top of each well lid's boss; S1 and S2 stand behind the real vials
        q = project(cam, (sx, STATION_Y, FACE_Z + 10.0))[0]
        spots[f"S{i + 1}"] = {"pt": to_out(q, crop), "visible": bool(vis[int(round(q[1])), int(round(q[0]))])}
    anchors["coupon_tray"]["spots"] = spots
    anchors["coupon_tray"]["what"] = "coupon tray: four stations S1-S4, each a specimen under a well lid (the spot); S4 a PTFE blank"
    whats = {"electrode_cap": "electrode cap (Ag/AgCl reference + Pt coil), carried on the head's electromagnet",
             "tube_rack": "tube rack, 2 x 8 open 0.5 mL tubes for the used seawater",
             "tip_rack": "second tip rack, 30 x 20 uL tips (next to Ben's rack 1)",
             "stock_holder": "Ben's 9-position 20 mL vial holder for the stocks",
             "seawater_vial": "seawater (ASW) stock vial with a magnetic cap",
             "rinse_cups": "rinse and park cups (the electrode cap parks in one)"}
    for k, v in whats.items():
        if k in anchors:
            anchors[k]["what"] = v
    for k in list(anchors):
        if k.startswith("vial:"):
            anchors[k]["what"] = f"{k[5:]} stock vial"
    meta = {"image": "cubxl-ar.jpg", "size": [OUT_W, OUT_H], "origin": "top-left, pixels",
            "photo_crop": {"x0": x0, "y0": y0, "w": cw, "h": ch, "scale": round(s, 6)},
            "camera": {"f_px_photo": round(float(cam["K"][0, 0]), 1), "slots_used": cam["n"],
                       "reprojection_rms_px_photo": round(cam["rms"], 2), "reprojection_max_px_photo": round(cam["max"], 2),
                       "reprojection_rms_px_out": round(cam["rms"] * s, 2),
                       "camera_position_mm_cubos": [round(float(v), 1) for v in cam["C"]]}}
    (out / "anchors.json").write_text(json.dumps({"_meta": meta, **anchors}, indent=1) + "\n")
    if a.debug:
        dbg = small.copy()
        for c in range(18):
            for r in range(10):
                p = to_out(project(cam, near_end(c, r))[0], crop)
                cv2.circle(dbg, (int(p[0]), int(p[1])), 3, (255, 0, 0), -1)
        for k, v in anchors.items():
            if k.startswith("_"):
                continue
            x0b, y0b, x1b, y1b = map(int, v["bbox"])
            col = (0, 200, 255) if v["ghost"] else (255, 120, 0)
            cv2.rectangle(dbg, (x0b, y0b), (x1b, y1b), col, 2)
            cv2.circle(dbg, (int(v["pt"][0]), int(v["pt"][1])), 6, col, -1)
            cv2.putText(dbg, k, (x0b, max(12, y0b - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
        cv2.imwrite(a.debug, cv2.cvtColor(dbg, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("wrote", out / "cubxl-ar.jpg", "and anchors.json")


if __name__ == "__main__":
    main()
