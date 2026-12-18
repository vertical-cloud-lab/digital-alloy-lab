# 8 in valve body printed by gas metal arc DED in ER316LSi (replacement for a 316L valve body): reconstruction

Near-net wire-arc DED preform for an 8 in 316L valve body replacement, built to qualify GMA-DED under ASME IX and the Section III arc-DED code case [S1][S2][S4]

Catalog row `epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body` in [`../catalog.md`](../catalog.md). Process WAAM (gas metal arc DED, spray transfer), material ER316LSi (deposited 316LSi stainless steel; 316L density used). **Fidelity D**: Only the nominal size (8 in) and the approximate mass (~1000 lb) are stated (S1 p.2), with a photo without scale; valve type, pressure class, ends and walls are not. The model is a generic NPS 8 gate valve body preform whose wall is taken from the qualification thick wall (S2 p.21) and whose neck height is set by the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.step`](epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.step), [`epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.stl`](epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ASME Additive Manufacturing Codification (Workshop on Advanced Manufacturing Technologies for Nuclear Applications, Rockville, MD)](https://www.nrc.gov/docs/ML2332/ML23324A268.pdf) (GBR Consulting and Lincoln Electric for the ASME Special Committee on AM; hosted by US NRC (ADAMS ML23324A268), 2023-10-26) | copyrighted, cited only | p.2 photo captioned 'Valve Built Using Gas Metal Arc DED, 8in Valve ~1000 lbs (EPRI/Lincoln Electric)' and photo of a PBF tee (Rolls-Royce); p.13 code status: Section III balloted DED and LPBF code cases for 316L; Section I issued a PBF code case for relief valve parts |
| S2 | [DED - Wire (aka Welding) Use Case Update (NRC Workshop)](https://www.nrc.gov/docs/ML2332/ML23324A242.pdf) (Lincoln Electric; hosted by US NRC (ADAMS ML23324A242), 2023-10) | copyrighted, cited only | p.20 'Replacement for 316L Valve Body - Project between Lincoln Electric & EPRI'; p.21 'ER316LSi Qualification': GMAAM PQR data summary (ASME BPVC-IX and Code Case 3020), beads per layer, layer width, thin/thick walls, tensile, side bends, CVN at -320 F; p.22 'ASME IX Qualification, 316LSi Printed Valve Body' with photo and tensile min/max/average; p.15 ASME research project specimen counts |
| S3 | [Quick Insight Brief: Directed Energy Deposition-Additive Manufacturing (3002019764)](https://restservice.epri.com/publicdownload/000000003002019764/0/Product) (EPRI, 2020-09) | copyrighted, cited only | DED-AM suited to 50-500 lb nuclear parts (valves, fittings, pump housings); DED not yet ASME-qualified; EPRI developing a 316L DED data package and code case |
| S4 | [NRC Perspective on AMT in US Nuclear Industry (LWRS meeting slides, 17_AMT-NRC)](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf) (US NRC, hosted by INL Light Water Reactor Sustainability program, 2025-04) | US-gov public domain | p.9: Arc DED data package and code case template; Section III working group preparing arc-DED and LPBF code cases |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The NRC workshop slide shows the printed body captioned "8in Valve ~1000 lbs (EPRI/Lincoln Electric)" (S1 p.2); Lincoln Electric's slides give the qualification walls: one bead (0.6 in) and nine beads (3.1 in) per layer at slow cooling and high heat input (S2 p.21). The body is drawn as a generic NPS 8 gate valve preform: an 8 in bore run 500 mm end to end (mid-range of ASME B16.10 face-to-face for NPS 8, est.), a 250 mm gate cavity rising into a neck and a 500 mm bonnet flange, all with the 3.1 in thick-wall width as the as-deposited wall. The neck height is set so the model weighs about the stated 1000 lb (printed by build.py).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nominal_valve_size` | 203 mm | S1 p.2 ('8in valve', stated nominal); bore taken as 8 in (est.) — nominal valve size (bore) | +-25 (nominal size, not measured bore) |
| `mass_as_printed` | 454 kg | S1 p.2 (~1000 lb, stated approximate) — mass as printed | +-50 |
| `thick_wall_layer_width` | 78.7 mm | S2 p.21 (3.1 in, 9 beads per layer, stated for the slow-cooling, high-heat-input qualification wall) — thick-wall layer width (PQR) | +-2; wall of the valve itself not stated |
| `thin_wall_layer_width` | 15.2 mm | S2 p.21 (0.6 in, 1 bead per layer, stated for the slow-cooling, high-heat-input qualification wall) — thin-wall layer width (PQR) | +-1 |
| `body_wall_thickness` | 40 mm | est.: mass 454 kg of steel (~57 L) around an NPS 8 run with a bonnet neck implies a thick near-net wall of ~30-50 mm before machining — researcher estimate, not used: with a typical neck a 40 mm wall gives only ~300 kg, so the model uses the 3.1 in PQR thick-wall width instead (see body_wall) | +-15 |
| `end_to_end_length` | 500 mm | est.: NPS 8 Class 300-600 gate/globe valve face-to-face ~420-660 mm (ASME B16.10 range) — end-to-end length | +-150 |
| `body_wall` | 78.7 mm | S2 p.21: the PQR thick wall (3.1 in, 9 beads per layer), assumed here to be the wall the body was deposited with; it reaches the stated ~1000 lb with a modest neck — as-deposited wall thickness (run, neck) | +-25 |
| `gate_cavity_d` | 250 mm | est.: gate cavity about 1.2 x the 8 in bore, typical of NPS 8 gate valves — gate (bonnet) cavity diameter | +-30 |
| `top_flange_od` | 500 mm | est.: bonnet flange around the neck, as on NPS 8 Class 300-600 gate valves — bonnet flange outer diameter | +-60 |
| `top_flange_t` | 60 mm | est.: bonnet flange thickness with machining stock — bonnet flange thickness | +-20 |
| `neck_top_z` | 435 mm | est.: set so the model weighs ~454 kg (S1 p.2, ~1000 lb) with the walls above — top of the bonnet flange above the run axis | +-80 |
| `pocket_depth` | 20 mm | est.: gate pocket below the bore — gate pocket depth below the bore | +-10 |

## What the evidence pins down

- 8 in valve, about 1000 lb as printed (S1 p.2)
- GMA-DED (spray transfer) in ER316LSi, qualified to ASME IX with thin (0.6 in) and thick (3.1 in, 9-bead) PQR walls (S2 p.21, p.22)
- replacement for a 316L valve body, EPRI and Lincoln Electric (S2 p.20)

## Still guessed

- valve type (gate or globe), pressure class and end connections
- wall thickness, end-to-end length and neck height
- where the original valve served
- **Plausible, not from evidence:** gate-valve layout: straight run with a central bonnet neck and a bonnet flange (type not stated)
- **Plausible, not from evidence:** 78.7 mm as-deposited wall (the PQR thick-wall width), 250 mm gate cavity, 500 mm end to end, plain ends
- **Plausible, not from evidence:** smooth surfaces (the real preform has the stepped, rippled bead surface)

## Model and FT-1

- Bounding box 500.0 × 499.8 × 615.1 mm, volume 57054.8 cm³ (453585.6 g in ER316LSi (deposited 316LSi stainless steel; 316L density used) by handbook density; 152336.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.03x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.022 (up axis y, height 499.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.03 (up axis y, height 499.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.029 (up axis x, height 500.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 79 x 47 x 11 mm block across the as-deposited wall (the thick PQR wall), on the T3 plate

## Printing it on FT-1

At about half a meter in every direction this is the largest part in the set; FT-1 can only take a ~0.03x shape model. A wire-arc preform is not an LPBF part: the useful FT-1 print is a full-size block across the 79 mm wall, to compare LPBF 316L with the GMA-DED wall's properties.
