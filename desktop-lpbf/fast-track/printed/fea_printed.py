"""CalculiX FEA for the FT-1 printing study (#260, PR 294, 2026-12-11): would a printed part do the job of the
machined one? Geometry is the fab pieces' (../fab/parts.py, the FT-1T3 set at 99c41ed), meshed with gmsh (C3D10),
solved with ccx 2.21. Units: mm, N, MPa, tonne, s; thermal in mW, mm, K (k in W/mK is the same number).

Cases
  recoater  T3 hopper arm (MK-28d) + carriage bracket (MK-28e), the hopper as a stiff block carrying its mass, the
            foot fixed on the X-LSM150B carriage: blade compliance (x, z), sag as the powder runs out, 10 h creep drift,
            first modes; 6061 against printed grades (orthotropic, build axis as they would be printed), at the
            temperature from the `scatter` case
  scatter   steady temperature of the same arm and bracket with the bed's scattered 1070 nm light on them (Lambertian
            sources over the three blanks, time-averaged, plus the box's multi-bounce floor), the box air at 39 C
  nozzle    T3 slot nozzle body (MK-27a) on its 2 mm PEEK base plate (MK-27b) on the 197 C block top: 6061 as drawn
            against printed bodies, with the argon inside, the bed's radiation and the scattered light on its exit face
  riser     piston-stage bracket plate (MK-15a) + riser (MK-15b): z stiffness under the stage, 6061 against printed
  nozzle_cal  the nozzle again near the as-drawn thermal FE's conditions (argon-side h 120 W/m2K, the exit face's
            radiation sink weighted by view factor), with a no-laser 6061 row to set against thermal_t3.md's 46 C

    /tmp/venv312/bin/python desktop-lpbf/fast-track/printed/fea_printed.py [recoater|scatter|nozzle|riser|nozzle_cal|all]

Writes out/fea.json and out/fea.md (tables, fea_report.py). Every deck is written to $PRINTED_RUN (/tmp/printed-ccx);
the two that decide the recoater (6061 and PPA-CF) are kept gzipped in out/ccx/ (1.4 MB each). The others are 1.4-4 MB
gzipped apiece, so they are regenerated rather than committed: the script makes every one from the CAD.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
sys.path.insert(0, str(FT / "fab"))
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(HERE))
import cadquery as cq  # noqa: E402
import gmsh  # noqa: E402

import materials as MAT  # noqa: E402

RUN = pathlib.Path(os.environ.get("PRINTED_RUN", "/tmp/printed-ccx"))
OUT = HERE / "out"
KEEP = OUT / "ccx"
V = cq.Vector
G = 9810.0                                  # mm/s2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


# --------------------------------------------------------------------------------------------------------------------
# mesh
# --------------------------------------------------------------------------------------------------------------------
def mesh(name, bodies, hmax, hmin=None, sizes=None):
    """bodies: [(label, cq.Shape)]; shared faces between bodies are merged (bonded). sizes: {body index: h} for
    bodies meshed coarser than hmax (set first, so the faces they share with finer bodies stay fine). Returns nodes,
    C3D10 tets, body index per tet, and boundary triangles with their element faces."""
    RUN.mkdir(parents=True, exist_ok=True)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add(name)
    vols_in = []
    for k, (_, shape) in enumerate(bodies):
        path = RUN / f"{name}_{k}.brep"
        shape.exportBrep(str(path))
        dts = gmsh.model.occ.importShapes(str(path))
        vols_in.append([t for d, t in dts if d == 3])
    gmsh.model.occ.synchronize()
    allv = [(3, t) for vs in vols_in for t in vs]
    owner = [k for k, vs in enumerate(vols_in) for _ in vs]
    body_of_vol = {}
    if len(allv) > 1:
        _, omap = gmsh.model.occ.fragment(allv[:1], allv[1:])
        gmsh.model.occ.synchronize()
        for i, ents in enumerate(omap):
            for d, t in ents:
                if d == 3:
                    body_of_vol.setdefault(t, owner[i])
    else:
        body_of_vol[allv[0][1]] = 0
    gmsh.option.setNumber("Mesh.MeshSizeMax", max([hmax] + list((sizes or {}).values())))
    gmsh.option.setNumber("Mesh.MeshSizeMin", hmin or hmax / 4)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 8)
    vols_of = {}
    for vt, k in body_of_vol.items():
        vols_of.setdefault(k, []).append(vt)
    for k in sorted(vols_of, key=lambda k: -(sizes or {}).get(k, hmax)):     # coarse bodies first
        pts = gmsh.model.getBoundary([(3, v) for v in vols_of[k]], combined=False, oriented=False, recursive=True)
        gmsh.model.mesh.setSize([p for p in pts if p[0] == 0], (sizes or {}).get(k, hmax))
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
    gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("General.NumThreads", 2)
    gmsh.model.mesh.generate(3)
    ntags, xyz, _ = gmsh.model.mesh.getNodes()
    xyz = xyz.reshape(-1, 3)
    tets, body = [], []
    for _, vt in gmsh.model.getEntities(3):
        for et, _, en in zip(*gmsh.model.mesh.getElements(3, vt)):
            if et == 11:
                t = en.reshape(-1, 10)
                tets.append(t)
                body.append(np.full(len(t), body_of_vol.get(vt, 0), dtype=np.int64))
    tets = np.vstack(tets).astype(np.int64)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]     # gmsh -> CalculiX C3D10 order
    body = np.concatenate(body)
    tri_all = []
    for _, tag in gmsh.model.getEntities(2):
        up, _ = gmsh.model.getAdjacencies(2, tag)
        if len(up) != 1:
            continue                                                   # outer boundary only
        for et, _, en in zip(*gmsh.model.mesh.getElements(2, tag)):
            if et == 9:
                tri_all.append(en.reshape(-1, 6).astype(np.int64))
    gmsh.finalize()
    idx = np.full(int(ntags.max()) + 1, -1, dtype=np.int64)
    idx[ntags.astype(np.int64)] = np.arange(len(ntags))
    c = xyz[idx[tets[:, :4]]]
    vol = np.einsum("ij,ij->i", np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), c[:, 3] - c[:, 0])
    neg = vol < 0
    if neg.any():
        tets[neg] = tets[neg][:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]]
    m = dict(name=name, ntags=ntags.astype(np.int64), xyz=xyz, idx=idx, tets=tets, body=body,
             labels=[b[0] for b in bodies])
    tri = np.vstack(tri_all)
    # element face of each boundary triangle (C3D10 faces 1..4 by corner nodes)
    faces = [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]
    keys = []
    for f in faces:
        k = np.sort(tets[:, list(f)], axis=1)
        keys.append(k[:, 0] * (1 << 42) + k[:, 1] * (1 << 21) + k[:, 2])
    keys = np.stack(keys, axis=1).ravel()
    order = np.argsort(keys, kind="stable")
    keys = keys[order]
    k = np.sort(tri[:, :3], axis=1)
    q = k[:, 0] * (1 << 42) + k[:, 1] * (1 << 21) + k[:, 2]
    pos = np.searchsorted(keys, q)
    ok = keys[np.minimum(pos, len(keys) - 1)] == q
    tri = tri[ok]
    g = order[pos[ok]]
    cc = xyz[idx[tri[:, :3]]]
    nrm = np.cross(cc[:, 1] - cc[:, 0], cc[:, 2] - cc[:, 0])
    area = 0.5 * np.linalg.norm(nrm, axis=1)
    nrm = nrm / np.maximum(2 * area[:, None], 1e-12)
    m["bnd"] = dict(tri=tri, el=g // 4 + 1, fc=g % 4 + 1, cen=cc.mean(axis=1), area=area, n=nrm,
                    body=body[g // 4])
    # outward normals: flip any pointing into its own tet
    tc = xyz[idx[tets[g // 4, :4]]].mean(axis=1)
    flip = np.einsum("ij,ij->i", m["bnd"]["cen"] - tc, nrm) < 0
    m["bnd"]["n"][flip] *= -1
    print(f"  mesh {name}: {len(ntags)} nodes, {len(tets)} C3D10, {len(tri)} boundary faces")
    return m


def node_ids(m, pred):
    p = m["xyz"]
    return m["ntags"][pred(p[:, 0], p[:, 1], p[:, 2])]


def nset(name, ids):
    ids = list(map(int, ids))
    out = [f"*NSET, NSET={name}"]
    for k in range(0, len(ids), 16):
        out.append(",".join(map(str, ids[k:k + 16])))
    return "\n".join(out) + "\n"


def write_mesh(f, m):
    f.write("*NODE, NSET=NALL\n")
    np.savetxt(f, np.column_stack([m["ntags"], m["xyz"]]), fmt=["%d", "%.6f", "%.6f", "%.6f"], delimiter=",")
    eids = np.arange(1, len(m["tets"]) + 1)
    for k in np.unique(m["body"]):
        sel = m["body"] == k
        f.write(f"*ELEMENT, TYPE=C3D10, ELSET=B{k}\n")
        np.savetxt(f, np.column_stack([eids[sel], m["tets"][sel]]), fmt="%d", delimiter=",")
    f.write(f"*ELSET, ELSET=EALL, GENERATE\n1,{len(eids)},1\n")


def elastic_block(name, mat, T=23.0, creep=False, axes=None, rho_override=None):
    """CalculiX material: isotropic for metals, engineering constants (local 3 = build direction) for prints.
    axes: (a, b) points for *ORIENTATION (local 1 along a, local 2 in the a-b plane)."""
    md = MAT.MATS[mat]
    rho = (rho_override if rho_override is not None else md["rho"]) * 1e-12
    s = f"*MATERIAL, NAME={name}\n"
    if md["E_xy"] == md["E_z"] and md["process"] in ("machined", "metal PBF"):
        E = md["E_xy"] * md["knock"](T)
        s += f"*ELASTIC\n{E:.1f},{md['nu']}\n"
        orient = ""
    else:
        o = MAT.ortho(mat, T, creep)
        s += ("*ELASTIC, TYPE=ENGINEERING CONSTANTS\n"
              f"{o['E1']:.1f},{o['E2']:.1f},{o['E3']:.1f},{o['nu12']},{o['nu13']},{o['nu23']},{o['G12']:.1f},{o['G13']:.1f}\n"
              f"{o['G23']:.1f},{T}\n")
        orient = name + "_OR"
        a, b = axes or ((1, 0, 0), (0, 1, 0))
        s += f"*ORIENTATION, NAME={orient}, SYSTEM=RECTANGULAR\n{a[0]},{a[1]},{a[2]},{b[0]},{b[1]},{b[2]}\n"
    s += f"*DENSITY\n{rho:.5e}\n"
    return s, orient


def run_ccx(job):
    t0 = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="2")
    r = subprocess.run(["ccx", "-i", job], cwd=RUN, env=env, capture_output=True, text=True)
    (RUN / f"{job}.log").write_text(r.stdout + r.stderr)
    if "*ERROR" in r.stdout or r.returncode != 0:
        tail = "\n".join([ln for ln in r.stdout.splitlines() if "ERROR" in ln][:10]) or r.stdout[-1500:]
        raise RuntimeError(f"ccx failed for {job}:\n{tail}")
    print(f"  ccx {job}: {time.time() - t0:.0f} s")


def read_dat(job):
    """displacement/temperature tables from *NODE PRINT, and eigenfrequencies, from the .dat"""
    lines = (RUN / f"{job}.dat").read_text().splitlines()
    out, freqs, cur, step = {}, [], None, 0
    i = 0
    while i < len(lines):
        ln = lines[i]
        low = ln.strip().lower()
        if low.startswith("displacements (vx,vy,vz) for set") or low.startswith("temperatures for set"):
            nm = ln.split("set")[1].split()[0]
            step += 1
            cur = out.setdefault(f"{nm}#{step}", [])
            i += 2
            continue
        if "e i g e n v a l u e   o u t p u t" in low:
            j = i + 1
            while j < len(lines) and not lines[j].strip()[:1].isdigit():
                j += 1
            while j < len(lines) and lines[j].strip()[:1].isdigit():
                p = lines[j].split()
                freqs.append(float(p[3]))          # cycles/time
                j += 1
            i = j
            cur = None
            continue
        if cur is not None:
            p = ln.split()
            if len(p) >= 2 and p[0].isdigit():
                cur.append([float(v) for v in p[1:]])
            elif ln.strip() == "" and cur:
                cur = None
        i += 1
    return {k: np.array(v) for k, v in out.items()}, freqs


# --------------------------------------------------------------------------------------------------------------------
# geometry from the fab pieces
# --------------------------------------------------------------------------------------------------------------------
def fab_piece(pid):
    import parts as F
    fn = {"MK-28d": ("mk28", 3), "MK-28e": ("mk28", 4), "MK-27a": ("mk27", None), "MK-27b": ("mk27", None),
          "MK-15a": ("mk15_plate", None), "MK-15b": ("mk15_riser", None)}[pid]
    res = getattr(F, fn[0])()
    if isinstance(res, list):
        res = [p for p in res if p.pid == pid][0]
    return res


def recoater_geometry():
    import ft_model as M
    T3 = M.T3
    hl, hw, hh = T3["hopper"]
    hy = T3["c"][1]
    arm = fab_piece("MK-28d").solid.translate(V(0, 0, hh - 8.0))       # part z 0 = arm underside (powder plane + 87)
    brk = fab_piece("MK-28e").solid
    hop = box(-hl / 2, hl / 2, hy - hw / 2, hy + hw / 2, 1.0, hh)       # the hopper as a stiff block (mass set below)
    z_car = M.levels("FT-1")["deck_top"] + M.P["rc_h"]
    return dict(arm=arm, brk=brk, hop=hop, z_car=z_car, hl=hl, hw=hw, hh=hh, hy=hy, y_end=hy + hw / 2,
                yr=M.RC150["y"])


# --------------------------------------------------------------------------------------------------------------------
# scattered 1070 nm light: Lambertian sources over the three blanks
# --------------------------------------------------------------------------------------------------------------------
def scatter_sources(nx=13, ny=3):
    import ft_model as M
    T3 = M.T3
    cx, cy = T3["c"]
    pts = []
    for (x0, x1, y0, y1) in T3["blanks"]:
        for x in np.linspace(x0 + 2, x1 - 2, nx):
            for y in np.linspace(y0 + 2, y1 - 2, ny):
                pts.append((cx + x, cy + y, 0.0))
    return np.array(pts)


def lambert_flux(cen, nrm, P_r, src, z_bed=0.0):
    """mean irradiance (W/m2) on surface points (mm) from P_r watts reflected diffusely, shared equally over the
    sources (the beam's time on each), Lambertian into the half-space above the bed. No shadowing (an upper bound)."""
    E = np.zeros(len(cen))
    for s in src:
        d = cen - s
        r2 = np.einsum("ij,ij->i", d, d)
        r = np.sqrt(r2)
        cos_s = np.clip(d[:, 2] / r, 0, None)                    # leaving the bed upward
        cos_r = np.clip(-np.einsum("ij,ij->i", d, nrm) / r, 0, None)   # arriving on the face
        E += (P_r / len(src)) * cos_s * cos_r / (math.pi * r2 * 1e-6)
    return E


# laser and box numbers (process/README §FT-1T3, analysis/out/fea/thermal_t3.md)
LASER_W = 400.0
A_RANGE = (0.3, 0.6)                       # absorptivity range the process model uses
DUTY = dict(no_dwell=33.0 / 39.9, dwell_10K=33.0 / 54.1)   # laser-on share of a layer: 0.83 with no dwell, 0.61 at
                                                             # the +10 K dwell's shortest layer (A 0.3)
BOX_AIR = 39.0                             # deg C with the fan (thermal FE)
H_CONV = 10.0                              # W/m2K, the argon-filled box with the fan (assumed)
EPS = 0.9
FLOOR_W_M2 = 600.0                         # multi-bounce 1070 nm on every face inside the box while lasing (estimate:
                                           # P_r * rho/(1-rho) / A_box, P_r 220 W, wall reflectance 0.6, 0.54 m2)


# --------------------------------------------------------------------------------------------------------------------
# case: scatter heating of the recoater arm and bracket (parked at x 76.5 while lasing)
# --------------------------------------------------------------------------------------------------------------------
PRINTS = ("PA6-CF (FDM)", "PPA-CF (FDM)", "PPS-CF (FDM)", "PC (FDM)", "ULTEM 9085 (FDM)", "PA12 (MJF)", "Rigid 10K (SLA)")


def case_scatter(results, mats=("6061-T6",) + PRINTS):
    import ft_model as M
    g = recoater_geometry()
    park_x = M.T3["park"][1]
    arm = g["arm"].translate(V(park_x, 0, 0))
    brk = g["brk"].translate(V(park_x, 0, 0))
    m = mesh("scatter", [("arm", arm), ("bracket", brk)], hmax=2.5)
    src = scatter_sources()
    b = m["bnd"]
    # faces of the arm's end against the hopper (y = y_end) and the foot's underside on the carriage
    on_end = (np.abs(b["cen"][:, 1] - g["y_end"]) < 1e-3) & (np.abs(b["n"][:, 1] + 1) < 1e-3)
    on_foot = (np.abs(b["cen"][:, 2] - g["z_car"]) < 1e-3) & (np.abs(b["n"][:, 2] + 1) < 1e-3)
    free = ~(on_end | on_foot)
    rows = []
    for mat in mats:
        md = MAT.MATS[mat]
        for A, duty_key in ((0.3, "no_dwell"), (0.6, "dwell_10K")):
            P_r = LASER_W * (1 - A)
            duty = DUTY[duty_key]
            E = (lambert_flux(b["cen"], b["n"], P_r, src) + FLOOR_W_M2) * duty
            q = md["alpha1070"] * E                                     # absorbed, W/m2
            job = f"sc_{mat.split()[0].replace('-', '')}_{int(A * 10)}"
            with open(RUN / f"{job}.inp", "w") as f:
                f.write("*HEADING\nscatter\n")
                write_mesh(f, m)
                f.write(nset("NFOOT", np.unique(b["tri"][on_foot].ravel())))
                f.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=-273.15, STEFAN BOLTZMANN=5.669E-11\n")
                f.write(f"*MATERIAL, NAME=M\n*CONDUCTIVITY\n{md['k']}\n*DENSITY\n{md['rho'] * 1e-12:.4e}\n"
                        f"*SPECIFIC HEAT\n1.0E9\n")
                f.write("*SOLID SECTION, ELSET=EALL, MATERIAL=M\n")
                f.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 40.0\n")
                f.write("*STEP\n*HEAT TRANSFER, STEADY STATE\n")
                f.write("*BOUNDARY\nNFOOT, 11, 11, 37.0\n")            # the carriage at the X-LSM150B's 36.7-39 C
                f.write("*DFLUX\n")
                for e, k, qq in zip(b["el"][free], b["fc"][free], q[free]):
                    f.write(f"{e},S{k},{qq * 1e-3:.6g}\n")
                f.write("*FILM\n")
                for e, k in zip(b["el"][free], b["fc"][free]):
                    f.write(f"{e},F{k},{BOX_AIR},{H_CONV * 1e-3:.6g}\n")
                # the hopper end: 2 x M3 through a 0.8 mm 304 wall, a contact conductance to the hopper's wall
                for e, k in zip(b["el"][on_end], b["fc"][on_end]):
                    f.write(f"{e},F{k},{T_HOPPER},{H_JOINT * 1e-3:.6g}\n")
                f.write("*RADIATE\n")
                for e, k in zip(b["el"][free], b["fc"][free]):
                    f.write(f"{e},R{k},{BOX_AIR},{EPS}\n")
                f.write("*NODE PRINT, NSET=NALL\nNT\n*END STEP\n")
            run_ccx(job)
            t, _ = read_dat(job)
            T = list(t.values())[0][:, 0]
            Tn = dict(zip(m["ntags"].tolist(), T))
            arm_nodes = np.unique(m["tets"][m["body"] == 0].ravel())
            brk_nodes = np.unique(m["tets"][m["body"] == 1].ravel())
            Ta = np.array([Tn[n] for n in arm_nodes])
            Tb = np.array([Tn[n] for n in brk_nodes])
            rows.append(dict(material=mat, A=A, duty=round(duty, 2), P_reflected_W=P_r,
                             flux_mean_W_m2=round(float(np.average(E[free], weights=b["area"][free])), 0),
                             flux_max_W_m2=round(float(E[free].max()), 0), alpha=md["alpha1070"],
                             arm_mean_C=round(float(Ta.mean()), 1), arm_max_C=round(float(Ta.max()), 1),
                             bracket_mean_C=round(float(Tb.mean()), 1), bracket_max_C=round(float(Tb.max()), 1),
                             HDT045=md["HDT045"], Tg=md["Tg"]))
            print("   ", rows[-1])
    results["scatter"] = dict(rows=rows, park_x=park_x, sources=len(src), floor_W_m2=FLOOR_W_M2, h=H_CONV,
                              T_hopper=T_HOPPER, h_joint=H_JOINT, box_air=BOX_AIR,
                              nodes=int(len(m["ntags"])), elements=int(len(m["tets"])))


T_HOPPER = 70.0        # the 304 hopper beside the bed while lasing (estimate; its -x wall is 9.5 mm from the blanks)
H_JOINT = 500.0        # W/m2K over the arm's 16 x 8 end face: two M3 through the hopper's end wall (estimate)


# --------------------------------------------------------------------------------------------------------------------
# case: recoater stiffness, sag, creep and modes
# --------------------------------------------------------------------------------------------------------------------
HOPPER_KG = dict(empty=0.088 + 0.024 + 0.005 + 0.015, powder=0.190)   # walls, clamp, cord, vibration motor; ~125 cm3 of
                                                                      # AlSi10Mg powder at ~1.5 g/cm3


def case_recoater(results, mats=None, temps=None):
    g = recoater_geometry()
    m = mesh("recoater", [("arm", g["arm"]), ("bracket", g["brk"]), ("hopper", g["hop"])], hmax=2.5, sizes={2: 8.0})
    p = m["xyz"]
    foot = node_ids(m, lambda x, y, z: np.abs(z - g["z_car"]) < 1e-3)
    blade = node_ids(m, lambda x, y, z: (np.abs(z - 1.0) < 1e-3) & (np.abs(x - (-g["hl"] / 2)) < 2.5))
    hop_vol = g["hl"] * g["hw"] * (g["hh"] - 1.0)
    mats = mats or ["6061-T6"] + list(PRINTS)
    temps = temps or {}
    rows = []
    m_full = HOPPER_KG["empty"] + HOPPER_KG["powder"]
    rho_h = m_full / (hop_vol * 1e-9)
    for mat in mats:
        T = temps.get(mat, 45.0)
        job = f"rc_{mat.split()[0].replace('-', '')}"
        with open(RUN / f"{job}.inp", "w") as f:
            f.write("*HEADING\nrecoater\n")
            write_mesh(f, m)
            f.write(nset("NFOOT", foot) + nset("NBLADE", blade))
            # arm printed flat (build axis = z), bracket printed with its L profile on the bed (build axis = x)
            s0, o0 = elastic_block("MARM", mat, T, False, axes=((1, 0, 0), (0, 1, 0)))
            s1, o1 = elastic_block("MBRK", mat, T, False, axes=((0, 1, 0), (0, 0, 1)))
            f.write(s0 + s1)
            f.write(f"*MATERIAL, NAME=MHOP\n*ELASTIC\n69000,0.3\n*DENSITY\n{rho_h * 1e-12:.5e}\n")
            f.write(f"*SOLID SECTION, ELSET=B0, MATERIAL=MARM{', ORIENTATION=' + o0 if o0 else ''}\n")
            f.write(f"*SOLID SECTION, ELSET=B1, MATERIAL=MBRK{', ORIENTATION=' + o1 if o1 else ''}\n")
            f.write("*SOLID SECTION, ELSET=B2, MATERIAL=MHOP\n")
            f.write("*BOUNDARY\nNFOOT, 1, 3, 0.0\n")
            nb = len(blade)
            # 1 gravity, full hopper; 2 gravity on the hopper alone; 3 1 N drag (+x) at the blade; 4 1 N up; 5 modes
            f.write("*STEP\n*STATIC\n*DLOAD\nEALL, GRAV, 9810., 0., 0., -1.\n"
                    "*NODE PRINT, NSET=NBLADE\nU\n*END STEP\n")
            f.write("*STEP\n*STATIC\n*DLOAD, OP=NEW\nB2, GRAV, 9810., 0., 0., -1.\n"
                    "*NODE PRINT, NSET=NBLADE\nU\n*END STEP\n")
            f.write("*STEP\n*STATIC\n*DLOAD, OP=NEW\n*CLOAD, OP=NEW\n" +
                    "".join(f"{n},1,{1.0 / nb:.6g}\n" for n in blade) + "*NODE PRINT, NSET=NBLADE\nU\n*END STEP\n")
            f.write("*STEP\n*STATIC\n*DLOAD, OP=NEW\n*CLOAD, OP=NEW\n" +
                    "".join(f"{n},3,{1.0 / nb:.6g}\n" for n in blade) + "*NODE PRINT, NSET=NBLADE\nU\n*END STEP\n")
            f.write("*STEP\n*FREQUENCY\n4\n*END STEP\n")
        run_ccx(job)
        disp, freqs = read_dat(job)
        steps = sorted(disp.items(), key=lambda kv: int(kv[0].split("#")[1]))
        ux = [float(v[:, 0].mean()) * 1000 for _, v in steps]          # um
        uz = [float(v[:, 2].mean()) * 1000 for _, v in steps]
        md = MAT.MATS[mat]
        cr = md["creep10h"]
        sag_full, sag_hop = uz[0], uz[1]
        d_empty = -sag_hop * HOPPER_KG["powder"] / m_full                 # the blade rises as the powder runs out
        row = dict(material=mat, T_C=T, E_xy_at_T_MPa=round(md["E_xy"] * md["knock"](T), 0),
                   sag_full_um=round(sag_full, 2), rise_as_hopper_empties_um=round(d_empty, 2),
                   creep_drift_10h_um=round(sag_full * (1 / cr - 1), 2) if cr < 1 else 0.0,
                   drag_x_um_per_N=round(ux[2], 2), drag_z_um_per_N=round(uz[2], 3),
                   lift_z_um_per_N=round(uz[3], 2), f1_Hz=round(freqs[0], 0), f2_Hz=round(freqs[1], 0))
        rows.append(row)
        print("   ", row, flush=True)
    results["recoater"] = dict(rows=rows, hopper_kg=HOPPER_KG, nodes=int(len(m["ntags"])),
                               elements=int(len(m["tets"])), blade_nodes=int(len(blade)))


# --------------------------------------------------------------------------------------------------------------------
# case: T3 nozzle body on the hot block
# --------------------------------------------------------------------------------------------------------------------
T_BLOCK_FRONT = 197.0       # the block top under the nozzle, MK-27 as drawn (thermal_t3.md: front wall 196.4-197.3)
T_ARGON = (25.0, 36.0)      # in at the feed, out at the slot (thermal_t3.md, as drawn)
H_INT = 40.0                # W/m2K inside the plenum, holes and slot channel (laminar slot ~17, plenum and jets
                            # higher; the as-drawn FE's 14.2 W into the argon over ~0.016 m2 gives ~35-60)
T_BED = 200.0               # the substrate and powder in the slot's view


T_SINK_EXIT_VF = 127.0      # the exit face's radiation sink weighted by view factor: ~0.4 of its view is the 200 C bed,
                            # the rest the ~39 C box and lid: (0.4 x 473^4 + 0.6 x 312^4)^0.25 = 400 K (estimate)


def case_nozzle(results, mats=("6061-T6", "AlSi10Mg (DMLS, stress relieved)", "ULTEM 1010 (FDM)",
                                "PEKK (FDM, Antero 800NA)", "PPS-CF (FDM)", "Rigid 10K (SLA)"),
                key="nozzle", h_int=H_INT, t_sink_exit=T_BED, scatter=True, As=(0.3, 0.6)):
    """key 'nozzle': the bounding case (h_int 40, the exit face sees 200 C over its whole view). key 'nozzle_cal':
    the as-drawn thermal FE's conditions as near as this model gets them (argon side h 120, the exit face's sink
    weighted by view factor), with and without the scattered light, to set it against thermal_t3.md's 46 C body."""
    import ft_model as M
    gas = M.t3_gas()
    nz = gas["noz"]
    body = fab_piece("MK-27a").solid
    base = fab_piece("MK-27b").solid
    m = mesh("nozzle", [("body", body), ("base", base)], hmax=2.0)
    b = m["bnd"]
    y_exit = nz["y"][1]
    on_bottom = (np.abs(b["cen"][:, 2] - 0.0) < 1e-3) & (b["n"][:, 2] < -0.99)
    # internal faces (plenum, holes, slot channel): inside the body's outline, not on the outer box faces
    x0, x1 = nz["x"]
    y0, y1 = nz["y"]
    inner = ((b["cen"][:, 0] > x0 + 0.5) & (b["cen"][:, 0] < x1 - 0.5) & (b["cen"][:, 1] > y0 + 0.5) &
             (b["cen"][:, 1] < y1 - 0.05) & (b["cen"][:, 2] > 0.05) & (b["cen"][:, 2] < nz["z"][1] - 0.05))
    slot_ch = inner & (b["cen"][:, 1] > nz["slot"]["y"][0] - 0.1)
    inner_up = inner & ~slot_ch
    exit_face = (np.abs(b["cen"][:, 1] - y_exit) < 1e-3) & (b["n"][:, 1] > 0.99)
    outer = ~(on_bottom | inner)
    src = scatter_sources()
    rows = []
    for mat in mats:
        md = MAT.MATS[mat]
        for A in As:
            P_r = LASER_W * (1 - A)
            duty = DUTY["no_dwell"]
            E = (lambert_flux(b["cen"], b["n"], P_r, src) + FLOOR_W_M2) * duty * (1.0 if scatter else 0.0)
            q = md["alpha1070"] * E
            job = f"{'nz' if key == 'nozzle' else 'nc'}_{mat.split()[0].replace('-', '')}_{int(A * 10)}" + \
                ("" if scatter else "_dark") + ("" if h_int == H_INT else f"_h{int(h_int)}")
            with open(RUN / f"{job}.inp", "w") as f:
                f.write("*HEADING\nnozzle\n")
                write_mesh(f, m)
                f.write(nset("NBOT", np.unique(b["tri"][on_bottom].ravel())))
                f.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=-273.15, STEFAN BOLTZMANN=5.669E-11\n")
                f.write(f"*MATERIAL, NAME=MB\n*CONDUCTIVITY\n{md['k']}\n*DENSITY\n{md['rho'] * 1e-12:.4e}\n"
                        "*SPECIFIC HEAT\n1.0E9\n")
                f.write("*MATERIAL, NAME=MP\n*CONDUCTIVITY\n0.25\n*DENSITY\n1.3e-9\n*SPECIFIC HEAT\n1.0E9\n")
                f.write("*SOLID SECTION, ELSET=B0, MATERIAL=MB\n*SOLID SECTION, ELSET=B1, MATERIAL=MP\n")
                f.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 100.0\n")
                f.write("*STEP\n*HEAT TRANSFER, STEADY STATE\n")
                # the block top under the 2 mm PEEK plate, through a 2,000 W/m2K contact (as the thermal FE)
                f.write("*FILM\n")
                for e, k in zip(b["el"][on_bottom], b["fc"][on_bottom]):
                    f.write(f"{e},F{k},{T_BLOCK_FRONT},{2000.0 * 1e-3:.6g}\n")
                for e, k, c in zip(b["el"][inner_up], b["fc"][inner_up], b["cen"][inner_up]):
                    f.write(f"{e},F{k},{T_ARGON[0]},{h_int * 1e-3:.6g}\n")
                for e, k, c in zip(b["el"][slot_ch], b["fc"][slot_ch], b["cen"][slot_ch]):
                    tg = T_ARGON[0] + (T_ARGON[1] - T_ARGON[0]) * np.clip((c[1] - nz["slot"]["y"][0]) /
                                                                         (nz["slot"]["y"][1] - nz["slot"]["y"][0]), 0, 1)
                    f.write(f"{e},F{k},{tg:.2f},{h_int * 1e-3:.6g}\n")
                for e, k in zip(b["el"][outer], b["fc"][outer]):
                    f.write(f"{e},F{k},{BOX_AIR},{H_CONV * 1e-3:.6g}\n")
                f.write("*RADIATE\n")
                for e, k, n_ in zip(b["el"][outer], b["fc"][outer], b["n"][outer]):
                    # faces looking at the hot bed (+y exit face, down-facing) see ~200 C; the rest the box
                    Ts = t_sink_exit if (n_[1] > 0.7) else BOX_AIR
                    f.write(f"{e},R{k},{Ts},{EPS}\n")
                f.write("*DFLUX\n")
                for e, k, qq in zip(b["el"][outer], b["fc"][outer], q[outer]):
                    f.write(f"{e},S{k},{qq * 1e-3:.6g}\n")
                f.write("*NODE PRINT, NSET=NALL\nNT\n*END STEP\n")
            run_ccx(job)
            t, _ = read_dat(job)
            T = list(t.values())[0][:, 0]
            Tn = dict(zip(m["ntags"].tolist(), T))
            bn = np.unique(m["tets"][m["body"] == 0].ravel())
            Tb = np.array([Tn[n] for n in bn])
            zb = m["xyz"][m["idx"][bn], 2]
            ex_nodes = np.unique(b["tri"][exit_face & (b["body"] == 0)].ravel())
            Tex = np.array([Tn[n] for n in ex_nodes]) if len(ex_nodes) else np.array([np.nan])
            rows.append(dict(material=mat, A=A if scatter else None, scatter=scatter, h_int=h_int,
                             t_sink_exit=t_sink_exit, P_reflected_W=P_r if scatter else 0.0, alpha=md["alpha1070"],
                             body_mean_C=round(float(Tb.mean()), 1), body_max_C=round(float(Tb.max()), 1),
                             body_lowest_2mm_mean_C=round(float(Tb[zb < 4.0].mean()), 1),
                             exit_face_max_C=round(float(Tex.max()), 1),
                             exit_flux_max_W_m2=round(float(E[exit_face].max()), 0) if exit_face.any() else None,
                             HDT045=md["HDT045"], Tg=md["Tg"]))
            print("   ", rows[-1])
    prev = results.get(key, {}).get("rows", []) if key != "nozzle" else []
    results[key] = dict(rows=prev + rows, T_block=T_BLOCK_FRONT, T_argon=T_ARGON,
                        nodes=int(len(m["ntags"])), elements=int(len(m["tets"])))


# --------------------------------------------------------------------------------------------------------------------
# case: piston-stage bracket plate + riser
# --------------------------------------------------------------------------------------------------------------------
def case_riser(results, mats=("6061-T6", "PPA-CF (FDM)", "PA6-CF (FDM)", "PC (FDM)", "PA12 (MJF)")):
    import parts as F
    plate = fab_piece("MK-15a").solid
    riser = fab_piece("MK-15b").solid
    rz = 10.0                                       # riser on the plate's top face (plate z 0..10)
    riser = riser.translate(V(0, 0, rz))
    m = mesh("riser", [("plate", plate), ("riser", riser)], hmax=4.0)
    p = m["xyz"]
    ry = F.FR["ry"]
    # the plate's underside over the two base rails (30 mm wide), held where the M6 T-nut screws are (+-70, rails):
    # fix 12 mm discs round each screw on the underside
    sup = node_ids(m, lambda x, y, z: (np.abs(z) < 1e-3) & (
        np.minimum.reduce([np.hypot(x - sx * 70.0, y - yy) for sx in (-1, 1) for yy in ry]) < 6.0))
    top = node_ids(m, lambda x, y, z: np.abs(z - (rz + float(np.max(p[:, 2]) - rz))) < 1e-3)
    zt = float(np.max(p[:, 2]))
    top = node_ids(m, lambda x, y, z: np.abs(z - zt) < 1e-3)
    rows = []
    for mat in mats:
        T = 25.0
        job = f"rs_{mat.split()[0].replace('-', '')}"
        with open(RUN / f"{job}.inp", "w") as f:
            f.write("*HEADING\nriser\n")
            write_mesh(f, m)
            f.write(nset("NSUP", sup) + nset("NTOP", top))
            s0, o0 = elastic_block("MPL", mat, T, False, axes=((1, 0, 0), (0, 1, 0)))
            s1, o1 = elastic_block("MRS", mat, T, False, axes=((1, 0, 0), (0, 1, 0)))
            f.write(s0 + s1)
            f.write(f"*SOLID SECTION, ELSET=B0, MATERIAL=MPL{', ORIENTATION=' + o0 if o0 else ''}\n")
            f.write(f"*SOLID SECTION, ELSET=B1, MATERIAL=MRS{', ORIENTATION=' + o1 if o1 else ''}\n")
            f.write("*BOUNDARY\nNSUP, 1, 3, 0.0\n")
            nt = len(top)
            f.write("*STEP\n*STATIC\n*CLOAD\n" + "".join(f"{n},3,{-10.0 / nt:.6g}\n" for n in top) +
                    "*NODE PRINT, NSET=NTOP\nU\n*END STEP\n")
        run_ccx(job)
        d, _ = read_dat(job)
        uz = list(d.values())[0][:, 2]
        k = 10.0 / (abs(float(uz.mean())) * 1000)               # N/um
        rows.append(dict(material=mat, uz_um_per_10N=round(float(uz.mean()) * 1000, 3), k_N_per_um=round(k, 1)))
        print("   ", rows[-1])
    results["riser"] = dict(rows=rows, nodes=int(len(m["ntags"])), elements=int(len(m["tets"])))


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "fea.json"
    results = json.loads(path.read_text()) if path.exists() else {}
    t0 = time.time()
    if which in ("scatter", "all"):
        case_scatter(results)
    if which in ("recoater", "all"):
        temps = {}
        for r in results.get("scatter", {}).get("rows", []):
            if r["A"] == 0.3:                                    # the hotter case (more reflected light, no dwell)
                temps[r["material"]] = max(temps.get(r["material"], 0), r["arm_mean_C"])
        case_recoater(results, temps={k: max(v, 40.0) for k, v in temps.items()})
    if which in ("nozzle", "all"):
        case_nozzle(results)
    if which in ("riser", "all"):
        case_riser(results)
    if which in ("nozzle_cal", "all"):
        results.pop("nozzle_cal", None)
        for h in (40.0, 120.0):                                   # 6061 with no laser: against thermal_t3.md's 46 C
            case_nozzle(results, mats=("6061-T6",), key="nozzle_cal", h_int=h, t_sink_exit=T_SINK_EXIT_VF,
                        scatter=False, As=(0.3,))
        case_nozzle(results, mats=("6061-T6", "AlSi10Mg (DMLS, stress relieved)", "ULTEM 1010 (FDM)",
                                   "PEKK (FDM, Antero 800NA)", "PPS-CF (FDM)", "Rigid 10K (SLA)"),
                    key="nozzle_cal", h_int=120.0, t_sink_exit=T_SINK_EXIT_VF, scatter=True, As=(0.3,))
    results["made"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    path.write_text(json.dumps(results, indent=1, default=float))
    import gzip
    import shutil
    import fea_report
    fea_report.write(results)
    KEEP.mkdir(parents=True, exist_ok=True)
    for job in ("rc_6061T6", "rc_PPACF"):
        if (RUN / f"{job}.inp").exists():
            with open(RUN / f"{job}.inp", "rb") as fi, gzip.open(KEEP / f"{job}.inp.gz", "wb", compresslevel=9) as fo:
                shutil.copyfileobj(fi, fo)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
