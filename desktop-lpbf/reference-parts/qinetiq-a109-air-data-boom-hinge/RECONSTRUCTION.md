# QinetiQ A109S air-data boom hinge (recycled titanium): reconstruction

Hinge part on the air-data boom of a Leonardo A109S helicopter (S1), printed from titanium recovered from scrapped aircraft; announced by QinetiQ in 2026 (S1).

Catalog row `qinetiq-a109-air-data-boom-hinge` in [`../catalog.md`](../catalog.md). Process LPBF, material Titanium recovered from decommissioned aircraft (98 % recycled); Ti-6Al-4V assumed. **Fidelity D**: S1's photo of the fitted hinge gives its layout (a frame plate with a central window and a lug block that takes the boom arm's two bolts), but no dimension is published; the scale rests on an assumed #10 bolt.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`qinetiq-a109-air-data-boom-hinge.step`](qinetiq-a109-air-data-boom-hinge.step), [`qinetiq-a109-air-data-boom-hinge.stl`](qinetiq-a109-air-data-boom-hinge.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [UK pioneers 3D printing of aircraft parts using recycled titanium](https://www.qinetiq.com/en/news/uk-pioneers-3d-printing-of-aircraft-parts-using-recycled-titanium) (QinetiQ, 2026-02) | copyrighted, cited only | photo of the hinge fitted to the A109S (shape traced; private copy in the vendor cache), no dimensions; titanium recovered from decommissioned aircraft, 98 % recycled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

QinetiQ's photo of the hinge fitted to the A109S (S1; private copy, not reproduced) shows a titanium frame plate with rounded ends and a central window, bolted at each end onto a painted base mount, and a lug block on its front edge that takes the boom arm's end with two bolts. Lengths are measured in the photo in bolt-head widths and scaled from an assumed #10 bolt (3/8 in hex), so the scale is only as good as that assumption (+-25 %); the frame width and lug thickness are foreshortened or hidden and are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hex` | 9.5 mm | assumed: the bolts are #10 (3/16 in) with 3/8 in hex heads; the scale for every photo measurement below — no dimension is published | +-25 % |
| `frame_l` | 75 mm | S1 photo: 7.9 hex widths corner bolt to corner bolt, scaled from the assumed hex | +-25 % |
| `frame_w` | 38 mm | est.: S1 photo, foreshortened (about 4 hex widths) | +-30 % |
| `frame_t` | 5 mm | est.: S1 photo edge | +-2 mm |
| `corner_r` | 9 mm | S1 photo: rounded ends | +-4 mm |
| `win_l` | 36 mm | S1 photo: window in the frame, about half its length | +-30 % |
| `win_w` | 14 mm | est.: S1 photo, foreshortened | +-5 mm |
| `lug_l` | 43 mm | S1 photo: lug block 4.5 hex widths long | +-25 % |
| `lug_h` | 21 mm | S1 photo: lug block 2.2 hex widths tall | +-25 % |
| `lug_t` | 11 mm | est.: lug block thickness, not visible | +-4 mm |
| `bolt_sp` | 17 mm | S1 photo: the two lug bolts 1.8 hex widths apart | +-25 % |
| `bolt` | 5 mm | assumed: #10 bolt clearance hole | +-0.5 mm |
| `end_inset` | 8 mm | S1 photo: corner bolts near the rounded ends | +-3 mm |

## What the evidence pins down

- titanium, hinge part of an air-data boom on an A109S helicopter

## Still guessed

- the scale (an assumed #10 bolt)
- which parts of the fitting are printed: the painted base mount under it is taken to be a separate part
- **Plausible, not from evidence:** the lug block thickness and the frame width (both foreshortened or hidden in the photo)
- **Plausible, not from evidence:** the lug standing square to the frame
- **Plausible, not from evidence:** every size, through the assumed bolt

## Model and FT-1

- Bounding box 75.0 × 38.0 × 26.0 mm, volume 20.7 cm³ (None g in Titanium recovered from decommissioned aircraft (98 % recycled); Ti-6Al-4V assumed by handbook density; 55.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.457x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis z, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.457 (up axis z, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.277 (up axis y, height 38.0 mm)
- Fine features: none flagged
- Full-size section that fits: the lug block with its two bolt holes and the frame under it, cut to 11 mm tall, on the T3 plate at full size

## Printing it on FT-1

About 75 x 38 x 26 mm: the lug stands 21 mm above the frame, above FT-1 build heights, so the whole part fits only at about 0.46x (D40); at full size, the frame plate (5 mm thick) with an 11 mm slice of the lug fits on T3. Titanium is not an FT-1 alloy; use 316L for geometry.
