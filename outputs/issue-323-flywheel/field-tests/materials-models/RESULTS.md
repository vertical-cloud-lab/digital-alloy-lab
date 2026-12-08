# Issue #323 field tests: composition and microstructure to property models for flywheel rotors

Run on 2026-12-04, on a CPU-only CI runner with 2 threads. All numbers below come from the scripts in this folder.
Approximations are marked as such.

## Environment and commands

Python 3.12 venv with torch 2.15.0+cpu, mace-torch 0.3.17, chgnet 0.4.2, ase 3.30.0, pymatgen 2026.10.24,
orix 0.15.0, pycalphad 0.12.0, kawin 0.5.0, numpy 2.5.5, scipy 1.18.1 and matplotlib 3.11.2.

```bash
export OMP_NUM_THREADS=2
python mlip_elastic.py --models mace-medium,chgnet,mace-mpa --alloys   # CHGNet alloy step stopped, see below
python mlip_elastic.py --models mace-omat                              # elements only
python mlip_analysis.py                  # -> mlip_summary.csv/.json, fig_mlip_parity.png
python texture_modulus.py                # -> texture_modulus_results.json, fig_texture_modulus.png
python fe_tib2_bounds.py                 # -> fe_tib2_bounds.csv, fe_tib2_results.json, fig_fe_tib2_bounds.png
python steel_equations.py                # -> steel_equations_results.json, fig_hardenability.png
# CALPHAD (the database is downloaded to /tmp, not committed; URL and sha256 are in the sanitizer)
python -I sanitize_matcalc_tdb.py /tmp/data/matcalc/mc_fe_v2062.tdb /tmp/data/matcalc/clean/mc_fe_clean.tdb
python -I calphad_steels.py /tmp/data/matcalc/clean/mc_fe_clean.tdb   # -> calphad_results.json, fig_calphad_4340.png
python kawin_example.py                  # -> kawin_example_results.json
```

The models that were downloaded went to `~/.cache/mace/`:

| Model | File |
|---|---|
| MACE-MP-0 "medium" | `2023-12-03-mace-128-L1_epoch-199.model` |
| MACE-MPA-0 "medium-mpa-0" | `mace-mpa-0-medium.model` |
| MACE-OMAT-0 "medium-omat-0" | `mace-omat-0-medium.model` |

CHGNet 0.3.0 weights ship with the chgnet package.

## 1. Universal ML interatomic potentials: single-crystal elastic constants

**Method.** The cell is relaxed with ASE `FixSymmetry` and `FrechetCellFilter` (fmax 1e-4 eV/Å). The six Voigt strains are
applied at −0.5, −0.25, +0.25 and +0.5 %. For the multi-atom cells (Ti, TiB2) the ions are relaxed at each strain, and
C_ij is the slope of a linear fit of stress against strain. MACE runs in float64; CHGNet uses its default float32.
Polycrystal moduli are pymatgen Voigt-Reuss-Hill averages.

The method was checked independently. For MACE-MP-0 Fe, an E–V Birch–Murnaghan fit gives B = 74 GPa, close to the
stress-fit (C11+2C12)/3 = 68 GPa, and energy-based C11−C12 = 38.8 GPa matches the stress fit (38.7 GPa). Ti C66 from
energies is −10.9 GPa, against −10.8 GPa from stresses.

**Experimental references (GPa, room temperature):**

| Material | Source |
|---|---|
| Fe | Rayne & Chandrasekhar, Phys. Rev. 122, 1714 (1961) |
| Ni | Alers, Neighbours & Sato, J. Phys. Chem. Solids 13, 40 (1960) |
| Al | Kittel / Simmons & Wang tabulation |
| α-Ti | Fisher & Renken, Phys. Rev. 135, A482 (1964) |
| TiB2 | Spoor et al., APL 70, 1959 (1997) |

These are the values given in the brief. I did not re-check them against the originals (no full text was retrieved).
Independent measurements of TiB2 scatter widely, especially C12 and C13. The NIST evaluation (Munro 2000) gives
polycrystal E = 565 GPa, against 579 GPa for the VRH average of Spoor's constants.

| Material | C_ij | Exp. | MACE-MP-0 | MACE-MPA-0 | MACE-OMAT-0 | CHGNet |
|---|---|---|---|---|---|---|
| Fe | C11 | 231.4 | 94 (-60%) | 295 (+28%) | 416 (+80%) | 107 (-54%) |
|  | C12 | 134.7 | 55 (-59%) | 163 (+21%) | 227 (+69%) | 115 (-15%) |
|  | C44 | 116.4 | 105 (-10%) | 130 (+12%) | 105 (-10%) | 106 (-9%) |
|  | **E_VRH** | **211** | **129 (-39%)** | **257 (+22%)** | **271 (+28%)** | **73 (-65%)** † |
| Ni | C11 | 246.5 | 278 (+13%) | 291 (+18%) | 281 (+14%) | 285 (+16%) |
|  | C12 | 147.3 | 177 (+20%) | 178 (+21%) | 169 (+15%) | 189 (+28%) |
|  | C44 | 124.7 | 98 (-22%) | 136 (+9%) | 125 (+0%) | 114 (-9%) |
|  | **E_VRH** | **223** | **201 (-10%)** | **249 (+12%)** | **237 (+6%)** | **216 (-3%)** |
| Al | C11 | 108.2 | 85 (-21%) | 115 (+6%) | 106 (-2%) | 53 (-51%) |
|  | C12 | 61.3 | 53 (-14%) | 65 (+6%) | 51 (-18%) | 40 (-35%) |
|  | C44 | 28.5 | 25 (-11%) | 29 (+3%) | 33 (+15%) | 3 (-89%) |
|  | **E_VRH** | **71** | **57 (-19%)** | **74 (+4%)** | **80 (+13%)** | **12 (-83%)** |
| α-Ti | C11 | 162.4 | 82 (-50%) | 193 (+19%) | 163 (+1%) | 101 (-38%) |
|  | C12 | 92.0 | 103 (+12%) | 152 (+65%) | 120 (+31%) | 83 (-9%) |
|  | C13 | 69.0 | 68 (-1%) | 100 (+44%) | 75 (+9%) | 65 (-5%) |
|  | C33 | 180.7 | 109 (-40%) | 226 (+25%) | 227 (+25%) | 74 (-59%) |
|  | C44 | 46.7 | 9 (-81%) | 43 (-7%) | 49 (+4%) | 8 (-84%) |
|  | **E_VRH** | **115** | **78 (-32%)** † | **98 (-15%)** | **104 (-9%)** | **28 (-76%)** |
| TiB2 | C11 | 660.0 | 532 (-19%) | 737 (+12%) | 738 (+12%) | 385 (-42%) |
|  | C12 | 48.0 | 169 (+253%) | 109 (+127%) | 129 (+170%) | 255 (+432%) |
|  | C13 | 93.0 | 189 (+103%) | 136 (+46%) | 110 (+18%) | 206 (+121%) |
|  | C33 | 432.0 | 422 (-2%) | 407 (-6%) | 443 (+2%) | 434 (+0%) |
|  | C44 | 260.0 | 150 (-42%) | 319 (+23%) | 293 (+13%) | 67 (-74%) |
|  | **E_VRH** | **579** | **399 (-31%)** | **634 (+10%)** | **629 (+9%)** | **201 (-65%)** |

† The tensor is not positive definite, so the crystal is mechanically unstable in that model and its VRH value is not
meaningful. This happens for CHGNet Fe (C11 < C12, minimum eigenvalue −7.4 GPa) and MACE-MP-0 α-Ti (relaxed-ion
C66 = −10.8 GPa; clamped-ion 14.7 GPa, so the soft internal shuffle makes hcp Ti unstable along the Burgers path).

| | MACE-MP-0 | MACE-MPA-0 | MACE-OMAT-0 | CHGNet |
|---|---|---|---|---|
| MAE over all C_ij (GPa) | 54 | 33 | 35 | 71 |
| Mean \|error\| of E_VRH | 26 % | 12 % | 13 % | 59 % |
| Lattice parameter error | ≤ 0.5 % | ≤ 1.1 % | ≤ 1.9 % | ≤ 0.7 % |
| Fe E/ρ (MJ/kg; experiment 26.8) | 16.1 | 32.9 | 33.6 | 9.1 |

Full rows are in `mlip_summary.csv`.

**Magnetism.** MACE gives no magnetic moments. CHGNet gives 2.44 μB for bcc Fe (experiment about 2.2 μB) but
0.07 μB for Ni (experiment about 0.6 μB). CHGNet's PES is also non-harmonic at these strains. Energy-based Al C44
moves from 2.2 to 8.4 GPa between 0.25 % and 2 % strain, and Fe C′ stays at or below zero.

**Alloying trend.** These are random bcc 54-atom supercells, ±0.5 % strains, ionic relaxation, cubic-averaged.

| Model | Fe (same supercell) | Fe-9.3 at.% Ni (2 configurations) | Fe-9.3 at.% Co |
|---|---|---|---|
| MACE-MP-0 | E_VRH 128.6 GPa | 0.0 % and −0.4 % | +4.6 % |
| MACE-MPA-0 | 256.6 GPa | −10.3 % and −9.7 % | +2.3 % |

The CHGNet alloy step was stopped after more than 5 minutes per supercell. Its bcc Fe is unstable, so a trend from it
would mean nothing. MACE-OMAT-0 alloys were not run, for lack of time. Configuration-to-configuration scatter is about
0.5 %. The measured trend I would validate against is Speich, Schwoeble & Leslie, Metall. Trans. 3, 2031 (1972),
doi:10.1007/BF02643211 (Fe–Ni, Fe–Co and others, 0–10 at.%). I could not retrieve its numbers here, so no experimental
comparison of the trend is claimed.

**Verdict: works, but not accurate enough to screen alloying effects on modulus out of the box.**
- The tools install, run and give tensors in seconds per element on a CPU.
- Errors on E of pure elements are 4–39 % for the MACE family and up to 83 % for CHGNet, and their sign varies by
  model. MACE-MP-0 softens; MPA-0 and OMAT-0 stiffen Fe by 22–28 %.
- The two MACE models disagree on the Fe–Ni trend (0 % against −10 %), which is larger than the 1–5 % effects to be
  screened.
- MACE-MPA-0 or OMAT-0 could be used for relative ranking only after fine-tuning on, or calibration against, DFT or
  measured elastic data for Fe alloys. CHGNet 0.3.0 and MACE-MP-0 medium should not be used for elastic constants of
  these metals.
- Plain DFT (PBE) would also need checking for magnetic Fe.

`fig_mlip_parity.png` shows the parity plots.

## 2. Texture to modulus (orix plus Voigt/Reuss/Hill averaging, experimental single-crystal C_ij)

**Method.** Orientation sets (20 000 grains) come from orix `Rotation.random`, `from_align_vectors` and
`from_axes_angles`. Each texture is computed as an ideal fibre and with a 10° Gaussian spread. The averages are tensor
Voigt `<C>`, Reuss `<S>` and Hill `(C_V + S_R^-1)/2`. The sample frame is z = ND (disk axis), with x = RD and y = TD in
the disk plane.

**bcc Fe.** The Zener ratio is A = 2C44/(C11−C12) = 2.41. Single-crystal values are E<100> = 132, E<110> = 220 and
E<111> = 283 GPa.

| Texture (10° spread) | E in-plane (RD) | E axial (ND) | Δf in-plane | Δf axial |
|---|---|---|---|---|
| random (Hill; Voigt/Reuss 227/195) | 211 | 211 | 0 | 0 |
| <111>∥ND γ-fibre | 232 | 275 | +4.8 % | +14.1 % |
| <100>∥ND (AM build direction) | 179 | 139 | −8.0 % | −18.8 % |
| <110>∥RD α-fibre | RD 232, TD 219, 45° 202 | 218 | +4.9 / +1.8 / −2.1 % | +1.7 % |

Ideal fibres move the values a little further. <111>∥ND gives 234 in-plane and 283 axial GPa (+5.3 % and +15.9 % in
f). <100>∥ND gives 175 and 132 GPa (−8.9 % and −20.8 % in f).

**α-Ti.** Random texture gives 115 GPa. The single crystal gives 143 GPa along c and 104 GPa in the basal plane. A basal
fibre (c∥ND) gives 104 in-plane and 143 axial GPa (Δf −4.6 % and +11.8 %).

**Verdict: works.** orix handles the orientation sampling, and the averaging is about 40 lines of numpy. Random-texture
Hill E for Fe, 211 GPa, matches handbook polycrystal values (about 208–211 GPa). Limitations:
- Voigt/Reuss/Hill ignore grain shape and grain-to-grain interaction; self-consistent or FFT models would narrow the
  bounds.
- No measured EBSD or ODF data were used. These are idealised textures.

The frequency shifts use f ∝ √E at fixed density. Disk plate modes follow the in-plane modulus; shaft bending follows
the axial modulus. See `fig_texture_modulus.png`.

## 3. Fe–TiB2 high-modulus steel: bounds

**Inputs.**
- Fe: E = 211 GPa (the Hill value from task 2), ν = 0.29, ρ = 7.874 g/cm³.
- TiB2: E = 565 GPa, ν = 0.108, ρ = 4.500 g/cm³, from Munro, J. Res. NIST 105, 709 (2000),
  doi:10.6028/jres.105.057. The brief's 560 / 0.11 / 4.52 lie within its stated uncertainty.

TiB2 is stiffer in both K and G, so the Hashin–Shtrikman bounds are valid in their standard form.

| TiB2 vol % | HS lower–upper E (GPa) | Voigt / Reuss E | ρ (g/cm³) | E/ρ, HS midpoint (MJ/kg) | E/ρ gain | f gain ∝ √(E/ρ) |
|---|---|---|---|---|---|---|
| 0 | 211 | 211 / 211 | 7.87 | 26.8 | 0 | 0 |
| 5 | 221–224 | 229 / 218 | 7.71 | 28.9 | +7.9 % | +3.9 % |
| 10 | 232–238 | 246 / 225 | 7.54 | 31.2 | +16.3 % | +7.8 % |
| 12.5 | 238–245 | 255 / 229 | 7.45 | 32.3 | +20.7 % | +9.9 % |
| 15 | 243–252 | 264 / 233 | 7.37 | 33.6 | +25.3 % | +11.9 % |
| 20 | 255–266 | 282 / 241 | 7.20 | 36.2 | +35.0 % | +16.2 % |
| 30 | 280–296 | 317 / 260 | 6.86 | 41.9 | +56.5 % | +25.1 % |

**Validation against measurements.**
- Tanaka, Oshima & Saito, Tetsu-to-Hagane 84, 747 (1998), doi:10.2355/tetsutohagane1955.84.10_747, measured 289 and
  293 GPa at 30 vol % TiB2 in bending tests. Both fall inside the HS band (280–296).
- The brief's commercial-HMS value, about 240 GPa near 12–13 vol %, falls inside the HS band (238–245). I did not
  independently find the primary source for 240 GPa.
- Springer et al., Sci. Rep. 7, 2757 (2017), doi:10.1038/s41598-017-02861-3, report about 13 vol % TiB2 and roughly
  25 % higher specific modulus than conventional structural metals (about 26 GPa cm³/g). That agrees with the
  20.7–25 % here.

**Verdict: works.** It is a closed-form model and is accurate enough for design screening. Limitations: it ignores
particle shape, clustering, porosity and texture, and the matrix modulus falls slightly with solutes. See
`fig_fe_tib2_bounds.png`.

## 4. Steel metallurgy equations

### (a) Hardenability (ASTM A255 multiplying factors)

**Method.**
- The carbon base is for ASTM grain size 7, in inches. Alloy factors are, for Mn ≤ 1.20, 1 + 3.3333 Mn, and Si 1 + 0.7 Si,
  Ni 1 + 0.363 Ni, Cr 1 + 2.16 Cr, Mo 1 + 3.00 Mo, Cu 1 + 0.365 Cu, V 1 + 1.73 V. These are the polynomial forms of
  A255 Table 5 as I recall them, and should be checked against the current A255 edition.
- D_I is converted to the largest round, or plate, with 50 % martensite at its centre. I did this by equating the
  centre half-temperature time of the ideally quenched bar with that of the real section. The series solutions for an
  infinite cylinder and slab use Bi = H × size, with Grossmann H in 1/in. Thermal diffusivity cancels.
- The H values are classic table values: oil 0.35 and 0.5, water 1.0 and 2.0.
- This is an approximation to Grossmann's charts. For a slab under ideal quench it gives a round-equivalent of about
  1.37 × thickness.

| Steel (nominal wt %) | D_I | Ms (Andrews) | Ac1 / Ac3 (Andrews) | Plate thickness through-hardened: oil H 0.35 / 0.5, water H 1.0 / 2.0 | 150 mm disk? |
|---|---|---|---|---|---|
| AISI 4340 (0.40C-0.70Mn-0.25Si-1.80Ni-0.80Cr-0.25Mo) | 168 mm (6.6 in) | 305 °C | 706 / 773 °C | 72 / 83 / 100 / 110 mm | **no** |
| 300M (0.42C-0.75Mn-1.60Si-1.80Ni-0.80Cr-0.40Mo-0.08V) | 464 mm (18.3 in)* | 294 °C | 745 / 844 °C | 275 / 292 / 314 / 326 mm | yes* |
| 4330V mod. (0.30C-0.85Mn-0.25Si-1.80Ni-0.85Cr-0.42Mo-0.08V) | 224 mm (8.8 in) | 341 °C | 705 / 804 °C | 108 / 121 / 140 / 151 mm | only with violent water quench |
| 26NiCrMoV14-5 (0.26C-0.30Mn-0.05Si-3.5Ni-1.5Cr-0.4Mo-0.10V) | 183 mm (7.2 in)** | 337 °C | 687 / 779 °C | 82 / 94 / 111 / 122 mm | no (to 50 % martensite) |

To through-harden a 150 mm plate needs D_I = 286, 265, 238 or 223 mm for H = 0.35, 0.5, 1.0 or 2.0.

\* The multiplicative factors become unreliable for deep-hardening, high-Si/Mo/V steels, so treat 300M's D_I as
optimistic. The V factor also assumes V is dissolved at the austenitizing temperature.

\*\* Ni = 3.5 % is outside the 2.0 % range of the Ni factor (extrapolated). Heavy NiCrMoV rotor forgings are designed
to through-harden to **bainite**, not 50 % martensite, so this criterion is conservative for them.

Maraging 18Ni(300) is air-hardening (Fe–Ni lath martensite). D_I and Andrews' formulas do not apply to it.

### (b) Ms, Koistinen–Marburger retained austenite, dimensional stability

**Equations.**
- Ms = 539 − 423C − 30.4Mn − 17.7Ni − 12.1Cr − 7.5Mo (Andrews, JISI 203, 721, 1965).
- Ac1 = 723 − 10.7Mn − 16.9Ni + 29.1Si + 16.9Cr.
- Ac3 = 910 − 203√C − 15.2Ni + 44.7Si + 104V + 31.5Mo.
- f_RA = exp[−0.011 (Ms − T_q)] (Koistinen & Marburger, Acta Metall. 7, 59, 1959).

**Retained austenite after quenching to 20 °C:** 4340 4.3 %, 26NiCrMoV14-5 3.1 %, 300M 4.9 %, 4330V 2.9 %.
After −80 °C: 4340 1.4 %, NiCrMoV 1.0 %.

**Baseline disk** (materials.json): R = 0.8 m, t = 0.15 m, 2368 kg. With 4340 and a centre stress of 0.6 σy
(600 MPa), the solid-disk ω_max is 539 rad/s (5146 rpm, 431 m/s tip speed). If all the retained austenite transforms in
service (ΔV/V ≈ 4 % × fraction, linear ≈ 1/3):

| Steel, quench temperature | f_RA | Radial growth at r = 0.8 m | e for 10 % cos θ asymmetry | ISO 21940 G at ω_max / at 0.5 ω_max | Unbalance force at ω_max |
|---|---|---|---|---|---|
| 4340, 20 °C | 4.3 % | 0.46 mm | 15 μm | G 8.3 / 4.2 | 10.6 kN |
| 4340, −80 °C | 1.4 % | 0.15 mm | 5.1 μm | G 2.8 / 1.4 | 3.5 kN |
| 26NiCrMoV14-5, 20 °C | 3.1 % | 0.33 mm | 11 μm | G 5.9 / 2.9 | 7.5 kN |
| 26NiCrMoV14-5, −80 °C | 1.0 % | 0.11 mm | 3.6 μm | G 2.0 / 1.0 | 2.5 kN |

The eccentricity is e = a ε R / 3 for u_r = ε r (1 + a cos θ). This is a mass-redistribution estimate that ignores
compatibility stresses, so treat it as approximate.

For comparison, the ISO 1940/21940 example tables put flywheels at G 6.3 and turbine and generator rotors at G 2.5.
Energy-storage rotors are typically balanced tighter still.

**Caveats.** Koistinen–Marburger assumes a fast, complete quench. A heavy section forms bainite, and tempering at
≥ 500 °C decomposes most retained austenite. The dimensional risk is therefore mainly for low-temper, high-strength
conditions.

**Verdict: works.** These are closed-form equations with uncertainty of roughly ±25 °C on Ms and ±20 % on D_I. See
`fig_hardenability.png`.

## 5. CALPHAD and precipitation (pycalphad 0.12, kawin 0.5)

**Database.** MatCalc open steel database `mc_fe` v2.062 (TU Wien), released under ODbL 1.0 / DbCL 1.0. It is
downloaded from matcalc.at (URL and sha256 in `sanitize_matcalc_tdb.py`). It is 489 KB, so it was not committed.
pycalphad could not read it as shipped. The errors, in order, were:
1. `UnicodeDecodeError` (latin-1 author names);
2. `ParseException ... REFERENCE_ELEMENT FE`;
3. unknown parameter type `HMVA(...)`;
4. typos `G(G_PHASE;FE:CU:SI;0)` and `6000.00.00`;
5. a missing `!` that glued two PARAMETER commands together;
6. an inline `$` comment that hid a `!`;
7. after loading, `TypeError: 'NoneType' object is not iterable` in `filter_phases`, from phase MNB4 left without
   constituents.

`sanitize_matcalc_tdb.py` fixes or drops these. It drops 7 unparseable commands (Pd–Mn, MnB4 and BCC_DISL), the
MatCalc-only ADD_COMPOSITION_SET and ATTACH_CONTRIBUTION commands (which loses the BCC_B2 order/disorder coupling), and
the HMVA vacancy parameters. After that, the database loads in about 15 s with 132 phases.

**AISI 4340**, metastable equilibrium with graphite suspended, phases FCC/BCC/cementite/M23C6/M7C3/M6C/M2C(HCP)/ξ/Laves/
σ/μ, on a 10 K grid:
- Ae1 ≈ 670 °C and Ae3 ≈ 730–740 °C. Andrews' empirical Ac1/Ac3 are 706/773 °C. Ac values sit above Ae, and the
  difference is about 35–40 K.
- At 550 °C: ferrite 92.3 %, cementite 6.8 %, M6C 0.9 % (mole of atoms). M23C6 appears only in the intercritical range.
- With graphite allowed, 1.1 % graphite plus 2.0 % M7C3 and 0.7 % M6C appear at 550 °C. That is not what forms in
  quenched-and-tempered 4340, which is why graphite is suspended.
- Each run takes 12–30 s. See `fig_calphad_4340.png`.

**18Ni(300) maraging** (Fe-18.5Ni-9Co-4.8Mo-0.6Ti-0.1Al), equilibrium only:
- At 480 °C: BCC 66 %, "GAMMA_PRIME" (an L12 model allowing Fe/Ni) 24 %, μ 6 %, FCC 3 %. No η-Ni3Ti, although the
  ETA phase (Ni3Ti, sites 3:1) is in the database and was considered.
- At 820 °C, where the real alloy is solution-treated to single-phase austenite, it still predicts 3 % γ′ and 2.7 % μ.
- So mc_fe as sanitized is **not reliable for maraging chemistries**.
- Ni3Ti/Ni3Mo precipitation kinetics were **not attempted**. kawin needs mobility data in a TDB it can read; mc_fe's
  mobility file is MatCalc `.ddb`, which I did not convert within the 15-minute cap.

**kawin** ran its documented example `01_Binary_Precipitation` (Al3Zr in Al-0.4 at.% Zr at 450 °C, with the bundled
Al–Zr TDB). After 25 h it gives mean radius 4.4 nm, 3.95×10²² m⁻³ and volume fraction 1.55 %, in a 80–92 s solve.

**Verdicts.**
- **pycalphad with mc_fe works for low-alloy steels**, after the sanitizer and with graphite suspended. Phase
  boundaries are plausible but about 40 K below Andrews' Ac values and unvalidated against measured Ae1/Ae3.
- **For maraging it gives implausible equilibria.**
- **kawin works** for its own example. Applying it to rotor steels needs mobility data and interfacial energies that we
  do not have in an open, readable form.

## What this means for flywheel rotor metallurgy

- **Stiffness from alloying is a small lever and current universal MLIPs cannot resolve it.** Substitutional alloying
  moves E of steel by a few percent. Pure-element E errors are 4–39 % (MACE family) to 83 % (CHGNet), and the models
  disagree on the Fe–Ni trend. Measured data (Speich et al. 1972) or DFT remain the reference for composition effects
  on modulus.
- **Texture and reinforcement are the big levers.** In Fe (A = 2.41), a <111>∥ND γ-fibre raises in-plane E by
  about 10 % and axial E by about 30 %. The <100>∥ND fibre typical of AM build directions cuts in-plane E by 15–17 % and
  axial E by about 35 %, a −8 % / −19 % shift in natural frequency. A disk printed or rolled with uncontrolled texture
  can therefore shift rotor modes by more than any alloy addition. An α-fibre also makes the in-plane modulus vary
  around the circumference (202–232 GPa), which splits mode pairs.
- **Fe–TiB2 HMS gives a predictable gain.** At 12.5 vol %, E is 238–245 GPa and E/ρ rises 21 %, which is +10 % in
  frequency at fixed geometry. This is bounded tightly enough by Hashin–Shtrikman to use in design screening, with
  ductility and fatigue still to be checked.
- **Through-hardening a 150 mm disk is the binding metallurgical constraint.** On the ideal-diameter criterion, 4340
  reaches 50 % centre martensite only to about 83 mm plate in oil and about 110 mm in agitated water. 4330V needs a
  violent water quench. 300M or a NiCrMoV rotor steel designed for a bainitic through-section are the realistic routes;
  a hollow or rim-and-hub design is the other.
- **Retained austenite is a dimensional-stability and balance risk.** About 3–4 % as-quenched, if it transforms in
  service, grows the 0.8 m disk radially by 0.3–0.5 mm. That is comparable to magnetic-bearing and motor air gaps. A
  10 % non-uniformity is an unbalance of G 6–8 at full speed, worse than the G 2.5 typical of turbine-class rotors. A sub-zero treatment
  (−80 °C: G 2–2.8) and a ≥ 500 °C temper remove most of it.
