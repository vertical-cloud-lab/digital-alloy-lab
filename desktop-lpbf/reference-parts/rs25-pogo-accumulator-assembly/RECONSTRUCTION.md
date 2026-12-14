# RS-25 pogo accumulator assembly: printed pogo Z-baffle (LPBF Alloy 718): reconstruction

Pogo suppressor on each RS-25: a gas-charged accumulator on the LOX duct ahead of the high-pressure oxidizer turbopump adds compliance to the feed line so it cannot couple with the vehicle's structural modes (S11). The Z-baffle is the slotted cartridge at the accumulator's opening that lets liquid oxygen move in and out while keeping the gas pocket in place. Printed in Alloy 718, it replaced a welded assembly (127 welds cut to 4, S14; more than 100 welds eliminated, S1) and was hot-fired on development engine E0528 at Stennis on 2017-12-13 (S1).

Catalog row `rs25-pogo-accumulator-assembly` in [`../catalog.md`](../catalog.md). Process LPBF, then HIP and machining, material IN718. **Fidelity C**: scaled from a NASA photo (S15, public domain) of the printed slotted, flanged part held by an MSFC engineer: the thumb on the flange (about 23 mm) sets 0.87 mm/px, giving a flange about 265 mm across (+-15 %); S14 (NASA, 2021) names this part as the hot-fired RS-25 pogo Z-baffle and shows its shape, and its optical breadboard (25 mm hole pitch assumed) gives about 250 mm as a cross-check; S13's CT gives the flange-hole count (about 32) and the height-to-diameter ratio (about 0.56). Stated: nothing in mm. Scaled: flange OD, bore, flange band, hood rise, slot count, width and pitch. Estimated: wall, body diameter and the web's exact path.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rs25-pogo-accumulator-assembly.step`](rs25-pogo-accumulator-assembly.step), [`rs25-pogo-accumulator-assembly.stl`](rs25-pogo-accumulator-assembly.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA Tests 3-D Printed Rocket Part to Reduce Future SLS Engine Costs](https://www.nasa.gov/humans-in-space/nasa-tests-3-d-printed-rocket-part-to-reduce-future-sls-engine-costs/) (NASA, 2017-12-21) | US-gov public domain (text); the photo of the part on Engine 0528 is credited to Aerojet Rocketdyne (copyrighted, cited only) | 'beachball-sized'; the assembly is the pogo accumulator and the pogo Z-baffle; more than 100 welds eliminated; hot-fired on development engine E0528 |
| S12 | [Analysis of pogo on the space shuttle: accumulator design guidelines and planar multiengine model development (NASA CR, Aerospace Corp.)](https://ntrs.nasa.gov/citations/19770006184) (NASA / The Aerospace Corporation, 1977) | NASA contractor report (cited only) | baseline shuttle accumulator: 0.017 m3 (0.6 ft3) helium-charged, two line diameters ahead of the HPOTP inlet flange (context only; no longer used for the size) |
| S11 | [Design Analysis of the Ares I Pogo Accumulator](https://ntrs.nasa.gov/citations/20090034946) (NASA, 2009) | US government work (cited only) | the Shuttle accumulator sits between the low- and high-pressure oxidizer turbopumps, is precharged with helium then fed GO2, and holds its liquid level with a multi-holed overflow pipe (context only) |
| S13 | [Nondestructive Evaluation of Additive Manufacturing State-of-the-Discipline Report](https://ntrs.nasa.gov/citations/20140016447) (NASA, 2014-11) | US-gov public domain | Fig. 16: CT plan view and section of the DMLS Pogo-Z baffle, no scale: a flanged cartridge with about 32 flange holes; height about 0.56 x the cartridge diameter |
| S14 | [Additive Manufacturing for SLS and Beyond (MIT APETS presentation)](https://ntrs.nasa.gov/citations/20210025775) (NASA MSFC, 2021-12) | US-gov work, NTRS 'public use permitted' | p. 4: 'RS-25 Pogo Z-Baffle - used existing design with AM to reduce complexity from 127 welds to 4 welds', next to the RS-25 hot-fire; photo of the printed baffle under a structured-light scanner (slotted hood, bolted flange ring, short body); committed as ref-ntrs-20210025775-p4-zbaffle-scan.jpg |
| S15 | [3-D printed engine part held by an MSFC propulsion engineer (NASA image MSFC-1500693)](https://images.nasa.gov/details/MSFC-1500693) (NASA MSFC, 2015-06-22) | US-gov public domain | an MSFC propulsion engineer holds the printed slotted, flanged RS-25 part in the MSFC additive manufacturing lab; his thumb on the flange gives the scale; committed as ref-nasa-msfc-1500693-zbaffle-held.jpg |

Committed reference images (public domain or openly licensed only):

- [`ref-nasa-msfc-1500693-zbaffle-held.jpg`](ref-nasa-msfc-1500693-zbaffle-held.jpg): the printed Z-baffle held by an MSFC engineer; his thumb on the flange gives the scale (S15; US-gov public domain (NASA photo))
- [`ref-ntrs-20210025775-p4-zbaffle-scan.jpg`](ref-ntrs-20210025775-p4-zbaffle-scan.jpg): the printed Z-baffle on a fixture under a structured-light scanner: slotted hood, flange ring, body (S14; US-gov public domain (NASA presentation photo))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Identity: S14 (NASA, 2021) shows the RS-25 hot fire beside a photo of the printed part, captioned 'RS-25 Pogo
   Z-Baffle - 127 welds to 4 welds'. S15 (NASA, 2015) shows the same slotted, flanged part held by an MSFC
   propulsion engineer. S1 says the assembly is the pogo accumulator and the pogo Z-baffle; this model is the
   baffle.
2. Scale: in S15 (1920 x 1171 px) the engineer's thumb on the flange is 25-27 px across at the nail; an adult
   man's thumb is about 22-24 mm there, so about 0.87 mm/px at the flange. The flange spans about 300 px across
   its long axis: 265 mm (+-40 mm). The flange band is about 34 px (30 mm), giving a 205 mm bore. Cross-check:
   in S14's scan photo the part stands on an optical breadboard; assuming the usual 25 mm (or 1 in) hole pitch,
   the holes near the part are about 48 px apart and the flange about 480 px across, about 250 mm.
3. Slots: 13 counted across the hood in S15, about 7 px wide at 17-20 px pitch: 6.5 mm at 15 mm.
4. Height: S13's CT section gives the height as about 0.56 x the diameter (148 mm at 265 mm); the hood rise
   (54 mm, from the S14 and S15 views) plus the 14 mm flange leaves an 80 mm body behind the flange.
5. Flange holes: about 32 (S13 CT plan view), 8 mm (scaled from S15).
6. Wall, body diameter and the inclined web below the hood are estimates; the internal plates and vanes in S13's
   CT are not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 265 mm | S15 photo, about 300 px across the flange at 0.87 mm/px (thumb scale); cross-check: S14 scan photo, about 480 px across the flange against breadboard holes about 48 px apart (25 mm pitch assumed), about 250 mm — 300 px x 0.88 mm/px = 265 mm | +-40 mm |
| `bore` | 205 mm | S15 photo, flange ring band about 34 px wide at the flange's left side (30 mm); 265 - 2 x 30 | +-35 mm |
| `flange_thk` | 14 mm | S15 photo, flange edge band about 15 px at the lower left (scaled) | +-5 mm |
| `flange_bolts` | 32 count | S13 Fig. 16 CT plan view (about 32 holes); S15 shows 10 holes over about 120 deg of the flange (consistent) | +-4 |
| `bolt_hole` | 8 mm | S15 photo, holes about 9 px across (scaled) | +-2 mm |
| `body_od` | 219 mm | est.: S14/S15 show a short body behind the flange a little inside the bolt circle | +-20 mm |
| `body_len` | 80 mm | S13 Fig. 16: overall height about 0.56 x the diameter (148 mm at 265 mm), less the hood and flange | +-30 mm |
| `wall` | 4 mm | est.: plausible shell and hood wall for an Alloy 718 LOX part; not published | unknown |
| `hood_rise` | 54 mm | S14 and S15 photos: the slotted hood bulges forward of the flange face by about 0.2 x the flange diameter (scaled) | +-20 mm |
| `hood_lip` | -45 mm | S14/S15 photos: the hood covers the upper ~70 % of the opening; its lower lip about 0.22 x the bore below the axis (scaled) | +-20 mm |
| `slots` | 13 count | S15 photo, 13 slots counted across the hood (S14 shows 13-14) | +-1 |
| `slot_w` | 6.5 mm | S15 photo, slots about 7 px wide (scaled) | +-2 mm |
| `slot_pitch` | 15 mm | S15 photo, slot pitch about 17-20 px across the foreshortened hood (scaled) | +-3 mm |

## What the evidence pins down

- what the printed part is: the slotted, flanged pogo Z-baffle of the RS-25 accumulator assembly (S1, S14), hot-fired on E0528 (S1)
- overall size: a flange about 265 mm across (S15 thumb scale), hood bulging about 54 mm forward of the flange face
- 13 slots across the hood, about 6.5 mm wide at about 15 mm pitch (S15)
- about 32 flange holes (S13)

## Still guessed

- every dimension to +-15 % at best (a thumb is the only scale)
- the hood's exact outline and curvature
- the internal plates, vanes and U-channels S13's CT shows
- the mating accumulator shell, which is not drawn
- **Plausible, not from evidence:** the hood drawn as a spherical cap (the real hood has a pointed-arch outline at the top, S14)
- **Plausible, not from evidence:** the web below the hood drawn as a flat inclined plate to the body floor
- **Plausible, not from evidence:** the body behind the flange (diameter and length from S13's height ratio only)
- **Plausible, not from evidence:** the 4 mm wall
- **Plausible, not from evidence:** the internal plates and vanes S13's CT shows inside the cartridge (not drawn)

## Model and FT-1

- Bounding box 265.0 × 148.0 × 264.3 mm, volume 809.7 cm³ (6631.2 g in IN718 by handbook density; 2161.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.101x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0743 (up axis y, height 147.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.101 (up axis y, height 147.96 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0785 (up axis y, height 147.96 mm)
- Fine features: smallest channel/hole 0.659 mm at 0.101 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm-tall slice of the slotted hood (13 slots, 6.5 mm wide at 15 mm pitch, about 100 x 50 mm) on the T3 plate

## Printing it on FT-1

At about 265 x 148 x 264 mm the baffle is far beyond FT-1's beds (best whole-part scale 0.10 on the D40 plate,
where the 4 mm wall would be 0.4 mm and the slots 0.65 mm). Print a full-size 11 mm-tall slice of the slotted hood (about
100 x 50 mm, 6.5 mm slots at 15 mm pitch) on the T3 plate as a slotted-baffle coupon, or a 30 mm flange-ring arc
with three bolt holes. Alloy 718 is not an FT-1 alloy yet; 316L stands in.
