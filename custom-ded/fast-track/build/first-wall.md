# First-wall test plan: the fast-track powder DED

For [issue 523](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/523) (ping 11), 2026-12-17. It starts
where [`commissioning.md`](commissioning.md) ends (stage C9) on the goal 3 pick
(`IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400`).

**Status: a plan. Nothing has been built.** The settings are the melt-pool model's starting values and this plan's
estimates; the single tracks in commissioning stage C8 replace them before the first wall.

## The answer

1. **First wall: one bead wide, 60 mm long, 30 mm tall (60 layers of 0.5 mm), CuNi 90/10 on a 316 plate held at
   400 °C, 700 W at 10 mm/s, 5 s between layers, under 500 ppm O₂.** A 316L wall at 600 W goes first (W0) to prove
   the machine on the easiest powder, then CuNi 90/10 (W1), then NAB at 750 W under 100 ppm (W2).
2. **Then the 60 × 10 × 30 mm wall** (W3, seven tracks per layer at 1.2 mm hatch): the geometry ping 2 plans on the
   Mines and Utah machines ([`../../pings/README.md`](../../pings/README.md), ping 2), so the three machines' walls can
   be compared. Then a **two-feeder gradient wall from CuNi 90/10 to 70/30** (W4), the first thing only the goal 3
   pick can do.
3. **A wall passes** if it is continuous over its full length and height, has no cracks, reaches at least 99.0 %
   relative density by Archimedes and at most 1 % porosity on its sections, and picks up no more than 200 ppm of
   oxygen over its powder (pass lines proposed here, estimates).
4. **Powder is the limit.** Counting the whole time the feeder runs (it can't stop for a 5 s dwell), a thin wall takes
   142-166 g and a 10 mm wall 623-730 g, more than one 0.5 kg atomizer lot. The thin walls fit the lab's lots; the
   10 mm wall needs bought powder or pooled lots.

## 1. Before the first wall

- Commissioning C1-C8 passed and filed, the LSO's approval (C6.7), and EHS's holds H3 (argon) and H4 (Ni-bearing
  powders), as [`commissioning.md`](commissioning.md) lists them.
- C8 gave at least one continuous, crack-free track on 316 at 400 °C with 10-30 % dilution for the alloy of the wall.
- C7 gave each feeder's curve (g/min per volt), its start-up time and its heel, and the catch efficiency.
- The chamber leak-down passed (half-life at least 10 s from +500 Pa) and a measured purge reached the alloy's O₂
  limit in the time [`purge_curve.py`](purge_curve.py) predicts for the fitted mixing efficiency.

## 2. The walls

| Wall | Alloy | Geometry | Plate | Power, speed | O₂ limit at start | G-code |
|---|---|---|---|---|---|---|
| W0 | 316L | one bead, 60 × 30 mm | 316, 25 °C | 600 W, 10 mm/s | 500 ppm | [`out/first_wall_316L_thin.ngc`](out/first_wall_316L_thin.ngc) |
| **W1** | **CuNi 90/10** | **one bead, 60 × 30 mm** | **316, 400 °C** | **700 W, 10 mm/s** | **500 ppm** | [`out/first_wall_CuNi90_thin.ngc`](out/first_wall_CuNi90_thin.ngc) |
| W2 | NAB | one bead, 60 × 30 mm | 316, 400 °C | 750 W, 10 mm/s | 100 ppm | [`out/first_wall_NAB_thin.ngc`](out/first_wall_NAB_thin.ngc) |
| W3 | the alloy that passed first | 60 × 10 × 30 mm, 7 tracks at 1.2 mm | 316, 400 °C | as W1 or W2 | as W1 or W2 | [`out/first_wall_CuNi90_10mm.ngc`](out/first_wall_CuNi90_10mm.ngc), [`out/first_wall_NAB_10mm.ngc`](out/first_wall_NAB_10mm.ngc) |
| W4 | CuNi 90/10 to 70/30 in 5 steps (10, 15, 20, 25, 30 wt% Ni) | one bead, 60 × 30 mm, 12 layers per step | 316, 400 °C | 700 W, 10 mm/s | 500 ppm | [`out/gradient_wall_CuNi90_to_70.ngc`](out/gradient_wall_CuNi90_to_70.ngc) |

[`tracks.py`](tracks.py) writes all of these. The head rises one layer (0.5 mm) per pass, the passes alternate
direction (as the wall study, [`../../sim/wall/README.md`](../../sim/wall/README.md)), and every 10 layers the program
stops the feeder and pauses so the wall height can be measured and Z corrected. The plate floats in its clamps: the
wall study found a floating 150 mm plate bows 0.06-0.11 mm and a clamped one up to 0.34 mm.

**Why these powers.** At 400 °C and 10 mm/s the melt-pool model puts the fusion power of a thin wall at 474 W for
CuNi 90/10, 485 W for NAB and 437 W for CuNi 70/30, and over-melt at 1,024, 1,005 and 994 W
([`../../sim/meltpool/process_windows.csv`](../../sim/meltpool/process_windows.csv), IR 1070 nm, base absorptance).
700-750 W is 1.5-1.6 times the fusion power, inside the window and under the 800 W source's limit. With the model's
low absorptance the fusion power rises to 790 W (CuNi 90/10) and 727 W (NAB), which is why C8's tracks set the real
value. On a cold plate the CuNi 90/10 fusion power is 642 W (367-1,071 W across the absorptance range), so the 400 °C
preheat is what gives the 800 W source its margin.

**Why 5 s between layers.** The wall study's 80-layer wall at 10 mm/s with a 5 s dwell reached 480-690 °C at the top
by layer 80 ([`../../sim/wall/README.md`](../../sim/wall/README.md)). These walls stop at layer 60. If the top glows
past layer 30 or the bead widens, lengthen the dwell (section 6).

**Taking the settings from C8.** For each alloy, take the speed of the best C8 block at 400 °C and the lowest power
whose tracks were continuous, crack-free and diluted 10-30 %, then add 10 % (this plan's rule, estimate) for the
wall's heat build-up working against the first layers. Feed: C7's curve at the rate that made 0.5 mm high tracks.
Write the values into the `tracks.py` call for the wall and regenerate its G-code.

## 3. Running a wall

| Step | What | Check |
|---|---|---|
| 1 | Grind and degrease a 152 × 152 × 6.35 mm 316 plate (1/4 in. plate cut to 6 × 6 in., line X-CONS-POWDER), weigh it on a 0.01 g balance, clamp it floating on the heater | flat within 0.1 mm (dial indicator) |
| 2 | Fill the hopper in the glovebox from a sealed jar; record the lot and the weight | lot number on the log |
| 3 | Close the door; heater to 400 °C (about 25 min, [`../../design/architecture.md`](../../design/architecture.md) section 8) while purging at 100 L/min | plate at 400 ± 10 °C |
| 4 | Purge until the analyzer reads under the alloy's limit (500 ppm CuNi, 100 ppm NAB) and holds it for 60 s at the 25 L/min process flow | about 27-35 min at a mixing efficiency of 0.7 ([`out/purge_curve.json`](out/purge_curve.json)) |
| 5 | Set the standoff to 12 mm with the gauge block; start the program; resume at its first pause | log running: O₂, plate temperature, commanded power, photodiode |
| 6 | Every 10 layers (program pause): measure the wall height at 3 points with the side camera and scale, correct the Z offset if it is off by more than 0.5 mm | standoff 12 ± 1 mm |
| 7 | After the last layer: gas on while it cools; heater down at about 100 °C/h (estimate) to under 100 °C before opening | no oxide tint on the top |
| 8 | Weigh the plate with the wall; collect and weigh the overspray on the floor tray | deposit and catch efficiency |
| 9 | Photograph all four sides with a scale; label the plate with the wall id | photos on the log |

**Stop the wall** (feed hold, laser off by the program or the interlock) if: O₂ rises over the alloy's limit (the
software permissive does this), the back-reflection photodiode trips, a feeder alarms, the bead balls up or humps
along the length, or the standoff falls under 10 mm. Write down the layer and the reason; the wall is still sectioned.

## 4. What to measure

| Property | How | Standard | Specimens |
|---|---|---|---|
| Geometry | Height and width every 5 mm along the wall (calipers or a laser-line scan); the usable width after skimming both faces | | whole wall |
| Density | Archimedes in water with a density kit on a 0.1 mg balance; relative to the helium-pycnometer density of the same powder lot | [ASTM B311](https://www.astm.org/b0311-22.html) (dense PM parts, < 2 % porosity); pycnometry [ASTM B923](https://www.astm.org/b0923-21.html) | 2 blocks of about 10 mm, cut between the sections |
| Porosity, lack of fusion, cracks | Polished sections, unetched, at 50× and 100×; pore area fraction by image analysis; largest pore; round (gas) against irregular (lack-of-fusion) pores | preparation [ASTM E3](https://www.astm.org/e0003-11r17.html); image analysis as [ASTM E1245](https://www.astm.org/e1245-03r23.html) | 3 transverse sections at 15, 30 and 45 mm, 1 longitudinal through the middle; first and last 5 mm discarded |
| Microstructure | Etched sections: layer bands, grain growth across layers, (NAB) κ phases and martensite | ASTM E3, E407 etchants | the same sections |
| Hardness | Vickers HV0.5, a line from the plate to the top every 1 mm | [ASTM E384](https://www.astm.org/e0384-22.html) | the middle transverse section |
| Conductivity | Eddy-current %IACS on a ground face, against a wrought coupon of the same alloy measured with the same probe | [ASTM E1004](https://www.astm.org/e1004-17.html) | the longitudinal section's offcut |
| Chemistry | Ni, Al, Fe, Mn at 3 heights (XRF or EDS); Fe shows the dilution from the 316 plate | | the middle section |
| Oxygen | Inert-gas fusion, wall against its powder lot | [ASTM E2575](https://www.astm.org/e2575-19.html) | one 1-2 g piece from the top half (outside lab, estimate) |
| Gradient (W4) | EDS line scan of Ni along the height; the length of each step change | | the longitudinal section |

Discard the first 3 mm above the plate in every property measurement except chemistry: the 316 dilutes it.

## 5. Pass lines (proposed, estimates)

| | Pass | Why |
|---|---|---|
| Continuity | full 60 mm length and all 60 layers, no gaps or humps | it is the first question |
| Height | at least 28.5 mm (95 % of plan) with the standoff kept at 12 ± 1 mm | the open-loop layer height worked |
| Width | ± 15 % of the mean over the middle 50 mm | steady melt pool through the heat build-up |
| Cracks | none on the 4 sections at 100× | NAB and Cu-Ni walls in the literature are crack-free when dense |
| Relative density | ≥ 99.0 % (Archimedes) | the study's density objective ([`../README.md`](../README.md)) |
| Porosity on sections | ≤ 1.0 % area, no lack-of-fusion pore over 0.2 mm | the sections confirm the Archimedes number |
| Oxygen | ≤ the powder lot's oxygen + 200 ppm | the chamber, not the powder, should not add oxide |
| Conductivity | within 15 % of the wrought coupon | a check on oxide and porosity, as the arc route's 102 % IACS Cu result ([`../../routes/README.md`](../../routes/README.md)) |
| Gradient (W4) | each step's mean Ni within ± 2 wt% of plan; transition under 2 mm (4 layers) | the two-feeder mix and the hoses work |

## 6. If a wall fails

| What you see | First change | Then |
|---|---|---|
| Wall shorter than planned (standoff grows) | set the layer step to the measured growth per layer for the next 10 layers | feed +10 % |
| Wall grows faster than planned (standoff shrinks) | layer step +0.05 mm | feed -10 % |
| Lack of fusion between layers, unmelted particles | power +10 % (to 800 W at most) | speed 7.5 mm/s (fusion power 417 W for CuNi 90/10 at 400 °C, against 474 W at 10 mm/s) |
| Bead widens, slumps or the top glows past layer 30 | dwell 10 s | power -50 W every 10 layers after layer 20 |
| Round gas pores | check the O₂ log and the analyzer; dry the powder (2 h at 120 °C under argon or vacuum, estimate) | carrier gas -1 L/min; check the hose fittings for in-leak |
| Oxide films between layers (NAB) | purge to 50 ppm before the start | local shielding on the nozzle |
| Cracks | check the plate stayed at 400 °C; cool slower | 5 s → 10 s dwell to even the layers' temperature |
| Fe-rich base thicker than 3 mm | power -10 % for the first 5 layers | |

Change one thing at a time and build the wall again with a new id.

## 7. Powder, argon and time

Powder counts the whole time the feeder runs: 4 s settle, run-in and run-out, the 5 s dwells, and a settle after
each pause ([`tracks.py`](tracks.py)). The deposit is the wall's volume at a 1.5 mm bead; the catch it implies is about
15 % for a thin wall, against the 30 % the feed rates were sized at and the stream-gas study's bound of 25 % or less
measured ([`../../sim/stream-gas/README.md`](../../sim/stream-gas/README.md)). C7.5 measures the real number.

| Wall | Feed | Deposit | Powder fed | Beam on | Build time (with dwells) |
|---|---|---|---|---|---|
| W0 316L | 12.0 g/min | 21.6 g | 149 g | 6 min | 12 min |
| W1 CuNi 90/10 | 13.4 g/min | 24.1 g | 166 g | 6 min | 12 min |
| W2 NAB | 11.5 g/min | 20.6 g | 142 g | 6 min | 12 min |
| W3 NAB, 10 mm | 11.5 g/min | 119.6 g | 623 g | 42 min | 54 min |
| W3 CuNi 90/10, 10 mm | 13.4 g/min | 140.0 g | 730 g | 42 min | 54 min |
| W4 gradient | 13.4 g/min in all | | 81 g CuNi 90/10 + 80 g CuNi 70/30 | 6 min | 12.3 min |

**By alloy,** with C8's matrix ([`commissioning.md`](commissioning.md)) and before the feeder's heel (C7.3):

- **CuNi 90/10:** matrix 104 g + W1 166 g + W3 730 g + W4 81 g, about 1.1 kg. The atomizer has made only C63000 NAB
  so far (ping 2), so buy a gas-atomized CuNi 90/10 lot of at least 1.5 kg (line X-CONS-POWDER in
  [`order.md`](order.md)).
- **NAB:** matrix 89 g + W2 142 g + W3 623 g, about 0.85 kg: two of the atomizer's 0.5 kg lots plus the heel, or one
  lot if W3 is built in CuNi 90/10.
- **CuNi 70/30:** 80 g for W4 plus the heel; a small bought lot.
- **316L:** 8 g + 149 g; a 1 kg bought lot also serves C7's calibration runs.

Calibration powder (C7) is caught in a cup and can go back into its jar after sieving. Overspray from a wall is
weighed for the catch and kept apart; this plan doesn't reuse it.

**Argon per wall session:** purge to 100 ppm at a mixing efficiency of 0.7 takes 35 min at 100 L/min (3.5 m³), and
the process flow of 25 L/min over a thin wall and an hour's cooling adds about 1.8 m³: about 5 m³, or about two
sessions per size-300 cylinder (estimate; [`purge_curve.py`](purge_curve.py),
[`../../design/architecture.md`](../../design/architecture.md) section 6).

**Time:** a wall session is half a day (heat 25 min, purge 35 min, build 12-54 min, cool about 1 h, weigh and
photograph). Sectioning, polishing and measuring take about 2 days per wall (estimate). W0 to W4 take about 2 weeks
at 20 h/week after C9.

## 8. Records

One row per wall in [`out/first_wall_log.csv`](out/first_wall_log.csv): the settings as run, the powder lot and
weights, the O₂ at the start and its maximum, the plate temperature, the pauses and Z corrections, then each
measurement in section 4 and the pass or fail of each line in section 5. Photos and section images go in a folder per
wall id next to it.

## 9. Open questions

- **The settings.** All powers and feeds here are the model's and this plan's; C8 replaces them.
- **Ping 2's walls** (process trials on the Mines FormAlloy X2 and Utah InssTek MX-Lab, PR 537, in progress) will
  measure the window for the same alloys and geometry on 1 kW and 500 W IR machines. If they land first, take their
  power-to-fusion ratio as C8's starting point.
- **Ping 3's back-reflection trip** (PR 533, in progress) sets the photodiode's threshold; until then C4.14 and the
  stop rule above use a provisional value.
- **CuNi 70/30 powder** for W4 is not on the study's order list; [`order.md`](order.md) lists it as an option.
