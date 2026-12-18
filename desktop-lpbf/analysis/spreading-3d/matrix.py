"""The case lists for s3d.py on ORC (issue 502). Each line: "name --key value ...", one case.

    python matrix.py          # writes orc/cases_*.txt and prints the counts

m1: the 12 mm plate section ("sec" bed: FT-1's piston gaps, land and overflow slot at either end of a 12 mm stretch
of plate), 1 mm wide, 10 layers, at FT-1's 40 mm/s and 30 um unless a case says otherwise. Powder: #346's spec PSD
(D50 37 um, 20-75 um) with #346's contact set (Gamma 1 mJ/m2, mu 0.5, mu_r 0.2), unless a case says otherwise.
fl: the full-length beds (the 39.8 mm and 112 mm plates), 10 layers, long --time.
cn: canaries: short, fast cases that reach the layer changes quickly.
r3: reruns at dt = 0.1 t_R of the cases that diverged at 0.2 (and the cord's and roller's chamber cases).
m2: 26 mm/s, the 'now' recoater's top speed (issue 544).
cn3: canaries for dt = 0.1 t_R.
x: checks on the contact model: #501's prior point for commercial AlSi10Mg (posterior_v0.json, still the prior), and
the softened stiffness (E 1 MPa here; #501 v0 uses 50 MPa) at 5 and 25 MPa on fewer layers.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = ("cord", "steel", "rubber", "brush", "roller")
FEEDS = ("sheet", "pile", "doser", "chamber", "two-sided")
BASE = "--bed sec --W 1e-3 --refine 5e-4 --layers 10 --frame-layers 0,9 --frame-dt 0.01"
LOTS = ("09pol5", "4yghtr", "9fxeqt", "abc57t", "by02uy", "c3k0n5", "lo7ty1")


def m1():
    out = []
    add = lambda name, extra="": out.append(f"m1_{name} {BASE} {extra}".rstrip())  # noqa: E731
    # A. every tool with every feed, 30 um
    for t in TOOLS:
        for f in FEEDS:
            add(f"{t}_{f}", f"--tool {t} --feed {f}")
    # B. thinner layers with the hopper's sheet
    for t in TOOLS:
        add(f"{t}_sheet_dz20", f"--tool {t} --feed sheet --dz 20e-6")
    for t in ("cord", "steel", "roller"):
        add(f"{t}_sheet_dz15", f"--tool {t} --feed sheet --dz 15e-6")
    # C. recoat speed
    for t in ("cord", "steel"):
        for v in ("0.02", "0.08"):
            add(f"{t}_sheet_v{int(float(v) * 1e3)}", f"--tool {t} --feed sheet --v {v}")
    # D. the tool's gap over the land (blade gap above the layer)
    for t in ("cord", "steel"):
        for lift in ("10e-6", "20e-6"):
            add(f"{t}_sheet_lift{int(float(lift) * 1e6)}", f"--tool {t} --feed sheet --lift {lift}")
    # E. powders: commercial 20-63 um and the lab's lots, sieved 20-63 um (as atomized they run to 280 um, D50 ~100 um
    # by volume: far coarser than a 30 um layer, so they are not run)
    add("cord_sheet_c2063", "--tool cord --feed sheet --psd c2063")
    for lot in LOTS:
        add(f"cord_sheet_lot_{lot}", f"--tool cord --feed sheet --psd lot:{lot}")
    # F. prior ensemble over cohesion, sliding and rolling friction (until #501's posterior lands)
    prior = {"g05": "--gamma-w 0.5 --mu-pp 0.4 --mu-r 0.1", "g2": "--gamma-w 2", "g3": "--gamma-w 3",
             "g1lo": "--mu-pp 0.3 --mu-r 0.05", "g1hi": "--mu-pp 0.7 --mu-r 0.3"}
    for k, v in prior.items():
        add(f"cord_sheet_{k}", f"--tool cord --feed sheet {v}")
    for k in ("g05", "g2"):
        add(f"cord_chamber_{k}", f"--tool cord --feed chamber {prior[k]}")
        add(f"steel_sheet_{k}", f"--tool steel --feed sheet {prior[k]}")
    # G. FT-1 as drawn: the return at the spread's height, before the plate steps down
    add("cord_sheet_retsim", "--tool cord --feed sheet --ret sim")
    add("cord_sheet_dz20_retsim", "--tool cord --feed sheet --dz 20e-6 --ret sim")
    # H. dose
    for dfac in ("1.5", "3"):
        add(f"cord_sheet_dose{dfac.replace('.', 'p')}", f"--tool cord --feed sheet --dose-factor {dfac}")
    return out


def fl():
    b = "--W 1e-3 --refine 5e-4 --layers 10 --frame-layers 0,9 --frame-dt 0.02"
    return [f"fl_d40_cord_sheet --bed d40 {b} --tool cord --feed sheet",
            f"fl_d40_cord_chamber --bed d40 {b} --tool cord --feed chamber",
            f"fl_d40_steel_sheet --bed d40 {b} --tool steel --feed sheet",
            f"fl_d40_cord_sheet_dz20 --bed d40 {b} --tool cord --feed sheet --dz 20e-6",
            # the 112 mm T3 plate costs ~9x a 12 mm section per step and ~5x the steps: 4 layers on a 0.5 mm strip
            # fit ORC's 3-day limit (10 layers on 1 mm would take about 6 days on a P100)
            "fl_t3_cord_sheet --bed t3 --W 5e-4 --refine 5e-4 --layers 4 --frame-layers 0,3 --frame-dt 0.02 "
            "--tool cord --feed sheet"]


def x():
    return [f"x_cord_sheet_ref501 {BASE} --tool cord --feed sheet --psd c2063 --gamma-w 0.2 --mu-pp 0.4 --mu-pw 0.4 "
            "--mu-r 0.05",
            f"x_cord_sheet_E5 {BASE} --tool cord --feed sheet --E 5e6 --layers 4 --frame-layers 3",
            f"x_cord_sheet_E25 {BASE} --tool cord --feed sheet --E 2.5e7 --layers 3 --frame-layers 2"]


def cn():
    b = "--bed sec --Lp 2e-3 --W 5e-4 --refine 5e-4 --layers 3 --v 0.1 --frame-layers 2 --frame-dt 0.01"
    return [f"cn_{t}_{f} {b} --tool {t} --feed {f}" for t, f in
            (("cord", "sheet"), ("cord", "chamber"), ("cord", "two-sided"), ("roller", "pile"), ("brush", "doser"),
             ("steel", "chamber"))]


DT10 = "--dt-fac 0.1"
# the cases that diverged at dt = 0.2 t_R on 17 Dec (DEME's 50 m/s abort, angular velocities to 1e8 rad/s: the SDS
# rolling spring and damper run past their explicit limits on the 20 um spheres), and the chamber cases with the cord
# and roller (the cord's chamber canary diverged as the floor rose for layer 1; steel's ran its three layers)
RERUN_DT10 = ("cord_sheet_dz20", "roller_sheet", "roller_pile", "roller_doser", "roller_sheet_dz20",
              "cord_chamber", "roller_chamber", "cord_chamber_g2")


def r3():
    """Reruns at dt = 0.1 t_R, under their m1 names (the diverged folders are kept as <name>.div1)."""
    rows = {r.split(" ", 1)[0]: r for r in m1()}
    out = [f"{rows['m1_' + n]} {DT10}" for n in RERUN_DT10]
    b = "--W 1e-3 --refine 5e-4 --layers 10 --frame-layers 0,9 --frame-dt 0.02"
    out.append(f"fl_d40_cord_chamber --bed d40 {b} --tool cord --feed chamber {DT10}")
    out.append(x()[2] + f" {DT10}")                    # x_cord_sheet_E25 diverged in its second layer
    return out


def m2():
    """FT-1's 'now' recoater, the used X-LSM150A, tops out at 26 mm/s (issue 544): every tool on the hopper's sheet,
    and the cord and steel on the dose chamber, at 26 mm/s."""
    out = []
    for t in TOOLS:
        out.append(f"m2_{t}_sheet_v26 {BASE} --tool {t} --feed sheet --v 0.026" + (f" {DT10}" if t == "roller" else ""))
    out.append(f"m2_cord_chamber_v26 {BASE} --tool cord --feed chamber --v 0.026 {DT10}")
    out.append(f"m2_steel_chamber_v26 {BASE} --tool steel --feed chamber --v 0.026")
    return out


def p1():
    """Issue 501's posterior_v1.json (rev 1, 18 Dec 00:35 UTC): alsi10mg_ref calibrated at E_sim = 1 MPa (this
    campaign's E) against poured and tapped packing. Posterior medians w 0.565 mJ/m2, mu_pp 0.379, mu_pw 0.392,
    mu_r 0.085, on its PSD (ref501: D50v 42 um, 15-75 um). Key cases, and w and mu_r at their 5 and 95 % bounds."""
    post = "--psd ref501 --gamma-w 0.565 --mu-pp 0.379 --mu-pw 0.392 --mu-r 0.085"
    out = [f"p1_cord_sheet {BASE} --tool cord --feed sheet {post}",
           f"p1_steel_sheet {BASE} --tool steel --feed sheet {post}",
           f"p1_cord_sheet_v26 {BASE} --tool cord --feed sheet --v 0.026 {post}",
           f"p1_cord_sheet_dz20 {BASE} --tool cord --feed sheet --dz 20e-6 {post} {DT10}",
           f"p1_cord_chamber {BASE} --tool cord --feed chamber {post} {DT10}",
           f"p1_cord_sheet_wlo {BASE} --tool cord --feed sheet {post.replace('--gamma-w 0.565', '--gamma-w 0.186')}",
           f"p1_cord_sheet_whi {BASE} --tool cord --feed sheet {post.replace('--gamma-w 0.565', '--gamma-w 1.07')}",
           f"p1_cord_sheet_murhi {BASE} --tool cord --feed sheet {post.replace('--mu-r 0.085', '--mu-r 0.186')}"]
    return out


def cn3():
    """Canaries for dt = 0.1 t_R: the two short cases that diverged at 0.2 (the cord's chamber, the roller)."""
    b = "--bed sec --Lp 2e-3 --W 5e-4 --refine 5e-4 --layers 3 --v 0.1 --frame-layers 2 --frame-dt 0.01"
    return [f"cn3_cord_chamber {b} --tool cord --feed chamber {DT10}",
            f"cn3_roller_sheet {b} --tool roller --feed sheet {DT10}"]


if __name__ == "__main__":
    for name, rows in (("m1", m1()), ("fl", fl()), ("cn", cn()), ("x", x()), ("r3", r3()), ("m2", m2()),
                       ("cn3", cn3()), ("p1", p1())):
        path = os.path.join(HERE, "orc", f"cases_{name}.txt")
        open(path, "w").write("\n".join(rows) + "\n")
        print(name, len(rows), path)
