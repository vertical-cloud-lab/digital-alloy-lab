# Blue Origin BE-4 oxidizer boost pump housing (one-piece printed aluminum with integral flow passages; Monel turbine stages): reconstruction

The BE-4's oxidizer boost pump raises the pressure of the liquid oxygen arriving from the tank so the main oxidizer turbopump does not cavitate; it is driven by a multi-stage hydraulic turbine. Blue Origin printed the housing as one aluminum part with integral flow passages and printed the turbine stages, nozzle and rotors in Monel; the printed OBP was tested in 2016-2017 (S1). The BE-4 powers Vulcan Centaur (first flight January 2024) and New Glenn (S2).

Catalog row `blue-origin-be4-ox-boost-pump` in [`../catalog.md`](../catalog.md). Process LPBF (est.; source says 3-D additive manufacturing), material AlSi10Mg. **Fidelity D**: the source names the printed parts and materials but gives no dimension; the housing is sized from the engine's LOX flow and its layout is a generic boost-pump arrangement.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`blue-origin-be4-ox-boost-pump.step`](blue-origin-be4-ox-boost-pump.step), [`blue-origin-be4-ox-boost-pump.stl`](blue-origin-be4-ox-boost-pump.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Blue Origin's Liquid-Fueled BE-4 Rocket Engine Utilizes Additive Manufacturing to Make Boost Pump Components](https://3dprint.com/163811/additive-manufacturing-blue-origin/) (3DPrint.com (quoting Blue Origin), 2017-02-02) | copyrighted, cited only | printed aluminum housing with integral flow passages, printed Monel turbine stages; OBP photo |
| S2 | [Edison answer, rocket propulsion, part 12 (BE-4)]() (Edison Scientific (lab query), 2026) | lab-generated summary | BE-4 thrust about 2,400 kN (550,000 lbf); first Vulcan flight January 2024 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the materials and the printed pieces; no size. S2 gives the thrust (about 2,400 kN).
2. LOX flow is estimated as about 600 kg/s (Isp 310 s and mixture ratio 3.6 assumed), 0.54 m3/s; an 8 m/s inlet
   velocity gives a 300 mm bore.
3. The housing is drawn as an 8 mm wall barrel 400 mm long with two flanges, a strut-mounted hub, and a toroidal
   turbine-drive manifold with a side inlet and six feed holes into the barrel. All of this is a plausible layout.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 2400 kN | S2 (stated, about 550,000 lbf) | +-5 % |
| `lox_flow` | 618 kg/s | derived: thrust / (Isp 310 s est. x g) x O/F 3.6/(1+3.6) (est.) | +-15 % |
| `bore` | 300 mm | derived: about 8 m/s inlet velocity at the LOX volume flow (est.) — volume flow 0.54 m3/s | +-60 mm |
| `wall` | 8 mm | est.: aluminum pressure wall of a low-pressure boost pump | +-4 mm |
| `length` | 400 mm | est.: inducer plus hydraulic-turbine stages, about 1.3 bore diameters | +-100 mm |
| `flange_od` | 380 mm | est.: inlet and outlet bolted flanges | +-40 mm |
| `flange_t` | 20 mm | est. | +-6 mm |
| `hub_dia` | 110 mm | est.: bearing and shaft hub carried on struts | +-30 mm |
| `strut_t` | 12 mm | est.: six inlet struts | +-4 mm |
| `torus_r` | 185 mm | est.: turbine-drive manifold (annular box ring) centerline radius | +-30 mm |
| `torus_tube` | 50 mm | est.: manifold ring section, 50 x 50 mm with 4 mm walls | +-15 mm |
| `drive_port` | 40 mm | est.: turbine drive-flow inlet bore | +-10 mm |
| `nozzle_hole` | 10 mm | est.: six feed holes from the manifold to the turbine nozzle ring | +-4 mm |

## What the evidence pins down

- a single printed aluminum housing with integral internal flow passages (S1)
- printed Monel hydraulic-turbine stages, nozzle and rotors (not drawn) (S1)

## Still guessed

- size, flange and port positions
- the real internal passage routing
- rotor and turbine parts (not drawn)
- **Plausible, not from evidence:** the whole layout: barrel, strut-mounted hub, annular turbine-drive manifold with six feed holes, two flanges
- **Plausible, not from evidence:** every dimension (sized from an estimated 600 kg/s LOX flow)
- **Plausible, not from evidence:** AlSi10Mg: the source says aluminum

## Model and FT-1

- Bounding box 474.6 × 419.8 × 400.0 mm, volume 8188.2 cm³ (21862.6 g in AlSi10Mg by handbook density; 21862.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0375x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0275 (up axis z, height 400.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0375 (up axis z, height 400.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0375 (up axis z, height 400.0 mm)
- Fine features: smallest wall 0.15 mm at 0.0375 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.375 mm at 0.0375 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 0.1x model (38 x 38 x 40 mm) on the D40 plate, or a full-size 11 mm slice of the manifold wall and feed hole

## Printing it on FT-1

The housing (about 0.4 m across, est.) is far beyond FT-1's beds. A 0.1x model on the D40 plate keeps the barrel,
struts and manifold but its 0.4 mm manifold wall is at FT-1's limit; a full-size 11 mm slice through the manifold
and one feed hole on the T3 plate shows the integral passage at true wall thickness.
