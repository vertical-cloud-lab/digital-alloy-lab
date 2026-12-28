# Rolls-Royce Trent XWB-97 front bearing housing (1.5 m, 48 EBM titanium airfoils, flight-test article 2015): reconstruction

Front bearing housing of the Trent XWB-97 (A350-1000), behind the fan: the core flow passes through its 48 airfoils, which also carry the front bearing's loads out to the casing. Rolls-Royce flew it on its flying test bed in 2015 as the largest AM part flown in an engine at the time; it was not planned for production (S1, S5).

Catalog row `rr-trent-xwb-97-front-bearing-housing` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity C**: the outer diameter (1.5 m), depth (0.5 m) and 48 airfoils are stated (S1, S5); the vane-root, flange and bearing-bore diameters are scaled from an axial photo of the flying-test-bed housing (S4) against the 1.5 m ring (+-3 %); axial positions, vane chord, camber and thickness, wall thicknesses and the conical support are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rr-trent-xwb-97-front-bearing-housing.step`](rr-trent-xwb-97-front-bearing-housing.step), [`rr-trent-xwb-97-front-bearing-housing.stl`](rr-trent-xwb-97-front-bearing-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Rolls-Royce to fly largest 3D printed part ever flown](https://3dprintingindustry.com/news/rolls-royce-to-fly-largest-3d-printed-part-ever-flown-42795/) (3D Printing Industry, 2015-02-19) | copyrighted, cited only | 1.5 m across, 0.5 m thick, 48 airfoils ('48 aerofoils', stated); photo (not committed) |
| S4 | [3D printing of critical aircraft structures (impact case study)](https://sheffield.ac.uk/royce-institute/impact-and-outreach/impact/case-studies/3d-printing-aircraft-structures) (University of Sheffield, Henry Royce Institute, 2021-11) | copyrighted, cited only | photo 'Trent XWB-97 flying test bed engine front bearing housing, showing 3D printed core inlet vane assembly' (3840 x 5315 px, axial view): radii of the vane annulus, the inner flanges and the bore |
| S5 | [Rolls-Royce set to fly world's largest 3D printed aerospace part](https://www.tctmagazine.com/additive-manufacturing-3d-printing-news/rolls-royce-set-to-fly-worlds-largest-3d-printed-aerospace-part/) (TCT Magazine, 2015-02) | copyrighted, cited only | '1.5m diameter titanium structure with 0.5m-thick front bearing housing containing 48 aerofoils' made with Arcam's technology; research at Sheffield, piloting at the MTC; not planned for production |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Outer diameter 1.5 m, depth 0.5 m and the 48 airfoils are stated (S1, S5).
2. S4 is a 3840 x 5315 px photo looking along the axis of the flying-test-bed housing in its handling frame. The
   camera is slightly off axis, so diameters were read top to bottom (vertical extents), where centers line up:
   outer ring 3530 px, vane-root ring 2690 px, slotted bearing ring 990 px, bore 640 px, plus two bolted flange
   rings (about 2000 and 1250 px). With 1,500 mm for the outer ring: 0.425 mm/px, so 1,143, 421, 272, 850 and
   531 mm.
3. The vane annulus is drawn in the front 260 mm of the 500 mm depth, the bearing housing at the back, joined by a
   conical web; these axial positions are estimates. The vanes are cambered solid sections (35 deg turning,
   200 mm chord, 10 mm thick), estimated from their look in S4.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ring_od` | 1500 mm | S1, S5 (stated 1.5 m); the outer gas-path ring in S4, 3530 px top to bottom — taken as the outer ring of the vane annulus; any flange under the handling frame is hidden | +-60 mm |
| `depth` | 500 mm | S1, S5 (stated 0.5 m thick) — axial depth of the whole housing | +-25 mm |
| `n_aerofoils` | 48 count | S1, S5 (stated: 48 aerofoils); 48 vanes visible in S4 | exact |
| `hub_od` | 1143 mm | S4, vane-root ring 2690 px top to bottom (scaled from the 1.5 m ring) | +-30 mm |
| `bore` | 272 mm | S4, bearing bore 640 px | +-15 mm |
| `brg_od` | 421 mm | S4, slotted bearing-housing ring 990 px | +-20 mm |
| `flange1_d` | 850 mm | S4, middle bolted flange ring about 2000 px across | +-40 mm |
| `flange2_d` | 531 mm | S4, inner bolt ring about 1250 px across | +-30 mm |
| `ring_wall` | 10 mm | est.: plausible for this part type, not published | +-4 mm |
| `hub_wall` | 12 mm | est.: plausible for this part type, not published | +-5 mm |
| `vane_len` | 260 mm | est.: plausible for this part type, not published (axial length of the vane annulus, about half the depth) | +-60 mm |
| `chord` | 200 mm | est.: plausible for this part type, not published (about 2.3 pitches at mid-span; the vanes are strongly cambered in S4) | +-60 mm |
| `vane_t` | 10 mm | est.: plausible for this part type, not published (maximum thickness, solid vane) | +-4 mm |
| `camber` | 35 deg | est.: S4 shows strongly turned vanes (fan-exit de-swirl) | +-15 deg |
| `web_t` | 8 mm | est.: plausible for this part type, not published (conical bearing support) | +-3 mm |
| `n_bolts` | 36 count | est.: S4 shows many more holes than drawn; one bolt circle stands for them |  |

## What the evidence pins down

- 1.5 m outer diameter, 0.5 m depth, 48 airfoils (stated)
- a vane annulus from about 1,143 to 1,500 mm diameter, i.e. vanes about 180 mm tall (S4, scaled)
- a bearing bore of about 270 mm inside a slotted housing of about 420 mm (S4, scaled)
- S4 calls the printed piece the core inlet vane assembly: the 48 airfoils and their rings

## Still guessed

- axial positions and lengths of everything inside the 0.5 m depth
- vane chord, camber and thickness (hollow or solid)
- which parts of the housing are printed and which are machined forgings joined to them
- bosses, oil and service passages, instrumentation
- **Plausible, not from evidence:** vane section: a circular-arc camber line with 35 deg turning, 200 mm chord and 10 mm solid section
- **Plausible, not from evidence:** axial layout: the vane annulus in the front 260 mm, a conical web to a bearing housing at the back
- **Plausible, not from evidence:** one bolt circle of 36 holes stands for the many bolt rows, bosses and oil pipes in S4
- **Plausible, not from evidence:** Ti-6Al-4V: the sources say titanium only

## Model and FT-1

- Bounding box 1500.0 × 1489.1 × 500.0 mm, volume 62398.0 cm³ (276423.2 g in Ti-6Al-4V by handbook density; 166602.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0239x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.022 (up axis z, height 500.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0239 (up axis z, height 500.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0139 (up axis z, height 500.0 mm)
- Fine features: smallest wall 0.191 mm at 0.0239 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.239 mm at 0.0239 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one vane with 15 mm stubs of the outer and vane-root rings, shortened to 104 mm, on the T3 plate

## Printing it on FT-1

At 1.5 m across the housing is about 14x the T3 plate's length; a whole model fits only at about 0.03x, where the
vanes would be 0.3 mm thick. Print one vane at full size instead: its 180 mm span is longer than the plate, so
print a 100 mm span slice with stubs of both rings, lying on its side (11 mm tall), or its root fillet region on
the D40 plate. The real part is EBM titanium; an AlSi10Mg print is a shape check only.
