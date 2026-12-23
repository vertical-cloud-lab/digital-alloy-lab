# Copper DED process trials on Mines' and Utah's machines (issue 513)

**Status: a plan. Nothing has been sent to Mines, Utah or any vendor.** The drafts in [`outreach/`](outreach/) are
for Sterling to send himself. This folder is ping 2 of the copper DED study
([issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469),
[PR 471](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/471), [`../pings/README.md`](../pings/README.md)),
tracked in [issue 513](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/513). It answers decision 8 in
[`../decisions.md`](../decisions.md): set the process window for CuDED-1 on machines the lab can already use, with its
own powder, before buying a laser.

Every number below has a source link, comes from a model in this repo (`plan.py` runs PR 471's melt-pool model), or
is labeled an estimate. `plan.py` writes all the tables; [`out/plan_summary.md`](out/plan_summary.md) has them in
full.

## The answer

1. **Run the power question on two spot sizes, because that tests the model, not just one number.**
   - **The Utah MX-Lab** (500 W, 0.4 mm spot) can reach most of the published-IR band on a cold plate:
     - NAB: 336–580 W at 10 mm/s, so 500 W covers about two-thirds of it;
     - CuNi 90/10: 300–519 W, so 500 W covers about 90 % (model, [`out/plan_summary.md`](out/plan_summary.md) section 1).
     - It brackets the fusion threshold on both alloys, so it measures the absorptance.
   - **The Mines FormAlloy X2** (1 kW, 1.2 mm spot, proxy) is close to CuDED-1: CuDED-1 needs about 0.83 × the X2's
     plate power at the same speed (model, section 1b).
     - On a cold plate, though, 1 kW reaches only the bottom of the band: NAB 852–1,472 W at 10 mm/s, where 1 kW is
       about a quarter of the way up.
     - A 400 °C plate lowers the band to 617–1,066 W (model, section 2), which puts most of it in reach. Ask Mines
       for a heated plate (question M4).
   - **The one-bead walls are within reach on both machines,** and they test PR 471's claim that CuNi and NAB walls
     need only about 0.4–0.7 kW of IR. On the X2 the NAB wall band is 340–588 W at 10 mm/s (model).
   - **The odds before the trial,** spread evenly over the published band (model; the even spread is an assumption,
     section 11a):
     - 1 kW makes walls in every case, 400 °C pads in 48–80 % of the band, and cold pads in 0–24 %.
     - 1.5 kW makes 400 °C pads in every case, and cold pads in 64–100 %.
     - So the trial mostly decides between "1 kW with a heater" and "1.5 kW". The X2's cold-plate tracks will
       probably not fuse at 1 kW (44–76 %, section 11b), and that result alone rules out cold pads at 1 kW.
   - **A five-track fine ladder** at 20 W steps (10 W on the MX), run once the coarse tracks have been read, pins the
     threshold to about ±1 % in absorptance, against about ±5 % from the coarse ladder (section 11b).
2. **What each site runs.**
   - **Mines X2, about 2 days** (12.8 machine hours base, 2.9 more for options; estimate):
     - single tracks, tilted tracks, one-bead walls, a 60 × 10 × 30 mm wall and density cubes in NAB and CuNi;
     - a nine-step two-feeder gradient from Cu-30Ni to Cu;
     - a feeder run-down test.
   - **Mines CMT cobot, about half a day** (2.9 h): ERCuNiAl beads and two walls, centered on the Fronius CMT window
     of Kim et al. 2020 (7 m/min wire, 5 mm/s; [`../survey/cu-ded-record.csv`](../survey/cu-ded-record.csv) row W21).
   - **TIG with 99.99 % Cu wire in an argon tent, about a day** (5.8 h): repeats the 102 % IACS walls of Williams
     et al. 2019 ([RAPDASA 2019](https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf); see
     [`../routes/README.md`](../routes/README.md)), plus a wall under local shielding only and a wall on a preheated
     Cu plate. It runs at Mines if the cobot's TPS/i has TIG and a cold-wire feeder (question M8), and at BYU
     otherwise.
   - **Utah MX-Lab, 2 days** (11.0 h): the same blocks as the X2 at the MX's scale, with a reduced
     30 × 5 × 10 mm wall. The full 60 × 10 × 30 mm wall takes about 12 h per alloy at the MX's 1.5 cm³/h
     ([datasheet](https://dipaul.ru/upload/iblock/c19/74xw2oocyxtfsb060f664hnz00l0ya8i.pdf)), so it is an
     overnight option.
3. **Powder is not what limits the trial.**
   - **At Utah:** the base plan uses about 60–70 g of each 0.5 kg lot at 50 % catchment, or 90–100 g counting the
     purges and the feeder heel (model, section 6).
   - **At Mines:** the X2 uses about 0.51 kg of NAB and 0.59 kg of CuNi at 50 % catchment. The limit is filling its
     hoppers, which takes about 2 kg of each powder (ONR YIP Facilities attachment; see the sources below).
   - **NAB stock:** the lab holds about 0.70 kg of 45–150 µm NAB (model of the measured Oct 27–28 sieving). That
     only just covers both sites if the X2 can run from a small charge (697 g needed at 50 % catchment, section 8), and not
     at 30 % catchment (0.99 kg). A full 2 kg fill needs about 2.1 kg of NAB, which means three more atomizer runs.
     Most of a fill comes back after the session if Mines returns it (question M3).
4. **Buy before the trips** (model, section 7):
   - **CuNi powder, 2.5 kg.** No maker was found that stocks gas-atomized CuNi 90/10 AM powder. So ask for a custom
     90/10 lot, or use stocked CuNi 70/30 (C71500) and get 90/10 from the gradient.
   - **Pure Cu and C71500 powder, 2 kg each.** Only about 25 g of each is deposited; the rest fills the X2's
     hoppers. Ask whether Mines already holds these powders (question M3).
   - **One spool of 1.2 mm ERCuNiAl wire.**
   - **2 kg of 1.0 mm oxygen-free C10100 Cu wire.**
5. **What changes in CuDED-1:** see [`decision-map.md`](decision-map.md). In short, the measured thresholds and the
   preheat ratio settle 1 kW against 1.5 kW and whether the 400 °C heater stays (decisions 2–4). Catchment and
   feeder run-down size the feeders and the atomizer lots (decision 5). The gradient shows whether two feeders
   blend in the head (decision 5). The local-shielding walls settle the chamber question (decision 6).
6. **When** (estimate, [`schedule.md`](schedule.md)):
   - send the requests in the first week of January 2027 and order powder and wire at once;
   - Utah in late January to mid-February;
   - Mines in February;
   - sections and measurements through mid-March, and the CuDED-1 decisions by late March.

## What the trial measures, and why

PR 471's melt-pool model ([`../sim/meltpool/README.md`](../sim/meltpool/README.md)) is an Eagar–Tsai moving
Gaussian source on a plate, and a 2D Gaussian model for a one-bead wall.

- **What it predicts:** CuNi and NAB walls need about 0.4–0.7 kW of IR, and pads on a cold plate 1.1–1.6 kW.
- **The validation gap:** its published IR validation points ran at only about 44–76 % of the model's liquid-pool
  fusion power ([`../sim/meltpool/validation.csv`](../sim/meltpool/validation.csv)). So the real absorptance is
  higher than the liquid-pool value: powder heating, multiple reflection, or a keyhole.
- **What the trial does:** it resolves that band. `plan.py` runs the same model at each machine's spot, speed and
  layer height, and lays every power ladder across the band:

> band = 0.44–0.76 × the model's fusion power with base liquid-pool absorptance

- **Two outputs:**
  - The trial measures the delivered power `P*` at which a track or wall first fuses, on two spot sizes (X2 and
    MX). That gives an effective absorptance, `η_eff = A_base × P_fusion,base / P*`. That is the one number the
    model is missing. With two spots, the spot scaling is checked too.
  - It gives CuDED-1's power directly: CuDED-1 (1 mm spot) needs about 0.83 × the X2's measured plate power and
    0.86–0.88 × its one-bead wall power (model, section 1b). The MX's factors are about 2.0–2.1 (plate) and
    2.9–3.2 (wall), so the MX feeds CuDED-1 only through the model.

Model thresholds at 25 °C, delivered power (W), low layer height (model, [`out/model_thresholds.csv`](out/model_thresholds.csv)):

| Machine (spot) | Alloy | v (mm/s) | Plate fusion | Plate band | One-bead wall fusion | Wall band |
|---|---|---|---|---|---|---|
| X2 (1.2 mm) | NAB | 5 / 10 / 15 | 1,798 / 1,937 / 2,076 | 791–1,366 / 852–1,472 / 913–1,578 | 596 / 774 / 927 | 262–453 / 340–588 / 408–704 |
| X2 (1.2 mm) | CuNi 90/10 | 5 / 10 / 15 | 1,613 / 1,756 / 1,899 | 710–1,226 / 773–1,335 / 836–1,443 | 556 / 731 / 883 | 245–423 / 322–556 / 389–671 |
| MX (0.4 mm) | NAB | 5 / 10 / 15 | 740 / 763 / 786 | 326–562 / 336–580 / 346–598 | 178 / 214 / 243 | 78–135 / 94–163 / 107–184 |
| MX (0.4 mm) | CuNi 90/10 | 5 / 10 / 15 | 659 / 683 / 707 | 290–501 / 300–519 / 311–537 | 164 / 199 / 226 | 72–125 / 87–151 / 100–172 |
| CuDED-1 (1 mm) | NAB | 5 / 10 | 1,496 / 1,611 | 658–1,137 / 709–1,224 | 515 / 677 | 226–391 / 298–515 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="out/fig_windows_dark.png">
  <img alt="Four panels of delivered laser power against scan speed, for NAB and CuNi 90/10 on the X2 and the MX. Each shows the model's published-IR fusion band on a cold plate and on a 400 °C plate, the planned coarse ladder, the machine's maximum and the power below which a fused track means 1 kW is enough on CuDED-1. The MX's 150-500 W ladder spans most of its cold-plate band; the X2's 500-1,000 W ladder reaches only the bottom of its cold-plate band but most of its 400 °C band." src="out/fig_windows_light.png">
</picture>

The same in absorptance, for CuDED-1 itself (table view: [`out/decision_thresholds.csv`](out/decision_thresholds.csv)):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="out/fig_decision_dark.png">
  <img alt="Dot plot of the effective absorptance CuDED-1 needs at 10 mm/s with a 1.3 times margin, for 1 kW and 1.5 kW lasers, against the published-IR band, for NAB and CuNi 90/10 pads on a cold plate, pads on a 400 °C plate, and one-bead walls. Walls need 0.12-0.19, below the whole band. Cold pads need about 0.42 at 1 kW, at or above the band's top, and about 0.28 at 1.5 kW. Pads on a 400 °C plate need about 0.31 at 1 kW, in the band's lower half, and about 0.21 at 1.5 kW." src="out/fig_decision_light.png">
</picture>

`figures.py` draws both, in light and dark versions.

- **The CuDED-1 row reproduces** PR 471's [`process_windows.csv`](../sim/meltpool/process_windows.csv): 1,496 W
  plate and 515 W wall for NAB at 5 mm/s. `check_trials.py` checks this.
- **Preheat:** a 400 °C plate cuts every plate threshold to 0.72–0.74 × the 25 °C value (model, section 2).
- **Layer height:** the feed rate is set per speed so that each block holds its layer height (0.4 and 0.7 mm on
  the X2, 0.12 and 0.20 mm on the MX). That keeps the powder's heat sink comparable across speeds.

## The machines

From [`machines.csv`](machines.csv), which gives every value's source, or marks it a proxy or an open question:

| | Mines FormAlloy X2 | Mines WAAM cobot | Utah InssTek MX-Lab |
|---|---|---|---|
| Heat source | 1 kW laser ([ADAPT](https://adapt.mines.edu/capabilities/)); 1070 nm and 1.2 mm spot are proxies from [Purdue's FormAlloy page](https://engineering.purdue.edu/MMRL/equipment/formalloy-x2) (M2) | Fronius TPSi400 with CMT on a UR10e; TIG and cold wire unconfirmed (M8) | 500 W Yb fiber (ONR YIP Facilities; the 2020 datasheet says 300 W, U1); 0.4 mm spot ([datasheet](https://dipaul.ru/upload/iblock/c19/74xw2oocyxtfsb060f664hnz00l0ya8i.pdf), U2) |
| Feed | 4 powder feeders; 50–200 µm powder; about 2 kg per hopper fill; about half the powder caught (ONR YIP Facilities) | wire; G-code from Cura | 6 feeders, 0.03–2 g/min, 0.42 L hoppers, about 0.5 kg lots |
| Envelope | 250 × 250 × 300 mm | cobot reach | 150 × 150 × 150 mm, 3-axis |
| Control | closed-loop melt-pool monitoring | CMT synergic lines | melt-pool height control (DMT) |
| Atmosphere | inert chamber, below 100 ppm O₂ (proxy, M6) | local torch gas | shielding gas; chamber purge level unknown (U4) |
| Heater, tilt | unknown (M4, M5); 3° and 6° wedge plates machined at BYU as a fallback | interpass control by waiting (M8) | unknown heater (U5); no tilt axes, so wedge plates |
| Copper history | Cu-Ni powder pre-placed in a groove and melted into a track (ONR YIP Facilities, Fig. 3c) | none found | Al-bronze C95300 at 98.9 % density on InssTek DMT machines ([InssTek materials database](https://www.phillipscorp.com/wp-content/uploads/2026/04/InssTek-Materials-Database.pdf)) |

"ONR YIP Facilities" is the ONR YIP proposal's Facilities attachment on branch `onr-yip-figs-oct27-integrate` at
`b553306` (`near-term-submissions/onr-yip/attachments/src/field10-facilities.html`). It also gives the session
reference used for the X2's wall feed rate: four 25 mm cubes in about 3 machine hours and 2 labor hours. The M and
U numbers are the questions in [`outreach/mines-request.md`](outreach/mines-request.md) and
[`outreach/utah-request.md`](outreach/utah-request.md).

## Materials

| Feedstock | Form | Source and status | Used for |
|---|---|---|---|
| **NAB (C63000)**, the lab's lot `k7m2q9` and later runs | ultrasonic-atomized powder (rePOWDER), sieved to 45–150 µm | the lab has 1,015 g under 250 µm from Oct 27–28; about 703 g in 45–150 µm (model on the SEM size distribution, D10/D50/D90 = 45.8/103.7/208.5 µm, [`../lab-fit/feedstock.md`](../lab-fit/feedstock.md)). Oxygen not measured yet | X2 and MX tracks, walls, cubes |
| **CuNi 90/10 (C70600)** | gas-atomized powder, 45–150 µm | **not found as a stocked AM powder** (two searches, 2026-12-17). Continuum Powders released a CuNi 70/30 (C715) powder in 10–45, 15–53 and 45–106 µm cuts, with custom cuts offered ([3DPrint.com, Dec 2025](https://3dprint.com/322830/continuum-releases-two-copper-nickel-3d-printing-powders/)). Ask for a 2.5 kg custom 90/10 lot ([`outreach/vendor-rfq-cuni-9010.md`](outreach/vendor-rfq-cuni-9010.md)); else run C71500 and get 90/10 from the gradient | X2 and MX CuNi blocks |
| **Cu and C71500** | gas-atomized powders | Oerlikon Metco 55 is a >99 % Cu powder used in a Cu-Ni DED study ([J. Manuf. Mater. Process. 2025](https://mdpi.com/2504-4494/9/6/170)); C71500 as above. Ask Mines first (M3) | X2 two-feeder gradient |
| **ERCuNiAl** (AWS A5.7, C63280) | 1.2 mm wire | the wire Kim et al. 2020 ran with CMT (survey row W21). Smallest spool found: 30 lb (Zoro listing, search snippet, not verified) | CMT beads and walls |
| **99.99 % Cu** | 1.0 mm bare wire | Williams 2019 used 1 mm 99.99 % electrical wire (102 % IACS in an argon enclosure, about 20 % with ERCu welding wire). Specify oxygen-free C10100 so that oxygen in the wire can't form porosity (estimate) | TIG beads and walls |

## The test matrix

[`matrix.csv`](matrix.csv) has 362 specimens, one row each: settings, the model's threshold and band, the model's
call ("below the band", "in the published-IR band", "fused at base coupling"), the powder or wire, the time, what
to measure, and which CuDED-1 decision it feeds.

| Site and machine | Block | Per alloy (NAB and CuNi) | Settings |
|---|---|---|---|
| Mines X2 | single tracks, cold plate | 36 | 500–1,000 W in 100 W steps × 5, 10, 15 mm/s × 0.4 and 0.7 mm layers, 30 mm long, on a same-alloy plate |
| | fine ladder, set on the day | 5 | five tracks at 20 W steps across the bracket the coarse tracks show, 10 mm/s, 0.4 mm layers |
| | single tracks, tilted | 6 | the top three powers at 10 mm/s on 3° and 6° wedges (back reflection, decision map) |
| | one-bead walls | 4 | 0.40, 0.55, 0.75, 1.0 × the model's wall power (NAB 300–750 W), 20 layers, 30 mm long |
| | 60 × 10 × 30 mm wall | 1 | 1.3 × the measured plate threshold, at most 1 kW, 10 mm/s, 5 g/min |
| | 12 mm density cubes | 4 | at the wall power, at 0.85 and 1.15 × its energy per gram of powder (feed cut at 1 kW), and on a 6° wedge |
| | *option:* tracks on a 400 °C plate | 18 | if Mines has a heater (M4) |
| | *option:* CuNi wall, local shielding only | 1 (CuNi) | if Mines allows a build with the chamber unpurged (M6) |
| | two-feeder Cu-Ni gradient | 1 wall, 9 steps | C71500 + Cu: 30, 25, 20, 15, 10, 7.5, 5, 2.5, 0 wt% Ni, 4 mm per step, 60 × 1.2 × 36 mm, 5 mm/s |
| | feeder run-down | 1 (CuNi) | feed at 3 g/min until the feeder starves; weigh the heel |
| Mines CMT cobot | ERCuNiAl beads | 9 | wire 5, 7, 9 m/min × travel 5, 7.5, 10 mm/s, 100 mm long |
| | torch angle | 2 | ±10° at 7 m/min and 5 mm/s |
| | walls | 2 | 100 × 12 × 35 mm at 150 °C and at 300 °C interpass: Maleta et al. 2024 held CuNi 90/10 CMT walls at 150 °C ([doi:10.3390/ma17010050](https://doi.org/10.3390/ma17010050)); Wang et al. 2021 tested CuAl8Ni6 CMT walls at 100–300 °C ([doi:10.3389/fmats.2021.739542](https://doi.org/10.3389/fmats.2021.739542)) |
| TIG (Mines or BYU) | 99.99 % Cu beads in the tent | 3 | 125, 140, 150 A, 2 mm/s, wire 22 mm/s (wire/travel 11; Williams 2019: 10–12) |
| | wall W1, tent, steel base | 1 | 60 × 8 × 50 mm cut from 100 mm long; measure 45 mm up, as Williams |
| | wall W2, local shielding only | 1 | same settings: the chamber question for pure Cu |
| | wall W3, tent, Cu base at 300 °C | 1 | 60 × 10 × 30 mm: no Fe dilution, so the full height counts |
| Utah MX-Lab | single tracks, cold plate | 48 | 150–500 W in 50 W steps × 5, 10, 15 mm/s × 0.12 and 0.20 mm layers, 20 mm long |
| | fine ladder, tilted, one-bead walls, wall, cubes | 5, 6, 4, 1, 3 | as the X2, scaled: 10 W fine steps; 40-layer walls; a 30 × 5 × 10 mm wall; 8 mm cubes |
| | *option:* 400 °C plate tracks; the full 60 × 10 × 30 mm wall | 24; 1 | if Utah has a heater (U5); if an overnight run is allowed (U6) |

**Notes on the design:**

- **Walls start from arc runs.** Arc walls are built 100 mm long and the middle 60 mm is cut out, so that the arc
  start and stop don't count.
- **The fine ladder is set on the day.** Read the coarse tracks under a stereo microscope, then run five tracks across
  the bracket where fusion starts. If nothing fused at the machine's maximum, run them on the 400 °C plate if there
  is one. The matrix lists placeholder powers at the band's center for the powder and time budget.
- **The wall's power is set on the day.** It is 1.3 × the plate threshold measured that morning, because the model's
  absorptance is the unknown.
- **The cold-plate call is the conservative case.** The model's call for walls and cubes uses cold-plate physics,
  but heat builds up in a wall.
- **Why the gradient is a one-bead wall:** the model puts every step except pure Cu within 1 kW (section 3). Pure
  Cu at the top needs 901–1,556 W, so 1 kW sits 15 % of the way up the band: it may not fuse, and that result is
  still informative. The intermediate alloys come from a Cu-Ni blend model in `plan.py` (Nordheim residual
  resistivity fitted to C70600 and C71500; estimate).
- **The feeder run-down** answers decision 5's request to "measure each feeder's heel against the 0.5 kg lots".

## Substrates and fixtures

[`substrates.csv`](substrates.csv) lists each plate, its size and what goes on it. All layouts are estimates,
with tracks at a pitch of 3–4 bead widths.

| Material | Thickness | Pieces, base / with options | Mass (kg) |
|---|---|---|---|
| NAB plate (C63000, or the nearest stocked Al bronze) | 12 mm (X2), 10 mm (MX) | 10 / 13 | 3.5 / 4.6 |
| CuNi 90/10 plate (C70600) | 12 mm (X2), 10 mm (MX) | 11 / 15 | 4.8 / 6.5 |
| Mild steel plate (A36) | 12 mm | 6 | 11.0 |
| Cu plate (C10100) | 12 mm | 1 | 0.8 |
| Aluminum wedge stock for the 3° and 6° wedges | 15–25 mm | 4 | 0.6 |

Same-alloy plates keep Fe out of the tracks' dilution measurement. The arc walls go on mild steel, as Williams et
al. 2019 did, and are measured above the diluted zone.

## Measurements

| Specimen | Measure | Method (instrument) | Where |
|---|---|---|---|
| Single tracks | continuity and balling; width, height, depth, dilution, contact angle | top photo; one transverse section per track: cut, mount, polish to 0.05 µm, etch | BYU |
| One-bead walls | the lowest power with fused layers; layer height, width | side photo; one transverse section | BYU |
| 60 × 10 × 30 mm walls, reduced walls, cubes | density | Archimedes in water (ASTM B962) on the as-built part and again after machining the faces; reference density from a dense piece of the same heat (a slice of the atomizer charge or crucible heel, or wrought bar for bought powder) measured on the same balance, not a handbook value | BYU |
| | porosity, lack of fusion, gas pores | polished transverse and longitudinal sections, area fraction by image analysis | BYU |
| | hardness | Vickers HV1 line from base to top at 1 mm pitch (ASTM E384 / E92) | BYU |
| | conductivity | eddy-current %IACS on a milled face (ASTM E1004), 60 kHz; for example a [Foerster SIGMATEST 2.070](https://foerstergroup.com/en/usa/products/sigmatest-2070) (60–960 kHz, 5, 8 and 14 mm probes) | BYU or the host (open question) |
| Gradient wall | composition per step; hardness and conductivity per step | EDS line scan or XRF on the polished side; HV1 per step; %IACS at 960 kHz with the smallest probe | BYU |
| TIG Cu walls | conductivity at 4 heights, as Williams; plus a four-wire bar | eddy current at 60 kHz with a 13–14 mm probe; a 3 × 3 × 50 mm EDM bar on a micro-ohmmeter (ASTM B193) | BYU |
| | oxygen | inert-gas fusion on wall chips | outside lab (estimate) |
| CMT walls | density, sections, hardness, conductivity | as the laser walls, on blocks cut from the middle | BYU |
| Powders, before and after the trip | size, flow, apparent density, O and N, shape | sieve or laser diffraction; Hall flow (ASTM B213); ASTM B212; inert-gas fusion; SEM | BYU and an outside lab |

Results go into the templates in [`results/`](results/README.md). `results/ingest.py` turns them into thresholds,
absorptance and the decision-map verdicts. On a synthetic trial drawn from the model, it recovers the absorptance
to within 1.4 % for NAB and 2.3 % for CuNi.

**Eddy current needs metal thickness: about 3 skin depths under the probe** (model, section 9).

- At 60 kHz: NAB 2.9 mm, CuNi 90/10 2.7 mm, Cu 0.8 mm.
- At 960 kHz: about 0.7 mm for both alloys.
- So the 10 mm walls, the 5 mm MX walls and the cubes are read at 60 kHz.
- The 1.2 mm one-bead walls and the gradient are read only at 960 kHz, after milling one side flat.

## Powder and wire

The full per-block budget is in [`powder_budget.csv`](powder_budget.csv), each site's need against its lot in
[`lots.csv`](lots.csv), and the totals in [`feedstock_totals.csv`](feedstock_totals.csv). Bookkeeping follows
[`../lab-fit/feedstock_use.py`](../lab-fit/feedstock_use.py):

- **Catchment:** 30, 50 and 70 %.
- **Purge:** 2 minutes of feed per feed setting.
- **Heel:** a 30 g heel per feeder.
- **What counts as fed:** tracks at feed rate × time, walls and cubes at deposit ÷ catchment.
- **Wire:** 25 % on top for starts and trimming (estimate).

| Site | Feedstock | Used at 30 / 50 / 70 % catchment (g) | On hand needed (g) | Fits? |
|---|---|---|---|---|
| Utah MX | NAB | 94 / 62 / 47 | 124 / 92 / 77 | yes, in a 0.5 kg lot. With the full wall: 586 / 370 / 277 g, which does not fit at 30 % |
| Utah MX | CuNi | 111 / 72 / 56 | 141 / 102 / 86 | yes. With the full wall: 681 / 428 / 319 g |
| Mines X2 | NAB | 770 / 505 / 391 | 2,000 (hopper fill) | the fill sets the need |
| Mines X2 | CuNi | 896 / 585 / 452 | 2,000 | 942 g at 50 % with the local-shielding wall |
| Mines X2 | Cu, C71500 | 40 / 25 / 18 each | 2,000 each | the fill sets the need |
| Mines CMT | ERCuNiAl | 838 | 1,047 | one spool |
| TIG | 99.99 % Cu | 1,057 | 1,321 | 2 kg |

**Small charge against a full fill.** NAB is the one feedstock where the lab's stock might cover both sessions.

- **With a small charge on the X2** (100 g heel, estimate), it needs 697 g at 50 % catchment against about 703 g on
  hand. That is too tight to rely on: it does not cover 30 % catchment (994 g).
- **With a full 2 kg fill,** three more atomizer runs are needed, at 682 g of 45–150 µm powder per run at the
  Oct 27 yield (model, section 7).
- **The fill is a float, not a cost:** about 1.4–1.5 kg of each 2 kg fill is left after the session. Bringing it home
  depends on Mines (question M3) and on an oxygen check before reuse.

## Shipping, handling, schedule, decisions and outreach

- **[`shipping-and-handling.md`](shipping-and-handling.md)** covers the powders.
  - Classification: the Cu-Ni and NAB powders are suspected carcinogens (Carc 2) and skin sensitizers.
  - Transport: they are not regulated for ground transport in these amounts unless a burn-rate test or the maker
    says Division 4.1.
  - Packing, the hand-carry to Utah, ground shipping to Mines, handling at the hosts, collecting overspray, and the
    questions for BYU EHS (decision 11).
- **[`schedule.md`](schedule.md)** runs from the requests to the decisions, with the machine hours per day.
- **[`decision-map.md`](decision-map.md)** links each measured result to the CuDED-1 choice it changes.
- **[`outreach/`](outreach/)** holds one request each for Mines and Utah, the questions for BYU's EHS, research
  administration and shipping, and a vendor request for a custom CuNi 90/10 lot. All are addressed by role, with
  no contact details.

## Open questions

**For Sterling:**

1. Send the outreach drafts, or edit them first.
2. Choose between a custom CuNi 90/10 lot and C71500 as the trial's "CuNi".
3. Decide whether to atomize three more NAB runs now or wait for Mines' answer on a small charge.

**For the other issue 469 children (noted here, nothing edited in their files):**

- **The atomizer runs.** If Mines needs a full fill, three more NAB runs are needed in January. Whoever schedules
  the rePOWDER should know.
- **EHS.** The extension of the EHS approval to Ni-bearing powders (decision 11, [`../safety/`](../safety/README.md))
  gates the sieving and packing of CuNi.
- **CuDED-1's heater and feeders.** The heater spec and the feeder heel requirement should wait for this trial's
  results (decision map).

## Limits

- **The thresholds are the PR 471 model's.** It is a conduction model with a guessed absorptance, and resolving
  that guess is the trial's point. Fusion on a wall or cube that is heating up will come earlier than the
  cold-plate call says.
- **Some machine values are proxies:** the X2's spot and wavelength (Purdue's FormAlloy page), and the MX's power
  (500 W against 300 W in the datasheet). The X2's 1.2 mm spot sets every X2 threshold. With a 2 mm spot, every
  threshold rises about 1.8 times (model, section 1c): the NAB plate band at 10 mm/s becomes 1,507–2,603 W, out of
  reach, and the one-bead wall band 616–1,064 W. The X2 then becomes a wall-only test, and the plate question moves
  to the MX.
- **The Cu-Ni intermediate alloys in the gradient are interpolated,** not measured alloys.
- **Some powder figures are estimates:** the X2 hopper fill and catchment are a Mines staff rule quoted in the
  ONR YIP attachment, and the X2's wall feed rate is backed out of a session reference. The NAB stock is a model on
  the measured sieving.
- **Machine hours are estimates,** with plate changes of 25 min (X2) and 15 min (MX), 15 s of dwell per layer and
  10 s of positioning per track.

## Files and how to re-run

```
cd custom-ded/trials
python plan.py          # writes matrix.csv, powder_budget.csv, lots.csv, feedstock_totals.csv and out/
python check_trials.py  # checks the plan's own numbers
python results/ingest.py               # after the sessions: thresholds, absorptance and the decision map
python results/ingest.py --make-example  # the same on a synthetic trial (results/example/)
python figures.py       # the two figures in out/, light and dark (needs matplotlib)
```

Outputs: [`matrix.csv`](matrix.csv), [`powder_budget.csv`](powder_budget.csv), [`lots.csv`](lots.csv),
[`feedstock_totals.csv`](feedstock_totals.csv) and [`substrates.csv`](substrates.csv); and in `out/`,
`model_thresholds.csv`, `decision_thresholds.csv`, `block_times.csv` and `plan_summary.md`, and from
`figures.py`, `fig_windows_*.png` and `fig_decision_*.png`.
`check_trials.py` re-runs `plan.py`, so it also fails if a committed output is stale.

`plan.py` imports `analytic.py` and `materials.py` from [`../sim/meltpool/`](../sim/meltpool/) without changing
them. It needs numpy and scipy and takes about 10 s.
