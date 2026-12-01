"""Linear-static FEA of the printed thrust structure with gmsh + CalculiX (C3D10), for three AM alloys.

    python analysis/fea_thrust_structure.py     # writes out/fea_thrust_structure.json, img/fea_thrust_structure.png

Geometry: the cached CAD part (out/cache/thrust_structure.brep). Load: vacuum thrust (the most the engine can
push) as a uniform pressure on the inner ring's seat, the face the injector shoulder bears on. Support: the
outer ring's surface that sits against the airframe tubes, fixed (bolted, sleeved joint idealised as rigid).
Margins: MS = allowable / (FS x stress) - 1 with FS 1.25 on yield and 1.5 on ultimate.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import gmsh
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

ALLOYS = {                  # first one is the design choice and the one rendered
    "AlSi10Mg (LPBF)": dict(E=70.0e3, nu=0.33),
    "Scalmalloy (LPBF)": dict(E=70.0e3, nu=0.33),
    "Ti-6Al-4V (LPBF+HIP)": dict(E=113.8e3, nu=0.342),
}
FS_Y, FS_U = 1.25, 1.5


def mesh(brep, size=3.0):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("ts")
    gmsh.model.occ.importShapes(str(brep))
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", size)
    gmsh.option.setNumber("Mesh.MeshSizeMin", size / 3)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.setOrder(2)
    tags, coords, _ = gmsh.model.mesh.getNodes()
    xyz = coords.reshape(-1, 3)
    et, en = gmsh.model.mesh.getElementsByType(11)
    conn = en.reshape(-1, 10)
    gmsh.finalize()
    idx = {int(t): i for i, t in enumerate(tags)}
    conn = np.vectorize(idx.get)(conn)
    conn = conn[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]          # gmsh tet10 -> Abaqus/CalculiX C3D10
    used = np.unique(conn)
    remap = -np.ones(len(xyz), int)
    remap[used] = np.arange(len(used))
    return xyz[used], remap[conn]


FACES = [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]        # C3D10 faces 1-4 (corner nodes)


def solve(xyz, conn, E, nu, F, st):
    r = np.hypot(xyz[:, 0], xyz[:, 1])
    z = xyz[:, 2]
    z_seat = st["Z_IF"] + st["inj_low_h"]
    fixed = np.where(r >= st["R_in"] - 0.05)[0]
    on_seat = (np.abs(z - z_seat) < 1e-3) & (r < st["ring_r1"] + 0.1)
    loads, area = [], 0.0
    for e, el in enumerate(conn):
        for fi, f in enumerate(FACES):
            nodes = el[list(f)]
            if on_seat[nodes].all():
                a = 0.5 * np.linalg.norm(np.cross(xyz[nodes[1]] - xyz[nodes[0]], xyz[nodes[2]] - xyz[nodes[0]]))
                loads.append((e + 1, fi + 1))
                area += a
    p = F / area
    with tempfile.TemporaryDirectory() as td:
        inp = Path(td) / "ts.inp"
        L = ["*NODE"] + [f"{i + 1}, {x:.6f}, {y:.6f}, {zz:.6f}" for i, (x, y, zz) in enumerate(xyz)]
        L += ["*ELEMENT, TYPE=C3D10, ELSET=EALL"] + [f"{e + 1}, " + ", ".join(str(n + 1) for n in el)
                                                    for e, el in enumerate(conn)]
        L += ["*NSET, NSET=FIX"] + [", ".join(str(n + 1) for n in fixed[i:i + 12]) for i in range(0, len(fixed), 12)]
        L += ["*MATERIAL, NAME=M", "*ELASTIC", f"{E}, {nu}", "*SOLID SECTION, ELSET=EALL, MATERIAL=M",
              "*STEP", "*STATIC", "*BOUNDARY", "FIX, 1, 3, 0.0", "*DLOAD"]
        L += [f"{e}, P{fi}, {p:.6f}" for e, fi in loads]
        L += ["*NODE PRINT, NSET=NALL", "U", "*EL PRINT, ELSET=EALL", "S", "*END STEP"]
        L.insert(0, "*HEADING")
        L.insert(1, "thrust structure")
        txt = "\n".join(L).replace("*NODE PRINT, NSET=NALL", "*NSET, NSET=NALL, GENERATE\n1, %d, 1\n*NODE PRINT, "
                                                              "NSET=NALL" % len(xyz))
        inp.write_text(txt)
        subprocess.run(["ccx", "-i", "ts"], cwd=td, check=True, capture_output=True)
        dat = (Path(td) / "ts.dat").read_text().splitlines()
    U, S = [], {}
    mode = None
    for line in dat:
        if "displacements" in line:
            mode = "u"
            continue
        if "stresses" in line:
            mode = "s"
            continue
        parts = line.split()
        if not parts:
            continue
        try:
            vals = [float(v) for v in parts]
        except ValueError:
            continue
        if mode == "u" and len(vals) == 4:
            U.append(vals[1:])
        elif mode == "s" and len(vals) == 8:
            sx, sy, sz, sxy, sxz, syz = vals[2:]
            vm = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (sxy ** 2 + sxz ** 2 + syz ** 2))
            S.setdefault(int(vals[0]), []).append(vm)
    U = np.array(U)
    vm_el = np.array([np.mean(S[e + 1]) for e in range(len(conn))])
    vm_max_ip = max(max(v) for v in S.values())
    return dict(seat_area_mm2=area, pressure_MPa=p, max_disp_mm=float(np.linalg.norm(U, axis=1).max()),
                axial_disp_seat_mm=float(U[on_seat, 2].mean()), vm_max_MPa=float(vm_max_ip),
                vm_p99_MPa=float(np.percentile(vm_el, 99.5)), n_nodes=len(xyz), n_elems=len(conn)), vm_el


def main():
    st = json.loads((P.OUT / "mass_properties.json").read_text())["stations_mm"]
    E = P.engine_result()
    fl = json.loads((P.OUT / "flight.json").read_text())["summary"] if (P.OUT / "flight.json").exists() else {}
    F = E["delivered"]["thrust_vac"]
    xyz, conn = mesh(P.OUT / "cache" / "thrust_structure.brep")
    meta = {m["key"]: m for m in json.loads((P.OUT / "parts.json").read_text())}
    vol_cm3 = meta["thrust_structure"]["volume_cm3"]
    res, vm_0 = {}, None
    for name, a in ALLOYS.items():
        r, vm = solve(xyz, conn, a["E"], a["nu"], F, st)
        m = P.MATERIALS[name]
        r["mass_kg"] = vol_cm3 * 1e-6 * m["rho"]
        r["MS_yield"] = m["sy"] / 1e6 / (FS_Y * r["vm_max_MPa"]) - 1
        r["MS_ultimate"] = m["su"] / 1e6 / (FS_U * r["vm_max_MPa"]) - 1
        res[name] = r
        if vm_0 is None:
            vm_0 = vm
        print(name, {k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
    out = dict(load_N=F, load_case="vacuum thrust on the injector seat; outer ring fixed", FS_yield=FS_Y,
               FS_ultimate=FS_U, results=res, flight_max_accel_power_on_g=fl.get("max_accel_power_on_g"))
    (P.OUT / "fea_thrust_structure.json").write_text(json.dumps(out, indent=1))

    import pyvista as pv
    pv.OFF_SCREEN = True
    cells = np.hstack([np.full((len(conn), 1), 10), conn]).ravel()
    grid = pv.UnstructuredGrid(cells, np.full(len(conn), pv.CellType.QUADRATIC_TETRA, np.uint8), xyz)
    grid.cell_data["von Mises (MPa)"] = vm_0
    pl = pv.Plotter(off_screen=True, window_size=(1100, 850))
    pl.set_background("white")
    surf = grid.linear_copy().extract_surface().cell_data_to_point_data()   # cell scalars do not draw off-screen here
    pl.add_mesh(surf, scalars="von Mises (MPa)", cmap="viridis", clim=(0, float(np.percentile(vm_0, 99.7))),
                scalar_bar_args=dict(title="von Mises (MPa)", color="black", vertical=True,
                                     position_x=0.86, position_y=0.15, height=0.7))
    pl.view_vector((0.75, -0.9, -0.55), viewup=(0, 0, 1))
    pl.reset_camera()
    pl.camera.zoom(1.25)
    r = res["AlSi10Mg (LPBF)"]
    pl.add_text(f"Thrust structure, AlSi10Mg LPBF, seen from below: {F / 1e3:.2f} kN vacuum thrust on the seat; colour scale clipped at the 99.7th percentile\n"
                f"max von Mises {r['vm_max_MPa']:.0f} MPa, MS(yield, FS 1.25) {r['MS_yield']:+.1f}, "
                f"deflection {r['max_disp_mm']:.3f} mm", position="upper_left", font_size=11, color="black")
    pl.screenshot(str(P.IMG / "fea_thrust_structure.png"))
    pl.close()


if __name__ == "__main__":
    main()
