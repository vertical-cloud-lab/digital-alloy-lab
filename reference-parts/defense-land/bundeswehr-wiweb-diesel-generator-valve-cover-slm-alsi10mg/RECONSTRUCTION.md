# Valve cover for the Bundeswehr's multipurpose diesel generators, reverse engineered and printed by LPBF in AlSi10Mg at WIWeB (2018): reconstruction

Cover over the valve train of the diesel engine in a Bundeswehr multipurpose generator. The worn cast original was obsolete and not stocked; soldiers on a deployment abroad asked for a replacement, and WIWeB scanned it, redesigned it for AM and printed it in AlSi10Mg, since metal printing on deployment was not yet possible (S1, S2).

Catalog row `bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), stress relieved, supports ground off, material AlSi10Mg. **Fidelity D**: the shape is read from the paper's photos of the original and the printed cover and from CAD views (S1, S2), but no dimension, drawing or scale object is published, so the 190 mm width is an estimate (+-30 %) and every other length is a ratio of it.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg.step`](bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg.step), [`bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg.stl`](bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Anwendung agiler Entwicklungsprinzipien fuer die Herstellung von Ersatzteilen mit additiven Fertigungsverfahren (Metalam 2018)](https://www.unibw.de/itpe/forschung/additive-fertigung/metalam_2018_01.pdf/@@download/file/Metalam_2018_01.pdf) (WIWeB, Erding, and Institut fuer Technische Produktentwicklung, Universitaet der Bundeswehr Muenchen, 2018) | copyrighted, cited only (figures kept out of the repo) | Abbildung 4 (gasket side of the worn original: rim, two windows, waisted center rib, round boss, thread inserts); Abbildung 8 (scan-to-CAD views and the five made parts side by side: original, first metal prototype, two half-scale plastic prototypes, final metal part); page 14 photos (inside and top views of the original and the printed cover). The text: a valve cover for multipurpose diesel generators, requested by soldiers on a deployment abroad, AlSi10Mg by SLM |
| S2 | [German Armed Forces 3D Print Obsolete Part](https://3dprint.com/227587/german-armed-forces-3d-print-obsolete-part/) (3DPrint.com, 2018-10-17) | copyrighted, cited only | CAD views of the redesigned cover, including a side view showing its wedge profile; 37 h print, 2 h heat treatment, 1 h grinding off supports |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's gasket-side photo (Abbildung 4) and its inside and top views (page 14) give the plan: a rounded rectangle
   about 0.9 as long as wide, a frame about 0.07 of the width around two windows, and a center rib carrying a round
   tube. The windows run through the front part; the back part is a closed hood.
2. S2's CAD side view gives the profile: a wedge, low at the front and rising to the back. It is drawn as a plane
   from 0.1 to 0.42 of the width.
3. With no scale in any photo, the width is set at 190 mm (+-30 %), a two-window rocker cover for a small diesel
   (est.). The model is about 0.8 kg in AlSi10Mg; the 37 h print time is consistent with a part of this size.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 190 mm | est.: no scale object or dimension is published. A two-window rocker cover for a small multi-cylinder diesel (est.); the 37 h print time (S2) also suits a part of this size in AlSi10Mg — sets the scale of the rest | +-30 % |
| `length` | 170 mm | S1 Abbildung 4 and page 14, the outline about 0.9 as long as it is wide | +-30 % |
| `corner_r` | 22 mm | S1, generously rounded corners in plan | +-40 % |
| `front_h` | 20 mm | S2 side view, the low end of the wedge about 0.1 of the width | +-40 % |
| `back_h` | 80 mm | S2 side view and S1 Abbildung 8, the wedge rises to about 0.42 of the width at the back | +-30 % |
| `wall` | 4.5 mm | est.: cast-like walls, kept in the AM redesign (S1 page 14 shows similar wall thicknesses) | +-1.5 mm |
| `rim` | 14 mm | S1 Abbildung 4, the frame around the windows about 0.07 of the width | +-30 % |
| `window_l` | 98 mm | S1, the two windows cover about the front 0.6 of the length | +-20 % |
| `rib_w` | 16 mm | S1, the center rib at its narrowest | +-30 % |
| `boss_od` | 34 mm | S1 page 14, the round tube on the rib about 0.18 of the width across | +-25 % |
| `boss_id` | 22 mm | S1 page 14, its bore about 0.12 of the width | +-25 % |
| `bolt_hole` | 8.5 mm | est.: M8 clearance for the cover's hold-down bolts | +-2 mm |
| `bolt_boss` | 18 mm | S1 page 14, round bosses at the corners | +-30 % |
| `lip` | 4 mm | S1 Abbildung 4, a gasket lip standing out from the wall at the base | +-50 % |
| `lip_t` | 4 mm | est.: lip thickness | +-50 % |

## What the evidence pins down

- a cast cover with rounded corners, low at the front and rising to a hood at the back (S1, S2)
- two windows through the front part, separated by a center rib that carries a round tube (S1)
- printed in AlSi10Mg by LPBF in 37 h, stress relieved for 2 h, supports ground off in 1 h (S2)
- made as a functional spare after two half-scale plastic prototypes and two metal prints (S1)

## Still guessed

- every absolute size
- the bolt pattern and thread inserts
- what closes the windows (a separate lid, est.)
- the generator and engine type
- **Plausible, not from evidence:** the overall size
- **Plausible, not from evidence:** a straight wedge from front to back (S2's side view shows the profile, not its numbers)
- **Plausible, not from evidence:** uniform 4.5 mm walls
- **Plausible, not from evidence:** four corner bolt bosses in place of the original's exact bolt pattern
- **Plausible, not from evidence:** the inside of the hood (no ribs or baffles drawn)

## Model and FT-1

- Bounding box 198.0 × 178.0 × 80.0 mm, volume 299.6 cm³ (800.0 g in AlSi10Mg by handbook density; 800.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.146x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.138 (up axis z, height 80.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.146 (up axis z, height 80.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.085 (up axis z, height 80.0 mm)
- Fine features: none flagged
- Full-size section that fits: a corner of the cover with its bolt boss, the wall and the lip, about 47 x 47 x 11 mm cut at the gasket plane, on the T3 plate

## Printing it on FT-1

At about 198 x 178 x 80 mm the cover is far larger than FT-1's beds, and its estimated size makes scaled copies of
little use. A full-size piece is the gasket-side corner: the wall, the lip and a corner bolt boss with its hole,
cut 11 mm up from the gasket plane (about 47 x 47 x 11 mm, T3). The real part is AlSi10Mg, FT-1's first powder, so
the piece tests the alloy, the wall and the boss as WIWeB printed them.
