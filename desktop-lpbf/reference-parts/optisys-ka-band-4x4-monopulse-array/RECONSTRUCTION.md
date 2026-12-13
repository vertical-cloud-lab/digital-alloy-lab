# Optisys Ka-band 4x4 monopulse tracking array (one-piece LPBF aluminum, replaces 100 parts, 2017): reconstruction

A small directional tracking antenna for aircraft: 16 Ka-band square waveguide elements whose signals a built-in network of combiners and a monopulse comparator combines into sum and difference beams for pointing. Optisys printed it as one aluminum piece on a Concept Laser machine in place of a 100-part assembly, 95 % lighter, with lead time cut to about two months, and vibration-tested it (S1).

Catalog row `optisys-ka-band-4x4-monopulse-array` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity C**: the shape and proportions come from Optisys's photo of the printed array in a hand (S1) and from Optisys's own patent drawing of the same layout (S4 FIG. 12); the scale comes from the hand (0.16 mm/px, +-15 %), and the 12.3 mm element pitch it gives is consistent with a Ka-band array characterized to 30 GHz (S5). No dimension is stated; the internal waveguide network is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`optisys-ka-band-4x4-monopulse-array.step`](optisys-ka-band-4x4-monopulse-array.step), [`optisys-ka-band-4x4-monopulse-array.stl`](optisys-ka-band-4x4-monopulse-array.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The Incredible Shrinking Antenna](https://3dprint.com/178724/3d-printed-antenna-one-component/) (3DPrint.com, 2017-06-21) | copyrighted, cited only | Ka-band 4x4 monopulse array for aircraft; 100 parts to 1; Concept Laser; aluminum; palm-sized; 95 % lighter; photo 'Optisys-Monopulse-DFAM' of the printed array in a hand (proportions read in pixels; the hand sets the scale) |
| S2 | [3D metal AM allows 100-to-1 parts reduction for satellite maker OptiSys](https://laserfocusworld.com/lasers-sources/article/16569481/3d-metal-am-allows-100to1-parts-reduction-for-satellite-maker-optisys) (Laser Focus World, 2017) | copyrighted, cited only | 100-to-1 part reduction |
| S4 | [Integrated tracking antenna array, US 11,482,793 B2 (priority 2017-12-20, granted 2022-10-25)](https://patents.google.com/patent/US11482793B2/en) (Optisys Inc (USPTO), 2022-10-25) | US patent (public domain drawings) | FIG. 12 (sheet 20): integrated tracking array 1200 with 16 square radiating elements 1205a-p in a 4 x 4 array, combiners 1210a-d, monopulse comparator 1215, structural lattice 1220, heat sink 1225, all one printed piece: the same layout as the photographed part; FIG. 15 a single square element; no dimensions |
| S5 | [Additive Manufacturing Yields Optimized Antennas](https://www.mwrf.com/technologies/components/article/21848750/additive-manufacturing-yields-optimized-antennas) (Microwaves & RF, n.d. (about 2017)) | copyrighted, cited only | 'The Ka-band monopulse tracking array produced as a one-piece component (Fig. 6) was characterized at frequencies to 30 GHz': the element pitch is checked against that wavelength (10 mm) |
| S6 | [WR-28 rectangular waveguide (26.5-40 GHz): inner 7.112 x 3.556 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard (EIA WR-28), n/a) | standard dimensions (cited only) | the internal feed channels (assumed Ka-band guide) |

Committed reference images (public domain or openly licensed only):

- [`ref-us11482793-fig12.png`](ref-us11482793-fig12.png): FIG. 12 of US 11,482,793 B2: integrated tracking array 1200 with 16 square elements, combiners, comparator and structural lattice (S4; US patent drawing (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Layout from Optisys's photo of the printed array in a hand (S1) and Optisys's patent FIG. 12 (S4), which shows the
   same arrangement: 16 square tubes, combiners under them, a comparator with waveguide bends, a structural lattice,
   oval port flanges.
2. Scale from the hand: fingers 17-19 mm wide over 100-110 px and the knuckle breadth (about 85 mm) over about 420 px,
   corrected for the array's top being nearer the camera: 0.16 mm/px (+-15 %). The 4 x 4 face spans 435 px corner to
   corner, so the pitch is 77 px = 12.3 mm, 1.23 wavelengths at 30 GHz, the frequency the array was characterized to
   (S5): a sensible pitch for a mechanically pointed tracking array.
3. From the photo at that scale (camera elevation about 38 deg from the face's 0.62 aspect): tubes 28 mm long with
   0.8 mm walls and 0.6 mm slots between them; a 49 mm square combiner layer 11 mm deep; a 40 mm comparator layer
   11 mm deep with the lattice under the overhang, two waveguide bends on one side and two oval port flanges.
4. Inside (plausible): each tube steps into a WR-28 slot (S6), H-plane tees join each 2 x 2 sub-array, and two
   channels run from the sub-arrays to the port flanges.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pitch` | 12.3 mm | S1 photo: the 4 x 4 face spans 435 px corner to corner (diagonal), 77 px per element, scaled from the hand; 1.23 wavelengths at 30 GHz (S5) | +-15 % |
| `tube_gap` | 0.6 mm | S1 photo: 3-4 px dark slots between neighboring tubes, along their full length | +-0.3 |
| `tube_wall` | 0.8 mm | S1 photo: 4-5 px bright rims at the tube mouths | +-0.3 |
| `tube_h` | 28.4 mm | S1 photo: the front tube's edge is 140 px long above the body (divided by cos 38 deg) | +-20 % |
| `comb_h` | 11 mm | S1 photo and S4 FIG. 12: combiner layer under the tubes (est. from the body's 155 px total, split between combiner and comparator) | +-4 |
| `comp_h` | 11 mm | S1 photo and S4 FIG. 12: comparator layer with the lattice and the port flanges (est.) | +-4 |
| `comp_w` | 40 mm | S1 photo: the lower body is set in from the element face, with lattice under the overhang (est.) | +-5 |
| `wg_a` | 7.112 mm | S6 WR-28 broad wall (Ka band from S1; guide size assumed) | assumed |
| `wg_b` | 3.556 mm | S6 WR-28 narrow wall (assumed) | assumed |
| `strut` | 0.9 mm | S1 photo: lattice struts about 5-6 px thick | +-0.3 |
| `flange_hole` | 2.2 mm | est.: the oval two-hole port flanges' holes (M2 clearance) | +-0.4 |

## What the evidence pins down

- 16 separate square tubes, 4 x 4, with full-length slots between them, standing on a combiner layer; a narrower comparator layer below with a lattice under the overhang, waveguide bends with windows and oval two-hole port flanges (S1 photo, S4 FIG. 12)
- proportions: tube length about 2.3 pitches, overall height about 4 pitches (S1 photo, +-10 %)
- Ka band, monopulse, one aluminum piece replacing 100 parts, Concept Laser, palm-sized (S1, S2)

## Still guessed

- the absolute scale (the hand, +-15 %)
- the elements' internal features (S4 FIG. 15 shows a square element with an internal transition; not drawn)
- the real combiner and comparator routing
- the heat sink or mounting base under the lattice (S4 1225; hidden in the photo)
- **Plausible, not from evidence:** the internal network: WR-28 slots, H-plane tees per 2 x 2 sub-array and two channels to the port flanges stand in for the real combiners and monopulse comparator (S4 FIGs. 5-9 show other versions)
- **Plausible, not from evidence:** the comparator bends drawn as closed bumps with windows
- **Plausible, not from evidence:** the lattice: a representative diamond patch on two sides (the photo shows it under the overhangs)
- **Plausible, not from evidence:** the port flanges' size and holes; AlSi10Mg (the sources say aluminum)

## Model and FT-1

- Bounding box 49.8 × 48.6 × 51.4 mm, volume 55.3 cm³ (147.7 g in AlSi10Mg by handbook density; 147.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.309x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.226 (up axis y, height 48.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.309 (up axis y, height 48.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.3 (up axis x, height 49.8 mm)
- Fine features: smallest wall 0.247 mm at 0.309 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.185 mm at 0.309 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the element face as an 11 mm slice of the tubes (49 x 49 x 11 mm) on the T3 plate

## Printing it on FT-1

The array is about 49 x 49 x 50 mm (plus the flanges and bends): the 4 x 4 element face fits the T3 plate's 47 mm
usable depth only just (turned diagonally it does not help), so print an 11 mm slice of the tubes at full size, or the
whole array at about 0.2 scale. The slice tests FT-1 on 0.8 mm walls with 0.6 mm slots between neighbors (near the
resolution) and on square 10 mm mouths. The lattice's 0.9 mm struts are at FT-1's limit; the internal WR-28 channels
(3.56 mm) need a drain path for powder.
