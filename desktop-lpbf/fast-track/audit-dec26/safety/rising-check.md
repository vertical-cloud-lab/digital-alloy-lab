> **Where this file comes from.** A helper agent wrote it on Dec 29, 2026 for the FT-1 safety audit (issue 664),
> to check one run of mine: `checks/lid_rising_absorptance.py`, the lid under the deck's reflection with an
> absorptance that rises as the face heats in air. It was told to write its own model and its own six numbers
> before opening my script or results, then to read the script for errors, and to read the paper behind the curve
> at first hand. "You" and "yours" in it are me and my script; its line numbers are for the script as committed
> here. Its scripts are in `checks/rising_check/` (only their file paths were changed, to run from that folder);
> the paper's pages it downloaded are not kept (DOI 10.3390/ma12172802). Its three corrections to my wording are
> taken into the README's F2. I did not re-run its scripts.

# Independent check: lid melt-through with rising absorptance (FT-1)

## Verdict

Your table stands as a calculation: I found no error in `lid_rising_absorptance.py`, and my own separately written
code gives your numbers to three figures when I feed it your property table and mesh (25.73 s against your 25.7 s,
9.41 against 9.4, 217.0 against 216.0, 1,504.1 K against 1,504.1 K, 868.6 K against 868.6 K, model B 13.00 s
against 13.0 s). With my own 304 properties (conductivity 4 to 5% higher than your straight line) the 360 W times
are 5 to 11% longer and the back faces of the "holds" cases are 15 to 24 K cooler. Statements (a) and (d) hold.
Statement (b) needs two corrections: the 225 W, 1.52 mm, a0 0.30 case flips to "holds, back 13 K under the
liquidus" in my model, so "216 s" is a margin and not a time; and by your own table 1.59 mm is at the margin too
(back face above the solidus; through in 75 s with the melt removed). Statement (c) is wrong for 1.52 mm: the back
face is 161 to 177 K under the solidus in your table (193 K in mine), not 200 K or more. From the paper, read at
first hand: the cold value in air is about 0.29 to 0.31, so 0.30 is the paper's case and 0.35 and 0.40 are above it;
0.508 and 0.653 are right and both are in air; in argon (under 5 ppm oxygen) the value stays at about 0.28 and
falls slightly when hot.

## 1. My own six numbers (computed by me, before opening the reviewed files)

My model: `checks/rising_check/own_model.py`. Axisymmetric (r, z), explicit finite volume, enthalpy method
(latent heat 2.7e5 J/kg between 1,673 and 1,727 K), 7 cells through the thickness, radial cells 0.3 mm out to
9 mm then growing 15% per cell to a radius of 159 mm, adiabatic rim. Gaussian spot, w = 2.645 mm, each ring gets
P x (exp(-2 r_in^2/w^2) - exp(-2 r_out^2/w^2)) x A(T_face). A(T) = a0 to 923.15 K, linear to 0.508 at 1,273.15 K,
linear to 0.653 at 1,727 K, flat above. Both faces lose 10 W/m2K convection plus radiation with emissivity = A(T)
of that face, to 293 K. Face temperature = first-cell temperature plus a half-cell conduction correction.
304 properties (my choice, from memory of the Incropera table): k 14.8 (293 K) to 33.5 (1,673 K), 30 liquid;
cp 475 to 700, 770 liquid; density 7,900. Energy balance closes to under 0.1 J in every run.

| Case (model A) | My result |
|---|---|
| 360 W, 1.98 mm, a0 0.35 | through at 28.5 s (front face liquid from 5.6 s) |
| 360 W, 1.59 mm, a0 0.35 | through at 10.0 s (front face liquid from 3.5 s) |
| 225 W, 1.98 mm, a0 0.35 | holds to 300 s; back face 1,484 K at 300 s and still rising; front face liquid from 120 s |
| 225 W, 1.52 mm, a0 0.30 | holds to 300 s, barely: back face 1,714 K at 300 s (13 K under the liquidus, above the solidus from 98 s), still rising |
| 180 W, 1.52 mm, a0 0.35 | holds to 300 s; back face 1,480 K at 300 s (193 K under the solidus), still rising; front face 1,681 K (above the solidus) |
| 90 W, 1.52 mm, a0 0.40 | holds; back face 854 K, front face 942 K at 300 s (front just past the 923 K knee) |
| Model B: 360 W, 1.98 mm, a0 0.35 | through at 13.6 s |

Mesh check (computed by me): 12 cells and 0.2 mm rings give 28.8 s and 10.05 s; model B with 14 cells gives 13.56 s.
With the absorptance held at 0.35, the 360 W, 1.98 mm sheet does not go through in 120 s (back 1,414 K), so the
rise is what takes it through.

## 2. Comparison

"Yours" is read in `checks/out/lid_rising_absorptance.md` and `.json`. The last column is my code run with
your property table (`lidmodel.py` lines 59-65), your mesh (12 cells, w/16 rings, growth 1.08, 0.2 m) and the
absorptance taken at the cell center as you do (`checks/rising_check/theirprops.py`, computed by me).

| Case | Mine, own properties | Yours | Mine / yours | Same verdict | My code, your properties and mesh |
|---|---|---|---|---|---|
| 360 W, 1.98 mm, 0.35, A | 28.5 s | 25.7 s | 1.11 | yes | 25.73 s |
| 360 W, 1.59 mm, 0.35, A | 10.0 s | 9.4 s | 1.06 | yes | 9.41 s |
| 225 W, 1.98 mm, 0.35, A | holds, 1,484 K | holds, 1,505 K | 21 K cooler | yes | not run |
| 225 W, 1.52 mm, 0.30, A | holds, 1,714 K (1,718 K at 600 s) | through at 216.0 s | n/a | **no** | through at 217.0 s |
| 180 W, 1.52 mm, 0.35, A | holds, 1,480 K | holds, 1,504 K | 24 K cooler | yes | holds, 1,504.1 K |
| 90 W, 1.52 mm, 0.40, A | holds, 854 K | holds, 869 K | 15 K cooler | yes | holds, 868.6 K |
| 360 W, 1.98 mm, 0.35, B | 13.6 s | 13.0 s | 1.05 | yes | 13.00 s |
| extra: 360 W, 1.52 mm, 0.35, A | 8.4 s | 8.0 s | 1.05 | yes | 7.97 s |
| extra: 360 W, 1.90 mm, 0.35, A | 22.5 s | 20.6 s | 1.09 | yes | not run |
| extra: 360 W, 1.59 mm, 0.35, B | 6.3 s | 6.2 s | 1.02 | yes | not run |
| extra: 225 W, 1.52 mm, 0.35, A | holds, 1,708 K | holds, 1,727 K (1,726.7) | 19 K cooler | yes | not run |
| extra: 225 W, 1.52 mm, 0.40, A | holds, 1,702 K | holds, 1,721 K | 19 K cooler | yes | not run |
| extra: 180 W, 1.52 mm, 0.40, A | holds, 1,472 K | holds, 1,496 K | 24 K cooler | yes | not run |

The whole gap between my column and yours is the property table, not the code. Your k is a straight line from
14.8 at 298 K to 33.5 at 1,673 K (`lidmodel.py` lines 63-64): 18.9 at 600 K, 21.6 at 800 K, 24.3 at 1,000 K. My
table has 19.8, 22.6 and 25.4, and those are also the values in the paper's own Table A1 (read at first hand:
"600 K | 19.8", "800 K | 22.6", "1000 K | 25.4"). My liquid values also differ (k 30 against 28, cp 770 against
800). Against that table your times are on the short (safe) side by 5 to 11%.

## 3. Your four statements

- **(a) 360 W: holds.** Your table: 7.6 to 9.9 s at 1.52 to 1.59 mm, 20.2 to 26.4 s at 1.90 to 1.98 mm. Mine
  (a0 0.35): 8.4, 10.0, 22.5 and 28.5 s. With property uncertainty, say 8 to 10 s and 20 to 29 s. "About half with
  the melt removed" is right at 14 gauge (11.2 and 13.0 s, ratios 0.54 and 0.51; mine 13.6 s, 0.48) but at
  16 gauge it is about two thirds (5.4 and 6.2 s against 8.0 and 9.4 s; mine 6.3 against 10.0 s).
- **(b) 225 W: holds in substance, with two corrections.**
  1. 1.52 mm is at the margin, but the verdict flips with small changes, so do not quote 216 s as a time. Mine
     holds for all three cold values (back 1,714, 1,708, 1,702 K at 300 s; 1,718 K at 600 s for 0.30), with the back
     face above the solidus from about 100 s. The same case goes through at 237 s in my model if the sheet radius
     is 44 mm instead of 159 mm.
  2. "Thicker sheets hold" is too strong for 1.59 mm. In your table its back face is at 1,683 to 1,694 K, which is
     above the solidus (your JSON: `t_back_sol` 141 to 178 s) and 33 to 44 K under the liquidus, and with the
     melt removed both 16 gauge sheets go through (51.1 s and 75.5 s, your last column). Only 14 gauge holds with
     a real margin: back 1,498 to 1,548 K (125 to 175 K under the solidus; 1,484 K in mine), with the front face
     molten and, in model B, a crater of 17 to 25% of the thickness.
  Also note the direction: at 225 W the lowest cold value is the worst (0.30 goes through, 0.35 and 0.40 hold). The
  spot is on the high branch in all three; the cold value only sets how much the cooler sheet radiates, because
  emissivity is tied to absorptance. Losses are 50 to 60% of the absorbed energy by 300 s (computed by me), so the
  225 W verdicts depend on the loss model as much as on the absorptance curve. A bright sheet whose thermal
  emissivity is under 0.30 (plausible for unoxidized stainless; from memory, not checked) is worse. Computed by
  me, own properties, a0 0.30, with the emissivity's cold value set to 0.15 and the hot branch unchanged: 225 W,
  1.52 mm goes through at 228 s (was: holds at 1,714 K); 225 W, 1.59 mm holds at 1,696 K (was 1,677 K); 180 W,
  1.52 mm holds at 1,519 K, 154 K under the solidus.
- **(c) 180 W: every thickness holds to 300 s, but the margin claim is wrong for 1.52 mm.** Back face under the
  solidus (1,673 K), from your table: 1.52 mm 161 to 177 K (1,512, 1,504, 1,496 K); 1.59 mm 204 to 220 K;
  1.90 mm 387 to 389 K; 1.98 mm 428 to 439 K. Mine at 1.52 mm: 193 K (a0 0.35) and 201 K (a0 0.40) at 300 s,
  183 K at 900 s (the back creeps up 10 K between 300 and 900 s), and 163 K with a 44 mm radius. Also, at
  1.52 mm the front face starts to melt after 141 to 155 s in your JSON (mine: front 1,681 K at 300 s), and at
  1.59 mm with a0 0.30 after 265 s. Corrected wording: "holds; back face about 160 to 200 K under the solidus at
  1.52 mm, 205 to 220 K at 1.59 mm, about 390 K and 430 K at 14 gauge; the front face of the 1.52 mm sheet starts
  to melt after about 140 s."
- **(d) 90 W: holds.** Nothing melts: back 662 to 869 K, front at most 961 K (yours); mine 854 and 942 K at 300 s,
  861 and 949 K at 900 s, so it is steady and does not run away. For a0 0.40 at 16 gauge the front face sits just
  past the 650 °C knee (961 and 944 K in your JSON against 923 K); with the paper's 0.30 it is 95 K under it.

## 4. Your script: what I checked (no error found that changes a number)

- Absorbed power, right. `lid_rising_absorptance.py` line 49 builds the base model with P = 1, so `Qlaser`
  (`lidmodel.py` line 123, exact ring integrals) is each ring's share; line 50 keeps it as `frac`; line 69 adds
  `p_inc * frac * Af`, in W.
- Loss, right. Lines 69-70 call `qloss` (`lidmodel.py` lines 135-136: eps x sigma x (T^4 - Tamb^4) + h x (T - Tamb))
  with eps = A(T) of that face's own cell, on both faces, h = 10 on both (lines 48-49).
- Curve, as described. Lines 35 and 39-42: a0 to 923.15 K, 0.508 at 1,273.15 K, 0.653 at 1,727 K and above.
- Units and the through test, right. Line 51 peak irradiance 2P/(pi w^2); `lidmodel.py` line 203 stops when the
  axis back face (line 80-85) reaches the liquidus. Model B (lines 87-144) removes fully liquid cells, moves the
  beam to the next live cell (lines 114-120), and stops when the axis column is gone (line 138); its energy
  balance is 0.0 in every JSON row.
- Small bias 1: the absorptance and the loss use the first cell's center temperature, not the face (lines 67-68,
  and line 116 in model B). Tested in my code with your table and mesh: 9.41 to 9.31 s and 25.73 to 25.71 s at
  360 W; 217.0 to 225.8 s at 225 W, 1.52 mm. Under 1% at 360 W, 4% the other way at the margin.
- Small bias 2 (short, safe side): the straight-line conductivity, 5 to 11% on the 360 W times (section 2).
- Bias 3 (long, unsafe side, slow cases only): the sheet is 0.2 m in radius with an adiabatic rim (`lidmodel.py`
  line 92), in effect infinite. With a 44 mm radius my 180 W, 1.52 mm back face is 30 K hotter and the 225 W,
  1.52 mm, 0.30 case goes through. No effect at 360 W (28.5 s both). It matters if the spot lands near an edge.
- Limit: runs stop at 300 s while the hold cases are still creeping up (4 K from 300 to 600 s at 225 W, 10 K from
  300 to 900 s at 180 W in mine). "Holds" means "holds for 300 s".
- Cosmetic: line 225 hard-codes 12 cells for the crater percentage.

## 5. The paper, read at first hand

Reached: the MDPI HTML page (https://www.mdpi.com/1996-1944/12/17/2802/htm) and its Figures 4 and 5 as images.
Numbers "from the figure" are read by eye, within about 0.005. The PMC copy was not reached.

- **(i) Cold value in air, and flat to 650 °C: yes, about 0.30.** Section 3.2: "Below 600 °C the agreement between
  the two curves is good. Above around 650 °C the energy coupling efficiency in the oxidizing environment increases
  dramatically, reaching a value of ηc = 0.508 at 1000 °C and ηc = 0.653 in the liquid phase." The text gives no
  number for the flat part. Figure 5, oxidizing series: about 0.294 (170 °C), 0.298 (285 °C), 0.288 (400 °C),
  0.315 (550 °C), 0.309 (650 °C). So a0 = 0.30 is the paper's polished value; 0.35 and 0.40 are above it. The
  paper says smoother surfaces couple less ("our values are lower. This can be a consequence of the much smaller
  surface roughness", Section 3.1, about 10.6 µm), so a brushed sheet may start higher.
- **(ii) 0.508 at 1,000 °C in air: yes** (quotation above; the plotted point sits at about 980 °C).
- **(iii) 0.653 in the liquid: yes, and it is the air series**, not argon (plotted at about 1,700 °C; the point at
  about 1,400 °C is about 0.64). Abstract: "At temperatures above 650 °C the energy coupling efficiency
  dramatically increases to around 65% at melting point and stays at this high level even in the liquid phase."
  Your straight line from 1,000 °C to the liquidus is within about 0.02 of the plotted curve (the curve is
  slightly higher near 1,200 °C: about 0.59 against 0.57).
- **(iv) Argon: flat at about 0.28, then a slight fall.** Section 3.1: "While below approximately 1000 °C the
  coupling efficiency is independent of the temperature, above this temperature a slight decrease of efficiency was
  measured." Figures 4 and 5: about 0.28 from 290 to 1,000 °C, about 0.26 to 0.27 in the liquid. No jump at
  melting ("a phase change does not affect the energy coupling"). The argon had "a residual oxygen content below
  5 ppm" (Section 2). A purged box with more oxygen than that lies between the two curves; the paper has no data
  there.
- **(v) Test conditions.** Section 2: "probes of 60 mm in diameter and 3 mm in thickness", "polished (root mean
  square surface roughness ... Rrms = 0.016 µm", "irradiated for 5 s; the temperature signal was recorded for
  15 s", "The effect of oxidation was studied for fiber laser irradiation (λ = 1.07 µm) in normal atmosphere."
  Table A2: fiber laser beam radius 0.486 mm, power 0 to 400 W. The rise is attributed to oxidation, not
  temperature: "the weight increase coincides with the increase in coupling efficiency at temperatures above
  650 °C. Therefore, the measured higher coupling efficiency can be directly related to the oxidation process"
  (Section 3.2; oxide about 600 nm at the melting point, Cr2O3 absorptivity 81.9%).
- **What follows for the audit (my inference, not in the paper).** Each point is one 5 s exposure, and the value
  is "an integral value" over that exposure. Oxide growth depends on time at temperature, so a lid held for 100 to
  300 s at 500 to 900 °C may absorb more than this curve says, and the knee may come below 650 °C. That touches
  the slow cases (225, 180 and 90 W), in the unsafe direction. The spot in the paper is also about 5 times smaller
  than the lid's.

## 6. Not reached

- I did not run your script; I read it and reproduced seven of its numbers with my code.
- Model B at 225 W (your 51.1 s and 75.5 s) is not independently checked; only model B at 360 W is.
- Of your 60 cases I ran 14 with my own properties (the 14th: 225 W, 1.59 mm, 0.30 holds at 1,677 K against your
  1,694 K). The rest are covered only by reading your table.
- After the six numbers in section 1 were written, I added two options to `own_model.py` (`face_extrap`, `eps0`);
  their defaults leave the section 1 runs unchanged, but I did not rerun those to prove it.
- No runs with a different convection coefficient. The emissivity was varied in three runs only (section 3b).
- `literature.md` and the earlier helper's two exact-solution checks were not opened.
- Figure values are read by eye; the paper's text gives no number for the cold value or the argon level.
