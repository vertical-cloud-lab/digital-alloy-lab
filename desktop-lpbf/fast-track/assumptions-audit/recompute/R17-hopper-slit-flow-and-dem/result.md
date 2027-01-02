# R17 result: hopper slit flow and DEM contact parameters

All numbers come from `recompute.py` (run it to reproduce). Checker worked only from the brief and outside sources.

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| Free-flow Beverloo rate, 1.5 mm x 30 mm slit, AlSi10Mg (g/s) | 4.0 | 4.5 | 5.6 |
| Same, 57 mm slit, AlSi10Mg (g/s) | 7.5 | 8.5 | 10.6 |
| Same, 30 mm / 57 mm slit, 316L (g/s) | 12 / 22 | 14 / 27 | 17 / 33 |
| Effective surface energy implied by flow data, AlSi10Mg 35-45 um (mJ/m2) | 0.06 | 0.1-0.2 | 0.3 |
| Bond number F_pull-off/W, AlSi10Mg, 40 um, at that energy | 7 | 11-21 | 32 |
| Bond number, 316L, 30 um, at 0.1-0.3 mJ/m2 | 6 | 6-19 | 19 |
| Surface energy at which the 1.5 mm slot just arches, AlSi10Mg (mJ/m2) | 0.045 | 0.09 | 0.18 |
| Same, 316L (mJ/m2) | 0.10 | 0.21 | 0.41 |

1. **AlSi10Mg 20-63 um: expect arching, not free gravity flow, in the 1.5 mm slit.** Two measured commercial and lab AlSi10Mg
   lots (D50 35 and 42 um) did not flow in a Hall funnel (2.5 mm) or a Carney funnel (5 mm). A slot needs about half the outlet of a
   cone, so a 1.5 mm slot is below the arching size (Bc slot about 1.7 mm at the expected energy; range 0.8-5 mm). It will need vibration, and a poor lot may
   not flow even then. Coarser, well-sieved lots (D50 above about 60 um) do flow in Hall funnels, so this is lot dependent.
2. **316L: marginal, probably flows by gravity.** Heavier powder has a Bond number about 0.6x that of AlSi10Mg at the same size and surface energy,
   and Bc scales with 1/density. Expected slot Bc is about 0.7-2 mm at 0.1-0.3 mJ/m2, against a 1.5 mm slit. A good 15-45 um 316L lot
   (Hall 17 s/50 g measured in one study) should pass through the slit freely and not stop when the vibrator stops. A fine or oxidized lot (the other
   316L lot in that study did not flow in the Hall funnel) can arch. Treat 316L as the powder that needs a shutter.
3. **Stop when the vibrator stops:** AlSi10Mg yes, by arching (that is the same property that makes it need vibration; the stop is not
   robust, because vibration-induced compaction can raise the strength or a shock can collapse the arch). 316L no, or only for lots that also arch. If B is
   above Bc the powder keeps flowing; there is no third state.
4. **DEM:** 1 mJ/m2 is about 5-10x too high for these powders, judged against the flow data (window 0.1-0.2 mJ/m2, see below). With it, Bo is about 100 and
   the slot Bc is 8-17 mm, so the sim hopper arches hard at any vibration a real one would see. 0.1-0.3 mJ/m2 is defensible. Young's modulus
   of 1-5 MPa is a normal speed-up choice if overlap stays at or below about 3-4% (computed 1.2-3.5% under a 20 mm head).

## Decision reading

- **1.5 mm slit:** fine for AlSi10Mg (it arches by itself; vibration opens it, the rate is about 4-9 g/s if it flows). For 316L the slit is at the arching limit, so
  it is not a robust gravity-off valve. It is not too small for flow: B/d is 25-100, far above the Beverloo jam size of about 1.4 d (0.08 mm).
- **Shutter:** needed for 316L, and cheap insurance for AlSi10Mg (any lot below about 0.05 mJ/m2 effective, i.e. cleaner, coarser, or dry, would leak). Threshold: a shutter is
  needed whenever the slot Bc falls below 1.5 mm, i.e. effective energy below about 0.09 mJ/m2 (AlSi10Mg) or 0.21 mJ/m2 (316L), both inside the uncertainty range.
- **Piston feed ($2,000):** not forced by these numbers. Gravity-plus-vibration plus a shutter is enough for powders that arch or flow. A piston is justified only if the
  lab's own coarse, non-spherical powder shows Hall "no flow" and also fails when vibrated; there is no number here to say it will.

## Assumptions and sources

**A. Flow data (opened).**
- Marinucci et al., Materials 2022, 15, 7565, doi:10.3390/ma15217565, Tables 3-4: AlSi10Mg lab-atomized (CL31: D10/50/90 = 24.8/35.3/49.8 um)
  and commercial (HM, sieved 20-50 um: 29.5/41.8/57 um): "no flow" in both Hall and Carney funnels; apparent density 1.45 and 1.41 g/cm3, tap 1.65 and 1.53, Hausner 1.14 and 1.09.
  This is the closest match to the design's powder. Both lots are lot-sized samples, so the "some lots don't flow" statement is two of two here, not a rate.
- Muniz-Lerma et al., Materials 2018, 11, 2386, doi:10.3390/ma11122386, Tables 1-2 (AlSi7Mg, not AlSi10Mg): D50 63 and 70 um flowed (Hall 33.0 and 32.7 s/50 g; Carney 6.1 s);
  D50 31 um (D10 14, D90 58) did not flow in Hall but flowed in Carney (15.3 s). So the threshold outlet for a 31 um lot lies between 2.5 and 5 mm.
- 316L: one study (search-result snippet only, paper not opened; ASTM B213/B212 on two lots) reported Hall 17.13 s/50 g (apparent 4.45, tap 5.04 g/cm3, Hausner 1.13) for one lot and no flow
  (4.08, 4.88, 1.20) for another. A DEM paper reported 29 s/50 g and AOR 32 deg for a 316L (snippet). Bulk densities for 316L above come from these, size 25-40 um is my assumption. Mark as unverified.

**B. Beverloo.** Form W = C rho_b sqrt(g) (B - k d)^1.5 per unit slot length, C 0.55-0.65, k 1.4 (Beverloo 1961; Nedderman, Statics and Kinematics of Granular Materials, 1992: from memory,
unverified). Checked against the powder-A Hall and Carney rates: back-fit C is 1.2 and 1.1 (rho_b = 1400 assumed), so Beverloo with C 0.6 under-predicts for a free-flowing lot; the table values are
therefore if anything low for a powder that flows. They are the rate with no cohesion; cohesive powders flow slower or not at all.

**C. Cohesion and arching.** Pull-off force F = 3 pi gamma R*, R* = d/4 (JKR, equal spheres, LAMMPS convention; Meier et al., arXiv 1804.06816, opened, Sec. 2.3 and 2.4: gives 1e-8 N and F/W = 13 for Ti-6Al-4V,
34 um, 0.1 mJ/m2; my script gets 8e-9 and 9, difference is their density/size distribution). Powder tensile strength sigma_t = 1.1 (1-e)/e F/d^2 with e = 0.45 (Rumpf, from memory,
unverified), unconfined yield sigma_c = 1.5-3 sigma_t (assumed, no source), Bc = H sigma_c/(rho_b g) with H = 1-2 for a slot and 2-2.5 for a cone (Jenike charts: from memory, unverified;
a 64 deg V is beyond the mass-flow limit for stainless, so funnel flow). I did not open Jenike (1964) or a measured flow function for AlSi10Mg. The result is therefore an order-of-magnitude
estimate calibrated to the Hall/Carney data, not an independent prediction. Combined H x f spans 3-7.5 for the cone, giving the ranges quoted.

**D. Calibration window.** Non-flow in Hall for AlSi10Mg (D50 40 um) gives gamma at least 0.06-0.15; non-flow in Carney gives at least 0.12-0.30; flow of the 63 um powder A in Hall gives at most 0.09-0.23.
The overlap is 0.1-0.2 mJ/m2, close to Meier's 0.1 mJ/m2 for Ti-6Al-4V (fit to a funnel angle of repose of about 41 deg). Caveats: the Hall funnel is a poor test (funnel flow, a tap-start, no vibration), so "no flow" is only a lower bound,
and powders from different alloys and lots differ in oxide, moisture and roughness; Meier states values vary by orders of magnitude.

**E. DEM parameters published (limited verification).**
- Meier 2018 (opened): Ti-6Al-4V, mu = 0.4, restitution 0.4, gamma 0.1 mJ/m2, particle-size scaling of adhesion as 1/d2, Young's modulus lowered "by orders of magnitude" as standard practice. Rolling friction not used (they argue cohesion dominates).
- Search-result snippets, papers not opened (unverified): a 2026 arXiv calibration (arXiv 2605.09371) used E = 10 MPa, nu = 0.33, restitution 0.9 and rolling viscous damping 0.3 for an Al6061 powder and fitted sliding friction, rolling friction and surface energy;
  a NIST/Granular Matter LPBF paper (doi:10.1007/s40964-023-00543-3) found both sliding and rolling friction needed to match the AOR and cut run time up to 62% with a softer modulus; a 2023 SS316L study calibrated to Hall 29 s/50 g and AOR 32 deg.
  I could not read parameter tables from these, so I give no AlSi10Mg- or 316L-specific numbers for Poisson, restitution or friction beyond: real E about 70 GPa (Al alloy) and 193 GPa (316L), nu 0.3-0.33 (handbook values, from memory, unverified); sliding friction 0.2-0.5 and restitution 0.4-0.9 are the spread seen in these snippets.

**F. Scaling with softened E (computed).**
- JKR pull-off is 3 pi gamma R*, independent of E, so no change to gamma is needed to keep the pull-off force. What softening changes: Hertz contact time rises as E^(-2/5) (100x from 200 GPa to 2 MPa) and overlap at a given force as E^(-2/3);
  at pull-off, the contact radius of a 20 um particle at 1 mJ/m2 goes from 30-42 nm (real) to 1-1.7 um (soft), and the Tabor parameter from 0.05 (real 316L: DMT-like) to about 170 (soft: strongly JKR). The adhesive energy is therefore stored in a much larger
  neck. Keep gamma at the flow-calibrated value, do not raise it to compensate; instead check overlap (needs less than about 5% of R under the head load: 1.2-3.5% computed) and that the time step and impact speeds (restitution) are sensible.
- When particles are enlarged by s, keep Bo (the ratio of adhesion to weight): gamma_sim = s^2 gamma_real (Meier Table 1: 2x particle diameter is 4x energy). Runs with enlarged particles and unscaled 1 mJ/m2 are therefore equivalent to a much less cohesive real powder than 1 mJ/m2 suggests, and the
  slot-to-particle ratio B/d is changed too, which Beverloo and arching both depend on; compare at fixed B/d and Bo.
- Measure the effective energy on the actual powder (the lab's own, which may be coarser) with a Hall or Carney time or an AOR, and refit; the answer changes the decision if the lab's powder flows in a Hall funnel, in which case AlSi10Mg also needs a shutter.

## Not pinned down

Measured flow function (sigma_c vs consolidation stress) for either powder; Jenike H(theta) values; effect of the 1.0 mm lip (a free-flowing powder on a stationary bed will also self-block when its heap reaches the slit; on a moving hopper it will not);
vibration-induced flow in the slot; 316L Hall data for the exact 15-45 or 20-63 um cuts. Each could move Bc by a factor of two or more.
