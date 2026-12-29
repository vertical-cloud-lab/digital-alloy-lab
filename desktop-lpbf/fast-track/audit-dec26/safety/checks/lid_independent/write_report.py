import os, json
from report_parts import *

def have(fn):
    return os.path.exists(fn)

S = []
S.append("""# Lid burn-through: independent check (stationary 1070 nm spot on the underside of a 304 sheet)

Written by a helper agent for the FT-1 safety audit (issue 664). My model, scripts and raw outputs are in `checks/lid_independent/`.
Order of work: the tables of sections 2, 4 and 5 (my lid numbers, checks and sensitivities) and section 1 were in this file before I opened the audit's burn-through tables, scripts or README. The validation runs of section 3 had been started by then and finished afterwards, with their script unchanged. The reading notes under the tables, section 6 and section 7 were written after that, from the same numbers.

## 1. The model in ten lines

1. Axisymmetric (r, z) finite-volume model of a disc of sheet, radius 200 mm (the 400 x 300 mm lid treated as large; outer edge insulated). Heated face z = 0, back face z = L.
2. The state is enthalpy per cell, so energy is conserved exactly; temperature and conductivity come from 1 K tables. Latent heat is spread linearly between solidus and liquidus.
3. Mesh: 12 cells through the thickness; radial cells of w/16 (0.165 mm for the 5.29 mm spot) out to 3 w, then growing 8 % per cell to 200 mm (107 radial cells).
4. Source: Gaussian flux 2 A P / (pi w^2) exp(-2 r^2 / w^2) on the heated face, integrated exactly over each ring; absorptance A constant; w = 2.645 mm (5.29 mm spot) or 2.48 mm (4.96 mm spot).
5. Losses from both faces: eps sigma (T^4 - 293^4) + h (T - 293), with eps = A and h = 10 W/m2K unless stated.
6. Model A (melt stays in place): stiff integrator (scipy LSODA, banded Jacobian, rtol 1e-6) with root-finding for the events. "Heated face starts to melt" = heated-face center at the solidus; "through" = back-face center at the liquidus. Face temperatures are cell-center values extrapolated half a cell with the local flux.
7. Model B (melt removed as it forms): identical to A until the first cell is fully liquid; from that state on, explicit Euler steps (0.67 ms, 0.8 of the stability limit); a cell is deleted, with its heat, the moment it is fully liquid, and the beam then lands on the next cell of that column. "Through" = the column on the axis is gone.
8. 304 properties (from memory, Mills-type table; they agree with Kim 1975 as quoted in `literature.md` to a few percent): density 7,900 kg/m3 (constant, fixed mesh); k = 14.8 W/mK at 298 K rising linearly to 33.5 W/mK at 1,673 K; liquid 28 W/mK with no stirring (18 and 56 tried); cp = 480, 500, 530, 540, 560, 570, 595, 600, 620, 630, 640, 660, 670, 690, 700 J/kgK at 298, 373, 473, ... 1,673 K (100 K steps from 373 K), liquid 800 J/kgK.
9. Solidus 1,673 K, liquidus 1,727 K, latent heat 270 kJ/kg. Heat needed from 293 K: 830 kJ/kg to the solidus, 1,140 kJ/kg to fully liquid (Kim: about 1,110 kJ/kg).
10. Not modeled: melt flow (Marangoni or buoyant stirring, sagging, dripping), evaporation, any change of absorptance as the surface heats, oxidizes or melts, thermal expansion and buckling, the box frame as a heat sink, warming of the air inside the closed box.
""")
S.append("## 2. Checks on my own model\n")
S.append(checks_md())
S.append("""
Reading: the model reproduces both exact solutions to better than 0.1 % on the base mesh (from 0.1 s on). Halving or doubling the mesh moves model A's burn-through times by 0.7 to 1.5 %, steady temperatures by 1 to 5 K, and the face-melting time of the near-threshold case by 1 to 4 %. The time integration error is below 0.1 % (the explicit run of the holding case matches LSODA's 1436.3 / 1278.9 K at 100 s). Numerical error in A is negligible next to the absorptance and the melt assumption.
""")
if have("b_refine.json"):
    b = json.load(open("b_refine.json"))
    S.append("Model B on three meshes (5.29 mm spot):\n")
    S.append("| case | mesh | A: through (s) | B: through (s) |\n|---|---|---|---|")
    for r in b:
        S.append("| %d W x %.2f, %.2f mm | %d x %d per w | %s | %s |" % (r["P"], r["A"], r["L_mm"], r["nz"], r["n_per_w"], f(r["t_through_A"], 2) if r["t_through_A"] is not None else "holds to 120 s", f(r["t_through_B"], 2) if r["t_through_B"] is not None else "holds to 120 s"))
    S.append("")
    S.append("B converges more slowly than A, from below: its time grows by 3 to 5 % per mesh halving in the clear case and by about 10 % in the case near its threshold. On the base mesh B is therefore somewhat short of its converged value, which is the side a lower bound should err on.\n")
S.append("## 3. Validation against published burn-through tests (Braunreuther 2014, Table 11)\n")
if have("validate_out.json"):
    S.append(open("val_text_pre.md").read() if have("val_text_pre.md") else "")
    S.append(validation_md())
    S.append(open("val_text_post.md").read() if have("val_text_post.md") else "")
else:
    S.append("(validation runs still in progress when this draft was written)\n")
S.append("\n## 4. Results for the lid\n")
S.append(open("res_text_pre.md").read() if have("res_text_pre.md") else "")
S.append("**Table 4a. 5.29 mm spot (1/e2 diameter).**\n")
S.append(main_table("base529"))
S.append("\n**Table 4b. 4.96 mm spot.**\n")
S.append(main_table("base496"))
S.append(open("res_text_post.md").read() if have("res_text_post.md") else "")
S.append("\n## 5. Sensitivity (model A, 5.29 mm spot unless stated)\n")
if have("sens_text_pre.md"):
    S.append(open("sens_text_pre.md").read())
try:
    S.append("**5a. Emissivity** (base: emissivity = absorptance). Entries: time to through, or the heated / back face temperature at 300 s if it holds.\n")
    S.append(sens_table(["eps03", "eps08"], ["emissivity 0.3", "emissivity 0.8"], baselabel="emissivity = absorptance"))
    S.append("\n**5b. Convection** (base: 10 W/m2K on both faces).\n")
    S.append(sens_table(["h5", "h20"], ["h = 5 W/m2K", "h = 20 W/m2K"], baselabel="h = 10 W/m2K"))
    S.append("\n**5c. Spot size.**\n")
    S.append(sens_table(["base496"], ["4.96 mm spot"], baselabel="5.29 mm spot"))
    S.append("\n**5d. Conductivity of the liquid** (base 28 W/mK; 56 W/mK stands for a stirred pool).\n")
    S.append(sens_table(["kliq18", "kliq56"], ["liquid 18 W/mK", "liquid 56 W/mK"], baselabel="liquid 28 W/mK"))
except Exception as e:
    S.append("(sensitivity runs still in progress: %s)" % e)
if have("sens_text_post.md"):
    S.append(open("sens_text_post.md").read())
for fn in ("sec6.md", "sec7.md"):
    if have(fn):
        S.append(open(fn).read())
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "report_rebuilt.md"), "w").write("\n".join(S) + "\n")
print("written", sum(len(x) for x in S))
