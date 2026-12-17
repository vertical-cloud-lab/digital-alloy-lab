"""The process fiber's support mast with its reel, in CalculiX (#409).

`lo_parts.fiber_supports` (L12) draws an 80/20 30-3030 mast standing on the bench top, a boom on its top along the
fiber's high run and a drop hanging from the boom beside the riser, with the spare fiber wound on a reel (a 12 in.
PVC ring on a 5052 disc, 3 mm as first drawn, 1/4 in. since #409) on the mast's side just under the boom. This model asks how stiff that is and what it
takes to keep its first modes clear of the fans, the pumps and 60 Hz.

Model: the three members are equivalent square tubes with the 30 mm profile's second moment (ft_struct.I_TSLOT) and
its real mass per length; each is meshed on its own (C3D10) and the joints between them are rigid patches on
translational and rotational springs, as in ft_joints (the mast to the boom has two 30-4302 brackets, the drop to the
boom one). The reel's disc and ring are meshed as solids, bonded to each other, with the spare fiber's mass spread
into the ring; the disc is held to the mast's face by two M6 screws in the slot, 60 mm above and below its center
(est.: the CAD draws the disc touching the face, without screws), each a rigid patch on springs. The mast's foot is
a rigid patch on springs to ground, set by the base:

- drawn: two 30-4302 brackets on adjacent faces, each with one #10 wood screw into the maple (lo_parts FSUP; est.
  1 kN m/rad and 10 kN/mm, a third of one bracket on T-nuts in ft_joints: a wood screw instead of an M6 in a nut);
- plate: the mast on a 1/2 in. 6061 base plate, an M8 end screw and a 30-4302 bracket on each face, the plate
  through-bolted to the top with 4 M8 (B5; 100 kN m/rad and 100 kN/mm, ft_joints' stiffened joint);
- fixed: rigid, the bound.

`brace` adds a 30-3030 kicker from the bench top, 300 mm forward of the mast (the run's direction, over the clear
strip between the laser and the base frame), up to the mast's face at z_k, on single brackets. `tie` holds the
mast's top band (50-80 mm under the boom) to the room's wall in both horizontal directions (two struts, 2 kN/mm each,
est.). `tie='boom_end'` is the CAD's tie (#409, B5): a steel angle from a Unistrut channel on the wall onto the
boom's back end, s and n held at 2 kN/mm and its yaw by the angle's two M6 in the boom's slot (2 x 20 kN/mm x 18^2
mm^2). `droptie` adds the 30-3030 the CAD draws from the drop's foot to the mast (single brackets). `screws` places
the disc's M6s along the mast. The mast's frame: s is the run's direction (world -y), n across it (world +x).

Run: python ft_mast.py run <case> [hmax] [hdisc] ; python ft_mast.py all [hmax] [hdisc] ; python ft_mast.py tables ;
     python ft_mast.py plot [case hmax hdisc] (modes 1-4 from the run's saved fields)
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys
import time

os.environ.setdefault("FT_STRUCT_RUN", "/tmp/r4-fixture/mast")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import ft_struct as S  # noqa: E402
import ft_joints as J  # noqa: E402

OUT = S.OUT
RUN = S.RUN
JSON = OUT / "struct-mast.json"
FT = HERE.parent.parent
sys.path.insert(0, str(FT / "cad" / "vendor" / "laser-optics"))
import lo_parts as LO  # noqa: E402

F = LO.FSUP
ZB = -272.6                         # the bench top (ft_model P["bench_z"])
A_REAL = 314.4                      # mm2, 30-3030 (80/20: 3.144 cm2, 0.870 kg/m)
KG_M = 0.870
PVC = dict(E=2.9e3, nu=0.38, rho=1400.0)               # rigid PVC pipe (est., typical)
AL5052 = dict(E=70.3e3, nu=0.33, rho=2680.0)
FIBER_KG = 0.19                     # the spare: 3.1 m of IPG's armoured cable (est. 0.06 kg/m)
KR_MID, KT_MID = 3.0e6, 2.0e4       # one 30-4302 on T-nuts (ft_joints' middle)
KR_STIFF, KT_STIFF = 1.0e8, 1.0e5   # two brackets, or an end plate (ft_joints' stiffened)
BASES = {"drawn": (1.0e6, 1.0e4), "plate": (1.0e8, 1.0e5), "fixed": (None, None)}
CASES = {
    "drawn": dict(base="drawn", brace=None),
    "plate": dict(base="plate", brace=None),
    "fixed": dict(base="fixed", brace=None),
    "plate_kicker": dict(base="plate", brace=dict(z_k=500.0, foot=300.0)),
    "plate_tie": dict(base="plate", brace=None, tie=True),
    # the #409 fix: a 30-3030 tie from the drop's foot to the mast (the four members a closed frame), and the reel's
    # disc 1/4 in. on four M6 in the mast's slot (z +-60 and +-150 from its center)
    "plate_tie_frame": dict(base="plate", brace=None, tie=True, droptie=True),
    "plate_tie_frame_disc": dict(base="plate", brace=None, tie=True, droptie=True, disc_t=6.35, screws=(-150, -60, 60, 150)),
    # as drawn after #409 (the CAD): plate, the boom's back end tied to the wall, the drop tie, the 1/4 in. disc on four
    # screws at +-50 and +-120
    "fixed409": dict(base="plate", brace=None, tie="boom_end", droptie=True, disc_t=6.35, screws=(-120, -50, 50, 120)),
    "fixed409_noyaw": dict(base="plate", brace=None, tie="boom_end", tie_yaw=False, droptie=True, disc_t=6.35,
                           screws=(-120, -50, 50, 120)),
    "plate_frame_disc": dict(base="plate", brace=None, droptie=True, disc_t=6.35, screws=(-150, -60, 60, 150)),
    "drawn_tie": dict(base="drawn", brace=None, tie=True),
    # the reel settled (#494): off the mast and onto the wall. The mast as drawn after #409 without the reel, and the
    # reel on its own on the wall: the 1/4 in. disc held at four points on a 200 mm square (two Unistrut P1000 channels,
    # 1/4-20 spring nuts), each a patch on springs to a rigid wall (the wall's own stiffness is unknown: its material
    # isn't known yet)
    "fixed409_noreel": dict(base="plate", brace=None, tie="boom_end", droptie=True, disc_t=6.35, reel=False),
    "reel_wall": dict(base="fixed", brace=None, disc_t=6.35, wall_only=True,
                      wall_screws=((-100.0, -100.0), (-100.0, 100.0), (100.0, -100.0), (100.0, 100.0))),
}
TIE_K = 2.0e3                       # N/mm in each of s and n: two struts from the mast's top to the wall (est.)


def geometry(case=None):
    """Members and reel in the supports' own frame: s along the run (x here), n across it (y), z world. The mast's
    center at s = s_mast, n = n_face + 15."""
    sm, sd, nm = F["s_mast"], F["e"], F["n_face"] + 15.0
    z_run = ZB + 1136.7 + 15.0 - F["e"]                 # the drawn mast is 1136.7 long (ft_model's FIBER info)
    zt = z_run + F["e"] - 15.0                           # the mast's top, the boom's bottom face
    eq = S.equivalent_tube(S.I_TSLOT, A_REAL)
    al = dict(S.MAT["al6061"], rho=KG_M / (eq["A"] * 1e-6))
    G = []

    def member(name, bb, axis):
        G.append(dict(name=name, kind="member", bodies=[(name, S.tube_box(*bb, eq["t"], axis) if axis != "y"
                                                          else _tube_y(bb, eq["t"]))], mats=[al], env=("box", bb)))
    if not (case and case.get("wall_only")):
        member("mast", (sm - 15, sm + 15, nm - 15, nm + 15, ZB, zt), "z")
        member("boom", (sd - 15, F["s_boom_end"], nm - 15, nm + 15, zt, zt + 30), "x")
        member("drop", (sd - 15, sd + 15, nm - 15, nm + 15, F["z_drop"], zt), "z")
    r = F["reel"]
    dd, dt = r["disc"]
    if case and case.get("disc_t"):
        dt = case["disc_t"]
    zc = zt - r["below_boom"] - dd / 2
    n0 = nm + 15.0 + r["gap"]
    disc = cq.Solid.makeCylinder(dd / 2, dt, cq.Vector(sm, n0, zc), cq.Vector(0, 1, 0))
    ring = cq.Solid.makeCylinder(r["od"] / 2, r["L"], cq.Vector(sm, n0 + dt, zc), cq.Vector(0, 1, 0)).cut(
        cq.Solid.makeCylinder(r["od"] / 2 - r["wall"], r["L"] + 2, cq.Vector(sm, n0 + dt - 1, zc), cq.Vector(0, 1, 0)))
    ring_kg = ring.Volume() * PVC["rho"] * 1e-9
    pvc = dict(PVC, rho=PVC["rho"] * (ring_kg + FIBER_KG) / ring_kg)      # the spare fiber's mass in the ring
    if not (case and case.get("reel") is False):
        G.append(dict(name="reel", kind="reel", bodies=[("disc", disc), ("ring", ring)], mats=[AL5052, pvc],
                      env=("box", (sm - dd / 2, sm + dd / 2, n0, n0 + dt + r["L"], zc - dd / 2, zc + dd / 2))))
    if case and case.get("droptie"):
        zt_ = F["z_drop"] + 15.0                          # the tie's center, 15 over the drop's foot
        member("drop tie", (sd + 15, sm - 15, nm - 15, nm + 15, zt_ - 15, zt_ + 15), "x")
    info = dict(zt=zt, zc=zc, n0=n0, sm=sm, nm=nm, sd=sd, eq=eq, dt=dt, disc_kg=disc.Volume() * AL5052["rho"] * 1e-9,
                ring_kg=ring_kg, fiber_kg=FIBER_KG)
    return G, info


def _tube_y(bb, t):
    x0, x1, y0, y1, z0, z1 = bb
    b = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    return b.cut(cq.Solid.makeBox(x1 - x0 - 2 * t, y1 - y0 + 2, z1 - z0 - 2 * t, cq.Vector(x0 + t, y0 - 1, z0 + t)))


def kicker(G, info, brace):
    """A 30-3030 kicker in the s-z plane from the base plate (foot mm from the mast's axis, on the side away from the
    boom's overhang) up to the mast's face at z_k above the top; with both=True a second one across (n-z plane)."""
    eq = info["eq"]
    sm, nm = info["sm"], info["nm"]
    r_in = (30.0 ** 4 - 64 * S.I_TSLOT / math.pi) ** 0.25 / 2
    out = []
    dirs = [(1, 0)]                                    # forward (world -y): behind the mast is the bench's edge
    for k, (ds, dn) in enumerate(dirs):
        p0 = np.array([sm + ds * brace["foot"], nm + dn * brace["foot"], ZB + 15.0])
        p1 = np.array([sm + ds * 15.0, nm + dn * 15.0, ZB + brace["z_k"]])
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        p1 = p1 + d * 8.0                                  # 8 mm into the mast's face, so the ends share nodes
        G.append(dict(name=f"kicker {k}", kind="kicker", bodies=[(f"kicker {k}", J.rtube(p0, p1, r_in))],
                      mats=[dict(S.MAT["al6061"], rho=KG_M / (math.pi * (15 ** 2 - r_in ** 2) * 1e-6))],
                      env=("cyl", (p0, p1, 15.0)), foot=p0))
    return out


def mesh(G, hmax, hdisc, tag):
    meshes, mats = [], []
    for gi, g in enumerate(G):
        h = hdisc if g["kind"] == "reel" else hmax
        meshes.append(S.mesh_bodies(g["bodies"], f"m_{tag}_g{gi}", hmax=h, hmin=min(1.0, h / 3), curv=8))
        mats += g["mats"]
    m = J.merge(meshes)
    print(f"  merged: {len(m['ntags'])} nodes, {len(m['tets'])} C3D10", flush=True)
    return m, mats


def nodes_of(m, gi):
    return m["ntags"][m["ngroup"] == gi]


def run(name, hmax=4.0, hdisc=5.0):
    case = CASES[name]
    t0 = time.time()
    G, info = geometry(case)
    if case["brace"]:
        kicker(G, info, case["brace"])
    tag = f"{name}_h{hmax:g}_{hdisc:g}"
    m, mats = mesh(G, hmax, hdisc, tag)
    X = m["xyz"]
    ix = {g["name"]: gi for gi, g in enumerate(G)}
    nxt = int(m["ntags"].max()) + 1
    L_nodes, L_extra, L_bc, springs = [], [], [], []
    used = set()

    def node(p):
        nonlocal nxt
        k = nxt
        nxt += 1
        L_nodes.append(f"{k},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n")
        return k

    def rigid(nm_, ids, c):
        ids = [int(i) for i in ids if int(i) not in used]
        if len(ids) < 3:
            raise RuntimeError(f"{nm_}: {len(ids)} nodes")
        used.update(ids)
        r1, r2 = node(c), node(c)
        L_extra.append(S.nset(nm_, ids) + f"*RIGID BODY, NSET={nm_}, REF NODE={r1}, ROT NODE={r2}\n")
        return r1, r2

    def pair(nm_, A, B, c, kr, kt):
        a, b = rigid(nm_ + "A", A, c), rigid(nm_ + "B", B, c)
        for d in (1, 2, 3):
            springs.append((kt, a[0], b[0], d))
            springs.append((kr, a[1], b[1], d))

    def sel(gi, pred):
        ids = nodes_of(m, gi)
        q = X[m["idx"][ids]]
        return ids[pred(q)]
    tol = 0.05
    zt, zc, n0, sm, nm, sd = info["zt"], info["zc"], info["n0"], info["sm"], info["nm"], info["sd"]
    gm, gb, gd, gr = ix.get("mast"), ix.get("boom"), ix.get("drop"), ix.get("reel")
    wall_only = bool(case.get("wall_only"))
    if wall_only:                                          # the reel alone on the wall (#494): each screw to ground
        for k, (ds, dz) in enumerate(case["wall_screws"]):
            A = sel(gr, lambda q, ds=ds, dz=dz: (np.abs(q[:, 1] - n0) < tol)
                    & (np.hypot(q[:, 0] - (sm + ds), q[:, 2] - (zc + dz)) <= 9.0))
            r1, r2 = rigid(f"JW{k}", A, (sm + ds, n0, zc + dz))
            for d in (1, 2, 3):
                springs.append((KT_MID, r1, None, d))
                springs.append((KR_MID, r2, None, d))
    # mast top / boom bottom: two brackets (stiffened); drop top / boom: one bracket
    if not wall_only:
        pair("JMB", sel(gm, lambda q: np.abs(q[:, 2] - zt) < tol),
             sel(gb, lambda q: (np.abs(q[:, 2] - zt) < tol) & (np.abs(q[:, 0] - sm) <= 15 + tol)), (sm, nm, zt), KR_STIFF, KT_STIFF)
        pair("JDB", sel(gd, lambda q: np.abs(q[:, 2] - zt) < tol),
             sel(gb, lambda q: (np.abs(q[:, 2] - zt) < tol) & (np.abs(q[:, 0] - sd) <= 15 + tol)), (sd, nm, zt), KR_MID, KT_MID)
    # the reel's two M6 screws: disc nodes on its back face within 9 mm (the washer), mast nodes on its +n face within 9
    if "drop tie" in ix:                                   # its ends: one bracket each, on the drop's and the mast's faces
        gt = ix["drop tie"]
        bt = G[gt]["env"][1]
        for nm_, gx, xf in (("JTD", gd, bt[0]), ("JTM", gm, bt[1])):
            A = sel(gt, lambda q, xf=xf: np.abs(q[:, 0] - xf) < tol)
            B = sel(gx, lambda q, xf=xf: (np.abs(q[:, 0] - xf) < tol) & (q[:, 2] >= bt[4] - tol) & (q[:, 2] <= bt[5] + tol))
            pair(nm_, A, B, (xf, nm, (bt[4] + bt[5]) / 2), KR_MID, KT_MID)
    for k, dz in enumerate(case.get("screws", (-60.0, 60.0)) if gr is not None and not wall_only else ()):
        A = sel(gr, lambda q, dz=dz: (np.abs(q[:, 1] - n0) < tol) & (np.hypot(q[:, 0] - sm, q[:, 2] - (zc + dz)) <= 9.0))
        B = sel(gm, lambda q, dz=dz: (np.abs(q[:, 1] - (nm + 15)) < tol) & (np.hypot(q[:, 0] - sm, q[:, 2] - (zc + dz)) <= 9.0))
        pair(f"JR{k}", A, B, (sm, nm + 15, zc + dz), KR_MID, KT_MID)
    # kickers: each end a single bracket (its foot on the base plate, fixed with it; its top on the mast's face)
    for g in G:
        if g["kind"] != "kicker":
            continue
        gi = ix[g["name"]]
        p0 = np.asarray(g["foot"])
        ids_k = nodes_of(m, gi)
        qk = X[m["idx"][ids_k]]
        foot_ids = ids_k[np.linalg.norm(qk - p0, axis=1) <= 16.0]
        r1, r2 = rigid(f"KF{gi}", foot_ids, p0)
        for d in (1, 2, 3):
            springs.append((KT_MID, r1, None, d))
            springs.append((KR_MID, r2, None, d))
        inm = J.inside_env(G[gm]["env"], qk, tol)
        mast_ids = nodes_of(m, gm)
        qm = X[m["idx"][mast_ids]]
        inn = J.inside_env(g["env"], qm, tol)
        pair(f"KT{gi}", mast_ids[inn], ids_k[inm], qk[inm].mean(0), KR_MID, KT_MID)
    if case.get("tie") == "boom_end":                   # the CAD's tie (B5): an angle from the wall onto the boom's back end
        # the angle's leg lies on the boom's last 60 mm, two M6 in its top slot 36 mm apart: s and n held (TIE_K), and
        # its yaw by the two T-nuts' shear (2 x KT_MID x 18^2); the wall side (two 1/2-13 into spring nuts, axial) is
        # stiffer than that
        band = sel(gb, lambda q: (q[:, 0] < sd - 15.0 + 60.0) & (np.abs(q[:, 2] - (zt + 30.0)) < tol))
        r1, r2 = rigid("TIE", band, (sd - 15.0 + 30.0, nm, zt + 30.0))
        for d in (1, 2):
            springs.append((TIE_K, r1, None, d))
        if case.get("tie_yaw", True):
            springs.append((2.0 * KT_MID * 18.0 ** 2, r2, None, 3))
    elif case.get("tie"):
        band = sel(gm, lambda q: (q[:, 2] > zt - 80.0) & (q[:, 2] < zt - 50.0) & (np.abs(q[:, 1] - (nm - 15)) < tol))
        r1, _ = rigid("TIE", band, (sm, nm - 15, zt - 65.0))
        for d in (1, 2):
            springs.append((TIE_K, r1, None, d))
    # the mast's foot
    foot = sel(gm, lambda q: np.abs(q[:, 2] - ZB) < tol) if not wall_only else []
    kr, kt = BASES[case["base"]]
    if wall_only:
        pass
    elif kr is None:
        L_extra.append(S.nset("FOOT", foot))
        L_bc.append("FOOT,1,3\n")
    else:
        r1, r2 = rigid("FOOT", foot, (sm, nm, ZB))
        for d in (1, 2):
            springs.append((kt, r1, None, d))
        springs.append((10 * kt, r1, None, 3))
        for d in (1, 2, 3):
            springs.append((kr, r2, None, d))
    job = f"mast_{tag}"
    eids = np.arange(1, len(m["tets"]) + 1)
    el = len(m["tets"]) + 1
    with open(RUN / f"{job}.inp", "w") as f:
        f.write(f"*HEADING\nFT mast {job}\n*NODE, NSET=NALL\n")
        np.savetxt(f, np.column_stack([m["ntags"], X]), fmt=["%d", "%.6f", "%.6f", "%.6f"], delimiter=",")
        f.write("".join(L_nodes))
        for k in np.unique(m["body"]):
            s_ = m["body"] == k
            f.write(f"*ELEMENT, TYPE=C3D10, ELSET=B{k}\n")
            np.savetxt(f, np.column_stack([eids[s_], m["tets"][s_]]), fmt="%d", delimiter=",")
        f.write("".join(L_extra))
        for i, (k_, n1, n2, d) in enumerate(springs):
            es = f"SP{i}"
            if n2 is None:
                f.write(f"*ELEMENT, TYPE=SPRING1, ELSET={es}\n{el},{n1}\n*SPRING, ELSET={es}\n{d}\n{k_:.6e}\n")
            else:
                f.write(f"*ELEMENT, TYPE=SPRING2, ELSET={es}\n{el},{n1},{n2}\n*SPRING, ELSET={es}\n{d},{d}\n{k_:.6e}\n")
            el += 1
        for k in np.unique(m["body"]):
            mt = mats[int(k)]
            f.write(f"*MATERIAL, NAME=M{k}\n*ELASTIC\n{mt['E']},{mt['nu']}\n*DENSITY\n{mt['rho'] * 1e-12:.5e}\n"
                    f"*SOLID SECTION, ELSET=B{k}, MATERIAL=M{k}\n")
        if L_bc:
            f.write("*BOUNDARY\n" + "".join(L_bc))
        # a 1 Hz lower bound shifts ccx's factorization off zero (as ft_fixture.py: unshifted, one of its cases
        # returned a spurious negative eigenvalue); the drawn mast's first mode is 2.3 Hz, over the bound
        f.write("*STEP\n*FREQUENCY, SOLVER=SPOOLES\n10, 1.0\n*NODE FILE\nU\n*END STEP\n")
    t = S.run_ccx(job)
    fr = S.read_freqs(job)
    blocks = [b for b in S.read_frd(job) if b["name"] == "DISP"]
    modes = []
    for k, blk in enumerate(blocks[:10]):
        U = S.field(m, blk, 3)
        mag = np.linalg.norm(U, axis=1)
        j = int(np.argmax(mag))
        share = {g["name"]: float(mag[m["ngroup"] == gi].max() / (mag.max() + 1e-30)) for gi, g in enumerate(G)}
        # the reel's rigid tilt against the mast's sway at the reel's center
        d = U[j] / (np.linalg.norm(U[j]) + 1e-30)
        if gm is not None:
            um = U[m["ngroup"] == gm]
            xm = X[m["ngroup"] == gm]
            at = np.argmin(np.abs(xm[:, 2] - zc) + 100 * (np.abs(xm[:, 0] - sm) > 15.5))
            mast_at_reel = float(np.linalg.norm(um[at]) / (mag.max() + 1e-30))
        else:
            mast_at_reel = 0.0
        reel_max = float(mag[m["ngroup"] == gr].max() / (mag.max() + 1e-30)) if gr is not None else 0.0
        modes.append(dict(f_hz=fr[k] if k < len(fr) else None, max_in=G[int(m["ngroup"][j])]["name"],
                          max_at=X[j].round(0).tolist(), dir_sn_z=d.round(2).tolist(), share=share,
                          mast_at_reel=mast_at_reel, reel_max=reel_max))
        print(f"  mode {k + 1}: {modes[-1]['f_hz']:.1f} Hz, max in {modes[-1]['max_in']} at {modes[-1]['max_at']}, "
              f"dir (s, n, z) {modes[-1]['dir_sn_z']}, mast at the reel {modes[-1]['mast_at_reel']:.2f}", flush=True)
        np.save(RUN / f"{job}_U{k + 1}.npy", U.astype(np.float32))
    np.save(RUN / f"{job}_xyz.npy", X.astype(np.float32))
    np.save(RUN / f"{job}_group.npy", m["ngroup"].astype(np.int16))
    mass = sum(g_kg for g_kg in (info["disc_kg"], info["ring_kg"], info["fiber_kg"]))
    r = dict(case=case, hmax=hmax, hdisc=hdisc, freqs_hz=[round(x, 2) for x in fr], modes=modes, ccx_s=round(t),
             nodes=int(len(m["ntags"])), elements=int(len(m["tets"])), reel_kg=round(mass, 3),
             members_kg=round(KG_M * (1136.7 + (F["s_boom_end"] - sd + 15) + (info["zt"] - F["z_drop"])) / 1000, 3),
             groups=[g["name"] for g in G], wall_s=round(time.time() - t0),
             utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), commit=S.model_commit())
    R = json.loads(JSON.read_text()) if JSON.exists() else {"runs": {}}
    R["runs"][tag] = r
    R["meta"] = dict(method=__doc__.split("\n\n")[1] + "\n\n" + __doc__.split("\n\n")[2], BASES=BASES,
                     KR_MID=KR_MID, KT_MID=KT_MID, KR_STIFF=KR_STIFF, KT_STIFF=KT_STIFF, PVC=PVC, AL5052=AL5052)
    JSON.write_text(json.dumps(R, indent=1, default=float))
    return r


LABELS = {   # case -> what it is, for the table
    "drawn": "as drawn before #409: two brackets, one #10 wood screw each, the reel on a 3 mm disc",
    "plate": "on B5's 1/2 in. base plate",
    "fixed": "the foot rigid (the bound)",
    "plate_kicker": "plate, a 30-3030 kicker from the bench top",
    "plate_tie": "plate, the mast's top tied to the wall",
    "drawn_tie": "as drawn, the mast's top tied to the wall",
    "plate_tie_frame": "plate, top tied, the drop tied to the mast",
    "plate_tie_frame_disc": "the same, the reel's disc 1/4 in. on four M6",
    "plate_frame_disc": "plate, drop tie, 1/4 in. disc, no wall tie",
    "fixed409": "**as drawn after #409: plate, the boom's end tied to the wall (two M6: yaw held), drop tie, 1/4 in. disc**",
    "fixed409_noyaw": "the same, the tie without yaw (one M6)",
    "fixed409_noreel": "**the reel moved to the wall (#494): the mast as drawn after #409 without it**",
    "reel_wall": "**the reel on its own on the wall (#494): the 1/4 in. disc on four 1/4-20 at a 200 mm square, the wall rigid**",
}


def tables():
    """fixturing.md's mast table, in Markdown, from struct-mast.json."""
    R = json.loads(JSON.read_text())["runs"]
    L = ["| Case | Mesh (members / disc, mm) | Modes 1-4 (Hz) | Mode 1: where it moves most |", "|---|---|---|---|"]
    for k, r in R.items():
        md = r["modes"][0]
        nm = k.rsplit("_h", 1)[0]
        L.append(f"| {LABELS.get(nm, nm)} | {r['hmax']:g} / {r['hdisc']:g} | "
                 f"{', '.join(f'{f:.1f}' for f in r['freqs_hz'][:4])} | {md['max_in']} |")
    print("\n".join(L))


def plot_modes(name="fixed409", hmax=8.0, hdisc=6.0, n=4):
    """Modes 1-n of a run as small multiples: the mesh's nodes, deformed, shaded by |u| (one hue)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    job = f"mast_{name}_h{hmax:g}_{hdisc:g}"
    X = np.load(RUN / f"{job}_xyz.npy").astype(float)
    r = json.loads(JSON.read_text())["runs"][f"{name}_h{hmax:g}_{hdisc:g}"]
    rng = np.random.default_rng(0)
    pick = rng.choice(len(X), size=min(len(X), 30000), replace=False)
    fig = plt.figure(figsize=(3.2 * n, 4.6), dpi=130)
    for k in range(1, n + 1):
        U = np.load(RUN / f"{job}_U{k}.npy").astype(float)
        mag = np.linalg.norm(U, axis=1)
        sc = 80.0 / mag.max()
        P = X[pick] + sc * U[pick]
        ax = fig.add_subplot(1, n, k, projection="3d")
        ax.computed_zorder = False                     # draw the deformed shape over the one at rest
        ax.scatter(X[pick, 0], X[pick, 1], X[pick, 2], s=0.2, c="#d9d9d9", alpha=0.35, depthshade=False, zorder=1)
        ax.scatter(P[:, 0], P[:, 1], P[:, 2], s=0.6, c=mag[pick] / mag.max(), cmap="Blues", vmin=-0.25, vmax=1.0,
                   depthshade=False, zorder=2)
        ax.set_box_aspect(np.ptp(X, axis=0))
        ax.view_init(elev=18, azim=-60)
        ax.set_axis_off()
        md = r["modes"][k - 1]
        ax.set_title(f"mode {k}: {r['freqs_hz'][k - 1]:.1f} Hz\nmost in the {md['max_in']}", fontsize=9, color="#191919")
    fig.suptitle(f"Fiber mast, boom, drop and reel as fixed (#409: base plate, wall tie, drop tie, 1/4 in. disc); "
                 f"gray: at rest; blue: the mode, exaggerated, darker = more motion", fontsize=9.5, color="#191919",
                 x=0.01, ha="left")
    fig.tight_layout()
    png = OUT / f"struct-mast-{name}-modes.png"
    fig.savefig(png, facecolor="white")
    print(f"  wrote {png.name}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    RUN.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "run":
        run(sys.argv[2], *(float(a) for a in sys.argv[3:5]))
    elif cmd == "all":
        for nm in CASES:
            run(nm, *(float(a) for a in sys.argv[2:4]))
    elif cmd == "tables":                     # fixturing.md's mast table
        tables()
    elif cmd == "plot":                       # plot [case hmax hdisc]: modes 1-4 from the run's saved fields
        plot_modes(*(sys.argv[2:3] or ["fixed409"]), *(float(a) for a in sys.argv[3:5]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
