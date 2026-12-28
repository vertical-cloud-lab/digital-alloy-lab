# ESA / TNO Tropomi mirror redesigned for SLM in Ti-6Al-4V (hollow, lattice windows, three lugs): reconstruction

One of a pair of 'precisely distorted' mirrors forming the optical cavity that focuses light onto the slit of the Tropospheric Monitoring Instrument (Tropomi) spectrometer on ESA's Sentinel-5P; ESA and TNO redesigned it for SLM in titanium as a trial (the flight mirror stayed aluminum), cutting mass 54 % at the same stiffness (S1).

Catalog row `esa-tropomi-mirror-titanium-redesign` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: no dimension is published; the envelope is scaled from the stated mass of the solid aluminum original (S1) and the proportions in S1's images, and the wall chosen so the model weighs near the stated 127.7 g; the layout (hollow body, four lattice windows per side, three lugs) follows the photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`esa-tropomi-mirror-titanium-redesign.step`](esa-tropomi-mirror-titanium-redesign.step), [`esa-tropomi-mirror-titanium-redesign.stl`](esa-tropomi-mirror-titanium-redesign.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Mirror, mirror: testing 3D printing for space](https://www.esa.int/articles/mirror-mirror-testing-3d-printing-for-space) (ESA, 2014-10-07) | copyrighted, cited only | text: ESA with TNO redesigned a Tropomi mirror for SLM in titanium; original aluminum 284.6 g with NiP coating; printed 127.7 g, 54 % lighter, no loss of optical performance; images 'Tropomi mirror test redesign using AM' and 'Reworking Tropomi mirror' (Al 6061 original 284.6 g, CAD 129.7 g, SLM Ti6Al4V 127.7 g, first eigenfrequency about 2100 Hz for both) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Masses from S1: the Al 6061 original is 284.6 g (105 cm3), the SLM titanium part 127.7 g (28.8 cm3).
2. The original reads as a near-solid block about 3 x 0.55 x 1 its width in S1's comparison image; at about 85 %
   fill that gives 126 x 42 x 23 mm, used as the redesign's envelope (+-15 %).
3. Layout from S1's photo of the printed part: hollow body, four elliptical lattice windows on each long side, three
   lugs; a 1.5 mm wall and 3.5 mm facesheet make the model weigh close to 127.7 g.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass_original` | 284.6 g | S1 (stated, Al 6061) | +-0 |
| `mass_am` | 127.7 g | S1 (stated, SLM Ti-6Al-4V) | +-0 |
| `length` | 126 mm | est.: original Al block about 3 x 0.55 x 1 of its width (S1 image) at about 85 % fill holds 284.6 g / 2.70 g/cm3 = 105 cm3, giving a width of 42 mm | +-15 % |
| `width` | 42 mm | est.: as above | +-15 % |
| `height` | 23 mm | est.: as above | +-15 % |
| `corner_r` | 12 mm | S1 photos: well-rounded plan corners (scaled) | +-5 |
| `wall` | 1.5 mm | est.: shell wall that brings the model near the stated 127.7 g | +-0.4 |
| `face_t` | 3.5 mm | est.: thicker optical facesheet under the NiP coating (1.4 mm left at the center of the concave face) | +-1 |
| `face_radius` | 1000 mm | plausible: S1 calls the mirrors 'precisely distorted'; drawn as a concave cylinder | unknown |
| `windows_per_side` | 4 count | S1 photos: four elliptical lattice windows on each long side | +-0 |
| `window_a` | 24 mm | S1 photos: window length about 0.19 of the body length (scaled) | +-5 |
| `window_b` | 11 mm | S1 photos: window height about half the side height (scaled) | +-3 |
| `strut` | 1 mm | S1 photos: lattice struts (scaled; drawn as a few bars per window) | +-0.4 |
| `lug_w` | 12 mm | S1 photos: three lugs, one at each end and one on a long side (scaled) | +-4 |
| `lug_t` | 4 mm | S1 photos (scaled) | +-2 |
| `lug_hole` | 4.5 mm | est.: M4 clearance | +-1 |

## What the evidence pins down

- masses: original Al 6061 284.6 g, CAD redesign 129.7 g, SLM Ti-6Al-4V 127.7 g (54 % lighter); first eigenfrequency about 2100 Hz for both; NiP coating; same optical performance (S1)
- hollow body with four lattice-filled elliptical windows on each long side and three mounting lugs (S1 images)

## Still guessed

- all dimensions (scaled from mass, +-15 %)
- optical surface shape
- internal ribs, if any
- **Plausible, not from evidence:** concave cylindrical face R 1000 mm (the real figure is a precise freeform)
- **Plausible, not from evidence:** lattice drawn as three bars per window
- **Plausible, not from evidence:** lug shape

## Model and FT-1

- Bounding box 159.6 × 62.2 × 23.2 mm, volume 27.1 cm³ (120.2 g in Ti-6Al-4V by handbook density; 72.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.48x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.48 (up axis z, height 22.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.224 (up axis z, height 22.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.13 (up axis z, height 22.9 mm)
- Fine features: none flagged
- Full-size section that fits: a 40 mm long slice of the mirror (one lattice window each side, 42 x 23 mm section) standing on end on the D40 plate, cut to 15 mm

## Printing it on FT-1

The mirror is about 150 x 52 x 23 mm with lugs: it fits the T3 plate's footprint lying flat only if cut to 11 mm,
or about 0.45x whole. A good FT-1 test is a full-size 40 mm slice with one lattice window per side (1 mm struts, 1.5
mm walls) on the D40 plate, which checks the thin shell and the lattice; Ti-6Al-4V or AlSi10Mg.
