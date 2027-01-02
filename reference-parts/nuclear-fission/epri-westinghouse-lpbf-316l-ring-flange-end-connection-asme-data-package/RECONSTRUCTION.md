# Ring flange end connection (2 in bore, 8.5 in OD) with pipe stub, LPBF 316L ASME Section III data-package component: reconstruction

Flanged end connection built by Westinghouse to generate the ASME Section III data package for LPBF 316L (EPRI, DOE award DE-NE0008521) [S1][S2]

Catalog row `epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity C**: Flange OD (8.5 in), thickness (1.5 in; 1-3/4 in on another slide), bore (2 in) and overall height (3 in) are stated with photos (S1 p.15-16, S2 p.22). The bolt pattern, stub diameter and ring-joint groove come from matching those numbers to an ASME B16.5 NPS 2 Class 900/1500 ring-joint flange, not from the part.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package.step`](epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package.step), [`epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package.stl`](epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Qualification of Laser Powder Bed Fusion-AM for Nuclear Pressure Retaining Applications (Advanced Manufacturing for Nuclear: Applications, Techniques, Needs, and Challenges; AMM Annual Program Review)](https://www.energy.gov/sites/prod/files/2019/02/f59/ne-amm-gandy-icme-in-situ-monitoring.pdf) (EPRI (US DOE award DE-NE0008521), slides hosted by US DOE Office of Nuclear Energy, 2019) | copyrighted, cited only | PDF p.8 Rolls-Royce 2 in 316L tee sections (~67 h build); p.14 data-package scope (EOS, Renishaw, SLM machines; 5 parameter sets; 5 powder heats; components >8 in dia, ~0.5 in thick; argon and nitrogen); p.15 photos and stated dims of the three components; p.16 Westinghouse ring flange build and specimen layout; p.17 ORNL gate valve body build (6.6 days, 23.6 lb) |
| S2 | [ASME Data Package and Code Case Development, 316L Laser Powder Bed Fusion (DOE AMM Technical Review Meeting FY-20, December 2-3, 2020)](https://www.energy.gov/sites/default/files/2021/03/f83/ne-amm-marc-albert-030221.pdf) (EPRI (US DOE award DE-NE0008521), slides hosted by US DOE Office of Nuclear Energy, 2020-12-02) | copyrighted, cited only | PDF p.21 machines (EOS M280, EOS M290, Renishaw 250), 4 vendors, HIP+SA and SA-only conditions; p.22 photos with dims in inches and mm; p.23 data package contents; p.24 draft code case contents, record 20-254; p.30 heat treatments per build; p.38 fatigue data from the Rolls-Royce build; p.45-46 summary, code case submitted August 2020, EPRI report 3002018273 |
| S3 | [NRC Perspective on AMT in US Nuclear Industry (LWRS meeting slides, 17_AMT-NRC)](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf) (US NRC, hosted by INL Light Water Reactor Sustainability program, 2025-04) | US-gov public domain | p.6: only 'a couple of components' introduced into US plants via 10 CFR 50.59; p.9: ASME special committee 316L LPBF data package and code case template, ASME PTB-13, Section III working group preparing LPBF and arc-DED code cases |
| S4 | [Qualification of Laser Powder Bed Fusion-AM for Nuclear Pressure Retaining Applications (DOE-EPRI technical report)](https://www.epri.com/research/products/000000003002018273) (EPRI, 2020) | copyrighted, cited only | full data package report cited by S2 p.46 (not read here; may hold component drawings) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The slides state the flange OD, thickness and bore (S1 p.15, S2 p.22) and, for the completed part, a 3 in overall height with the pipe stub (S1 p.16). An 8.5 in OD, 1.5 in thick flange with a 2 in bore is an ASME B16.5 NPS 2 Class 900/1500 flange, so its bolt circle, holes and weld-neck hub base diameter are used (researcher's match), and the R24 ring-joint groove is drawn with recalled ASME B16.20 groove dimensions. The model is a disk, a straight stub to the 76.2 mm height, the bore, eight holes and the groove on the face opposite the stub.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_od` | 215.9 mm | S1 p.15-16 (8.5 in, stated); S2 p.22 (216 mm) — flange OD | +-1 |
| `flange_thickness` | 38.1 mm | S1 p.15 and S2 p.22 (1.5 in / 38 mm, stated); S1 p.16 gives 1-3/4 in (44.5 mm) for the completed part — flange thickness | +6.4/-0 |
| `bore` | 50.8 mm | S1 p.15-16 (2 in); S2 p.22 (51 mm) — bore | +-1 |
| `overall_height` | 76.2 mm | S1 p.16 (3 in tall, stated) — overall height (flange plus pipe stub) | +-2 |
| `bolt_circle_diameter` | 165.1 mm | est.: ASME B16.5 NPS 2 Class 900/1500 (6.5 in) matches the stated OD and thickness — bolt circle diameter | +-3 |
| `bolt_hole_count` | 8 count | est.: ASME B16.5 NPS 2 Class 900/1500 — bolt hole count | may be 0 if left undrilled for specimens |
| `bolt_hole_diameter` | 25.4 mm | est.: ASME B16.5 NPS 2 Class 900/1500 (1.0 in holes for 7/8 in bolts) — bolt hole diameter | +-2 |
| `pipe_stub_od` | 104.8 mm | est.: B16.5 NPS 2 Class 1500 weld-neck hub base 4-1/8 in; specimens were cut radially from the 'pipe section' (S1 p.16) — pipe stub OD | +-10 |
| `ring_joint_groove_pitch_diameter` | 95.25 mm | est.: ASME B16.20 R24 groove for NPS 2 Class 900/1500 (3.75 in) — ring-joint groove pitch diameter (R24) | +-2; groove may not be machined |
| `groove_width` | 11.91 mm | est.: ASME B16.20 R24 ring-joint groove width (0.469 in, recalled, not read from the standard) — ring-joint groove width at the face | +-1 |
| `groove_depth` | 7.92 mm | est.: ASME B16.20 R24 ring-joint groove depth (0.312 in, recalled) — ring-joint groove depth | +-1 |
| `groove_side_angle` | 23 deg | est.: standard 23 deg side walls of an octagonal ring-joint groove — groove side-wall angle | +-1 |

## What the evidence pins down

- 216 mm (8.5 in) OD, 38 mm (1.5 in) flange, 51 mm (2 in) bore, 76 mm (3 in) overall height (S1 p.15-16, S2 p.22)
- flange plus pipe section: tensile and Charpy bars were cut radially from both (S1 p.16)
- LPBF 316L, HIP+SA and SA-only builds (S2 p.30)

## Still guessed

- bolt pattern, ring groove and raised face
- pipe stub diameter and whether it tapers
- flange thickness (38.1 vs 44.5 mm between slides)
- **Plausible, not from evidence:** 8 bolt holes, 25.4 mm on a 165.1 mm circle (B16.5 NPS 2 Class 900/1500; the specimen build may be undrilled)
- **Plausible, not from evidence:** R24 octagonal ring-joint groove (B16.20, recalled; may not be machined)
- **Plausible, not from evidence:** straight 104.8 mm pipe stub (a weld-neck hub would taper)

## Model and FT-1

- Bounding box 215.8 × 215.8 × 76.2 mm, volume 1394.3 cm³ (11085.0 g in 316L by handbook density; 3722.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.166x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.144 (up axis z, height 76.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.166 (up axis z, height 76.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0963 (up axis z, height 76.2 mm)
- Fine features: none flagged
- Full-size section that fits: a radial slice from the bore to the rim through a bolt hole and the ring groove, cut to the flange plus 9 mm of the stub: about 83 x 47 x 11 mm, on the T3 plate

## Printing it on FT-1

The flange is 216 mm across, so FT-1 takes it only at about 0.17x (D40). The data package cut its tensile and Charpy bars radially from the flange and the pipe section (S1 p.16); a full-size radial slice on T3 (83 x 47 x 11 mm, laid flat) reproduces that radial direction and includes a bolt hole and the groove.
