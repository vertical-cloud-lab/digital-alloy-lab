"""The T3 bed as a CalculiX solid for the coupled model: the well block, the plate stack in its bore with the 0.1 mm
argon gap, the bars and the powder over the plate at a build height, the cartridges as heat sources, and the gas's
heat transfer on the top faces (one-way: the thermal FE's flat-plate correlation; two-way: the CFD's, face by face).

Structured hexahedra (C3D8) on grid lines through every material boundary (gcfd's frame, mm: the plate's center at
the origin, the gas along +y, the powder plane z = 0; the plate's top at z = -h, h the height built). Rectangular
corners (the bore's R5 corners are left out). Materials: 6061 (block, plate), argon in the 0.1 mm gap (k 0.0204 W/m K, set
so the plate-to-block conductance is the thermal FE's 2.0 W/K; argon alone is 0.026 at 200 C, plus radiation), as-built AlSi10Mg bars (k 130), AlSi10Mg powder in argon (k 0.25).

Boundary conditions besides the top: the nozzle's and collector's footprints on the block top through their 2 mm PEEK
base plates (h 125 W/m2K) to the FE's body temperatures (46 and 79 C); the block's sides and bottom, and the plate's
underside, to the box air by a film coefficient (convection plus linearized radiation) tuned once so that the held
set point takes the FE's 108.5 W with the argon on (31.3 W plate, 77.2 W block).

Heaters: four 50 W cartridges in the heater plate (vertical, 6 x 6 x 20 mm), four in the block (horizontal, from its
end faces, at y +-35.55). The heat equation here is linear (films, fixed fluxes), so each state is solved by
superposition: one run with the laser and the boundary conditions, one per heater group at 1 W, then the heater powers
that hold the substrate's top center and the block at their set points, clamped to 0-200 W (a clamped heater lets
its part float, as ftctl's do).

Thermal growth (mechanical step, same mesh): the temperature field into *STATIC with the block's base fixed at its
standoffs (z only, with a pin and a roller), giving the plate's and block's top rise and the plate-to-bore closing.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "common"))
import params as P  # noqa: E402
from ccx_axi import run_ccx, read_frd  # noqa: E402

MAT = {
    "AL": dict(k=167.0, rho=2700.0, cp=896.0, E=68.9e9, nu=0.33, a=23.6e-6),
    "GAP": dict(k=0.0204, rho=1.0, cp=520.0, E=1e6, nu=0.0, a=0.0),   # set so plate-to-block is the FE's 2.0 W/K
    "BAR": dict(k=130.0, rho=2670.0, cp=900.0, E=70e9, nu=0.33, a=21e-6),
    "POW": dict(k=0.25, rho=1470.0, cp=900.0, E=1e6, nu=0.0, a=0.0),
}
BARS = ((-52.0, 52.0, -22.5, -9.5), (-52.0, 52.0, -6.5, 6.5), (-52.0, 52.0, 9.5, 22.5))
PH = ((-36.0, -12.0), (36.0, -12.0), (-36.0, 13.0), (36.0, 13.0))     # heater plate cartridges (T3 hp_heaters)
NOZ_Y, COL_Y = (-45.5, -32.5), (32.5, 45.5)                              # PEEK footprints on the block top (y)
T_NOZ, T_COL = 46.0, 79.0


def _lines(breaks, h):
    breaks = sorted(set(round(b, 4) for b in breaks))
    out = [breaks[0]]
    for a, b in zip(breaks[:-1], breaks[1:]):
        n = max(1, int(math.ceil((b - a) / h - 1e-9)))
        out += list(np.linspace(a, b, n + 1)[1:])
    return np.array(out)


class Bed:
    def __init__(self, h_built=0.0, hx=4.0, hz=2.0, half=False):
        self.hb = h_built
        self.half = half          # half=True: x >= 0 only (the gas model's symmetry plane x = 0; adiabatic there)
        pz = -h_built
        xb = [-68, -56.1, -56, -52, -40, -38, -36 - 3, -36 + 3, -20, 0, 20, 36 - 3, 36 + 3, 38, 40, 52, 56, 56.1, 68,
              -48, 48]
        yb = [-45.5, -38.55, -32.55, -32.5, -25.6, -25.5, -22.5, -15, -12 - 3, -12 + 3, -9.5, -6.5, 0, 6.5, 9.5,
              13 - 3, 13 + 3, 22.5, 25.5, 25.6, 32.5, 32.55, 38.55, 45.5]
        zb = [-40, -23, -17, 0, pz, pz - 6, pz - 8, pz - 28, pz - 30]
        zb = [z for z in zb if z >= -40.0001] + [-40]
        if half:
            xb = [x for x in xb if x >= 0] + [0.0]
        self.X = _lines(xb, hx)
        self.Y = _lines(yb, hx)
        self.Z = _lines(zb, hz)
        self.pz = pz

    def material(self, x, y, z):
        pz = self.pz
        in_bore = abs(x) < 56.1 and abs(y) < 25.6
        in_plate = abs(x) < 56 and abs(y) < 25.5
        if not in_bore:
            return "AL" if -40 < z < 0 else None
        if pz - 30 < z < pz:
            return "AL" if in_plate else "GAP"
        if pz < z < 0:
            for x0, x1, y0, y1 in BARS:
                if x0 < x < x1 and y0 < y < y1:
                    return "BAR"
            return "POW"
        return None   # under the plate in the bore: gas, not meshed

    def build(self):
        X, Y, Z = self.X, self.Y, self.Z
        nx, ny, nz = len(X), len(Y), len(Z)
        nid = lambda i, j, k: 1 + i + nx * (j + ny * k)
        elems, emat, used = {}, {}, set()
        e = 0
        for k in range(nz - 1):
            zc = 0.5 * (Z[k] + Z[k + 1])
            for j in range(ny - 1):
                yc = 0.5 * (Y[j] + Y[j + 1])
                for i in range(nx - 1):
                    xc = 0.5 * (X[i] + X[i + 1])
                    m = self.material(xc, yc, zc)
                    if m is None:
                        continue
                    e += 1
                    c = [nid(i, j, k), nid(i + 1, j, k), nid(i + 1, j + 1, k), nid(i, j + 1, k),
                         nid(i, j, k + 1), nid(i + 1, j, k + 1), nid(i + 1, j + 1, k + 1), nid(i, j + 1, k + 1)]
                    elems[e] = (c, (i, j, k))
                    emat[e] = m
                    used.update(c)
        nodes = {}
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    n = nid(i, j, k)
                    if n in used:
                        nodes[n] = (X[i] * 1e-3, Y[j] * 1e-3, Z[k] * 1e-3)
        self.nodes, self.elems, self.emat = nodes, elems, emat
        self.nid = nid
        # exterior faces: C3D8 faces S1 (z-, nodes 1234), S2 (z+, 5678), S3 (y-, 1265), S4 (x+, 2376), S5 (y+, 3487), S6 (x-, 4158)
        occ = set(ijk for _, ijk in elems.values())
        self.occ = occ
        return self

    def faces(self, which):
        """Exterior faces by direction: 'z+','z-','x+','x-','y+','y-' -> list of (elem, face_no, center_mm, area_m2)."""
        X, Y, Z = self.X, self.Y, self.Z
        d = {"z-": ((0, 0, -1), 1), "z+": ((0, 0, 1), 2), "y-": ((0, -1, 0), 3), "x+": ((1, 0, 0), 4),
             "y+": ((0, 1, 0), 5), "x-": ((-1, 0, 0), 6)}[which]
        (di, dj, dk), fno = d
        out = []
        for e, (c, (i, j, k)) in self.elems.items():
            if (i + di, j + dj, k + dk) in self.occ:
                continue
            xc = 0.5 * (X[i] + X[i + 1]); yc = 0.5 * (Y[j] + Y[j + 1]); zc = 0.5 * (Z[k] + Z[k + 1])
            dx, dy, dz = X[i + 1] - X[i], Y[j + 1] - Y[j], Z[k + 1] - Z[k]
            if di:
                xc = X[i + 1] if di > 0 else X[i]; a = dy * dz
            elif dj:
                yc = Y[j + 1] if dj > 0 else Y[j]; a = dx * dz
            else:
                zc = Z[k + 1] if dk > 0 else Z[k]; a = dx * dy
            out.append((e, fno, (xc, yc, zc), a * 1e-6))
        return out


def heater_elems(bed: Bed):
    ph, bh = [], []
    for e, (c, (i, j, k)) in bed.elems.items():
        xc = 0.5 * (bed.X[i] + bed.X[i + 1]); yc = 0.5 * (bed.Y[j] + bed.Y[j + 1]); zc = 0.5 * (bed.Z[k] + bed.Z[k + 1])
        if bed.emat[e] != "AL":
            continue
        if bed.pz - 28 < zc < bed.pz - 8 and any(abs(xc - hx) < 3 and abs(yc - hy) < 3 for hx, hy in PH):
            ph.append(e)
        if -23 < zc < -17 and abs(abs(yc) - 35.55) < 3 and 48 < abs(xc) < 68:
            bh.append(e)
    return ph, bh


def elem_volume(bed, e):
    i, j, k = bed.elems[e][1]
    return (bed.X[i + 1] - bed.X[i]) * (bed.Y[j + 1] - bed.Y[j]) * (bed.Z[k + 1] - bed.Z[k]) * 1e-9


def write_and_run(bed: Bed, wd: pathlib.Path, name: str, top: dict, side_h: float, laser_W: float,
                  heat: dict, homogeneous=False, mech=None, precice_if=None, run=True, steady_step="1.0, 1.0"):
    """top: dict with 'mode' 'film' (h, Tsink per face via callables of (x_mm, y_mm)) for the top faces.
    heat: {'plate': W, 'block': W}. homogeneous: all sink temperatures 0 K (unit heater responses)."""
    wd.mkdir(parents=True, exist_ok=True)
    job = wd / f"{name}.inp"
    TK = lambda c: (0.0 if homogeneous else c + 273.15)
    ph, bh = heater_elems(bed)
    with open(job, "w") as fh:
        fh.write("*NODE, NSET=NALL\n")
        for n, (x, y, z) in bed.nodes.items():
            fh.write(f"{n}, {x:.9g}, {y:.9g}, {z:.9g}\n")
        for m in MAT:
            ids = [e for e, mm in bed.emat.items() if mm == m]
            if not ids:
                continue
            fh.write(f"*ELEMENT, TYPE=C3D8, ELSET=E_{m}\n")
            for e in ids:
                fh.write(f"{e}, " + ", ".join(str(x) for x in bed.elems[e][0]) + "\n")
        for m, p in MAT.items():
            if not any(mm == m for mm in bed.emat.values()):
                continue
            fh.write(f"*MATERIAL, NAME={m}\n*CONDUCTIVITY\n{p['k']}\n*SPECIFIC HEAT\n{p['cp']}\n*DENSITY\n{p['rho']}\n"
                     f"*ELASTIC\n{p['E']}, {p['nu']}\n*EXPANSION, ZERO=473.15\n{p['a']}\n")
            fh.write(f"*SOLID SECTION, ELSET=E_{m}, MATERIAL={m}\n")
        fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, %g\n" % (473.15 if not homogeneous else 0.0))
        fh.write("*STEP\n*HEAT TRANSFER, STEADY STATE\n1, 1\n")
        fh.write("*DFLUX\n")
        for grp, ids in (("plate", ph), ("block", bh)):
            W = heat.get(grp, 0.0)
            if W and ids:
                vol = sum(elem_volume(bed, e) for e in ids)
                for e in ids:
                    fh.write(f"{e}, BF, {W / vol:.8g}\n")
        # laser: layer-mean absorbed power on the bars' top faces (or the plate's top over the bars' footprint)
        tops = bed.faces("z+")
        if laser_W:
            sel = []
            for e, f, (x, y, z), a in tops:
                if any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in BARS) and abs(z - 0.0) < 1e-6 or \
                   (bed.hb == 0 and any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in BARS) and abs(z) < 1e-6):
                    sel.append((e, f, a))
            atot = sum(a for _, _, a in sel)
            for e, f, a in sel:
                fh.write(f"{e}, S{f}, {laser_W / atot:.8g}\n")
        if precice_if is not None:     # the coupled interface: top faces at z = 0 with |y| <= precice_if (mm)
            iface = [(e, f) for e, f, (x, y, z), a in tops if abs(z) < 1e-6 and abs(y) <= precice_if]
            fh.write("*SURFACE, NAME=Sbed, TYPE=ELEMENT\n")
            for e, f in iface:
                fh.write(f"{e}, S{f}\n")
            nodes_if = sorted({n for e, f in iface for n in bed.elems[e][0][4:]})
            fh.write("*NSET, NSET=Nbed\n")
            for i in range(0, len(nodes_if), 10):
                fh.write(", ".join(str(n) for n in nodes_if[i:i + 10]) + "\n")
        fh.write("*FILM\n")
        for e, f, (x, y, z), a in tops:
            if precice_if is not None and abs(z) < 1e-6 and abs(y) <= precice_if:
                h, Ts = top["h"](x, y), top["T"](x, y)
                fh.write(f"{e}, F{f}NU, {Ts + 273.15:.6g}, {h:.6g}\n")    # overwritten by the adapter
                continue
            if abs(z) < 1e-6:          # powder plane: block top, powder, bars, plate (h = 0)
                if NOZ_Y[0] <= y <= NOZ_Y[1]:
                    fh.write(f"{e}, F{f}, {TK(T_NOZ):.6g}, 125\n")
                elif COL_Y[0] <= y <= COL_Y[1]:
                    fh.write(f"{e}, F{f}, {TK(T_COL):.6g}, 125\n")
                else:
                    h, Ts = top["h"](x, y), top["T"](x, y)
                    fh.write(f"{e}, F{f}, {(0.0 if homogeneous else Ts + 273.15):.6g}, {h:.6g}\n")
            else:                      # the plate's underside in the bore, and any other up-facing face
                fh.write(f"{e}, F{f}, {TK(P.BOX_AIR_C):.6g}, {side_h:.6g}\n")
        for d in ("z-", "x+", "x-", "y+", "y-"):
            for e, f, (x, y, z), a in bed.faces(d):
                if bed.half and d == "x-" and abs(x) < 1e-6:
                    continue                 # symmetry plane: adiabatic
                hh = side_h
                if d == "z-" and abs(x) < 56.1 and abs(y) < 25.6:
                    hh = UNDER_H             # the plate's underside, into the well under it (the stage, the rod)
                fh.write(f"{e}, F{f}, {TK(P.BOX_AIR_C):.6g}, {hh:.6g}\n")
        fh.write("*NODE FILE\nNT\n*END STEP\n")
    if precice_if is not None:
        txt = job.read_text().replace("*STEP\n*HEAT TRANSFER, STEADY STATE\n1, 1\n",
                                      f"*STEP, INC=2000000\n*HEAT TRANSFER, STEADY STATE\n{steady_step}\n")
        job.write_text(txt)
    if not run:
        return job
    info = run_ccx(job)
    T = read_frd(job.with_suffix(".frd"), ("NDTEMP",))["NDTEMP"][-1][1]
    return {n: v[0] for n, v in T.items()}


def probes(bed: Bed, T: dict):
    """Substrate top center, block (the side near a heater, mid-height, as a thermocouple), means."""
    def at(x, y, z):
        i = int(np.argmin(np.abs(bed.X - x))); j = int(np.argmin(np.abs(bed.Y - y))); k = int(np.argmin(np.abs(bed.Z - z)))
        n = bed.nid(i, j, k)
        return T.get(n, np.nan)
    sub = at(0.0, 0.0, bed.pz)
    blk = at(60.0, 0.0, -20.0)
    return sub, blk


def solve_state(h_built=0.0, laser_W=0.0, top=None, side_h=None, wd=None, setpoint=200.0, block_set=None,
                heater_max=200.0):
    """Steady state with the heaters holding their set points if they can. Returns temperatures and heater powers."""
    bed = Bed(h_built).build()
    wd = pathlib.Path(wd or tempfile.mkdtemp(prefix="bed_"))
    top = top or dict(h=lambda x, y: P.H_BED_FE, T=lambda x, y: P.T_BED_GAS_C)
    side_h = SIDE_H if side_h is None else side_h
    T0 = write_and_run(bed, wd, "base", top, side_h, laser_W, {})
    Gp = write_and_run(bed, wd, "unit_plate", top, side_h, 0.0, {"plate": 1.0}, homogeneous=True)
    Gb = write_and_run(bed, wd, "unit_block", top, side_h, 0.0, {"block": 1.0}, homogeneous=True)
    s0, b0 = probes(bed, T0)
    sp_, bp_ = probes(bed, Gp)
    sb_, bb_ = probes(bed, Gb)
    tgt_s = setpoint + 273.15
    tgt_b = (block_set if block_set is not None else setpoint) + 273.15
    M = np.array([[sp_, sb_], [bp_, bb_]])
    q = np.linalg.solve(M, [tgt_s - s0, tgt_b - b0])
    free = [True, True]
    for _ in range(3):
        for i in range(2):
            if q[i] < 0:
                q[i] = 0.0; free[i] = False
            elif q[i] > heater_max:
                q[i] = heater_max; free[i] = False
        if all(free):
            break
        if free[0] and not free[1]:
            q[0] = (tgt_s - s0 - sb_ * q[1]) / sp_
        elif free[1] and not free[0]:
            q[1] = (tgt_b - b0 - bp_ * q[0]) / bb_
        if all((0 <= q[i] <= heater_max) or not free[i] for i in range(2)):
            break
    q = np.clip(q, 0.0, heater_max)
    T = {n: T0[n] + q[0] * Gp[n] + q[1] * Gb[n] for n in T0}
    s, b = probes(bed, T)
    # top faces: temperatures for the gas side
    tops = [(e, f, c, a) for e, f, c, a in bed.faces("z+") if abs(c[2]) < 1e-6]
    def face_T(e):
        return float(np.mean([T[n] for n in bed.elems[e][0][4:]]))
    top_xyT = np.array([(c[0], c[1], face_T(e) - 273.15, a) for e, f, c, a in tops])
    # heat to the gas through the top (outside the PEEK footprints)
    q_gas = 0.0
    for (x, y, Tc, a) in top_xyT:
        if not (NOZ_Y[0] <= y <= NOZ_Y[1] or COL_Y[0] <= y <= COL_Y[1]):
            q_gas += top["h"](x, y) * a * (Tc - top["T"](x, y))
    plate_nodes = [n for e, m in bed.emat.items() if m == "AL" and abs(np.mean([bed.nodes[k][0] for k in bed.elems[e][0]])) < 0.056
                   and abs(np.mean([bed.nodes[k][1] for k in bed.elems[e][0]])) < 0.0255 for n in bed.elems[e][0]]
    blk_nodes = [n for e, m in bed.emat.items() if m == "AL" and not (abs(np.mean([bed.nodes[k][0] for k in bed.elems[e][0]])) < 0.0561
                 and abs(np.mean([bed.nodes[k][1] for k in bed.elems[e][0]])) < 0.0256) for n in bed.elems[e][0]]
    Tp_mean = float(np.mean([T[n] for n in set(plate_nodes)])) - 273.15
    Tb_mean = float(np.mean([T[n] for n in set(blk_nodes)])) - 273.15
    bar_top = [Tc for (x, y, Tc, a) in top_xyT if any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in BARS)]
    return dict(h_built_mm=h_built, laser_W=laser_W, q_plate_W=float(q[0]), q_block_W=float(q[1]),
                T_sub_C=s - 273.15, T_blockTC_C=b - 273.15, T_plate_mean_C=Tp_mean, T_block_mean_C=Tb_mean,
                T_bar_top_mean_C=float(np.mean(bar_top)) if bar_top else None,
                T_top_max_C=float(top_xyT[:, 2].max()), Q_gas_top_W=q_gas, n_elems=len(bed.elems)), top_xyT, (bed, T)


SIDE_H = 2.632    # W/m2K, the block's sides and bottom: tuned in calibrate() (with UNDER_H) to the FE's split
UNDER_H = 12.862  # W/m2K, the plate's underside: tuned so the held set point takes the FE's 31.3 W (plate), 77.2 W (block)


def calibrate(target=(31.3, 77.2)):
    """Tune UNDER_H (the plate's underside) and SIDE_H (the block's sides and bottom) so the held set point, with no
    laser and the FE's flat-plate correlation on top, takes the thermal FE's 31.3 W (plate) and 77.2 W (block)."""
    global SIDE_H, UNDER_H
    def f(u, sh):
        global UNDER_H
        UNDER_H = u
        r, _, _ = solve_state(0.0, 0.0, side_h=sh)
        return np.array([r["q_plate_W"], r["q_block_W"]]), r
    x = np.array([UNDER_H, SIDE_H])
    for it in range(4):
        F0, r = f(*x)
        res = F0 - np.array(target)
        print("calib", it, x.round(3), F0.round(2), flush=True)
        if np.max(np.abs(res)) < 0.2:
            break
        J = np.zeros((2, 2))
        for k in range(2):
            dx = np.zeros(2); dx[k] = 0.05 * x[k]
            J[:, k] = (f(*(x + dx))[0] - F0) / dx[k]
        x = np.maximum(x - np.linalg.solve(J, res), 0.2)
    UNDER_H, SIDE_H = float(x[0]), float(x[1])
    F0, r = f(*x)
    return (UNDER_H, SIDE_H), r


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("calibrate", "state"))
    ap.add_argument("--h", type=float, default=0.0)
    ap.add_argument("--laser", type=float, default=0.0)
    a = ap.parse_args()
    if a.what == "calibrate":
        sh, r = calibrate()
        print("under h, side h", [round(v, 3) for v in sh], json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}))
    else:
        r, _, _ = solve_state(a.h, a.laser)
        print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}))


def write_precice_solid(wd, h_built, laser_W, q_plate_W, q_block_W, side_h=None, y_if=32.5, steady_step="1.0, 1.0"):
    """The half bed (x >= 0) for ccx_preCICE: whole-bed powers in, halved here; the coupled faces are the top at z = 0
    with |y| <= y_if (the open floor between the nozzle and the collector), as surface Sbed / node set Nbed, with
    F2NU films that the adapter overwrites (Robin: the fluid's sink temperature and heat-transfer coefficient)."""
    bed = Bed(h_built, half=True).build()
    top = dict(h=lambda x, y: P.H_BED_FE, T=lambda x, y: P.T_BED_GAS_C)
    sh = SIDE_H if side_h is None else side_h
    job = write_and_run(bed, pathlib.Path(wd), "solid", top, sh, laser_W / 2.0,
                        {"plate": q_plate_W / 2.0, "block": q_block_W / 2.0}, precice_if=y_if, run=False,
                        steady_step=steady_step)
    return job, bed
