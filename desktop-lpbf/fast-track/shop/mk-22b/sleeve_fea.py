#!/usr/bin/env python3
"""MK-22b's sawn sleeve under its clamp collar: a linear CalculiX model of one quarter, to set the collar screws' torque.

    python3 sleeve_fea.py            # writes fea.json beside this file (work files go to /tmp/mk22b-fea)

Needs gmsh (pip install gmsh; on a bare Ubuntu runner also apt install libglu1-mesa) and CalculiX (apt install
calculix-ccx). Linear and elastic, no contact: the collimator is not in the model. What it answers:

  * how hard the collar has to squeeze each finger to close the bore's clearance onto the barrel;
  * whether the finger closes evenly along the collar's 15 mm, or tips in at the top first;
  * the stress in the finger and its root while doing it.

The model. Part frame as mk22b.py: z 0 = the face on the input plate, the sleeve up, the saw cut in the plane y = 0
from the open end down to z = SAW_Z0 (2 mm above the flange). The cut makes two fingers, the +y one and the -y one; by
symmetry (x -> -x, and y -> -y with the load) one quarter, x >= 0 and y >= 0, stands for the whole piece. The flange is
drawn as a plain 42 x 42 x 8 quarter block (its corner radius and the M4 holes do nothing to the fingers), fixed on
its plate face. The collar's half ring (steel, 11 mm of radial wall against the finger's 2.7 to 4.7 mm of aluminum) is
taken as rigid: the finger's outer face over the collar's band is tied to one rigid body that may move in y, move
along z and rock about x, which is what a collar half held by two screws does. Nothing holds the collar along the
sleeve: it has no shoulder, and its two halves rise together, so the screws carry nothing in z. (The first version,
Dec 29, also held the band's z. That restraint carried 1.4 kN of made-up axial force per kN of squeeze and made the
finger look about twice as stiff as it is. The independent check of the redraw caught it.)

Case A, the collar's push: a force on the rigid body along -y, free to rock. It gives the finger's stiffness and the
tilt of its band (how much more the top closes than the bottom).
Case B, the finger fully closed: the band moved in -y by the radial clearance, held square (no rocking). The reaction
force and moment give the squeeze at which the finger's inner crown lies on the barrel over the whole band; the barrel
has to supply the moment, so it presses harder near the top: the collar's squeeze for full-length contact is
F_B + |M_B| / (band/2).
"""
import json
import math
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WORK = pathlib.Path("/tmp/mk22b-fea")

# the piece (must match mk22b.py)
FLANGE_HALF, FLANGE_T = 42.0, 8.0
SLEEVE_R, HEIGHT = 17.5, 36.0
LIP, BEAM_R = 3.0, 9.0
SAW_W, SAW_Z0 = 1.5, 10.0
BAND = (21.0, 36.0)                       # the collar's 15 mm, flush with the sleeve's open end
BORE_OVER, BORE_TOL = 0.03, 0.02          # bore = barrel + 0.03, +0.02/0 (mk22b.py must say the same)
E_AL, NU_AL = 68900.0, 0.33               # 6061-T6, MPa
YIELD_AL = 276.0
BODY_LIMIT = 140.0                        # MPa in the finger's body: half of yield, the most the torque may give
# holding: the fiber cable snagged with 50 N along the collimator, friction 0.15 (anodized barrel in bare 6061),
# safety factor 2, shared by the two fingers' contact with the barrel
PULL, MU, SAFETY = 50.0, 0.15, 2.0
K_NUT, SCREW_D = 0.20, 6.0                # torque = K d F, black-oxide M6 as supplied, dry
K_OILED = 0.15                            # black-oxide screws often come lightly oiled: up to a third more tension
H_FINE, H_COARSE = 0.9, 3.0               # mesh sizes, mm


def mesh(bore_r):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("q")
    occ = gmsh.model.occ
    fl = occ.addBox(0, 0, 0, FLANGE_HALF, FLANGE_HALF, FLANGE_T)
    s1 = occ.addCylinder(0, 0, FLANGE_T, 0, 0, BAND[0] - FLANGE_T, SLEEVE_R)
    s2 = occ.addCylinder(0, 0, BAND[0], 0, 0, HEIGHT - BAND[0], SLEEVE_R)
    body, _ = occ.fuse([(3, fl)], [(3, s1), (3, s2)], removeObject=True, removeTool=True)
    bore = occ.addCylinder(0, 0, LIP, 0, 0, HEIGHT, bore_r)
    beam = occ.addCylinder(0, 0, -1, 0, 0, LIP + 2, BEAM_R)
    kerf = occ.addBox(-30, -SAW_W / 2, SAW_Z0, 60, SAW_W, HEIGHT)
    body, _ = occ.cut(body, [(3, bore), (3, beam), (3, kerf)])
    quad = occ.addBox(0, 0, -1, 60, 60, HEIGHT + 2)
    body, _ = occ.intersect(body, [(3, quad)])
    # split the outer cylinder at the band's lower edge so the band is its own face
    cutter = occ.addBox(-1, -1, BAND[0], 60, 60, HEIGHT)
    pieces, pmap = occ.fragment(body, [(3, cutter)])
    occ.synchronize()
    mine = set(pmap[0])                                    # pieces that came from the body
    occ.remove([dt for dt in pmap[1] if dt not in mine], recursive=True)
    occ.removeAllDuplicates()
    occ.synchronize()
    # mesh size: fine in the sleeve, coarse out in the flange
    f = gmsh.model.mesh.field
    d = f.add("MathEval")
    f.setString(d, "F", "%g + (%g - %g) * Min(1, Max(0, (Sqrt(x*x + y*y) - %g) / 12))"
                % (H_FINE, H_COARSE, H_FINE, SLEEVE_R + 1.0))
    f.setAsBackgroundMesh(d)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 0)
    gmsh.model.mesh.generate(3)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    xyz = xyz.reshape(-1, 3)
    etypes, etags, enodes = gmsh.model.mesh.getElements(3)
    els = []
    for t, et, en in zip(etypes, etags, enodes):
        if t != 11:
            sys.exit("unexpected element type %d" % t)
        els.append(en.reshape(-1, 10))
    els = np.vstack(els)
    vol = sum(occ.getMass(3, t) for _, t in gmsh.model.getEntities(3))
    gmsh.finalize()
    used = np.unique(els)
    idx = {int(t): i for i, t in enumerate(tags)}
    pts = {int(t): xyz[idx[int(t)]] for t in used}
    els = els[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]           # gmsh tet10 -> CalculiX C3D10 (edges 1-3 and 2-3 swap)
    return pts, els, vol


def run_case(name, bore_r, pts, els, case, value):
    WORK.mkdir(parents=True, exist_ok=True)
    tol = 1e-4
    ids = np.array(sorted(pts))
    P = np.array([pts[i] for i in ids])
    r = np.hypot(P[:, 0], P[:, 1])
    band = ids[(np.abs(r - SLEEVE_R) < 1e-3) & (P[:, 2] >= BAND[0] - tol)]
    base = ids[np.abs(P[:, 2]) < tol]
    symx = ids[(np.abs(P[:, 0]) < tol) & ~np.isin(ids, band) & ~np.isin(ids, base)]
    symy = ids[(np.abs(P[:, 1]) < tol) & ~np.isin(ids, base)]
    inner = ids[(np.abs(r - bore_r) < 1e-3) & (P[:, 2] > SAW_Z0 - tol)]
    ref, rot = int(ids.max()) + 1, int(ids.max()) + 2
    zc = sum(BAND) / 2

    def nset(nm, arr):
        out = ["*NSET, NSET=%s" % nm]
        a = [str(int(i)) for i in arr]
        out += [", ".join(a[k:k + 12]) for k in range(0, len(a), 12)]
        return out

    L = ["*HEADING", "MK-22b sleeve quarter, %s" % name, "*NODE"]
    L += ["%d, %.6f, %.6f, %.6f" % (i, *pts[i]) for i in ids]
    L += ["%d, 0.0, %.6f, %.6f" % (ref, SLEEVE_R, zc), "%d, 0.0, %.6f, %.6f" % (rot, SLEEVE_R, zc)]
    L += ["*ELEMENT, TYPE=C3D10, ELSET=EALL"]
    L += ["%d, %s" % (k + 1, ", ".join(str(int(n)) for n in e)) for k, e in enumerate(els)]
    L += nset("BAND", band) + nset("BASE", base) + nset("SYMX", symx) + nset("SYMY", symy) + nset("INNER", inner)
    L += nset("REF", [ref]) + nset("ROT", [rot])
    L += ["*MATERIAL, NAME=AL6061", "*ELASTIC", "%g, %g" % (E_AL, NU_AL), "*SOLID SECTION, ELSET=EALL, MATERIAL=AL6061",
          "*RIGID BODY, NSET=BAND, REF NODE=%d, ROT NODE=%d" % (ref, rot),
          "*BOUNDARY", "BASE, 1, 3, 0.0", "SYMX, 1, 1, 0.0", "SYMY, 2, 2, 0.0",
          "REF, 1, 1, 0.0", "ROT, 2, 3, 0.0",
          "*STEP", "*STATIC"]
    if case == "A":
        L += ["*CLOAD", "%d, 2, %g" % (ref, -value)]
    else:
        L += ["*BOUNDARY", "%d, 2, 2, %g" % (ref, -value), "%d, 1, 1, 0.0" % rot]
    L += ["*NODE PRINT, NSET=INNER", "U", "*NODE PRINT, NSET=REF", "U, RF", "*NODE PRINT, NSET=ROT", "U, RF",
          "*EL PRINT, ELSET=EALL", "S", "*END STEP"]
    inp = WORK / ("%s.inp" % name)
    inp.write_text("\n".join(L) + "\n")
    res = subprocess.run(["ccx", "-i", name], cwd=WORK, capture_output=True, text=True)
    dat = WORK / ("%s.dat" % name)
    if res.returncode != 0 or not dat.exists() or "ERROR" in res.stdout:
        sys.exit("ccx failed for %s:\n%s" % (name, res.stdout[-2000:]))
    return parse(dat, pts, inner, ref, rot, bore_r, els)


def parse(dat, pts, inner, ref, rot, bore_r, els=None):
    sec, U, RF, S = None, {}, {}, {}
    for line in dat.read_text().splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("displacements"):
            sec = "U"
            continue
        if s.startswith("forces"):
            sec = "RF"
            continue
        if s.startswith("stresses"):
            sec = "S"
            continue
        p = s.split()
        try:
            v = [float(x) for x in p]
        except ValueError:
            continue
        if sec == "U" and len(v) == 4:
            U[int(v[0])] = v[1:]
        elif sec == "RF" and len(v) == 4:
            RF[int(v[0])] = v[1:]
        elif sec == "S" and len(v) == 8:
            sx, sy, sz, sxy, sxz, syz = v[2:]
            m = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (sxy ** 2 + sxz ** 2 + syz ** 2))
            S[int(v[0])] = max(S.get(int(v[0]), 0.0), m)
    rows = []
    for n in inner:
        x, y, z = pts[int(n)]
        ux, uy, uz = U[int(n)]
        th = math.degrees(math.atan2(y, x))
        ur = (ux * x + uy * y) / math.hypot(x, y)             # + outward
        rows.append((th, z, -ur))                              # closure, + inward
    zc = {k + 1: float(np.mean([pts[int(n)][2] for n in e[:4]])) for k, e in enumerate(els)}

    def reg(z0, z1):
        return max(m for e, m in S.items() if z0 <= zc[e] <= z1)
    return dict(rows=np.array(rows), ref_u=U[ref], rot_u=U[rot], ref_rf=RF.get(ref), rot_rf=RF.get(rot),
                mises_max=max(S.values()), mises=dict(finger_body=reg(SAW_Z0 + 1.0, BAND[0] - 1.0),
                                                      saw_cut_root=reg(SAW_Z0 - 1.0, SAW_Z0 + 1.0),
                                                      band=reg(BAND[0] - 1.0, HEIGHT), flange=reg(0.0, FLANGE_T)))


def closure_profile(rows, zc):
    """inner crown (theta 75-90 deg) closure at the band's bottom, middle and top, and near the saw cut (theta < 15)"""
    def at(th_lo, th_hi, z0, z1):
        m = (rows[:, 0] >= th_lo) & (rows[:, 0] <= th_hi) & (rows[:, 1] >= z0) & (rows[:, 1] <= z1)
        return float(rows[m, 2].mean()) if m.any() else float("nan")
    return dict(crown_bottom=at(75, 90.01, BAND[0] - 0.6, BAND[0] + 0.6),
                crown_middle=at(75, 90.01, zc - 0.6, zc + 0.6),
                crown_top=at(75, 90.01, HEIGHT - 0.6, HEIGHT + 0.01),
                cut_edge_top=at(0, 15, HEIGHT - 0.6, HEIGHT + 0.01),
                crown_at_saw_root=at(75, 90.01, SAW_Z0, SAW_Z0 + 0.6))


def torque(fs):
    return K_NUT * SCREW_D / 1000.0 * fs


def one_bore(barrel):
    bore = barrel + BORE_OVER
    bore_r = bore / 2
    pts, els, vol = mesh(bore_r)
    zc = sum(BAND) / 2
    half = (BAND[1] - BAND[0]) / 2
    tag = ("%.2f" % barrel).replace(".", "p")
    FQ = 500.0                                          # case A: 500 N on the quarter = 1 kN on one finger
    A = run_case("A_" + tag, bore_r, pts, els, "A", FQ)
    pa = closure_profile(A["rows"], zc)
    dA, pA = -A["ref_u"][1], A["rot_u"][0]              # band: inward translation at mid-band, tilt (+ = top in)
    per_kN = {k: round(v * 1000.0 / (2 * FQ), 1) for k, v in A["mises"].items()}
    out = dict(barrel_mm=barrel, bore_mm=round(bore, 3), wall_mm=round(SLEEVE_R - bore_r, 3),
               mesh=dict(nodes=len(pts), tets=len(els), quarter_volume_mm3=round(vol, 1)),
               case_A_one_kN_per_finger_free_to_rock=dict(
                   band_mid_closes_mm=round(dA, 5), band_tilt_rad=round(pA, 6),
                   crown_closure_mm={k: round(v, 5) for k, v in pa.items()},
                   top_over_bottom=round(pa["crown_top"] / pa["crown_bottom"], 2),
                   mises_MPa_per_kN=per_kN,
                   note="saw_cut_root is the sharp corner where the cut stops, singular in a linear model: read it "
                        "as a stress-concentration flag, not a number; band includes the rigid tie's edge"))
    need_N = PULL * SAFETY / MU / 2.0                    # contact force each finger must press on the barrel
    cases = {}
    for c in (BORE_OVER / 2, (BORE_OVER + BORE_TOL) / 2):
        B = run_case("B_%s_%d" % (tag, round(c * 1000)), bore_r, pts, els, "B", c)
        FB, MB = -2 * B["ref_rf"][1], 2 * B["rot_rf"][0]    # whole finger: inward force N, moment N mm (+ = top in)
        k11, k21 = FB / c, MB / c
        k22 = -k21 * dA / pA
        resid = (k11 * dA + k21 * pA) / (2 * FQ) - 1.0       # symmetry check on the 2 x 2 stiffness
        K = np.array([[k11, k21], [k21, k22]])
        # first touch: the crown at the band's top edge reaches the barrel (free to rock)
        f1 = 2 * FQ * c / (dA + half * pA)
        # past it: the barrel pushes back with N at the top edge; delta + half * phi = c
        def state(sq):
            # unknowns delta, phi, N:  K [d, p] = [sq - N, -half N];  d + half p = c
            M = np.array([[k11, k21, 1.0], [k21, k22, half], [1.0, half, 0.0]])
            d, p, n = np.linalg.solve(M, [sq, 0.0, c])
            return d, p, n
        d1, p1, n1 = state(f1 + 1000.0)
        dn_dsq = n1 / 1000.0
        hold = f1 + need_N / dn_dsq
        full = abs(FB) + abs(MB) / half
        lim = BODY_LIMIT / per_kN["finger_body"] * 1000.0    # squeeze at which the body reaches the limit
        cases["%.3f" % c] = dict(
            radial_clearance_mm=c, held_square=dict(squeeze_N=round(FB), moment_Nmm=round(MB)),
            stiffness_symmetry_residual=round(resid, 3),
            first_touch=dict(squeeze_per_finger_N=round(f1), screw_N=round(f1 / 2), torque_Nm=round(torque(f1 / 2), 2)),
            contact_force_per_extra_N_of_squeeze=round(dn_dsq, 3),
            hold=dict(contact_each_finger_N=round(need_N), squeeze_per_finger_N=round(hold), screw_N=round(hold / 2),
                      torque_Nm=round(torque(hold / 2), 2),
                      finger_body_MPa=round(per_kN["finger_body"] * hold / 1000.0),
                      saw_cut_root_flag_MPa=round(per_kN["saw_cut_root"] * hold / 1000.0)),
            full_length_contact=dict(squeeze_per_finger_N=round(full), screw_N=round(full / 2),
                                     torque_Nm=round(torque(full / 2), 2),
                                     finger_body_MPa=round(per_kN["finger_body"] * full / 1000.0)),
            body_limit=dict(MPa=BODY_LIMIT, squeeze_per_finger_N=round(lim), torque_Nm=round(torque(lim / 2), 2)))
    out["clearances"] = cases
    return out


def main():
    try:
        import gmsh  # noqa: F401
    except Exception as e:
        sys.exit("gmsh will not import (%s): pip install gmsh, and apt install libglu1-mesa" % e)
    if subprocess.run(["which", "ccx"], capture_output=True).returncode:
        sys.exit("no ccx: apt install calculix-ccx")
    results = [one_bore(b) for b in (25.6, 27.0, 29.5)]
    v = subprocess.run(["ccx", "-v"], capture_output=True, text=True).stdout.strip().splitlines()
    import gmsh
    doc = dict(made_by="shop/mk-22b/sleeve_fea.py", solver=(v[-1] if v else "ccx"), mesher="gmsh %s" % gmsh.__version__,
               model=[q for q in __doc__.split("\n\n") if q.startswith("The model.")][0].replace("\n", " "), band_mm=list(BAND), saw=dict(width_mm=SAW_W, stops_at_z_mm=SAW_Z0),
               material=dict(E_MPa=E_AL, nu=NU_AL, yield_MPa=YIELD_AL), mesh_size_mm=[H_FINE, H_COARSE],
               bore=dict(over_barrel_mm=BORE_OVER, tolerance_mm=[BORE_TOL, 0.0]),
               holding=dict(fiber_pull_N=PULL, friction=MU, safety=SAFETY,
                            contact_each_finger_N=round(PULL * SAFETY / MU / 2.0)),
               torque_rule=dict(K=K_NUT, K_if_oiled=K_OILED, screw_mm=SCREW_D, screws=2, squeeze_per_finger="2 x screw tension"),
               barrels=results)
    rows = []
    for r in results:
        hold = max(c["hold"]["torque_Nm"] for c in r["clearances"].values())
        lim = min(c["body_limit"]["torque_Nm"] for c in r["clearances"].values())
        first = [c["first_touch"]["torque_Nm"] for c in r["clearances"].values()]
        never = math.floor(lim * 4) / 4.0
        body = r["case_A_one_kN_per_finger_free_to_rock"]["mises_MPa_per_kN"]["finger_body"]
        at_never = lambda k: round(body * 2 * never / (k * SCREW_D / 1000.0) / 1000.0)    # noqa: E731
        rows.append(dict(barrel_mm=r["barrel_mm"], first_touch_Nm=[min(first), max(first)], hold_needs_Nm=hold,
                         body_limit_Nm=lim, set_Nm=math.ceil(hold * 4) / 4.0, never_over_Nm=never,
                         body_MPa_at_never_over=dict(dry_K=at_never(K_NUT), oiled_K=at_never(K_OILED))))
    doc["torque"] = dict(rule="set = what the loosest bore needs to hold, rounded up to 0.25 N m; never over = where the "
                              "finger's body reaches %d MPa (half of yield), rounded down; interpolate on the barrel "
                              "diameter (mk22b.py does)" % BODY_LIMIT, by_barrel=rows)
    (HERE / "fea.json").write_text(json.dumps(doc, indent=1) + "\n")
    for t in rows:
        print("barrel %.2f: first touch %.2f-%.2f N m, hold needs %.2f, body limit %.2f -> set %.2f, never over %.2f "
              "(body at never over %d MPa dry, %d oiled)"
              % (t["barrel_mm"], t["first_touch_Nm"][0], t["first_touch_Nm"][1], t["hold_needs_Nm"], t["body_limit_Nm"],
                 t["set_Nm"], t["never_over_Nm"], t["body_MPa_at_never_over"]["dry_K"],
                 t["body_MPa_at_never_over"]["oiled_K"]))
    for r in results:
        for k, c in r["clearances"].items():
            print("barrel %.2f wall %.2f c %s: first %.2f N m, hold %.2f N m (body %d MPa), full %.1f N m, limit %.2f N m, "
                  "resid %.3f, top/bottom %.2f" % (r["barrel_mm"], r["wall_mm"], k, c["first_touch"]["torque_Nm"],
                                                   c["hold"]["torque_Nm"], c["hold"]["finger_body_MPa"],
                                                   c["full_length_contact"]["torque_Nm"], c["body_limit"]["torque_Nm"],
                                                   c["stiffness_symmetry_residual"],
                                                   r["case_A_one_kN_per_finger_free_to_rock"]["top_over_bottom"]))


if __name__ == "__main__":
    main()
