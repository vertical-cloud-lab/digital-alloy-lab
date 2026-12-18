# 8 in valve body printed by gas metal arc DED in ER316LSi (replacement for a 316L valve body): reconstruction

Near-net wire-arc DED preform for an 8 in 316L valve body replacement, built to qualify GMA-DED under ASME IX and the Section III arc-DED code case [S1][S2][S4]

Catalog row `epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body` in [`../catalog.md`](../catalog.md). Process WAAM (gas metal arc DED, spray transfer), material ER316LSi (deposited 316LSi stainless steel; 316L density used). **Fidelity C**: The as-printed body is scaled from the S1 p.2 photo, which has a steel rule in inches standing against it; the rule's label spacing changes from 17.5 to 15.0 px/in down its length (the camera looks down), so features are scaled at the local value and hold to about +-10%. Cross-checks: the model weighs 447 kg against the stated ~1000 lb (454 kg) with 8 in bores, and the flange scales to 548 mm, the OD of an NPS 8 Class 1500/2500 flange. The bores, the flange thickness and the plan shape (round) are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.step`](epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.step), [`epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.stl`](epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ASME Additive Manufacturing Codification (Workshop on Advanced Manufacturing Technologies for Nuclear Applications, Rockville, MD)](https://www.nrc.gov/docs/ML2332/ML23324A268.pdf) (GBR Consulting and Lincoln Electric for the ASME Special Committee on AM; hosted by US NRC (ADAMS ML23324A268), 2023-10-26) | copyrighted, cited only | p.2 photo captioned 'Valve Built Using Gas Metal Arc DED, 8in Valve ~1000 lbs (EPRI/Lincoln Electric)', with a steel rule in inches standing against the as-printed body (534 x 717 px image, used here for scaling) and photo of a PBF tee (Rolls-Royce); p.13 code status: Section III balloted DED and LPBF code cases for 316L; Section I issued a PBF code case for relief valve parts |
| S2 | [DED - Wire (aka Welding) Use Case Update (NRC Workshop)](https://www.nrc.gov/docs/ML2332/ML23324A242.pdf) (Lincoln Electric; hosted by US NRC (ADAMS ML23324A242), 2023-10) | copyrighted, cited only | p.20 'Replacement for 316L Valve Body - Project between Lincoln Electric & EPRI'; p.21 'ER316LSi Qualification': GMAAM PQR data summary (ASME BPVC-IX and Code Case 3020), beads per layer, layer width, thin/thick walls, tensile, side bends, CVN at -320 F; p.20 photo of two machined bodies (run ends bored and coned, the branch flange at the base) and a CAD view of the test-specimen layout; p.22 'ASME IX Qualification, 316LSi Printed Valve Body': tensile min/max/average and Table 5-8 (room-temperature tensile data, thin and thick sections); p.15 ASME research project specimen counts |
| S3 | [Quick Insight Brief: Directed Energy Deposition-Additive Manufacturing (3002019764)](https://restservice.epri.com/publicdownload/000000003002019764/0/Product) (EPRI, 2020-09) | copyrighted, cited only | DED-AM suited to 50-500 lb nuclear parts (valves, fittings, pump housings); DED not yet ASME-qualified; EPRI developing a 316L DED data package and code case |
| S4 | [NRC Perspective on AMT in US Nuclear Industry (LWRS meeting slides, 17_AMT-NRC)](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf) (US NRC, hosted by INL Light Water Reactor Sustainability program, 2025-04) | US-gov public domain | p.9: Arc DED data package and code case template; Section III working group preparing arc-DED and LPBF code cases |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The NRC workshop slide (S1 p.2) shows the as-printed body standing on its build plate, captioned "8in Valve ~1000 lbs (EPRI/Lincoln Electric)", with a steel rule in inches against it. The inch-label period along the rule, measured by autocorrelation, is 17.5 px/in on its upper half and 15.0 px/in on its lower half, so each feature is scaled at the rule's local value (1.45 mm/px at the neck to 1.69 at the stub). The run is a 247 mm stub (93 mm), a 340 mm main body (395 mm), a 42 mm coned shoulder and a 254 mm neck (105 mm), 635 mm in all; the branch leaves it 327 mm above the plate as a 326 mm cylinder to a 383 mm hub ring and a 548 mm flange 75 mm thick; a 110 mm boss stands opposite. 8 in bores (est.) run through the run and the branch. build.py prints the mass, 447 kg against the stated ~454 kg. Lincoln's slides (S2 p.20) show two such bodies machined, with the run ends bored and coned and the flange at the base.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nominal_valve_size` | 203 mm | S1 p.2 ('8in valve', stated nominal); bore taken as 8 in (est.) — nominal valve size (bore) | +-25 (nominal size, not measured bore) |
| `mass_as_printed` | 454 kg | S1 p.2 (~1000 lb, stated approximate) — mass as printed (checked against the model below) | +-50 |
| `thick_wall_layer_width` | 78.7 mm | S2 p.21 (3.1 in, 9 beads per layer, stated for the slow-cooling, high-heat-input qualification wall) — thick-wall layer width (PQR) | +-2; wall of the valve itself not stated |
| `thin_wall_layer_width` | 15.2 mm | S2 p.21 (0.6 in, 1 bead per layer, stated for the slow-cooling, high-heat-input qualification wall) — thin-wall layer width (PQR) | +-1 |
| `rule_scale_top` | 17.5 px/in | measured in S1 p.2: inch-label period on the rule's upper half (y 205-400 px) — rule scale, upper half (1.45 mm/px) | +-1 |
| `rule_scale_bottom` | 15 px/in | measured in S1 p.2: inch-label period on the rule's lower half (y 390-590 px) — rule scale, lower half (1.69 mm/px) | +-1 |
| `stub_d` | 247 mm | scaled: 146 px at 1.69 mm/px (S1 p.2) — bottom run end (on the build plate) OD | +-25 |
| `stub_h` | 93 mm | scaled: 55 px at 1.69 mm/px — bottom run end height | +-15 |
| `body_d` | 340 mm | scaled: 240 px across the top of the main body at 1.38-1.45 mm/px (331-348 mm) — main body OD | +-30 |
| `body_h` | 395 mm | scaled: 260 px at 1.52 mm/px (mean over its height) — main body height | +-40 |
| `shoulder_h` | 42 mm | scaled: 30 px at 1.40 mm/px — conical shoulder from the body to the neck | +-10 |
| `neck_d` | 254 mm | scaled: 175 px at 1.45 mm/px — top run end (neck) OD | +-25 |
| `neck_h` | 105 mm | scaled: 75 px at 1.40 mm/px — top run end height | +-15 |
| `branch_z` | 327 mm | scaled: branch axis 201 px above the bottom of the stub at 1.63 mm/px — branch axis height above the build plate | +-30 |
| `branch_d` | 326 mm | scaled: 217 px at 1.50 mm/px — branch OD | +-30 |
| `branch_len` | 389 mm | scaled: 259 px from the run axis to the hub at 1.50 mm/px — run axis to the flange hub | +-35 |
| `hub_d` | 383 mm | scaled: ring 255 px across between the branch and the flange — hub ring OD | +-35 |
| `hub_t` | 22 mm | scaled: 15 px — hub ring length | +-8 |
| `flange_od` | 548 mm | scaled: 365 px at 1.50 mm/px; an NPS 8 Class 1500/2500 flange (ASME B16.5) is 546-552 mm, a cross-check only (class not stated) — branch flange OD | +-40 |
| `flange_t` | 75 mm | scaled: the disc spans 78 px along the branch, less ~43 mm for its face seen about 9 deg from edge-on — branch flange thickness | +-20 |
| `boss_d` | 110 mm | scaled: 73 px at 1.50 mm/px; coaxial with the branch on the far side of the run — side boss OD | +-15 |
| `boss_len` | 70 mm | scaled: 47 px beyond the body surface — side boss length | +-15 |
| `run_bore` | 203 mm | est.: 8 in nominal (S1 p.2) through the run; S2 p.20 shows the run ends bored after machining — run bore | +-25 |
| `branch_bore` | 203 mm | est.: 8 in nominal through the branch and flange — branch bore | +-25 |

## What the evidence pins down

- 8 in valve, about 1000 lb as printed (S1 p.2)
- as-printed layout from the S1 p.2 photo: a vertical run (247 mm stub on the build plate, 340 mm body, coned shoulder, 254 mm neck; 635 mm tall), a 326 mm branch to a hub and a 548 mm flange, and a 110 mm boss opposite the branch
- the same body after machining (run ends bored and coned, flange faced), with the test-specimen layout (S2 p.20)
- GMA-DED (spray transfer) in ER316LSi, solution annealed 3 h at 2050 F, qualified to ASME IX with thin (0.6 in) and thick (3.1 in, 9-bead) PQR walls (S2 p.21, p.22)
- replacement for a 316L valve body, EPRI and Lincoln Electric (S2 p.20)

## Still guessed

- bores and internal shape
- flange thickness and the depth (plan) shape
- valve type and pressure class (the flange size fits Class 1500/2500, not stated)
- where the original valve served
- **Plausible, not from evidence:** 8 in (203 mm) bores through the run and the branch (the photo shows only the outside; S2 p.20 shows the run ends bored after machining)
- **Plausible, not from evidence:** round sections throughout, and a solid side boss
- **Plausible, not from evidence:** smooth surfaces (the real preform has the stepped, rippled bead surface)

## Model and FT-1

- Bounding box 726.0 × 547.7 × 635.0 mm, volume 56186.7 cm³ (446684.5 g in ER316LSi (deposited 316LSi stainless steel; 316L density used) by handbook density; 150018.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0274x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0201 (up axis y, height 547.66 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0274 (up axis y, height 547.66 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0243 (up axis y, height 547.66 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 46 x 71 x 11 mm block across the main body's wall (68.5 mm in the model, est.), on the T3 plate

## Printing it on FT-1

At 0.73 x 0.55 x 0.64 m it goes on FT-1 only as a ~0.03x shape model. A wire-arc preform is not an LPBF part: the useful FT-1 print is a full-size block across the body's wall (68.5 mm in the model, near the 3.1 in, 78.7 mm, thick wall Lincoln deposited for its ASME IX qualification), to compare LPBF 316L with the GMA-DED wall's properties.
