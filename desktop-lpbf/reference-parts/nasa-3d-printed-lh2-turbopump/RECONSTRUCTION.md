# NASA MSFC 3-D printed liquid hydrogen turbopump (AMDE fuel pump, 2015): reconstruction

Fuel (LH2) turbopump designed at NASA Marshall for the Additive Manufacturing Demonstrator Engine, a 35,000 lbf-class LOX/LH2 upper-stage demonstrator: a turbine of more than 2,000 hp drives the pump at above 90,000 rpm to deliver 1,200 gal/min of liquid hydrogen. About 90 % of its parts were printed (S4), with 45 % fewer parts than a conventional pump; 15 LH2 tests at MSFC in 2015 (S1).

Catalog row `nasa-3d-printed-lh2-turbopump` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting at four suppliers), material IN718. **Fidelity D**: envelope and topology only: the housing stack's proportions come from a NASA test-stand photo (S3) and render (S2), scaled from an assumed 4.5 in inlet line (+-25 %); the rotor is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-3d-printed-lh2-turbopump.step`](nasa-3d-printed-lh2-turbopump.step), [`nasa-3d-printed-lh2-turbopump.stl`](nasa-3d-printed-lh2-turbopump.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Successful NASA Rocket Fuel Pump Tests Pave Way for 3-D Printed Demonstrator Engine](https://www.nasa.gov/technology/manufacturing-materials-3-d-printing/successful-nasa-rocket-fuel-pump-tests-pave-way-for-3-d-printed-demonstrator-engine/) (NASA MSFC, 2015-08-26) | US-gov public domain | 90,000 rpm, more than 2,000 hp, 1,200 gal/min LH2, 15 tests, 45 % fewer parts, selective laser melting at four suppliers |
| S2 | [3-D Printed Turbopump, Heart of An Engine (infographic, pump-infographic3.jpg)](https://www.nasa.gov/wp-content/uploads/2015/08/pump-infographic3.jpg) (NASA MSFC, 2015) | US-gov public domain (committed, downsized) | CAD render of the housing stack: axial inlet with flange, bolted drum sections, square turbine manifold flange; maximum 95,000 rpm |
| S3 | [Engineers prepare a 3-D printed turbopump for a test (photo 06192015-027)](https://www.nasa.gov/wp-content/uploads/2015/09/06192015-027.jpg) (NASA MSFC (David Olive), 2015-06-19) | US-gov public domain (committed, cropped and downsized) | the pump on the stand: drum, end flanges, two bolt rows, a small down pipe and the large line at one end; all sizes scaled from that line, taken as 4.5 in |
| S4 | [Application of Additively Manufactured Components in Rocket Engine Turbopumps (JANNAF abstract)](https://ntrs.nasa.gov/citations/20150016257) (NASA MSFC (Calvert, Hanks, Schmauch, Delessio), 2015-06) | US-gov public domain | 90,000 rpm LH2 turbopump with 90 % of its parts additively made |
| S5 | [Testing of Selective Laser Melting Turbomachinery Applicable to Exploration Upper Stage](https://ntrs.nasa.gov/citations/20160008006) (NASA MSFC, 2015) | US-gov public domain | an SLM Ti-6Al-4V hydrogen-pump impeller sized for upper-stage needs, spin-tested to 147,600 rpm without failing |

Committed reference images (public domain or openly licensed only):

- [`ref-nasa-msfc-06192015-027-crop.jpg`](ref-nasa-msfc-06192015-027-crop.jpg): the printed turbopump on the MSFC test stand (cropped from photo 06192015-027) (S3; NASA photo, public domain)
- [`ref-nasa-msfc-pump-infographic.jpg`](ref-nasa-msfc-pump-infographic.jpg): NASA MSFC infographic with a CAD render of the turbopump and its operating numbers (S2; NASA infographic, public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The operating point (90,000-95,000 rpm, 2,000 hp, 1,200 gal/min) is stated (S1, S2); no dimension is published.
2. S3 (NASA photo on the test stand) gives the proportions: drum 591 px across, 773 px between end flanges, the
   near end flange 0.85 x the drum, the small down pipe half the large line. Taking the large line as 4.5 in
   (1,200 gal/min at about 10 m/s needs a bore near 100 mm) gives 0.367 mm/px, so a 217 mm drum, 284 mm long
   (+-25 %).
3. S2's render shows the order of features along the shaft (axial inlet flange, pump drum, bolted joint, square
   turbine-manifold flange); the station split is a plausible reading.
4. The rotor is drawn to show the topology only: the impeller tip (110 mm) is an estimate from a 520 m/s tip
   speed at 90,000 rpm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `inlet_line_od` | 114.3 mm | est.: the large line at the pump's end in S3 read as 4.5 in; 1,200 gal/min (S1) at about 10 m/s needs about a 100 mm bore — sets the S3 photo scale (0.367 mm/px) | +-25 % |
| `drum_od` | 217.207 mm | S3, foil-wrapped drum 591 px tall | +-25 % |
| `stack_len` | 284.096 mm | S3, end flange to end flange 773 px | +-25 % |
| `end_flange_od` | 184.626 mm | S3, the near end flange about 0.85 x the drum | +-25 % |
| `discharge_od` | 57.15 mm | S3, the small down pipe about half the large line | +-30 % |
| `inlet_bore` | 100 mm | est.: 1,200 gal/min (S1) at about 10 m/s | +-15 mm |
| `impeller_tip` | 110 mm | est.: 90,000 rpm (S1) at a 520 m/s tip speed typical of titanium LH2 impellers | +-20 mm |
| `turbine_dia` | 150 mm | plausible, not published | unknown |
| `flange_bolts` | 16 count | S3, about 8 bolts visible per half ring | +-4 |
| `bolt_hole` | 10.325 mm | S3, bolt heads about 14 mm across (3/8 in bolts, est.) | +-2 mm |
| `blade_thk` | 1.5 mm | plausible impeller/inducer blade, not published | unknown |

## What the evidence pins down

- operating point: above 90,000 rpm (95,000 maximum in S2), more than 2,000 hp, 1,200 gal/min of LH2 (S1, S2)
- topology: a single-shaft pump with an axial inlet, a radial discharge, a bolted bearing section and a turbine with a radial manifold (S2, S3)
- size class: a drum about 220 mm across and about 285 mm long between end flanges (S3, +-25 %)

## Still guessed

- absolute scale (hinges on the inlet line being 4.5 in)
- all internal geometry
- which printed parts are in which alloy (S5's development impeller was Ti-6Al-4V)
- **Plausible, not from evidence:** the split of the stack into pump, bearing and turbine sections and their diameters
- **Plausible, not from evidence:** the rotor: inducer with three straight blades, an 8-blade shrouded impeller of 110 mm tip, a 150 mm turbine disk with 24 blades (no published geometry)
- **Plausible, not from evidence:** the square turbine-manifold flange and the down-pointing discharge (S2 and S3 show them, positions simplified)
- **Plausible, not from evidence:** IN718 for the housings (S1 names SLM, not the alloys)

## Model and FT-1

- Bounding box 284.6 × 241.9 × 254.3 mm, volume 7371.3 cm³ (60370.9 g in IN718 by handbook density; 19681.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0622x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0456 (up axis y, height 241.21 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0622 (up axis y, height 241.21 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0598 (up axis y, height 241.21 mm)
- Fine features: smallest wall 0.0933 mm at 0.0622 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.373 mm at 0.0622 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the shrouded impeller alone (110 mm tip) at 0.33x on the D40 plate, or a full-size 11 mm slice of an impeller passage sector on the T3 plate

## Printing it on FT-1

The housing stack is about 285 x 250 x 290 mm (with bosses), far beyond FT-1's beds. The useful prints are the
rotating parts: the shrouded impeller (110 mm tip) at about 0.33x on the D40 plate (blades then 0.5 mm, near
FT-1's limit), or a full-size 11 mm-tall sector of the impeller's hub, blade and shroud on the T3 plate to test
closed-passage powder removal. All internal geometry here is plausible, not NASA's.
