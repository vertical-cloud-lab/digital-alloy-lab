#!/usr/bin/env python3
"""Thin-strip triangle meshes (Wavefront OBJ, meters) of FT-1's two beds, their recoaters and dose chambers, for the
Chrono DEM-Engine strip runs. Cut from the repo's own CadQuery models, not redrawn:

  beds        fab/parts.py mk24() (T3 well block MK-24), mk26() (T3 substrate MK-26), mk03() (Ø40 block MK-03),
              mk05() (Ø40 substrate disc MK-05)
  recoaters   fab/parts.py mk28() (T3 hopper walls MK-28a/b, cord clamp MK-28c), mk08_hopper() and mk08_clamp()
              (Ø40 hopper walls MK-08a/b, clamp MK-08c); the 3.0 mm cord as cad/ft_model.py draws it
  chambers    feed-piston/cad/dose_chamber.py block() and head() (the solids its dose_chamber_<bed>.stl is made from)

Each solid is intersected with the slab |y - y_bed| <= HW and a z window, tessellated by OCCT (absolute linear
deflection, angular deflection), merged, checked (closed, consistent winding, positive volume per shell: normals
out), moved to the DEM frame and written in meters.

DEM frame: x along the recoat stroke (the blade moves +x), y across, z up. z = 0 the powder plane (the block's top);
x = 0 the plate's upstream edge on the bed's center line; y = 0 the bed's center line (T3: world y 8.5; Ø40: 0).
Recoater meshes sit with the cord's lowest point at (x, z) = (0, 0), the powder plane.

Run (CadQuery 2.8, trimesh, matplotlib; Python 3.12):
    python -B desktop-lpbf/analysis/spreading-3d/cad/extract_meshes.py
    python -B .../extract_meshes.py --half-width 1.0 --zmin -6 --zmax 15 --chamber-zmin -40
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True        # don't leave __pycache__ in fab/, cad/ or feed-piston/

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
FT = REPO / "desktop-lpbf" / "fast-track"
sys.path[:0] = [str(FT / "fab"), str(FT / "cad"), str(FT / "feed-piston" / "cad")]

import cadquery as cq  # noqa: E402
import trimesh  # noqa: E402
from OCP.BRep import BRep_Tool  # noqa: E402
from OCP.BRepMesh import BRepMesh_IncrementalMesh  # noqa: E402
from OCP.TopAbs import TopAbs_REVERSED  # noqa: E402
from OCP.TopLoc import TopLoc_Location  # noqa: E402

import parts as F  # noqa: E402  fab/parts.py (imports cad/ft_model.py as F.M)
import dose_chamber as DC  # noqa: E402  feed-piston/cad/dose_chamber.py

M = F.M
P, T3 = M.P, M.T3
V = cq.Vector

LIN, ANG = 0.1, 0.1                  # mm, rad: OCCT deflections for every solid but the cord
LIN_CORD, ANG_CORD = 0.005, 0.05     # the cord: 126 facets round, 0.6 um chordal error on its 1.5 mm radius


# --------------------------------------------------------------------------------------------------------------------
# sources (file:line, found by text so they stay right when the files move)
# --------------------------------------------------------------------------------------------------------------------
def src(rel, pat, nth=1):
    p = REPO / rel
    k = 0
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if pat in line:
            k += 1
            if k == nth:
                return f"{rel}:{i}"
    return rel


FTM = "desktop-lpbf/fast-track/cad/ft_model.py"
FAB = "desktop-lpbf/fast-track/fab/parts.py"
DCP = "desktop-lpbf/fast-track/feed-piston/cad/dose_chamber.py"
DCR = "desktop-lpbf/fast-track/feed-piston/out/cad/README.md"


# --------------------------------------------------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------------------------------------------------
def bx(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def slab(shape, yc, hw, z0, z1, x0=-1e3, x1=1e3):
    """shape (any frame whose y = yc is the strip's center line) cut to |y - yc| <= hw, z0 <= z <= z1"""
    return shape.intersect(bx(x0, x1, yc - hw, yc + hw, z0, z1))


def tessellate(shape, lin, ang):
    """OCCT mesh with an absolute linear deflection (CadQuery's tessellate() passes isRelative=True), triangles wound
    by each face's orientation, so the solid's outside is the triangles' front side"""
    BRepMesh_IncrementalMesh(shape.wrapped, lin, False, ang, True)
    vs, fs = [], []
    for f in shape.Faces():
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f.wrapped, loc)
        if tri is None:
            continue
        trsf = loc.Transformation()
        rev = f.wrapped.Orientation() == TopAbs_REVERSED
        off = len(vs)
        for i in range(1, tri.NbNodes() + 1):
            p = tri.Node(i).Transformed(trsf)
            vs.append((p.X(), p.Y(), p.Z()))
        for i in range(1, tri.NbTriangles() + 1):
            a, b, c = tri.Triangle(i).Get()
            fs.append((off + a - 1, off + c - 1, off + b - 1) if rev else (off + a - 1, off + b - 1, off + c - 1))
    return np.asarray(vs, float), np.asarray(fs, np.int64)


def to_mesh(shapes, shift, lin=LIN, ang=ANG):
    """shapes (list of solids, already cut) -> one trimesh in the DEM frame (mm), every shell closed and wound out"""
    bodies = []
    for s in shapes:
        for sol in (s.Solids() if hasattr(s, "Solids") else [s]):
            if sol.Volume() < 1e-9:
                continue
            v, f = tessellate(sol, lin, ang)
            m = trimesh.Trimesh(v + np.asarray(shift, float), f, process=True)
            m.update_faces(m.nondegenerate_faces())
            m.remove_unreferenced_vertices()
            if not m.is_winding_consistent:
                trimesh.repair.fix_winding(m)
            if m.volume < 0:
                m.invert()
            bodies.append(m)
    m = trimesh.util.concatenate(bodies)
    m.merge_vertices()
    return m


def check(m):
    parts_ = m.split(only_watertight=False)
    return dict(triangles=int(len(m.faces)), vertices=int(len(m.vertices)), shells=len(parts_),
                watertight=bool(m.is_watertight), winding_consistent=bool(m.is_winding_consistent),
                every_shell_volume_positive=bool(all(p.volume > 0 for p in parts_)),
                volume_mm3=round(float(m.volume), 4),
                bbox_mm=[[round(float(a), 4) for a in m.bounds[0]], [round(float(a), 4) for a in m.bounds[1]]])


def write_obj(path, m, what):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(f"# {what}\n# units: m. Frame: x along the recoat stroke (blade moves +x), y across the strip, z up; "
                 "z = 0 the powder plane.\n# Made by extract_meshes.py; closed shells, counterclockwise from outside "
                 "(normals out).\n")
        for x, y, z in m.vertices * 1e-3:
            fh.write(f"v {x:.9f} {y:.9f} {z:.9f}\n")
        for a, b, c in m.faces + 1:
            fh.write(f"f {a} {b} {c}\n")


# --------------------------------------------------------------------------------------------------------------------
# the parts, each in a frame whose z = 0 is the powder plane
# --------------------------------------------------------------------------------------------------------------------
def bed_frame(bed):
    """world (ft_model) x of the plate's upstream edge on the center line, and the bed's center line y"""
    if bed == "t3":
        return T3["c"][0] - T3["plate"][0] / 2, T3["c"][1]
    return -P["plate_d"] / 2, 0.0


def bed_solids(bed):
    if bed == "t3":
        blk = F.mk24()[0].solid.translate(V(0, 0, -T3["well"][2]))        # part z 0 = block underside (world -40)
        plate = F.mk26().solid.translate(V(0, 0, -T3["sub_t"]))           # part z 0 = underside: top at z 0
    else:
        blk = F.mk03()[0].solid.translate(V(0, 0, -P["well"][2]))
        plate = F.mk05().solid.translate(V(0, 0, -P["sub_t"]))
    return blk, plate


def recoater(bed):
    """hopper walls (with lips), clamp, cord in the hopper frame (x across, centered on the slit; y along the slit,
    centered on the bed's center line; z from the powder plane), and the shift that puts the cord's lowest point at
    x = 0"""
    if bed == "t3":
        hl, hw, hh = T3["hopper"]
        walls = [pc.solid for pc in F.mk28()[:2]]                          # MK-28a, MK-28b (compounds of plates)
        clamp = F.mk28()[2].solid                                          # MK-28c, already in the hopper frame
        vz, mk = T3["hopper_v"], "MK-28"
    else:
        hl, hw, hh = P["hopper"]
        walls = [pc.solid for pc in F.mk08_hopper()]                       # MK-08a, MK-08b
        clamp = F.mk08_clamp().solid.translate(V(-hl / 2 - 4.0, 0, 0))     # part x 0..4 -> wall A's outside, x -14..-10
        vz, mk = P["hopper_v"], "MK-08"                                    # (symmetric about its slot: a shift is exact)
    xc = -hl / 2 - 2.0                                                     # the cord's center (ft_model, fab)
    rc = P["cord_d"] / 2
    cord = cq.Solid.makeCylinder(rc, 200.0, V(xc, -100.0, rc), V(0, 1, 0))
    return dict(walls=walls, clamp=clamp, cord=cord, shift_x=-xc, hl=hl, hw=hw, hh=hh, vz=vz, mk=mk, xc=xc, rc=rc)


# --------------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--half-width", type=float, default=1.0, help="slab half width in y, mm (default 1.0)")
    ap.add_argument("--zmin", type=float, default=-6.0, help="lowest z kept for beds, mm (default -6)")
    ap.add_argument("--zmax", type=float, default=15.0, help="highest z kept for recoaters, mm (default 15)")
    ap.add_argument("--chamber-zmin", type=float, default=-40.0,
                    help="lowest z kept for the dose-chamber blocks, mm (default -40: the whole block)")
    ap.add_argument("--out", type=pathlib.Path, default=HERE)
    ap.add_argument("--no-plot", action="store_true")
    a = ap.parse_args()
    hw_, out = a.half_width, a.out
    out.mkdir(parents=True, exist_ok=True)
    meshes, geo = {}, {}

    def emit(name, m, what, extra=None):
        meshes[name] = m
        write_obj(out / f"{name}.obj", m, what)
        info = dict(file=f"{name}.obj", what=what, **check(m))
        if extra:
            info.update(extra)
        geo.setdefault("meshes", {})[name] = info
        print(f"{name:20s} {info['triangles']:7d} tri  shells {info['shells']}  watertight {info['watertight']}  "
              f"winding {info['winding_consistent']}  vol>0 {info['every_shell_volume_positive']}", flush=True)

    for bed in ("t3", "d40"):
        x0, y0 = bed_frame(bed)
        sh = (-x0, -y0, 0.0)
        blk, plate = bed_solids(bed)
        mkb, mkp = ("MK-24", "MK-26") if bed == "t3" else ("MK-03", "MK-05")
        emit(f"{bed}_land", to_mesh([slab(blk, y0, hw_, a.zmin, 0.0)], sh),
             f"{bed} well block {mkb} (fab/parts.py) cut to |y| <= {hw_} mm, z {a.zmin}..0: land, bore walls, overflow "
             "slot")
        emit(f"{bed}_plate", to_mesh([slab(plate, y0, hw_, a.zmin, 0.0)], sh),
             f"{bed} substrate {mkp} (fab/parts.py), top at z 0, cut to |y| <= {hw_} mm")
        r = recoater(bed)
        shr = (r["shift_x"], 0.0, 0.0)
        tag = f"{bed} recoater {r['mk']}"
        emit(f"{bed}_hopper", to_mesh([slab(s, 0.0, hw_, -1.0, a.zmax) for s in r["walls"]], shr),
             f"{tag}: hopper walls A and B with their lips ({r['mk']}a/b, fab/parts.py), z <= {a.zmax} mm; cord's "
             "lowest point at x 0")
        emit(f"{bed}_clamp", to_mesh([slab(r["clamp"], 0.0, hw_, -1.0, a.zmax)], shr),
             f"{tag}: cord clamp {r['mk']}c (fab/parts.py), z <= {a.zmax} mm")
        emit(f"{bed}_cord", to_mesh([slab(r["cord"], 0.0, hw_, -1.0, a.zmax)], shr, LIN_CORD, ANG_CORD),
             f"{tag}: 3.0 mm silicone cord (ft_model.py), lowest point at (x, z) = (0, 0)")
        # dose chamber (the dose route's block replaces the bed's block: bore and overflow as above, plus the pocket)
        c = DC.CFG[bed]
        emit(f"chamber_{bed}", to_mesh([slab(DC.block(bed), y0, hw_, a.chamber_zmin, 0.0)], sh),
             f"{bed} dose-route well block {'FPV-04' if bed == 'd40' else 'FPV-05'} (dose_chamber.py block()): land, "
             f"bore, overflow slot and dose pocket, z {a.chamber_zmin}..0")
        hd, rope, _ = DC.head(bed, 0.0)
        top0 = c["head_top0"]
        emit(f"chamber_{bed}_head", to_mesh([slab(s.translate(V(0, 0, -top0)), y0, hw_, -50.0, 1.0)
                                             for s in (hd, rope)], sh),
             f"{bed} dose piston head FPV-07 and its 3 mm rope FPV-18 (dose_chamber.py head()), head top moved to z 0 "
             f"(at the start of a build it is at z {top0:g}, at the end {top0 + c['stroke']:g})")

        # ---------------- key numbers ----------------
        if bed == "t3":
            pl, bore, ovf, bw = T3["plate"][0], T3["bore"][0], T3["ovf_x"], T3["well"][0]
            blk_x = (T3["c"][0] - bw / 2 - x0, T3["c"][0] + bw / 2 - x0)
            cup = F.mk30()
            srcs = dict(plate=src(FTM, "plate=(112.0, 51.0)"), bore=src(FTM, "bore=(112.2, 51.2)"),
                        ovf=src(FTM, "ovf_x=(58.0, 63.0)"), well=src(FTM, "well=(136.0, 91.0, 40.0)"),
                        center=src(FTM, "c=(0.0, 8.5)"), block_fab=src(FAB, "def mk24"), plate_fab=src(FAB, "def mk26"),
                        cup=src(FAB, "def mk30"))
            ovf_y = 2 * T3["ovf_y"]
        else:
            pl, bore, ovf, bw = P["plate_d"], P["bore"], P["ovf_x"], P["well"][0]
            blk_x = (-bw / 2 - x0, bw / 2 - x0)
            cup = F.mk16()
            srcs = dict(plate=src(FTM, "bore=40.00, plate_d=39.80"), bore=src(FTM, "bore=40.00, plate_d=39.80"),
                        ovf=src(FTM, "ovf_x=(22.0, 29.0)"), well=src(FTM, "well=(80.0, 80.0, 40.0)"),
                        block_fab=src(FAB, "def mk03"), plate_fab=src(FAB, "def mk05"), cup=src(FAB, "def mk16"))
            ovf_y = 2 * P["ovf_y"]
        g = bore / 2 - pl / 2
        cbb = cup.solid.BoundingBox()
        z_floor = -P["bed_floor"]                                          # cup part z 0 = enclosure floor top
        cup_top = z_floor + cbb.zmax
        cup_floor = z_floor + 1.0                                          # pocket from part z 1.0 (fab)
        bedg = dict(
            mk=dict(block=mkb, plate=mkp, overflow_cup="MK-30" if bed == "t3" else "MK-16"),
            world_to_dem_mm=dict(dx=-x0, dy=-y0, dz=0.0, note="DEM = ft_model world + (dx, dy, dz), then mm -> m"),
            plate_length_x_mm=pl, plate_x_mm=[0.0, pl],
            plate_shape="112 x 51 R4.9 rectangle" if bed == "t3" else "Ø39.80 disc: at |y| = 1 mm its ends are at x "
                        f"{pl / 2 - math.sqrt((pl / 2) ** 2 - 1):.4f} and {pl / 2 + math.sqrt((pl / 2) ** 2 - 1):.4f}",
            plate_thickness_mm=T3["sub_t"] if bed == "t3" else P["sub_t"],
            bore_x_mm=[-g, pl + g], bore_gap_upstream_mm=round(g, 4), bore_gap_downstream_mm=round(g, 4),
            block_x_mm=[blk_x[0], blk_x[1]], block_length_x_mm=bw,
            land_upstream_mm=dict(x=[blk_x[0], -g], length=round(-g - blk_x[0], 4)),
            land_to_overflow_mm=dict(x=[pl + g, ovf[0] - x0], length_from_bore=round(ovf[0] - x0 - pl - g, 4),
                                     length_from_plate=round(ovf[0] - x0 - pl, 4)),
            overflow_slot_mm=dict(x=[ovf[0] - x0, ovf[1] - x0], width_x=ovf[1] - ovf[0], length_y=ovf_y,
                                  depth="through the 40 mm block (z 0 to -40), then the overflow cup",
                                  cup_top_z=round(cup_top, 3), cup_floor_z=round(cup_floor, 3),
                                  cup_inside_x=[round(cbb.xmin + 1.5 - x0, 3), round(cbb.xmax - 1.5 - x0, 3)],
                                  total_depth_to_cup_floor=round(-cup_floor, 3)),
            land_beyond_overflow_mm=dict(x=[ovf[1] - x0, blk_x[1]], length=round(blk_x[1] - (ovf[1] - x0), 4)),
            sources=dict(srcs, bed_floor=src(FTM, 'P["bed_floor"] ='), frame=src(FTM, "Frame: mm. Origin at the")),
        )
        # recoater numbers
        hl, vz = r["hl"], r["vz"]
        xs_, zsl = P["hopper_slit"] / 2, P["hopper_lip_z"]
        lf = F.lip_fold(hl, vz, xs_, zsl)
        s = r["shift_x"]
        rec = dict(
            mk=r["mk"], parts=dict(hopper=f"{r['mk']}a + {r['mk']}b (wall A at -x carries the clamp; wall B at +x "
                                   "leads)", clamp=f"{r['mk']}c", cord="3.0 mm silicone cord (parts.csv M3)"),
            hopper_mm=dict(length_x=hl, width_y=r["hw"], height=r["hh"], v_top_z=vz, sheet_t=F.SHEET_T,
                           wall_A_outer_x=round(-hl / 2 + s, 4), wall_B_outer_x=round(hl / 2 + s, 4)),
            cord_center_mm=[round(r["xc"] + s, 4), round(r["rc"], 4)], cord_radius_mm=r["rc"],
            cord_lowest_point_mm=[0.0, 0.0],
            slit_mm=dict(width=2 * xs_, center_x=round(s, 4), lip_bend_angle_from_wall_deg=round(lf["angle"], 3),
                         lip_A_upstream=dict(inner_corner=[round(s - lf["it"][0], 4), round(lf["it"][1], 4)],
                                             lowest_corner=[round(s - lf["ot"][0], 4), round(lf["ot"][1], 4)]),
                         lip_B_downstream=dict(inner_corner=[round(s + lf["it"][0], 4), round(lf["it"][1], 4)],
                                               lowest_corner=[round(s + lf["ot"][0], 4), round(lf["ot"][1], 4)])),
            slit_center_to_cord_lowest_point_x_mm=round(s, 4),
            clamp_mm=dict(x=[round(r["xc"] - 2.0 + s, 4), round(r["xc"] + 2.0 + s, 4)],
                          z=[1.5, 13.0 if bed == "d40" else T3["hopper_v"] + 12.0],
                          cord_slot="3.2 wide x 1.6 deep along y (z 1.5..3.1): 0.1 mm round the cord's sides and top"),
            sources=dict(hopper=src(FTM, "hopper=(30.0, 57.0, 95.0)") if bed == "t3" else src(FTM, "hopper=(20.0, 46.0"),
                         slit=src(FTM, "hopper_v=6.0, hopper_slit=1.5"), lip_fold=src(FAB, "def lip_fold"),
                         walls=src(FAB, "def mk28") if bed == "t3" else src(FAB, "def mk08_hopper"),
                         clamp=src(FAB, 'pc = Piece("MK-28c"') if bed == "t3" else src(FAB, "def mk08_clamp"),
                         cord=src(FTM, 'cord = cyl(P["cord_d"] / 2'), cord_d=src(FTM, "cord_d=3.0"),
                         mk_numbers=src(FTM, '"MK-28": "T3 hopper') + ", " + src(FTM, '"MK-08": "Ø40 hopper')),
        )
        d = DC.derived(bed)
        ch = dict(
            block="FPV-04 (replaces MK-03 on the dose route)" if bed == "d40" else "FPV-05 (replaces MK-24)",
            pocket_x_mm=[c["pocket"][0] - x0, c["pocket"][1] - x0], pocket_length_x_mm=c["pocket"][1] - c["pocket"][0],
            pocket_y_mm=[c["pocket"][2] - y0, c["pocket"][3] - y0], pocket_corner_r_mm=c["pocket_r"],
            land_pocket_to_bore_mm=round(-g - (c["pocket"][1] - x0), 4),
            block_x_mm=[c["block"][0] - x0, c["block"][1] - x0],
            pocket_depth_mm=(40.0 - c["floor_t"]) if c["floor_t"] else "through the block; a sleeve continues it to "
                                                                       f"z {c['sleeve_bot']:g}",
            head_top_z_mm=dict(start_of_build=c["head_top0"], end_of_build=c["head_top0"] + c["stroke"]),
            head_thickness_mm=c["head_t"], head_clearance_a_side_mm=DC.CLR,
            dose_route_cord_x_mm=[d["cord_x"][0] - x0, d["cord_x"][1] - x0],
            sources=dict(cfg=src(DCP, f'"{bed}": dict('), block=src(DCP, "def block"), head=src(DCP, "def head"),
                         readme=DCR, stl=f"desktop-lpbf/fast-track/feed-piston/out/cad/dose_chamber_{bed}.stl "
                         "(same solids, tessellated at 0.2 mm)"),
        )
        geo[bed] = dict(bed=bedg, recoater=rec, chamber=ch)

    geo["frame"] = ("mm in this file, m in the OBJ files. x along the recoat stroke (blade moves +x), y across, z up; "
                    "z 0 = powder plane (well block top); x 0 = the plate's upstream edge on the center line; y 0 = "
                    "the bed's center line. Recoater meshes: the cord's lowest point at (0, 0).")
    geo["cut"] = dict(half_width_y_mm=hw_, bed_z_mm=[a.zmin, 0.0], recoater_z_mm=[0.0, a.zmax],
                      chamber_z_mm=[a.chamber_zmin, 0.0],
                      tessellation=dict(linear_deflection_mm=LIN, angular_deflection_rad=ANG,
                                        cord=dict(linear_deflection_mm=LIN_CORD, angular_deflection_rad=ANG_CORD)))
    geo["mk_numbers"] = dict(t3="MK-28 (T3 hopper, 30 x 57, V from z 30)", d40="MK-08 (Ø40 hopper, 20 x 46, V from "
                             "z 6); the brief's 'MK-08 for T3' was swapped: parts.csv M3 and ft_model MADE")
    (out / "geometry.json").write_text(json.dumps(geo, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if not a.no_plot:
        plot(meshes, geo, out)


# --------------------------------------------------------------------------------------------------------------------
# x-z sections at y = 0
# --------------------------------------------------------------------------------------------------------------------
COL = {"land": "#257de0", "plate": "#f47230", "hopper": "#00b894", "clamp": "#f2a600", "cord": "#ee7fac",
       "chamber": "#008a17"}


def section(m):
    segs = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, 0, 0])
    return segs[:, :, [0, 2]] if len(segs) else np.zeros((0, 2, 2))


def plot(meshes, geo, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    for bed in ("t3", "d40"):
        g = geo[bed]
        pl = g["bed"]["plate_length_x_mm"]
        bxr = g["bed"]["block_x_mm"]
        hl = g["recoater"]["hopper_mm"]["length_x"]
        ov = g["bed"]["overflow_slot_mm"]["x"]
        fig = plt.figure(figsize=(15, 11), dpi=130)
        gs = fig.add_gridspec(3, 3, height_ratios=[1.0, 1.25, 1.0], hspace=0.45, wspace=0.25)
        axes = [fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1]),
                fig.add_subplot(gs[1, 2]), fig.add_subplot(gs[2, :])]
        sets = {
            0: ["land", "plate", "hopper", "clamp", "cord"],
            1: ["hopper", "clamp", "cord"],
            2: ["land", "plate"],
            3: ["land", "plate"],
            4: ["chamber", "chamber_head", "plate", "cord"],
        }
        # recoater shown in the overview at its file position (cord's lowest point on the plate's upstream edge)
        for k, ax in enumerate(axes):
            for key in sets[k]:
                if key == "chamber":
                    name = f"chamber_{bed}"
                elif key == "chamber_head":
                    name = f"chamber_{bed}_head"
                else:
                    name = f"{bed}_{key}"
                m = meshes[name].copy()
                lab = key
                if key == "chamber_head":
                    end = g["chamber"]["head_top_z_mm"]["end_of_build"]
                    m.apply_translation([0, 0, end])
                    lab = f"dose head (top at z {end:g}, end of build)"
                if k == 4 and key == "cord":
                    cx = g["chamber"]["dose_route_cord_x_mm"][0]
                    m.apply_translation([cx, 0, 0])
                    lab = "cord at the dose stroke's start"
                col = COL["chamber"] if key.startswith("chamber") else COL[key]
                seg = section(m)
                ax.add_collection(LineCollection(seg, colors=col, linewidths=1.4,
                                                 label=lab if key != "chamber" else "dose-route block"))
            ax.axhline(0, color="#9c9c9c", lw=0.6, ls=":", zorder=0)
            ax.set_xlabel("x (mm), stroke direction +x")
            ax.set_ylabel("z (mm)")
            ax.grid(color="#e6e6e6", lw=0.5)
        a0, a1, a2, a3, a4 = axes
        a0.set_xlim(bxr[0] - 4, bxr[1] + 4)
        a0.set_ylim(-7, 16)
        a0.set_title(f"{bed.upper()}: hopper route, x-z section at y = 0 (recoater at its file position: cord's lowest "
                     "point at x = 0)", fontsize=10, loc="left")
        a1.set_xlim(-3.5, hl + 4)
        a1.set_ylim(-0.8, 15.5)
        a1.set_aspect("equal")
        rc = g["recoater"]
        a1.set_title(f"{rc['mk']}: cord, clamp, lips (slit center x {rc['slit_mm']['center_x']:g})", fontsize=10,
                     loc="left")
        for lip in ("lip_A_upstream", "lip_B_downstream"):
            xz = rc["slit_mm"][lip]["inner_corner"]
            a1.plot(*xz, "o", ms=3, color="#333333")
        a2.set_xlim(-0.6, 0.6)
        a2.set_ylim(-0.8, 0.3)
        a2.set_aspect("equal")
        a2.set_title(f"upstream bore gap {g['bed']['bore_gap_upstream_mm']:g} mm", fontsize=10, loc="left")
        a3.set_xlim(pl - 1.0, bxr[1] + 1.0)
        a3.set_ylim(-6.6, 1.0)
        a3.set_title(f"downstream: bore gap, land {g['bed']['land_to_overflow_mm']['length_from_bore']:g} mm, overflow "
                     f"x {ov[0]:g}..{ov[1]:g}", fontsize=10, loc="left")
        ch = g["chamber"]
        a4.set_xlim(ch["block_x_mm"][0] - 4, ch["block_x_mm"][1] + 4)
        zlo = geo["cut"]["chamber_z_mm"][0]
        a4.set_ylim(zlo - 2, 4)
        a4.set_title(f"dose route: chamber x {ch['pocket_x_mm'][0]:g}..{ch['pocket_x_mm'][1]:g}, "
                     f"{ch['land_pocket_to_bore_mm']:g} mm land to the bore", fontsize=10, loc="left")
        for ax in axes:
            ax.legend(fontsize=7, loc="lower center" if ax is a4 else "upper right", frameon=False,
                      ncol=4 if ax is a4 else 1)
        fig.suptitle(f"FT-1 {bed.upper()} bed: strip meshes (|y| <= {geo['cut']['half_width_y_mm']:g} mm), sections at "
                     "y = 0 cut from the OBJ meshes", fontsize=12, x=0.01, ha="left")
        fig.savefig(out / f"sections_{bed}.png", bbox_inches="tight")
        plt.close(fig)
        print("wrote", out / f"sections_{bed}.png")


if __name__ == "__main__":
    main()
