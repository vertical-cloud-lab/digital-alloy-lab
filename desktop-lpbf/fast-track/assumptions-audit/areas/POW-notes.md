# POW: powder and DEM (issue 560)

29 rows in `POW.csv`. Paths are relative to `desktop-lpbf/fast-track/` unless they start with `desktop-lpbf/`.

## Inconsistencies

- **Dose factor:** 1.8 in `fast_track.py:74` and `desktop-lpbf/budgets.py:12`; 2.0 in `control/ftctl/commission.py:97` (`target_layers`) and PR 511. Current: 2.0 (the control's, what the bench sets). Effect: Ø40 15 mm build 45 g vs 50 g (`README.md:833`, `video/every-step/ch7/README.md:104`, :155); T3 smallest load 164 g (`README.md:273`, `analysis/configurations/powder_table.py:114`) vs 174 g (`feed-piston/README.md:402`) against a 175 g hopper.
- **Ø40 hopper outlet:** 1.5 mm slit in the design (`README.md:819`, `cad/README.md:131`, `parts.csv:53`); `analysis/out/configurations/README.md:73` and :505 still describe a 3.0 mm slot, 6 g a stroke, 7 strokes a fill (pre-#413, stale). `README.md:817` quotes the old 7 strokes only as history.
- **Unrendered placeholders** in the design text: `README.md:137` (AL_LAYERS, AL_STROKES), :824 (DOSE_TABLE), `analysis/configurations/readme_parts/powder.md:20-31`, `control/ftctl/config.py:205` (AL_LAYERS), `parts.csv:54` (NP_LAYERS). The headline dose per stroke and strokes per fill are not stated in the current README.
- **Hopper capacity:** "~30 cm3, ~42 g" (`README.md:800`, `feed-piston/README.md:403`, ch7) vs PR 511's 25.9 cm3 inside, 36 g to the brim, 27.5 g usable (30 cm3 is the outside envelope).
- **Overflow:** 12 cm3 slot and ~25 g excess (ch7 README:104) vs 19.5 cm3 and 18 g (PR 511).
- **Atomizer yield in the cut:** 17 % (8-30) at `README.md:1022` vs PR 481's 5 / 10 / 20 / 30 % and measured SEM fractions of 1.6-12 % for Al lots. Cut is 20-63 um in FT-1's spec, 15-63 um in PR 481.
- **Drying:** "2 h at ~200 C" (powder-spreading.md:101) vs "overnight" (reliability/maintenance-plan.md:150) vs "2 h or overnight" (ch7 README:137).
- **Solid density:** 2.67 (`fast_track.py:72`) vs 2.68 (commission.py, DEM). 0.4 %, ignore.
- **Bed packing:** 0.50 in the design (`budgets.py:14`, `fast_track.py:73`, commission.py `layer_mass_g`) vs 0.15-0.22 laid by the DEM single layers and 0.40-0.46 in DEM heaps. Basis differs (bulk vs a 30 um layer).

## Open PRs

- **PR 511** (hopper capacity, powder per build, drying): powder per build 45 -> 50 g (15 mm), 30 -> 33 g (10 mm); hopper ~30 cm3/42 g -> 25.9 cm3/36 g to the brim, 27.5 g usable (275 strokes), proposes MK-08 walls to 60 mm (59 g, 561 strokes); overflow 12 -> 19.5 cm3, excess 25 -> 18 g; drying to be reconciled. Current: PR 511's, once merged.
- **PR 517** (build powder): adds P2 (Carpenter AlSi10Mg 20-63 um, 10 kg, $830, not yet in this checkout's parts.csv), P3 vacuum oven (MTI DZF-6020, 200 C is its top), P4 balance, P5 sieve; restores `powder-spec.md` (5 wt% >63, 5 vol% <20, O <= 0.10 %). Supplier limits are 10 %/10 %.
- **PR 481** (319-type bar, still open, base main): yield in 15-63 um 5 / 10 / 20 / 30 %; 300 g a run; 17 runs for 5 kg. Replaces the 17 % in README.md:1022 for Al-Si-Cu; no FT-1 file changes.
- **PR 540** (DEM calibration, issue 501): `params/posterior_v0.json` is a prior only: E_sim 50 MPa with real w (vs 1-5 MPa, scaled w in the design's DEM), measured PSDs of seven atomized lots (D50 84-160 um, not 37 um). `posterior_v1.json` not yet there.
- **PR 539** (3D spreading, issue 502): real-size DEME hopper slices (T3 slit) and cord/HSS strips at gaps 30/40/50 um; results folder `analysis/spreading-3d/` not populated yet.

## Sources re-read

- Kraner et al., Characterization of non-ferrous metal powders (Mater. Tehnol. 54, 2020), via search snippet: AlSi10Mg Hall 0.95, AoR 45, apparent 1.40, tap 1.50, Hausner 1.06. Matches `powder-deposit.md:75-78`. Full text not opened (fetch timed out), so powder size unchecked.
- Materials 15, 7565 (2022), PMC9656814: commercial CL31 AlSi10Mg (vol D10/D50/D90 24.8/35.3/49.8 um) apparent 1.45, tap 1.65, Hausner 1.14, no flow in Hall or Carney funnels; lab-scale (D50 41.8) apparent 1.41, tap 1.53, Hausner 1.09, no flow. Conditions are close to our 20-63 um lot and contradict reading Kraner as typical.
- MDPI Powders 5(3):23: AlSi10Mg D50 34, 50, 86 um: Carney 14.2, 12.2, 8.0 s/50 g, apparent 1.37-1.59. Supports the 3.3 g/s Carney the repo uses for the free-flowing end; no E, nu, friction or surface energy values reported.
- Drying: searches of LPBF AlSi10Mg practice give 90-140 C for 2-4 h under vacuum (also 70 C 18 h); 200 C is at the top of the range, and one source says it does not remove all hydrogen porosity.
- Muñiz-Lerma et al., Materials 11, 2386 (2018): existence confirmed; the Hall/Carney figures (none; 15.3 s) were not re-read.

## Blocked

- Girnth et al., Prog. Addit. Manuf. (doi 10.1007/s40964-023-00543-3; the repo says 2024): Springer redirects to a login. Needs reading on the Pi rig: AoR table geometry (search summary says bulk cones on 2 mm plates; the repo calibrates a 5 mm table), the E-ratio finding ("unchanged down to ~75 MPa"), calibrated Gamma, friction, restitution.
- `mit.imt.si/izvodi/mit201/kraner.pdf` timed out: check Kraner's powder size range and Hall funnel.
- ResearchGate pages return 403.
- Haervig et al. 2017 (Powder Technol. 319) for the w-scaling with E; Ye 2026 and Pekok 2022 (Gamma 0.8, 1.4): not opened.

## Most consequential

1. **Does the bought lot flow through a 1.5 mm slit?** PMC9656814's commercial 20-63 um AlSi10Mg gave no flow in Hall or Carney funnels, while the design leans on Kraner's free-flowing 0.95 g/s. Flip: a lot with Carney over ~20 s/50 g or no flow needs a wider slit with the shutter or a second stage (piston feed, $2k+).
2. **30 um layer against D90 ~55 um** (0.55 x D90; literature wants 1.5-2 x D90 for a continuous layer, powder-spreading.md:220). Flip: if the real gap needs over ~60 um, move to 50-60 um layers and rework power and layer counts.
3. **Hopper capacity and dose factor:** as drawn the Ø40 hopper has 27.5 g usable against 33 g (10 mm) or 50 g (15 mm) dosed; the T3's 164-174 g load is 94-99 % of its 175 g hopper. Flip: any dose above 2.0x or packing under 0.5 forces a refill or the 60 mm rim or the doser line (~$1,000).
4. **DEM cohesion Gamma = 1 mJ/m2** gives Carney 0.7 g/s, 4-5x slower than the two Carney values re-read (3.3-3.5 g/s). Whether the vibrator pulse sets the dose, and whether the shutter is needed for AlSi10Mg, hinges on it. Flip: Gamma 0.5 or less lets the hopper leak after the brake.
5. **Spread-layer packing 0.5** vs DEM 0.15-0.22 in single layers (no multilayer run). Sets layer mass, the dose target, the overflow (fills at 0.30 packing) and the first-coupon pad layers.
6. **Drying 200 C, 2 h** sizes the vacuum oven (P3, $1,800-2,800); common practice is 90-140 C. Flip: only the oven's top temperature, so low.

## Cheap measurements

- **Day 0, on arrival, in the glovebox bag:** Carney and Hall flow of the bought lot, apparent and tap density (balance P4 + a cup and cylinder, under $200): settles flow, Hausner, and hopper mass capacity.
- **Day 0-1:** fill MK-08 with the lot and weigh the powder at the brim (g per cm3); weigh ten parked strokes at several pulses (`commission.dose_calibration`).
- **Day 1:** one spread layer on a bare plate, weighed against 50 mg (30 um at 0.5): the real layer packing and the first-layer coverage; photograph under raking light.
- Karl Fischer or an oven mass-loss on a sample before and after drying: whether 200 C is needed.

## Design facts

- Beds: Ø40 well (Ø39.8 plate), Ø25 sleeve (Ø24.8 plate, 15 g loads), T3 112 x 51 mm plate with three 104 x 13 mm blanks 11 mm tall (E8 sub-size, 367 layers at 30 um).
- Layer 30 um; AlSi10Mg 2.67-2.68 g/cm3; bed packing 0.50; dose factor 1.8 (design) or 2.0 (control); layer mass on Ø39.8 = 0.050 g.
- Ø40 hopper MK-08: ~30 cm3 outside envelope, 25.9 cm3 inside, slit 1.5 +/- 0.2 mm, lips 1.0 +/- 0.15 mm above the powder plane, 12 V vibration motor QFF-130DHVZ-12290, 3 mm silicone cord. Parked dosing: pulse 0.11 s, brake, choke wait 0.24 s, stroke at 40 mm/s (104 mm/s return), 66.6 mm spread; overflow slot 12.3 cm3 + cup 7.1 cm3.
- T3 hopper MK-28: 30 x 57 x 95 mm, ~125 cm3, 57 mm cord, same 1.5 mm slit; X-LSM150B stage, 140.5 mm used.
- Powder: Carpenter PowderRange AlSi10Mg 20-63 um, 10 kg, $830 (PR 517); spec 20-63 um, 5 wt% >63, 5 vol% <20, O <= 0.10 %.
- DEM: LAMMPS granular, Hertz-Mindlin + JKR (Gamma 1 mJ/m2), sliding 0.5 / 0.4 steel / 0.6 silicone, SDS rolling 0.2, restitution ~0.6, Poisson 0.30, E 5 MPa (hopper) or 1 MPa (strip); hopper coarse-grained l = 6 (D50 0.22 mm), strip at real size, 0.4 mm wide; PSD volume log-normal D50 37 um, sigma_ln 0.32, cut 20-75 um (D10/D50/D90 25.5/37.1/54.8); cord gap 40 um, spread 40 mm/s.
- Atomizer (PR 481): 300 g a run; SEM-measured 15-63 um mass fraction of collected Al powder 1.6-11.7 %, NAB 30.5 %.
