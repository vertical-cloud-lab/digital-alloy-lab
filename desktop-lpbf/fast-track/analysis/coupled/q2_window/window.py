"""Q2: the laser window and cover slide at 300 W. Temperature, thermal stress against the glass's limit, and the
focus shift from the thermal lens, with the gas side taken one way (fixed film coefficients and a 35 C box) or from
the coupled CFD (the gas temperature and film coefficient under the slide, and the bed's temperature for the
radiation the slide sees).

The stack (fast-track README FT-1T3; process/out/ft1t3-optics.md): the Edmund #29-606 window, 100 x 5 mm Corning 7980,
NIR II coat, on a 0.8 mm FKM gasket in a 120 mm ring in the door, its lower face about 147 mm and the beam 3.0 mm
across (2w) there; under it the 101.6 x 1.0 mm cover slide on its holder's ledge (opening 92 mm), lower face 130 mm
above the bed. The f-theta lens is outside the box and the heated zone (the head hangs in room air over a closed beam
tube), so it is not in this model.

Each glass is a CalculiX axisymmetric model (CAX8, *COUPLED TEMPERATURE-DISPLACEMENT, steady): absorbed laser power as
a body flux (bulk) and face fluxes (coatings, soot) with the beam's Gaussian profile (parked beam: the bound the optics
note gives) or spread evenly over the scan's footprint on that glass (the layer-mean heating while scanning); film
coefficients on its faces; gray radiation to an effective environment that includes the hot bed; the seat as a contact
conductance to the ring at the lid's temperature. The window and slide face each other across the gas pocket between
them (conduction plus radiation, by radius), iterated. The glass is free (it floats on the gasket and the ledge), so its
stress is its own temperature field's.

Thermal lens: the optical path through the glass, OPD(r) = integral of (dn/dT) dT dz + (n - 1) times the thickness
change from the FE, fitted with a parabola over the beam's 1/e2 radius (intensity-weighted), gives the lens's power;
a thin lens of power phi at distance d above the focus moves the focus up by about d^2 phi.

  python window.py run                  # one-way and coupled rows; writes out/q2/
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import tempfile
from dataclasses import dataclass, field, asdict, replace

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "common"))
import params as P  # noqa: E402
from ccx_axi import AxiMesh, Block, run_ccx, read_frd, write_set, WEDGE  # noqa: E402

OUT = HERE.parent / "out" / "q2"
SIGMA = 5.670e-8
FS = dict(k=1.38, rho=2201.0, cp=741.0, E=72.7e9, nu=0.16, alpha=0.52e-6, n=1.4496, dndT=9.0e-6, eps=0.90)
# Corning 7980 HPFS: k, rho, cp, E, nu, CTE (5-35 C) from Corning's data sheet; n at 1070 nm (Malitson, as the
# optics note); dn/dT near 1 um at room temperature about 9e-6/K (Leviton & Frey 2006); emissivity in the thermal IR.
GLASS_LIMIT_MPA = 6.9   # 1000 psi: the usual long-term tensile design stress for optical glass (Yoder, Mounting
                        # Optics in Optical Instruments); fused silica's intrinsic strength is far higher


@dataclass
class Glass:
    name: str
    R: float          # m, outer radius
    t: float          # m, thickness
    z_low: float      # m, lower face above the bed
    w_beam: float     # m, 1/e2 radius at this glass
    seat_r: tuple     # (r0, r1) m: annulus seated on the ring / ledge
    seat_face: int    # 1 = lower face seated (slide on its ledge), 3 = upper face (window clamped from below? see notes)
    h_seat: float     # W/m2K contact conductance at the seat
    scan_R: float     # m, radius of a disc with the scan footprint's area on this glass


WINDOW = Glass("window", 0.050, 0.005, 0.147, 1.5e-3, (0.046, 0.050), 1, 250.0, 0.021)
SLIDE = Glass("slide", 0.0508, 0.0010, 0.130, 1.28e-3, (0.046, 0.0508), 1, 300.0, 0.024)
# window seat: 0.8 mm FKM gasket (k ~0.2 W/m K): 0.2 / 0.8e-3 = 250 W/m2K; slide on its holder's ledge (light
# glass-on-aluminum contact, estimate 300 W/m2K); footprint radii from the scan field (blanks 104 x 45 mm) scaled by
# (1 - k h / F) at k 0.58-0.86 (optics note's chief-ray rule): about 60 x 26 mm on the window, 65 x 28 mm on the slide.


@dataclass
class Load:
    label: str
    P_W: float = 300.0                  # laser power reaching the glass
    bulk_ppm_cm: float = 20.0           # Corning 7980 bulk at 1070 nm (optics note)
    face_low: float = 200e-6            # absorbed fraction at the lower face (coat, soot)
    face_up: float = 200e-6             # absorbed fraction at the upper face
    parked: bool = False                # Gaussian at the axis (bound) or the scan's footprint (layer mean)
    duty: float = 33.9 / 39.5           # laser-on share of a layer with no dwell (300 W set)


@dataclass
class GasSide:
    label: str
    T_gas_C: float = 35.0               # gas under the slide
    h_low: float = 4.0                  # W/m2K on the slide's lower face
    T_lid_C: float = 40.0               # door and ring
    T_tube_C: float = 25.0              # beam tube over the window (room air)
    h_tube: float = 4.0                 # window's upper face, natural convection in the closed tube
    T_bed_C: float = 200.0              # bed seen by the slide (radiation)
    eps_bed: float = 0.35               # plate, bars and powder (estimate)
    F_bed: float = 0.107                # view factor slide -> plate area (112 x 51 mm at 130 mm)
    T_walls_C: float = 40.0             # the rest of what the slide sees


def mesh_glass(g: Glass, nr=70, nz=8):
    m = AxiMesh()
    # fine near the axis (beam), coarser to the rim; a break at the seat
    r_beam = 4 * g.w_beam
    m.add(Block("core", "FS", 0.0, r_beam, 0.0, g.t, 24, nz))
    m.add(Block("mid", "FS", r_beam, g.seat_r[0], 0.0, g.t, nr - 34, nz, rgrade=8.0))
    m.add(Block("rim", "FS", g.seat_r[0], g.R, 0.0, g.t, 10, nz))
    return m


def intensity(r, ld: Load, g: Glass):
    """Absorbable intensity (W/m2) at radius r, time-averaged."""
    if ld.parked:
        w = g.w_beam
        return 2 * ld.P_W / (math.pi * w ** 2) * np.exp(-2 * r ** 2 / w ** 2)
    Rs = g.scan_R
    I0 = ld.P_W * ld.duty / (math.pi * Rs ** 2)
    # top hat over the footprint, edges softened over the beam's width
    return I0 * 0.5 * (1 - np.tanh((r - Rs) / (2 * g.w_beam)))


def solve_glass(g: Glass, ld: Load, gs: GasSide, other_face_T=None, workdir=None, upper_is_pocket=None):
    """One CalculiX run. other_face_T: callable r -> K across the pocket (the other glass's facing surface)."""
    m = mesh_glass(g)
    wd = pathlib.Path(workdir or tempfile.mkdtemp(prefix=f"ccx_{g.name}_"))
    wd.mkdir(parents=True, exist_ok=True)
    job = wd / f"{g.name}.inp"
    TK = lambda c: c + 273.15
    low = m.boundary_faces(lambda r, z: abs(z) < 1e-12)
    up = m.boundary_faces(lambda r, z: abs(z - g.t) < 1e-12)
    rim = m.boundary_faces(lambda r, z: abs(r - g.R) < 1e-12)
    axis = m.nodes_where(lambda r, z: r < 1e-12)
    pin = [n for n in axis if abs(m.nodes[n][1]) < 1e-12]
    # bulk absorption coefficient (1/m): ppm/cm -> 1/m
    a_bulk = ld.bulk_ppm_cm * 1e-6 / 1e-2
    with open(job, "w") as fh:
        m.write_mesh(fh)
        write_set(fh, "N", "NAXIS", axis)
        fh.write("*MATERIAL, NAME=FS\n*CONDUCTIVITY\n%g\n*SPECIFIC HEAT\n%g\n*DENSITY\n%g\n*ELASTIC\n%g, %g\n*EXPANSION, ZERO=293.15\n%g\n"
                 % (FS["k"], FS["cp"], FS["rho"], FS["E"], FS["nu"], FS["alpha"]))
        fh.write("*SOLID SECTION, ELSET=EALL, MATERIAL=FS\n")
        fh.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=0, STEFAN BOLTZMANN=5.670E-8\n")
        fh.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 313.15\n")
        fh.write("*STEP\n*COUPLED TEMPERATURE-DISPLACEMENT, STEADY STATE\n1, 1\n")
        fh.write("*BOUNDARY\nNAXIS, 1, 1, 0\n%d, 2, 2, 0\n" % pin[0])
        # body flux (bulk absorption)
        fh.write("*DFLUX\n")
        for e in m.elems:
            r, z = m.centroid(e)
            q = a_bulk * float(intensity(np.array(r), ld, g))
            if q > 1e-3:
                fh.write(f"{e}, BF, {q:.6g}\n")
        # face absorption (coatings, soot): enters the glass at that face
        for faces, frac in ((low, ld.face_low), (up, ld.face_up)):
            for e, f in faces:
                r, z = m.face_center(e, f)
                q = frac * float(intensity(np.array(r), ld, g))
                if q > 1e-6:
                    fh.write(f"{e}, S{f}, {q:.6g}\n")
        # films and radiation
        fh.write("*FILM\n")
        if g.name == "slide":
            for e, f in low:   # chamber side
                r, _ = m.face_center(e, f)
                if r < g.seat_r[0]:
                    fh.write(f"{e}, F{f}, {TK(gs.T_gas_C):.6g}, {gs.h_low:.6g}\n")
            for e, f in up:    # pocket to the window: argon conduction across ~16 mm (natural convection is weak)
                r, _ = m.face_center(e, f)
                Ts = other_face_T(r) if other_face_T else TK(gs.T_lid_C)
                fh.write(f"{e}, F{f}, {Ts:.6g}, {0.018 / 0.016 + 1.0:.6g}\n")
        else:
            for e, f in up:    # beam tube
                fh.write(f"{e}, F{f}, {TK(gs.T_tube_C):.6g}, {gs.h_tube:.6g}\n")
            for e, f in low:   # pocket to the slide
                r, _ = m.face_center(e, f)
                if r < g.seat_r[0]:
                    Ts = other_face_T(r) if other_face_T else TK(gs.T_gas_C)
                    fh.write(f"{e}, F{f}, {Ts:.6g}, {0.018 / 0.016 + 1.0:.6g}\n")
        # seat: contact conductance to the ring / holder at the lid's temperature
        seat = low if g.seat_face == 1 else up
        for e, f in seat:
            r, _ = m.face_center(e, f)
            if g.seat_r[0] <= r <= g.seat_r[1]:
                fh.write(f"{e}, F{f}, {TK(gs.T_lid_C):.6g}, {g.h_seat:.6g}\n")
        for e, f in rim:
            fh.write(f"{e}, F{f}, {TK(gs.T_lid_C):.6g}, 5.0\n")
        # radiation (gray, eps 0.9): the slide's lower face sees the bed and the walls; the pocket faces see each
        # other (radiation to the other glass's local temperature); the window's top sees the tube
        fh.write("*RADIATE\n")
        if g.name == "slide":
            Teff = ((gs.F_bed * gs.eps_bed * TK(gs.T_bed_C) ** 4 + (1 - gs.F_bed * gs.eps_bed) * TK(gs.T_walls_C) ** 4)) ** 0.25
            for e, f in low:
                r, _ = m.face_center(e, f)
                if r < g.seat_r[0]:
                    fh.write(f"{e}, R{f}, {Teff:.6g}, {FS['eps']}\n")
            for e, f in up:
                r, _ = m.face_center(e, f)
                Ts = other_face_T(r) if other_face_T else TK(gs.T_lid_C)
                fh.write(f"{e}, R{f}, {Ts:.6g}, {0.82}\n")   # two gray faces at 0.9: 1/(1/0.9+1/0.9-1)
        else:
            for e, f in up:
                fh.write(f"{e}, R{f}, {TK(gs.T_tube_C):.6g}, {FS['eps']}\n")
            for e, f in low:
                r, _ = m.face_center(e, f)
                if r < g.seat_r[0]:
                    Ts = other_face_T(r) if other_face_T else TK(gs.T_gas_C)
                    fh.write(f"{e}, R{f}, {Ts:.6g}, {0.82}\n")
        fh.write("*NODE FILE\nNT, U\n*EL FILE\nS\n*END STEP\n")
    info = run_ccx(job)
    res = read_frd(job.with_suffix(".frd"), ("NDTEMP", "DISP", "STRESS"))
    T = res["NDTEMP"][-1][1]
    U = res["DISP"][-1][1]
    S = res["STRESS"][-1][1]
    nodes = np.array(list(m.nodes.keys()))
    rz = np.array([m.nodes[n] for n in nodes])
    Tn = np.array([T[n][0] for n in nodes])
    Uz = np.array([U[n][1] for n in nodes])
    Sn = np.array([S[n][:4] for n in nodes])   # SXX (rr), SYY (zz), SZZ (hoop), SXY (rz)
    # principal: hoop, and the in-plane pair from rr, zz, rz
    a, b, c = Sn[:, 0], Sn[:, 1], Sn[:, 3]
    p1 = 0.5 * (a + b) + np.sqrt((0.5 * (a - b)) ** 2 + c ** 2)
    smax = np.maximum(p1, Sn[:, 2])
    # optical path vs r: integrate dn/dT (T - Tref) along z at each node column, plus (n - 1) * thickness change
    rs = np.unique(np.round(rz[:, 0], 9))
    opd = []
    for r in rs:
        sel = np.abs(rz[:, 0] - r) < 1e-9
        zz, tt, uz = rz[sel, 1], Tn[sel], Uz[sel]
        o = np.argsort(zz)
        zz, tt, uz = zz[o], tt[o], uz[o]
        opd.append(FS["dndT"] * np.trapezoid(tt - 293.15, zz) + (FS["n"] - 1) * (uz[-1] - uz[0]))
    opd = np.array(opd)
    w = g.w_beam
    sel = rs <= w
    wt = np.exp(-2 * rs[sel] ** 2 / w ** 2)
    X = np.vstack([np.ones(sel.sum()), rs[sel] ** 2]).T
    coef = np.linalg.lstsq(X * wt[:, None], opd[sel] * wt, rcond=None)[0]
    phi = -2 * coef[1]                     # OPD = a0 - r^2 / (2 f): phi = 1/f
    d = g.z_low + g.t / 2                  # glass to the focus on the bed
    dz = d ** 2 * phi
    # the scanned footprint's edge (largest local curvature) for the layer-mean case
    phi_edge = None
    if not ld.parked:
        k = np.argmin(np.abs(rs - g.scan_R))
        win = (rs > rs[k] - w) & (rs < rs[k] + w)
        X2 = np.vstack([np.ones(win.sum()), rs[win] - rs[k], (rs[win] - rs[k]) ** 2]).T
        c2 = np.linalg.lstsq(X2, opd[win], rcond=None)[0]
        phi_edge = -2 * c2[2]
    Tface_low = lambda r_: float(np.interp(r_, rs, [Tn[(np.abs(rz[:, 0] - r) < 1e-9) & (np.abs(rz[:, 1]) < 1e-12)][0] for r in rs]))
    Tface_up = lambda r_: float(np.interp(r_, rs, [Tn[(np.abs(rz[:, 0] - r) < 1e-9) & (np.abs(rz[:, 1] - g.t) < 1e-12)][0] for r in rs]))
    absorbed = ld.P_W * (ld.duty if not ld.parked else 1.0) * (a_bulk * g.t + ld.face_low + ld.face_up)
    seat_sel = (rz[:, 0] >= g.seat_r[0] - 1e-9)
    T_seat = float(Tn[seat_sel].mean()) - 273.15
    return dict(glass=g.name, load=ld.label, gas=gs.label, T_max_C=round(float(Tn.max()) - 273.15, 2),
                T_seat_C=round(T_seat, 2), T_mean_C=round(float(Tn.mean()) - 273.15, 2),
                T_min_C=round(float(Tn.min()) - 273.15, 2), dT_center_rim_K=round(float(Tn.max() - Tn[np.argmax(rz[:, 0])]), 2),
                sigma_max_MPa=round(float(smax.max()) / 1e6, 3), sigma_limit_MPa=GLASS_LIMIT_MPA,
                absorbed_laser_W=round(absorbed, 4), phi_per_m=float(phi), focus_shift_mm=round(dz * 1e3, 4),
                focus_shift_xzR=round(dz / P.Z_R, 4),
                focus_shift_edge_mm=(round(d ** 2 * phi_edge * 1e3, 4) if phi_edge is not None else None),
                ccx_s=info["seconds"]), Tface_low, Tface_up, dict(r=rs.tolist(), opd=opd.tolist())


def solve_stack(ld_win: Load, ld_slide: Load, gs: GasSide, iters=4):
    """Window and slide, iterated across the pocket between them."""
    Ts_up = None
    Tw_low = None
    for _ in range(iters):
        rs_, Tsl_low, Tsl_up, prof_s = solve_glass(SLIDE, ld_slide, gs, other_face_T=Tw_low)
        rw_, Tw_low, Tw_up, prof_w = solve_glass(WINDOW, ld_win, gs, other_face_T=Tsl_up)
    return rw_, rs_, prof_w, prof_s


def gas_cases(coupled: dict | None = None):
    """One-way: the box gas at 35 C with natural convection under the slide and the bed at 200 C (FE set point).
    Coupled: from the heated CFD (under the slide, with the cross-flow on and at the 5 L/min hold), and the bed at
    Q1's coupled plateau temperature."""
    rows = [(GasSide("one-way: 35 C box, h 4 W/m2K, bed 200 C"), 1.0)]
    if coupled:
        for k, v in coupled.items():
            rows.append((GasSide(k, T_gas_C=v["T_gas_C"], h_low=v["h_low"], T_lid_C=v.get("T_lid_C", 40.0),
                                 T_bed_C=v.get("T_bed_C", 200.0), T_walls_C=v.get("T_walls_C", 40.0)),
                         float(v.get("duty_scale", 1.0))))
    rows.append((GasSide("slide purge (design option): 25 C argon across the slide, h 12 W/m2K", T_gas_C=25.0, h_low=12.0), 1.0))
    return rows


LOADS = [
    # (window load, slide load)
    (Load("clean: window NIR II 200 ppm a face, slide V-coat 200 ppm a face (scanning)"),
     Load("clean", bulk_ppm_cm=20.0)),
    (Load("bound: 0.1 % a face (scanning)", face_low=1e-3, face_up=1e-3),
     Load("bound", face_low=1e-3, face_up=1e-3)),
    (Load("window clean, slide sooted 1 % (scanning)"),
     Load("soot1", face_low=0.01)),
    (Load("window clean, slide sooted 2 % (scanning)"),
     Load("soot2", face_low=0.02)),
    (Load("parked beam, clean (bound)", parked=True),
     Load("parked clean", parked=True)),
]


def run(coupled=None):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for gs, sc in gas_cases(coupled):
        for lw, ls in LOADS:
            if sc != 1.0 and not lw.parked:      # ftctl's dwell: the same layer's light over a longer cycle
                lw, ls = replace(lw, duty=lw.duty * sc), replace(ls, duty=ls.duty * sc)
            rw, rsl, pw, ps = solve_stack(lw, ls, gs)
            rows.append(dict(case=lw.label, gas=gs.label, duty=lw.duty, window=rw, slide=rsl))
            print(f"{gs.label[:28]:28s} | {lw.label[:44]:44s} | win {rw['T_max_C']:6.1f} C {rw['sigma_max_MPa']:6.3f} MPa "
                  f"dz {rw['focus_shift_mm']:7.4f} | slide {rsl['T_max_C']:6.1f} C {rsl['sigma_max_MPa']:6.3f} MPa dz {rsl['focus_shift_mm']:7.4f}"
                  f" edge {rsl['focus_shift_edge_mm']}")
    (OUT / "window.json").write_text(json.dumps(dict(rows=rows, FS=FS, glass_limit_MPa=GLASS_LIMIT_MPA,
                                                     window=asdict(WINDOW), slide=asdict(SLIDE)), indent=1))
    return rows


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("run",))
    ap.add_argument("--coupled", help="JSON of the coupled gas states under the slide")
    a = ap.parse_args()
    cp = json.loads(pathlib.Path(a.coupled).read_text()) if a.coupled else None
    run(cp)
