# Powder stream, shielding gas and chamber purge (issue 469)

Reduced-order models of the custom copper DED head and chamber: where the powder goes, how much oxygen reaches the
melt pool, and how long the 0.4 m³ chamber takes to purge. Every number below comes from a script in this folder,
a cited source, or is labeled "estimate". Flows are standard L/min at 20 °C and 101.325 kPa, converted to the
lab's 86 kPa (Provo, about 1,400 m; estimate) inside the scripts.

## Answers first

**Powder stream** ([`stream.py`](stream.py), [`run_stream.py`](run_stream.py),
[`figures/stream_waist.png`](figures/stream_waist.png), [`figures/stream_catchment.png`](figures/stream_catchment.png)).
The lab's C63000 powder is sieved to 45-150 µm. The 4-jet head has an estimated geometry: four 1.2 mm jets at 27.5°,
meeting 14 mm below the exit.

| Head | Carrier (L/min) | Waist D86 (mm) | Focus below exit (mm) | Caught by a 1 / 2 / 3 mm pool at the focus | at ±1 mm standoff error | at ±2 mm |
|---|---|---|---|---|---|---|
| 4-jet | 3 | 2.63 | 14.0 | 26 / 69 / 93% | 20 / 59-60 / 87% | 8-11 / 34-40 / 68-70% |
| 4-jet | 4.5 | 2.65 | 13.9 | 26 / 68 / 92% | 20 / 58-60 / 85-87% | 9-10 / 35-37 / 67-69% |
| 4-jet | 6 | 2.66 | 13.9 | 25 / 68 / 92% | 19-20 / 57-60 / 85-87% | 9-10 / 36 / 66-69% |
| annular (0.6 mm slit) | 3 | 4.64 | 15.0 | 9 / 32 / 57% | 7-10 / 27-34 / 50-59% | 5-10 / 19-33 / 39-58% |
| annular | 6 | 4.89 | 13.9 | 9 / 30 / 54% | 8 / 28 / 52% | 6-7 / 22-24 / 44-45% |

- **The 4-jet waist is about 2.6 mm wide, and that does not change with carrier flow or particle size**
  (2.62-2.71 mm from the 45-63 µm to the 125-150 µm cut). The particles are heavy enough to fly almost
  ballistically from the jet exits: shield flow (5-15 L/min), turbulence and how the jets' gas fields are combined
  change the waist by under 2%.
- **What sets the waist is the spread of directions at the jet exits.** It is 2.1° rms for Fraunhofer's precision
  3-jet nozzle (measured). At 1.5° the waist would be 2.1 mm (84% caught by a 2 mm pool), and at 3.5° it would be
  4.1 mm (39%). An unbranded head's divergence is unknown. The annular slit, calibrated on two Precitec nozzles,
  spreads 4.6°, and that is why it catches less than half as much.
- **Standoff tolerance:** a 2 mm pool catches 68% at the focus, 58-60% at ±1 mm and 35-37% at ±2 mm.
- **Laser attenuation by the powder** (Beer-Lambert): 1.5-1.7% of the beam at 5 g/min and 3.0-3.4% at 10 g/min
  (4-jet, 4.5 L/min; 2.3% at 5 g/min with a 3 L/min carrier).
- **In-flight heating at 1 kW is small in the IR:** particles arrive at a mean of 39-119 °C at 1070 nm (Cu, NAB
  and CuNi, polished to oxidized). At 450 nm they arrive at 212-314 °C, and 10-27% pass 500 °C. None melt.
  Blue light therefore preheats the powder by 10-17% of the enthalpy it needs to melt, and IR does essentially
  nothing.
- **Decisions this affects:**
  1. **Powder efficiency and feed rate.** A 2 x 0.5 mm bead at 10 mm/s deposits 4.6 g/min of NAB. At best 68% of
     the feed lands in a 2 mm pool, and Donadello's measured capture was well below the geometric catchment, so
     plan on at least 7 g/min of feed and 30-50% overspray to recover.
  2. **Height control.** Keep the standoff within ±1 mm, either by measuring layer height or with a closed-loop
     Z: beyond that the catchment falls fast.
  3. **Nozzle.** Prefer discrete jets over an annular slit for 2 mm beads.
  4. **Measure before trusting these numbers.** Shoot powder at a slide at a few heights, or film it with a laser
     sheet, to get the lab head's real divergence. It moves the waist from 2.1 to 4.1 mm.



**Oxygen at the melt pool** ([`shield.py`](shield.py), [`run_shield.py`](run_shield.py),
[`figures/shield_o2.png`](figures/shield_o2.png)). With the lab's 4-jet head at 14 mm standoff:

| Carrier / central gas (L/min) | Open air, local shield only (ppm O2) | In a 500 ppm chamber | In a 100 ppm chamber |
|---|---|---|---|
| 3 / 15 | 1,900 (340-6,400) | 9 | 6 |
| 3 / 10 | 3,600 (650-12,000) | 14 | 7 |
| 3 / 5 | 8,100 (1,500-28,000) | 24 | 9 |
| 4.5 / 15 | 11,000 (2,900-24,000) | 32 | 10 |
| 4.5 / 10 | 19,000 (5,000-40,000) | 50 | 14 |
| 6 / 10 | 36,000 (13,000-62,000) | 91 | 22 |
| 6 / 5 | 53,000 (19,000-90,000) | 130 | 29 |

The range is the model band (transition Reynolds number ±30% and the ambient share of the entrained gas 0.25-0.75).
Moving the head from 8 to 20 mm raises the open-air values about 1.6x. Chamber values are a floor: see validation.

- **What the alloys need.** This study's commissioning targets are CuNi below 500 ppm O2 and NAB below 100 ppm,
  because aluminum oxide films hurt layer bonding ([`../../design/architecture.md`](../../design/architecture.md),
  labeled estimates there). Commercial chamber DED machines quote 50-100 ppm (InssTek ≤ 50, Meltio 50,
  FormAlloy < 100 ppm; PR 245 survey). We hold pure Cu to the NAB target (estimate): oxide on the pool and on
  the powder raises absorptance unevenly and leaves Cu2O at the bead boundaries.
- **Verdict: local shielding is not enough for any of the three alloys with this head.** In open air the pool
  sees 1,900 ppm at best (3 L/min carrier, 15 L/min central gas) and 10,000-50,000 ppm at the carrier flows a
  4-jet head usually needs. That is 4x the CuNi target and 20x the NAB target at best. Arc welders do weld CuNi
  and NAB under a torch cup, but the DED head is worse: its carrier jets are fast, thin and pointed across the
  axis, so they pull air into the focus, and the powder brings far more hot surface than a wire.
- **Oxygen pickup** (mass-transfer upper bound): each 1,000 ppm O2 at the pool adds at most 4.6 ppm O by mass
  through the pool itself and 77 ppm counting the hot deposit behind it (above about 500 °C, 50 mm², estimate),
  against about 300 ppm already in the powder (target in [`../../lab-fit/feedstock.md`](../../lab-fit/feedstock.md)).
  Open air at 2,000-20,000 ppm can add 150-1,500 ppm, which is as much as or more than the powder's own oxygen.
  In the chamber it adds about 10 ppm or less.
- **Decision it affects:** keep the sealed, purged chamber (already the design) and gate the laser on the chamber
  O2 analyzer at the alloy's limit, not on the nozzle gas. Keep carrier flow at 3-4 L/min (O2 rises about 10x from
  3 to 6 L/min). Purge the powder hopper and use metal or low-permeability carrier lines: Keller's in-chamber data
  (below) suggest the carrier path, not the chamber, sets the pool O2 once the chamber is clean.

**Chamber purge and leaks** ([`purge.py`](purge.py), `out/purge.json`). From air with welding-grade argon (5 ppm
O2, estimate) at 100 L/min:

| Chamber gas volume | To 500 ppm | To 100 ppm | Argon used (500 / 100 ppm) |
|---|---|---|---|
| 0.40 m³ (task value), well mixed | 20.5 min | 26.1 min | 2.1 / 2.6 std m³ |
| 0.40 m³, mixing efficiency 0.7 | 29.3 min | 37.3 min | 2.9 / 3.7 std m³ |
| 0.372 m³ (design: 850 x 750 x 600 mm less fixtures), well mixed | 19.1 min | 24.3 min | 1.9 / 2.4 std m³ |
| 0.40 m³, 15% dead volume exchanging at 5% of the flow (two-zone) | 39 min | 57 min | 3.9 / 5.7 std m³ |

Times scale inversely with flow (50 or 200 L/min double or halve them) while the argon used stays the same.
The well-mixed values match the design's `gas_budget.py` (19 and 24 min, 1.9 and 2.4 std m³) to within 1%.

- **Door seal.** During deposition (25 L/min process flow, design estimate) a 2.5 m door seal 15 mm deep with a
  uniform gap h gives a steady chamber level of:

  | Gap h | -1 Pa (suction) | 0 Pa | +1 Pa | +3 Pa | +10 Pa |
  |---|---|---|---|---|---|
  | 0.05 mm | 111 ppm | 89 ppm | 70 ppm | 42 ppm | 8 ppm |
  | 0.1 mm | 387 ppm | 173 ppm | 59 ppm | 8 ppm | 5 ppm |
  | 0.2 mm | 2,600 ppm | 340 ppm | 6 ppm | 5 ppm | 5 ppm |
  | 0.5 mm | 34,000 ppm | 840 ppm | 5 ppm | 5 ppm | 5 ppm |

  A small overpressure beats a tight seal: +3 Pa holds 100 ppm with any gap up to 0.5 mm (the 25 L/min process
  flow can hold +5 Pa through a 0.5 mm gap and about +80 Pa through 0.2 mm). Suction is what ruins it: a 0.2 mm
  gap at -1 Pa reaches 2,600 ppm. Argon is heavier than air, so the top of a 0.6 m chamber sits 2.3 Pa below
  its bottom.
- **Decision it affects:** purge at 100 L/min through a low diffuser with the exhaust high (argon fills from the
  bottom), allow 25-40 min and about 3-4 std m³ per purge to 100 ppm, and hold at least +3 Pa at the top of the
  chamber (+5 Pa at the floor) with a check valve or bubbler on the exhaust. Never let the exhaust fan pull the
  chamber below room pressure.

## 1. Powder stream

**Method** ([`stream.py`](stream.py)).

- **Gas:** each carrier jet and the central jet is a self-similar round turbulent jet (Pope, *Turbulent Flows*,
  2000):
  - centerline speed U_c = U_0 min(1, 5.8 d/s);
  - half-width 0.094 s, with a Gaussian profile;
  - turbulence u' = 0.25 U_c and an integral scale of 0.4 half-widths.

  Overlapping jets add by momentum flux (Reichardt's superposition). Adding velocities instead, or keeping only
  the fastest jet, is run as a bound. The gas is argon at 86 kPa and 20 °C.
- **Particles:**
  - drawn by mass from a split lognormal through the lab C63000 lot (D10/D50/D90 = 45.8/103.7/208.5 µm,
    [`../../lab-fit/feedstock.md`](../../lab-fit/feedstock.md)) and truncated to 45-150 µm;
  - accelerated along a 40 mm channel by 1D drag from the hose speed;
  - leaving each jet with a Gaussian spread of direction (2.1° rms per axis for discrete jets, from Donadello's
    measured 6° half-angle holding 98%; 4.6° for an annular slit, calibrated below);
  - moved under Schiller-Naumann drag and gravity with an exponential integrator, and dispersed by a discrete
    random walk in the jet turbulence.
- **Outputs:**
  - waist: the D86 diameter (86% of the mass, the 1/e² equivalent) at 0.25 mm planes;
  - catchment: the mass fraction inside a centered circle on the plane of the work surface;
  - attenuation: Beer-Lambert with extinction efficiency 1 through a Gaussian beam (1.5 mm at the work plane,
    converging, estimate), counting only the powder above the work surface;
  - heating: lumped, through the alloy's enthalpy (from [`../wall/props.py`](../wall/props.py)), with particle
    absorptances for polished and oxidized surfaces taken from the melt-pool study (estimates for CuNi and NAB).

**Validation.**

| Case | Model | Measured | Error |
|---|---|---|---|
| Precitec annular No. 1 (Doubenskaia et al. 2021, doi:10.1016/j.surfcoat.2020.126672, tabulated in Liu et al. 2021, doi:10.3390/cryst11111306), uncalibrated 2.1° | waist 1.74 mm, focus 9.59 mm | waist 3.4 ± 0.3 mm, focus 9.1 ± 0.3 mm | waist -49%, focus +0.5 mm |
| Precitec No. 2, uncalibrated | waist 1.93 mm, focus 9.54 mm | 3.9 ± 0.3 mm, 9.3 ± 0.3 mm | waist -50%, focus +0.2 mm |
| No. 1 with the slit divergence calibrated to 4.6° | 3.40 mm, 9.09 mm | 3.4 mm, 9.1 mm | fitted |
| **No. 2, held out, 4.6°** | **3.79 mm, 9.14 mm** | **3.9 ± 0.3 mm, 9.3 ± 0.3 mm** | **-2.7%, -0.16 mm** |
| Fraunhofer ILT 3-jet (Donadello et al. 2022, doi:10.1016/j.optlaseng.2021.106817), 2.1°: catchment at 12 mm in a 1.2 / 1.5 / 2.0 mm circle | 34 / 47 / 68% | capture efficiency ≤ 25% in the first layers, then 5-15% | model above measured, as a geometric upper bound must be |

The Precitec ring radius is ambiguous in the source: reading it as the outer edge of the slit puts the focus 2.1 and
2.8 mm too low, so the inner reading is used. The annular divergence is fitted on one nozzle and passes on the
other. The discrete-jet divergence is Donadello's own measurement, but the 3-jet comparison only bounds the result,
because capture efficiency also counts particles that hit the pool and bounce. Ferreira et al. 2020 (Metals 10:667,
doi:10.3390/met10050667) saw a stronger carrier raise the focus of an annular nozzle by 1.5 mm for +4 L/min. The
model's annular focus moves the same way: up by 1.1 mm from 3 to 6 L/min.

**Convergence** (4-jet, 4.5 L/min):

| Check | Waist | Catchment |
|---|---|---|
| 40,000 particles instead of 20,000 | 2.660 vs 2.650 mm | 0.681 vs 0.680 (2 mm pool) |
| 5 µs time step instead of 10 µs | 2.654 mm | 0.684 |
| A second random seed | 2.665 mm | 0.675 |

The statistical noise is about ±0.01 mm on the waist and ±0.01 on the catchment.

**Uncertainty.**

- **Exit divergence:** the largest unknown. It moves the waist 2.1-4.1 mm (1.5-3.5°) and the 2 mm-pool catchment
  84-39%.
- **Head geometry:** jet angle, bore and apex height are estimates. A 12 or 16 mm apex gives a 2.37 or 2.95 mm waist.
- **Particle shape:** the particles are taken as spheres. Satellites and irregular shapes raise the divergence.
- **Absorptances:** the heating numbers scale linearly with them.
- **Scope:** wall bounce and powder-gas coupling are not modeled. At 5-10 g/min the powder's mass flow is
  0.7-1.3x the carrier gas's, so in reality the powder slows the carrier jets. That lowers the particle speeds
  but changes the nearly ballistic waist little (estimate). The cluster runs in [`../cluster`](../cluster)
  include the coupling.
- **Use:** the catchment is a geometric upper bound on powder efficiency.


## 2. Shielding gas: method, validation, uncertainty

**Method** ([`shield.py`](shield.py)). The gas at the pool is a momentum-weighted mix of two streams:

- The **central (shield) jet**: a round argon jet whose centerline stays pure inside a potential core of
  K d* with d* = D√(ρ_Ar/ρ_air) and K = 5.0 (variable-density round-jet scaling), then
  X = 1 - K d*/x beyond it. For the lab's 5 mm bore the core is 29 mm long, longer than any standoff here, so the
  central gas arrives clean.
- The **carrier jets**: each entrains ambient gas as a round jet (Ricou & Spalding 1961,
  doi:10.1017/S0022112061000834) or, for an annular sheet, as a plane jet (Albertson et al. 1950), over the
  inclined path s = H/cos θ. The entrained share reaching the pool is scaled by an ambient fraction φ = 0.5 and a
  laminar-to-turbulent factor η(Re) = 1/(1 + (Re_t/Re)^n), because the 1.2 mm carrier jets run at Re 1,000-2,000.
- Pool O2 = X O2_ambient + (1 - X) O2_supply, with X the momentum-weighted ambient fraction.
- Chamber: the same X with the chamber level as "ambient".

**Validation.**

| Case | Model | Measured | Error |
|---|---|---|---|
| Keller et al. 2023, open air, annular head at 7 mm, carrier 4 / shield 7.5 L/min | 238 ppm | 250 ppm | -5% (fitted) |
| same, carrier 8 / shield 7.5 | 7,700 ppm | 6,600 ppm | +17% (fitted) |
| same, carrier 12 / shield 7.5 | 32,000 ppm | 38,000 ppm | -15% (fitted) |
| same, carrier 4 / shield 15, 22.5, 30 (not used in the fit) | 90, 46, 29 ppm | "near zero" on a 40,000 ppm axis | consistent |
| Keller, in a chamber at about 150 ppm, carrier 4 / shield 7.5-30 | 5 ppm | 148, 110, 90, 50 ppm | model too low by 10-30x |
| Zhang et al. 2023, slow coaxial shields 0.8-2.3 m/s | 5 ppm | 23,400 down to 370 ppm | model invalid |

Keller et al. 2023, Appl. Sci. 13:9470, doi:10.3390/app13169470; Zhang et al. 2023, Int. J. Adv. Manuf. Technol.,
doi:10.1007/s00170-023-11995-w. Keller's head geometry (gap, ring radius, bore) and lab pressure are estimates.

What this means:

- **Open air: two parameters (Re_t = 1,380, n = 4.4) fitted to three points.** The rms log error is 0.13
  (about 14%), and the three held-out points are consistent but only bound the answer. This calibrates the model;
  it does not validate it independently.
- **In a chamber the model misses an oxygen source.** Keller's pool O2 stayed near the chamber level and fell as
  clean shield gas was added. That fits a carrier stream carrying about 400-600 ppm (4 L/min of carrier diluted
  by 7.5-30 L/min of clean shield gives 148-50 ppm), for example from air in the powder hopper or permeable
  hoses. Our chamber numbers assume a clean carrier and are therefore a floor. Plan on the pool seeing roughly
  the chamber level unless the carrier path is purged and sealed.
- **Slow shields fail outright.** Zhang's low-velocity coaxial shields (under 2.3 m/s) let 370-23,400 ppm reach the
  pool where the model predicts a clean core. The model applies only to jets faster than about 5 m/s, such as the
  lab's central gas (about 5-15 m/s at 5-15 L/min through 5 mm).

**Uncertainty.** About a factor of 3 either way in open air (the band in the table), from the fit, the
head geometry (estimates: 1.2 mm jets at 27.5°, 5 mm central bore) and the ambient fraction. That band does not
change the verdict: even its low end (340 ppm at the best setting) is near the NAB limit, and the rest is far
above it. The chamber value is a floor (see above). Impinging-jet effects are lumped into φ. Cross drafts,
thermal plumes and the moving head are not modeled, and each of them makes open-air shielding worse.

## 3. Purge: method, validation, uncertainty

- **Well-mixed dilution:** c(t) = c_in + (c0 - c_in) exp(-ε Q t / V), with ε the mixing efficiency
  (1 = perfect mixing; 0.5-0.7 for a poorly placed inlet, 1.5 for an ideal bottom-fill displacement; estimates).
- **Two-zone:** a dead volume (10-25% of the chamber) exchanging with the swept zone at 2-10% of the flow (estimates),
  solved exactly with a matrix exponential.
- **Door gap:** plane Poiseuille flow through the gap, with steady advection-diffusion of O2 against (or with) the
  flow: back-diffusion falls as exp(-Pe) with the Péclet number Pe = u L/D (D = 2.0e-5 m²/s, estimate).
- **Check:** the design's own estimate (19 and 24 min at 100 L/min) is reproduced to within 1%.
- **Uncertainty:** the volume to use (0.372 vs 0.40 m³) is ±7%, and mixing is the big unknown (factor 1.4 for
  ε = 0.7, up to 2-4x with a stagnant corner). Measure it on the first purge with the O2 analyzer: the slope of
  ln(c - c_in) against time gives ε Q/V directly.

## Re-running

```bash
python run_shield.py    # < 10 s, writes out/shield.json and figures/shield_o2.png
python purge.py         # < 5 s, writes out/purge.json
python run_stream.py    # 16 min on one core (20,000 particles per run, 32 runs); out/stream_results.json, figures/stream_*.png
```

Python 3.12 with numpy, scipy and matplotlib. All runs are single core.
