# Interference and shielding for the scan controller (issue 551)

This folder answers three questions about the scan controller board:

- where its box should go in FT-1;
- how its cables should run and be grounded;
- which enclosure it should have.

The answers come from FT-1's CAD and a near-field model of every current-carrying neighbor. A 2D field solve covers
cable-to-cable coupling, and the enclosure options get shielding models whose formulas are checked against GetDP
(FEM) and Meep (FDTD). Every number is labeled by where it comes from:

- **simulated**: a solver's output;
- **model**: a formula or lumped circuit;
- **estimate**;
- **data sheet** or **published**.

## Answers

### Position: P3, on the bench where the PC tower stood

The box (a Hammond 1590D) lies flat on the bench. Its center is at world (547, 154, −245) mm and its connector side
faces +y (the back), where the PC's cables already leave. [`out/placement.json`](out/placement.json) has its
bounding box and axes for the enclosure CAD. The ranking is P3 > P1 > P4 > P2.

- **Magnetic pickup doesn't decide it.** At every position, every board net and cable is 60-145 dB under its
  threshold, even with no enclosure (simulated). The board nets use the routed board's loop areas.
- **The surrounding field and exposure to fast transients decide it.**
  - At P3 the box sits in 0.24 µT of 60-180 Hz field and 0.9 µT of SSR and galvo edges (simulated).
  - At the two cabinet positions it would sit in 7.7-31 µT and 7.8-24 µT (simulated).
  - P3 is more than 0.4 m from the contactors, the SSRs and the five switching supplies.
  - P3 keeps the PC's cable routes: a 2.4 m XY2-100 cable and a 1.35 m laser cable (model).
  - The heater harness runs along the bench ~100 mm from the box's left end (world x = 453 mm; CAD). Keep it
    there or farther.
- **P1, on rail B beside the Pi, is the fallback.**
  - Its USB and 24 V runs are short.
  - But the box would sit ~60 mm from the three HDR supplies (CAD), ~50 mm from the right-hand mains duct and
    ~90 mm above the heater's rail-C wiring. Those two routes are estimated; the CAD doesn't draw them.
- **P4, on the gantry by the head, is magnetically the quietest.**
  - It has the shortest DB-25 cable (0.43 m).
  - But it puts the box beside the build chamber's powder and heat.
  - USB, 24 V and the status wiring would all stretch 2-3 m from the cabinet.
- **P2 sits on the heater's 16.7 A DC loop.** The space by rail D is also smaller than the box.

### Cable routing

- **XY2-100 cable.** Use a 25-way cable with twisted pairs under an overall braid. Clamp the braid 360° in metal
  backshells at both ends; a pigtail undoes it. Take a 2 kV / 5 ns EFT burst on a line touching the cable for 1 m
  (model). The common mode at the head is:
  - 3-4 V with 360° bonds;
  - 150-190 V with a 50 mm pigtail;
  - 11 V to 1.4 kV with no braid.

  The low end of the no-braid range assumes the 4.7 nF holds a short cable; the high end is far from it. The
  receivers tolerate −7..+12 V. A 500 V / 50 ns contactor arc gives at most 13 mV with 360° bonds (model).
- **Separation.**
  - Keep the cable ≥ 100 mm from the mains cords, the heater harness and the cabinet's mains and heater ducts.
  - Keep it ≥ 50 mm from the Zaber 48 V cord.
  - Where cables must cross, cross at 90°.
  - At 100 mm along the frame, even an unshielded cable gets under 40 mV from that EFT burst (model).
- **Tie cables down along grounded metal: the frame, or a metal bench top or tray.** At 20-100 mm gaps, cables
  lying on the frame couple 5-120× less than cables 40 mm above it (simulated). Touching, they couple almost the
  same.
- **The XY2-100 cable may share the gantry run with the ±15 V head cable.** The CAD keeps them 16-20 mm apart. The
  galvo current is the largest magnetic aggressor on the XY2-100 cable, and it is still 83 dB under the RS-422
  threshold at P3 (simulated).
- **Laser cable.**
  - Run AOUT/AGND and GATE+/GATE− as twisted pairs under one shield.
  - Bond the shield at the box's EMC gland and at the laser's connector shell.
  - The laser's inputs respond in 20 µs (gate) and 100 µs (analog) (spec.md), so nanosecond spikes don't reach
    them. The fast, exposed inputs are the head's RS-422 receivers.
- **Run 24 V, USB and the PE strap together** from the cabinet's bottom gland (the one the PC's cord used). The ground
  loop they make then encloses almost no area.
- **Bundles.** There are two:
  - signal: the XY2-100 cable, which may share the gantry run with the ±15 V head cable, plus the laser cable on its
    own path;
  - box supply: 24 V, USB, the PE strap and the status-input cable.

  The status inputs come from the cabinet's relays and carry their contact transients. Keep them in the box-supply
  bundle, ≥ 100 mm from the XY2-100 cable beyond the first 0.3 m.

### Grounding

- Bond the box's M5 ground stud to the cabinet's PE stud with 4 mm² green/yellow wire, ≤ 0.5 m long.
- Screw the DB-25 flange to the box wall, metal to metal, and clamp the XY2-100 braid 360° at both ends.
- Keep GND_H to chassis through 1 MΩ ∥ 4.7 nF at the DB-25 (MH2). The 4.7 nF holds the HEAD domain's common mode
  during a fast edge. Without it, the cable's common mode is set by its capacitances alone (the "bound" column in
  the tables).
- Keep GND to chassis at 0 Ω at the 24 V entry (MH3). GND_L has no chassis tie on the board; it is referenced at the
  laser.

### Enclosure: option 1, the die-cast aluminum Hammond 1590D, grounded, with the lid gasketed

- **No enclosure stops 60 Hz magnetic fields.** The Al box gives 0.2 dB and the 1 mm steel box 9 dB (model; the 2D
  FEM agrees within 0.4 dB). Distance does that job, which is why the position matters more than the box.
- **From 20 kHz to 30 MHz the Al box gives 32-35 dB against magnetic fields** (model). The DB-25 cutout and the
  glands set that number; the wall alone gives 73 dB at 100 kHz.
- **Against electric fields** it gives 58 dB at 2 MHz, and 24 dB against plane waves at 100 MHz (model). Every
  opening is counted as an open slot.
- **The 1 mm steel DIN box** matches it from 20 kHz up and is 9 dB better at 60 Hz, which doesn't matter at these
  margins. The 1590D fits the board as laid out and is what the enclosure CAD uses.
- **The plastic DIN housing with a tin-plated steel can** gives 45-50 dB magnetic from 100 kHz to 2 MHz over the
  board (model). But a can can't span the four isolated domains without bridging them, and the connector edge and
  cables stay outside it.
- **Conductive filament, in plain numbers:**
  - Proto-pasta conductive PLA, printed 3 mm thick at 30 Ω·cm (published), is a 100 Ω/sq wall. It gives 9 dB
    against plane waves (6 dB at 100 MHz with the openings) and 0 dB against magnetic fields at every frequency
    in this machine (model; Meep agrees within 0.2 dB).
  - Graphene PLA (0.6 Ω·cm, published) gives 40 dB against plane waves and 0 dB magnetic below 1 MHz.
  - Electrifi (0.006 Ω·cm, published) has a 120 dB plane-wave wall, but only 2.6 dB magnetic at 100 kHz and 23 dB at
    2 MHz.
  - The openings cap Electrifi and graphene PLA at ~15 dB against plane waves at 100 MHz.
  - ESD-safe PETG gives 0 dB, except against electric fields below ~1 kHz.

  At best, a printed box is a static and electric-field shield. It does nothing against the 60 Hz-100 kHz magnetic
  fields in this machine.

![Magnetic field in a vertical slice through the cabinet and the bench](img/field_map_x490.png)

![Margins at the four positions](img/interference_margins.png)

![Transient common mode on the XY2-100 cable](img/transient_common_mode.png)

![Shielding effectiveness of the enclosure options](img/shielding_se_vs_frequency.png)

The 1920 × 1080 versions for video, with no text under 24 pt, are in [`img/video/`](img/video/).

## How it works

### 1. Geometry

[`geometry.py`](geometry.py) builds FT-1 from `ft_model.py` ("FT-1", 599 parts) and records every cable's routed
polyline, as `ft_electrical.py` draws it, in [`out/ft1_layout.json`](out/ft1_layout.json). It also records the
cabinet's constants and every part's bounding box.

The world frame:

- the origin is the powder plane's center, +x is the recoat direction, +y is toward the back and +z is up;
- the bench top is at z = −272.6 mm;
- the cabinet's inside is x 437-640, y −180-430, z 140-750 mm.

The cabinet's internal mains and heater wiring isn't drawn in the CAD. It is estimated as runs along the ducts and
rail C (`MAINS_INSIDE`, `HEATER_INSIDE` in `interference.py`). The CAD has no chiller; it is placed in front of the
bench's right end, where its hoses end (estimate).

### 2. Magnetic near field

The model is in [`interference.py`](interference.py).

- **Cables.** Every cable is a go/return pair along its routed polyline, with a separation for its type. B comes
  from the exact finite-segment Biot-Savart law.
- **Other sources.** Switching supplies, contactor coils, the laser's internal supply, the chiller and the galvos are
  magnetic dipoles of unknown orientation (the worst-case bound μ0m/2πr³).
- **Strengths.** Source strengths are estimates anchored to data-sheet values: the bed's 16.7 A, circuit B's
  15.2 A, the laser's 10 A label, the head's ±15 V at up to 6 A, and the chiller's 17.4 A. The full list is in the
  sources table below.
- **The cabinet wall.** A source inside the cabinet seen from outside, or the other way round, is attenuated by the
  cabinet. The cabinet is 14 ga steel, modeled as a Kaden sphere of its volume (σ 6 MS/m, μr 200, estimates)
  combined with the door seam's leakage (24.6 dB). That gives 6.5 dB at 60 Hz, 11.5 dB at 180 Hz and ~24.5 dB above
  3 kHz (model).

### 3. Victims and thresholds

- **Board nets.** Each net's loop area comes from the routed board, `../../kicad/scan-controller.kicad_pcb`. Its
  sha256 prefix is recorded in `out/placement.json`. Every layer carries its domain's ground pour, so a trace's loop
  is its routed length times 0.25 mm to the pour (7628 prepreg plus copper). The 0-10 V output counts its gain-of-4
  stage's input side four times.
- **Induced voltage.** The EMF is the loop area times the worst-orientation peak dB/dt at the worst point of the
  box's volume.
- **Cables.** The XY2-100 and laser cables take the worst-orientation flux through each segment of their route from
  the candidate position:
  - through a 1.2 mm differential ribbon, with −20 dB for twisting (estimate);
  - through a 30 mm common-mode ribbon over the frame.
- **Braid.** A braid bonded at both ends only helps above its ~3 kHz cutoff (model).
- **Thresholds.**
  - RS-422 differential: ±200 mV (TIA/EIA-422).
  - Common mode: −7..+12 V (SP3485 class).
  - 0-10 V line: 0.1 V (1 %).
  - Gate: ~2.5 V (estimate).
  - Watchdog RC nodes: 13 mV, a 1 % trip-time shift (estimate).
  - Heartbeat: 0.4 V of Schmitt hysteresis (estimate).

### 4. Electric coupling and fast transients

[`capacitance2d.py`](capacitance2d.py) solves Laplace's equation in 2D with finite differences at 0.125 mm. It
finds the capacitance matrix of the XY2-100 cable beside an aggressor cable:

- the XY2-100 cable has 12 conductors on a ring in PE and a PVC jacket, OD 8.5 mm, with or without a braid;
- the aggressor is a live wire and its return in 7.5 mm PVC;
- the gap is 0-100 mm, with both cables lying on a grounded frame or 40 mm above it.

A lumped model then turns that capacitance into the common-mode voltage of a transient on the aggressor
(estimates):

- **No braid:** the bound is the capacitive divider far from any termination. For a short cable, the 4.7 nF GND_H
  capacitor holds the cable's end, with the 60 pF barrier and the head's 1.5 kΩ receivers.
- **Braid:** the shield current goes through the braid's transfer impedance (15 mΩ/m, 1 nH/m), plus a 50 mm pigtail
  (50 nH) where there is one.
- **Common to differential conversion:** 2 % twisted-pair imbalance.
- **Scenarios:**
  - an IEC 61000-4-4 level-3 EFT burst (2 kV, 5 ns, on both conductors of a mains or relay line);
  - an unsuppressed contactor arc (500 V, 50 ns);
  - a motor PWM edge (48 V, 20 ns);
  - SSR switching (24 V, 10 µs).

  All four are estimates.
- **Solver check:** on a coax, the solver comes out 4.6 % low against the analytic capacitance (staircase grid).

### 5. Shielding effectiveness

[`shielding.py`](shielding.py) models each enclosure option against three kinds of field:

- **Magnetic near field.** Kaden's closed spherical shell at the box's volume-equivalent radius gives the wall's
  shielding. Bethe small-hole leakage gives each opening's, 30 mm inside it. Near resonance, λ/2L takes over.
- **Electric near field (at 0.1 m) and plane wave.** Schelkunoff's exact single-sheet formula gives the wall's
  shielding, and each opening leaks λ/2L (Ott 2009, section 6.10).
- **Openings.** They come from the enclosure CAD (`../../enclosure/out/enclosure.json`):
  - the DB-25 cutout, 39.5 × 11 mm, taken as open (a mated plug with a metal backshell closes most of it);
  - the hood's nylon 24 V gland (16.3 mm);
  - the two EMC glands with their shields clamped (4 mm effective, estimate);
  - the hood's gasketed rear edge;
  - the micro-USB cutout (12 × 9 mm);
  - the lid seam.

  Openings add in amplitude (worst case).

### 6. Solver checks

- **GetDP + Gmsh** ([`getdp_check.py`](getdp_check.py)): 2D magnetodynamics (the a-formulation), with walls meshed in
  structured quads at ≥ 6 layers per skin depth.
  - A circular shell of Al, steel and Electrifi from 60 Hz to 2 MHz matches Kaden's cylinder formula within 0.37 dB
    in all 9 cases.
  - The 1590D's long section matches the equal-area cylinder from −1.9 dB (field along its length) to +9.9 dB (field
    across it). The equivalent-radius model is therefore up to ~2 dB optimistic in the worst direction (simulated).
- **Meep** ([`meep_check.py`](meep_check.py)): 1D FDTD of a plane wave through a 3 mm print from 100 MHz to 1 GHz. It
  matches the sheet formula within 0.19 dB for Proto-pasta and 0.71 dB for graphene PLA (simulated).

## What the models leave out

- **Source strengths and the cabinet's internal routes are estimates.** A near-field probe or clamp-on current probe
  survey of the running cabinet would pin them down. The ranking is robust to factors of ~10, because the margins
  are 50 dB or more.
- **The transient model is 2D cross-sections with a lumped circuit, not a transmission-line solution.** The bound
  and short-cable columns bracket the answer. An EFT test on the assembled machine (IEC 61000-4-4, 1 kV on the
  XY2-100 cable's clamp, 2 kV on the mains) is the real proof.
- **Openings are counted as open slots, so the 1590D's high-frequency numbers are a floor.**
- **The conductive-filament resistivities are vendor and press figures.** Printed parts are often several times
  worse across layers; Proto-pasta quotes 115 Ω·cm across.

## How to rerun

Run these from this folder. `geometry.py` needs CadQuery (with shapely and ezdxf) to build FT-1's CAD; everything
else needs numpy, scipy and matplotlib, plus the Gmsh Python API with the `getdp` binary, and Meep, for the two
checks.

```bash
nice -n 10 python geometry.py                         # ~3 min: out/ft1_layout.json
python3 shielding.py                                  # out/shielding.json, out/shielding_sweep.json
OMP_NUM_THREADS=2 nice -n 10 python3 getdp_check.py   # ~1 min: out/getdp_check.json
OMP_NUM_THREADS=1 nice -n 10 python3 meep_check.py    # ~30 s: out/meep_check.json
python3 shielding.py                                  # again, to fold the checks into shielding.json
nice -n 10 python3 interference.py                    # out/interference.json, out/placement.json
OMP_NUM_THREADS=2 nice -n 10 python3 capacitance2d.py # ~1.5 min: out/capacitance2d.json
python3 plots.py                                      # img/*.png and img/video/*.png
python3 tables.py                                     # out/tables.md, and the tables below
```

`interference.py` reads the routed board's loop areas whenever `../../kicad/scan-controller.kicad_pcb` exists. If
the board file is missing, it falls back to the pre-layout estimates.

## Files

| file | what |
|---|---|
| `geometry.py` → `out/ft1_layout.json` | FT-1's cable routes, constants and part boxes from the CAD |
| `interference.py` → `out/interference.json`, `out/placement.json` | magnetic near field, pickup on board nets and cables, ranking, routing and grounding rules |
| `capacitance2d.py` → `out/capacitance2d.json` | 2D electrostatics and transient common mode |
| `shielding.py` → `out/shielding.json`, `out/shielding_sweep.json` | shielding effectiveness of the enclosure options |
| `getdp_check.py` → `out/getdp_check.json` | FEM check of the magnetic shielding formula |
| `meep_check.py` → `out/meep_check.json` | FDTD check of the plane-wave shielding of the prints |
| `plots.py` → `img/`, `img/video/` | the four figures, two variants each |
| `tables.py` → `out/tables.md` | the tables below |

## Sources

- Hammond Manufacturing, 1590D drawing (data sheet), via the enclosure CAD in `../../enclosure/`.
- Proto-pasta conductive PLA: 15 Ω·cm molded, 30 Ω·cm printed along layers, 115 Ω·cm across (vendor data, as
  listed by MatterHackers and Adafruit).
- Black Magic 3D graphene PLA: 0.6 Ω·cm (company figure in press coverage; the launch sheet says 1 Ω·cm).
- Multi3D Electrifi: 0.006 Ω·cm (retailer spec sheet); 0.001-0.1 Ω·cm depending on print settings (Filament2Print).
- 3DXTech 3DXSTAT ESD-safe PETG: 10⁷-10⁹ Ω surface resistance (vendor).
- H. Kaden, *Wirbelströme und Schirmung in der Nachrichtentechnik*, Springer, 1959.
- S. A. Schelkunoff, "The impedance concept and its application to problems of reflection, refraction, shielding and
  power absorption," *Bell System Technical Journal* 17, 17-48 (1938),
  [doi:10.1002/j.1538-7305.1938.tb00774.x](https://doi.org/10.1002/j.1538-7305.1938.tb00774.x).
- H. A. Bethe, "Theory of diffraction by small holes," *Physical Review* 66, 163 (1944),
  [doi:10.1103/PhysRev.66.163](https://doi.org/10.1103/PhysRev.66.163).
- H. W. Ott, *Electromagnetic Compatibility Engineering*, Wiley, 2009, section 6.10 (apertures).
- TIA/EIA-422-B (receiver threshold); IEC 61000-4-4 (electrical fast transient/burst immunity).
- C. Geuzaine and J.-F. Remacle, "Gmsh," *Int. J. Numer. Meth. Eng.* 79, 1309 (2009),
  [doi:10.1002/nme.2579](https://doi.org/10.1002/nme.2579); GetDP, [getdp.info](https://getdp.info).
- A. F. Oskooi et al., "Meep," *Comput. Phys. Commun.* 181, 687 (2010),
  [doi:10.1016/j.cpc.2009.11.008](https://doi.org/10.1016/j.cpc.2009.11.008).

## Full results

Regenerated by `tables.py` from `out/*.json`.

<!-- BEGIN tables.py -->
#### Candidate positions (simulated)

|  | position | B 60-180 Hz, µT | B 1-20 kHz edges, µT | B ≥ 20 kHz, µT | worst board margin, dB (no enclosure) | XY2-100 pair margin, dB | XY2-100 CM margin, dB | laser AOUT pickup | XY2-100 cable, m | laser cable, m |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | in the cabinet, rail B's free right end (beside the Pi node) | 31 | 7.8 | 0.87 | 72.6 (0-10 V output) | 79.7 | 62.7 | 101 uV | 2.44 | 1.7 |
| P2 | in the cabinet, back panel low right (by the mains terminals, rail D) | 7.7 | 24 | 0.25 | 74.7 (0-10 V output) | 81.4 | 64.4 | 53.1 uV | 2.26 | 1.53 |
| P3 | on the bench where the PC tower stood (under the cabinet, outside it) | 0.24 | 0.93 | 0.0053 | 104.6 (0-10 V output) | 83.2 | 66.1 | 16.9 uV | 2.42 | 1.35 |
| P4 | on the gantry's back cross-beam, by the scan head (shortest DB-25) | 0.15 | 0.3 | 0.0069 | 109.6 (0-10 V output) | 114.3 | 97.2 | 15.8 uV | 0.43 | 0.83 |

#### Board nets (loop areas from the routed board, model)

| net | loop, mm2 | threshold, V | threshold basis | margin at P1, dB (no box) | margin at P3, dB (no box) | margin at P3, dB (in the 1590D) |
|---|---|---|---|---|---|---|
| RS-422 pair on the board (driver to DB-25) | 7.79 | 0.2 | RS-422 receiver threshold +-200 mV (TIA/EIA-422) | 94.1 | 126.1 | 149.1 |
| 0-10 V output (op-amp to J3) | 46.16 | 0.1 | 0.1 V = 1 % of the 0-10 V command (the laser reads 1-10 V as 10-100 %, spec.md) | 72.6 | 104.6 | 127.6 |
| Gate output (UCC27517 to J3) | 20.24 | 2.5 | the laser's gate is a 5-24 V CMOS input (spec.md); ~2.5 V threshold assumed (estimate) | 107.7 | 139.8 | 162.7 |
| Watchdog RC timing nodes (74LVC1G123: U10 frame, U12 firmware) | 2.26 | 0.013 | a 1 % shift of the trip time: ~13 mV on the RC ramp (tw 30 us and 5 ms, spec.md section 3; estimate) | 81.1 | 113.1 | 136.1 |
| Heartbeat line WD_HB (Pico to U12's B input) | 21.0 | 0.4 | Schmitt-input hysteresis, ~0.4 V at 3.3 V (estimate) | 91.5 | 123.5 | 146.5 |

#### Sources (estimates unless the basis says otherwise)

| source | model | components (peak) | basis |
|---|---|---|---|
| Cabinet mains wiring, gland up the ducts to Q1 (inside) | pair | 60 Hz 60 Hz, 21.496 A; 180 Hz (rectifier harmonics) 180 Hz, 10.748 A | 15.2 A, circuit B's peak load (control README), taken as rms; 3rd harmonic 50 % (estimate: the HDR-150s have no PFC); internal route estimated (not drawn in the CAD) |
| Cabinet mains cord, gland to the outlet (outside) | pair | 60 Hz 60 Hz, 21.496 A; 180 Hz (rectifier harmonics) 180 Hz, 10.748 A | as above; SJOOW 14 AWG cord, conductors ~4 mm apart (estimate) |
| Heater 24 V DC loop in the cabinet (HRP-600-24, K1/K2, SSRs) | pair | SSR edges (~100 us) 3200 Hz, 16.7 A; HRP-600 output ripple 100000 Hz, 0.05 A | 16.7 A, the T3 bed's 8 cartridges at 24 V (control README); SSR switching time ~100 us and ripple 0.1 A p-p (estimates) |
| Heater harness to the bed (2 runs, sleeved pairs) | pair | SSR edges (~100 us) 3200 Hz, 8.35 A; HRP-600 output ripple 100000 Hz, 0.025 A | 16.7 A split over the two runs (estimate); pairs not twisted, 5 mm apart in the sleeve (estimate) |
| +-15 V cable to the scan head (galvo current) | pair | galvo current steps (~100 us) 3200 Hz, 6 A | +-(15 + 1.5) V at up to 6 A peak (hurrySCAN 20/30 data sheet, ft_electrical.py); 100 us rise (estimate) |
| Zaber 48 V cord (stepper chopping ripple) | pair | chopper ripple 30000 Hz, 0.5 A | PS14S-48V37; 1 A p-p ripple at ~30 kHz on the supply cord (estimate; the drives are inside the stages) |
| Laser mains cord (240 V, 10 A label) | pair | 60 Hz 60 Hz, 14.1421 A; 180 Hz (rectifier harmonics) 180 Hz, 7.07107 A | IPG label 200-240 V 10 A (control README); cord route estimated |
| Chiller mains cord (17.4 A max) | pair | 60 Hz 60 Hz, 24.6073 A; 180 Hz (rectifier harmonics) 180 Hz, 4.92146 A | TEYU CW-6000DN on circuit C, 17.4 A max (control README); position assumed (the CAD has no chiller; its hoses end in front of the bench's right end) |
| HRP-600-24 heater supply (stray field) | dipole | switching 100000 Hz, 0.005 A m2 | dipole sized for ~1 uT at 0.1 m at 100 kHz (estimate) |
| SDR-240-24 control supply | dipole | switching 100000 Hz, 0.002 A m2 | estimate |
| HDR-150-15 (+15 V) | dipole | switching 70000 Hz, 0.002 A m2 | estimate |
| HDR-150-15 (-15 V) | dipole | switching 70000 Hz, 0.002 A m2 | estimate |
| HDR-60-5 (Pi supply) | dipole | switching 70000 Hz, 0.001 A m2 | estimate |
| K1/K2 contactor coils (switching) | dipole | coil turn-off (~5 ms) 30 Hz, 0.01 A m2 | leakage moment 0.01 A m^2 (estimate) |
| Laser's internal supply (outside its chassis) | dipole | switching 100000 Hz, 0.01 A m2; 60 Hz 60 Hz, 0.02 A m2 | ~1.4 kW in a steel 6U chassis; 0.01-0.02 A m^2 outside it (estimate) |
| Chiller compressor and fan (assumed position) | dipole | 60 Hz 60 Hz, 0.05 A m2 | 0.05 A m^2 (estimate); position assumed |
| Scan head's galvo motors and drivers | dipole | galvo steps 3200 Hz, 0.005 A m2 | estimate |

#### Shielding effectiveness, magnetic near field, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Die-cast aluminum box (Hammond 1590), lid gasketed, grounded | 0.2 | 13.7 | 31.8 | 34.4 | 34.4 | 34.1 | 32 | 23.9 | 14.3 |
| 1a'. Same box, lid on its 4 screws only | 0.2 | 13.7 | 31.8 | 34.4 | 33.5 | 31.7 | 24.9 | 15.4 | 5.8 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 8.9 | 16.3 | 34.5 | 34.6 | 34.4 | 34.1 | 32 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 4.9 | 5.1 | 20.6 | 44.7 | 50 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3b. Graphene PLA print, 3 mm | 0 | 0 | 0 | 0 | 0 | 1 | 8.2 | 11.2 | 5.3 |
| 3c. Electrifi print, 3 mm | 0 | 0 | 0 | 2.6 | 22.8 | 27.9 | 24.8 | 15.4 | 5.8 |
| 3d. ESD-safe PETG print, 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### Shielding effectiveness, electric near field, 0.1 m, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Die-cast aluminum box (Hammond 1590), lid gasketed, grounded | 148.3 | 123.9 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 1a'. Same box, lid on its 4 screws only | 139.8 | 115.4 | 89.3 | 75.4 | 49.3 | 39.8 | 25.8 | 15.4 | 5.8 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 148.3 | 123.9 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 142.2 | 117.7 | 91.7 | 77.7 | 51.7 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 135.4 | 111 | 85 | 71 | 45 | 35.5 | 21.6 | 11.3 | 2.4 |
| 3b. Graphene PLA print, 3 mm | 139.7 | 115.2 | 89.2 | 75.2 | 49.2 | 39.7 | 25.7 | 15.2 | 5.7 |
| 3c. Electrifi print, 3 mm | 139.8 | 115.4 | 89.3 | 75.4 | 49.3 | 39.8 | 25.8 | 15.4 | 5.8 |
| 3d. ESD-safe PETG print, 3 mm | 24.1 | 5.6 | 0.4 | 0.1 | 0 | 0 | 0 | 0 | 0 |

#### Shielding effectiveness, plane wave, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Die-cast aluminum box (Hammond 1590), lid gasketed, grounded | 132.8 | 121.6 | 97.8 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 1a'. Same box, lid on its 4 screws only | 130.7 | 114.4 | 89.3 | 75.4 | 49.3 | 39.8 | 25.8 | 15.4 | 5.8 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 120.7 | 118 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 108.8 | 106.3 | 91 | 77.7 | 51.7 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 9.2 | 9.2 | 9.2 | 9.2 | 9.1 | 8.9 | 8 | 5.7 | 1.3 |
| 3b. Graphene PLA print, 3 mm | 39.6 | 39.6 | 39.5 | 39.4 | 37.1 | 33.7 | 24.2 | 14.8 | 5.7 |
| 3c. Electrifi print, 3 mm | 79.5 | 79.3 | 77.1 | 71.2 | 49.1 | 39.7 | 25.8 | 15.4 | 5.8 |
| 3d. ESD-safe PETG print, 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### Wall materials (published resistivity; SE is the wall alone, model)

| material | rho, ohm cm | R_s (3 mm or wall), ohm/sq | skin depth at 100 MHz, mm | plane wave at 100 MHz, dB | magnetic at 100 kHz, dB | magnetic at 60 Hz, dB | source |
|---|---|---|---|---|---|---|---|
| Conductive PLA (Proto-pasta), 3 mm print | 30 | 100 | 27.5664 | 9.2 | 0.0 | 0.0 | Proto-pasta: 15 ohm cm molded, 30 ohm cm printed along layers, 115 ohm cm across layers (vendor data, MatterHackers/Adafruit listings); 30 ohm cm used |
| Graphene PLA (Black Magic 3D), 3 mm print | 0.6 | 2 | 3.8985 | 39.6 | 0.0 | 0.0 | 0.6 ohm cm (company figure in press coverage; launch sheet 1 ohm cm); printed parts are usually worse than the filament (published studies) |
| Electrifi (copper-polyester), 3 mm print | 0.006 | 0.02 | 0.3898 | 119.6 | 2.8 | 0.0 | 0.006 ohm cm (retailer spec sheet); 0.001-0.1 ohm cm (Multi3D's own copy via Filament2Print), depending on print settings |
| ESD-safe PETG (3DXSTAT), 3 mm print | 3e+07 | 1e+08 | 27566.4448 | 0.0 | -0.0 | 0.0 | 3DXTech: 1e7-1e9 ohm surface resistance (vendor); 1e8 used. Static-dissipative, not a shield |
| Die-cast aluminum (Hammond 1590), 2.0 mm | 7.14e-06 | 3.57e-05 | 0.0135 | 300.0 | 72.6 | 0.41 | t: Hammond 1590 data sheet, wall ~0.08 in. (2 mm), 2.25-2.5 mm on some drawings (data sheet); sigma: 21-27 % IACS for A380/ADC12-type die-casting alloys (published range; Hammond names no grade), 25 % used (estimate) |

#### GetDP check: 2D magnetodynamic FEM vs Kaden's cylinder formula

| section | wall | f, Hz | skin depth, mm | FEM, dB (simulated) | formula, dB (model) | FEM - formula, dB | elements |
|---|---|---|---|---|---|---|---|
| ring | al_diecast | 60 | 17.3652 | 0.82 | 0.86 | -0.03 | 21128 |
| ring | al_diecast | 1000 | 4.2536 | 17.72 | 17.89 | -0.18 | 21128 |
| ring | al_diecast | 20000 | 0.9511 | 46.4 | 46.63 | -0.23 | 22920 |
| ring | al_diecast | 100000 | 0.4254 | 75.77 | 76.07 | -0.3 | 27016 |
| ring | steel_din | 60 | 1.8757 | 7.75 | 7.83 | -0.08 | 21118 |
| ring | steel_din | 1000 | 0.4594 | 17.35 | 17.52 | -0.17 | 23166 |
| ring | steel_din | 20000 | 0.1027 | 88.22 | 88.59 | -0.37 | 286970 |
| ring | electrifi | 100000 | 12.3281 | 4.56 | 4.72 | -0.16 | 21380 |
| ring | electrifi | 2e+06 | 2.7566 | 28.96 | 29.21 | -0.26 | 21380 |
| rect (x) | al_diecast | 60 | 17.3652 | 0.35 | 0.57 | -0.22 | 15970 |
| rect (x) | al_diecast | 1000 | 4.2536 | 14.28 | 16.03 | -1.75 | 15970 |
| rect (x) | al_diecast | 20000 | 0.9511 | 42.91 | 44.71 | -1.81 | 18640 |
| rect (x) | al_diecast | 100000 | 0.4254 | 72.25 | 74.13 | -1.89 | 29926 |
| rect_y (y) | al_diecast | 60 | 17.3652 | 1.49 | 0.57 | 0.92 | 15970 |
| rect_y (y) | al_diecast | 1000 | 4.2536 | 25.08 | 16.03 | 9.05 | 15970 |
| rect_y (y) | al_diecast | 20000 | 0.9511 | 54.49 | 44.71 | 9.77 | 18640 |
| rect_y (y) | al_diecast | 100000 | 0.4254 | 83.99 | 74.13 | 9.86 | 29926 |

#### Meep check: 1D FDTD plane wave through a 3 mm print

| material | f | FDTD, dB (simulated) | sheet formula, dB (model) |
|---|---|---|---|
| pla_protopasta | 100 MHz | 9.35 | 9.2 |
| pla_protopasta | 550 MHz | 9.39 | 9.2 |
| pla_protopasta | 1000 MHz | 9.39 | 9.21 |
| pla_graphene | 100 MHz | 39.82 | 39.64 |
| pla_graphene | 550 MHz | 41.85 | 41.36 |
| pla_graphene | 1000 MHz | 44.78 | 44.07 |

#### Transient common mode on the XY2-100 cable, 1 m side by side (2D solve + lumped model)

| aggressor | cables | gap, mm | C to the live wire, pF/m | no braid, bound | no braid, short cable | braid, 50 mm pigtail | braid, 360 degrees | differential, 360 degrees (2 % imbalance) |
|---|---|---|---|---|---|---|---|---|
| EFT burst on a mains or relay line | on the frame | 0 | 21.181 | 483 V | 10.6 V | 149 V | 3.14 V | 62.9 mV |
| EFT burst on a mains or relay line | on the frame | 20 | 0.698 | 23.7 V | 439 mV | 4.91 V | 103 mV | 2.07 mV |
| EFT burst on a mains or relay line | on the frame | 50 | 0.051 | 1.82 V | 33.6 mV | 374 mV | 7.9 mV | 160 uV |
| EFT burst on a mains or relay line | on the frame | 100 | 0.001 | 35 mV | 600 uV | 7 mV | 200 uV | < 0.1 mV |
| EFT burst on a mains or relay line | 40 mm above | 0 | 26.934 | 1.38e+03 V | 14.7 V | 189 V | 3.98 V | 79.7 mV |
| EFT burst on a mains or relay line | 40 mm above | 20 | 3.232 | 413 V | 2.07 V | 21.5 V | 454 mV | 9.07 mV |
| EFT burst on a mains or relay line | 40 mm above | 50 | 0.869 | 119 V | 566 mV | 5.86 V | 123 mV | 2.47 mV |
| EFT burst on a mains or relay line | 40 mm above | 100 | 0.12 | 16.5 V | 78 mV | 808 mV | 17 mV | 340 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 0 | 21.181 | 99.3 V | 2.17 V | 316 mV | 10.7 mV | 210 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 20 | 0.698 | 3.89 V | 71.8 mV | 8 mV | 300 uV | 10 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 50 | 0.051 | 287 mV | 5.3 mV | 1 mV | < 0.1 mV | < 0.1 mV |
| Unsuppressed contactor or relay contact arc | on the frame | 100 | 0.001 | 5 mV | 100 uV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 0 | 26.934 | 262 V | 2.79 V | 371 mV | 12.5 mV | 250 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 20 | 3.232 | 67.4 V | 337 mV | 36 mV | 1.2 mV | 20 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 50 | 0.869 | 19.1 V | 90.6 mV | 10 mV | 300 uV | 10 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 100 | 0.12 | 2.65 V | 12.5 mV | 1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 0 | 21.181 | 9.53 V | 209 mV | 188 mV | 4.8 mV | 100 uV |
| Motor lead, PWM edge | on the frame | 20 | 0.698 | 373 mV | 6.9 mV | 5 mV | 100 uV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 50 | 0.051 | 28 mV | 500 uV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 100 | 0.001 | 1 mV | < 0.1 mV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | 40 mm above | 0 | 26.934 | 25.2 V | 268 mV | 221 mV | 5.6 mV | 110 uV |
| Motor lead, PWM edge | 40 mm above | 20 | 3.232 | 6.47 V | 32.4 mV | 21 mV | 500 uV | 10 uV |
| Motor lead, PWM edge | 40 mm above | 50 | 0.869 | 1.84 V | 8.7 mV | 6 mV | 100 uV | < 0.1 mV |
| Motor lead, PWM edge | 40 mm above | 100 | 0.12 | 254 mV | 1.2 mV | 1 mV | < 0.1 mV | < 0.1 mV |

<!-- END tables.py -->
