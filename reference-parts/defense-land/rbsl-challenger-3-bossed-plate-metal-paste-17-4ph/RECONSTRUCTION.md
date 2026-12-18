# Challenger 3 prototype production part (plate with four holes, two in raised bosses), printed by RBSL by Metal Paste Deposition in 17-4PH on a printed metal support (2026): reconstruction

Not stated. RBSL calls it a Challenger 3 prototype production part (S1); a plate with four bolt holes, two of them on bosses that stand it off its mating face, reads as a mounting plate or bracket (est.). It is one of the several Challenger 3 production parts RBSL prints with design for AM (S2).

Catalog row `rbsl-challenger-3-bossed-plate-metal-paste-17-4ph` in [`../catalog.md`](../catalog.md). Process Metal Paste Deposition on a 17-4PH support with a ceramic release layer, sintered, support removed by hand, material 17-4PH. **Fidelity D**: the layout is read from one oblique photo of the part and its removed support (S1), with no dimension, drawing or scale object; the 80 mm length comes from an assumed M10 clearance hole (+-35 %) and every other length is a ratio of it.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rbsl-challenger-3-bossed-plate-metal-paste-17-4ph.step`](rbsl-challenger-3-bossed-plate-metal-paste-17-4ph.step), [`rbsl-challenger-3-bossed-plate-metal-paste-17-4ph.stl`](rbsl-challenger-3-bossed-plate-metal-paste-17-4ph.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huge opportunities but no hype (fonmag, Formnext magazine)](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/huge-opportunities-but-no-hype.html) (Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land, 2026-09-09) | copyrighted, cited only (photos kept out of the repo) | photo Media-07, captioned 'Another Challenger 3 prototype production part - printed using Metal Paste Deposition in 17-4PH stainless steel. Left is the metal support, right is the underside of the part after hand removal of the support.': the plate, its four holes and two bosses, and the support plate with a two-horned notch where the bosses sat; the material and the process |
| S2 | [3D printing bolsters tank production amid new UK investments](https://3dprintingindustry.com/news/3d-printing-bolsters-tank-production-amid-new-uk-investments-235670/) (3D Printing Industry, 2025-01-15) | copyrighted, cited only | RBSL uses design for AM to print several production parts on Challenger 3, and as design authority leads the qualification of its printed parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo (Media-07) shows the part's underside after the support came off, and the support beside it. The plate
   has rounded corners and four through holes; the two at one edge sit in rounded-square bosses flush with the
   plate's edges. The support is a plate with two holes and a two-horned notch at one edge, where the bosses sat.
2. Read from the photo: the plate about 0.78 as wide as it is long, the bosses about 0.3 of the length across and
   standing about 1.8 times the plate's thickness proud, and the holes about 0.14 of the length across.
3. With no scale object, the holes are taken as M10 clearance (11 mm), which makes the plate 80 mm long (+-35 %).
4. The X and the rings on the photographed face are read as the paths of the support's last layers, so the model's
   plate is flat.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 80 mm | est.: no dimension or scale object is published. With M10 clearance holes (11 mm, est.), the holes are about 0.14 of the plate's length in S1 — sets the scale of the rest | +-35 % |
| `width` | 62 mm | S1, the plate about 0.78 as wide as it is long | +-25 % |
| `plate_t` | 5 mm | S1, the plate's edge about half as tall as the bosses stand | +-40 % |
| `boss_h` | 9 mm | S1, the bosses stand about 1.8 times the plate's thickness proud of it | +-40 % |
| `boss_w` | 24 mm | S1, rounded-square bosses about 0.3 of the plate's length, flush with its edges | +-25 % |
| `boss_r` | 6 mm | S1, the bosses' rounded corners | +-40 % |
| `hole` | 11 mm | est.: M10 clearance | +-25 % |
| `hole_in` | 12 mm | S1, the plain holes' centers about 0.15 of the length in from the edges | +-30 % |
| `corner_r` | 6 mm | S1, the plate's rounded corners | +-40 % |

## What the evidence pins down

- a rounded-corner plate with four through holes, two of them in rounded-square bosses on one edge (S1)
- printed bosses down on a printed 17-4PH support whose notch held the bosses, the two separated by a release layer and parted by hand after sintering (S1)
- 17-4PH, Metal Paste Deposition (S1)

## Still guessed

- every absolute size
- what the part does and where it fits on Challenger 3
- the fasteners
- the face that is not shown
- **Plausible, not from evidence:** the overall size
- **Plausible, not from evidence:** M10 clearance holes
- **Plausible, not from evidence:** a flat plate: the X and the rings seen on its underside are read as the paths of the top layers of the support's release interface, not as shape
- **Plausible, not from evidence:** bosses of equal height with straight sides

## Model and FT-1

- Bounding box 80.0 × 62.0 × 14.0 mm, volume 30.8 cm³ (240.6 g in 17-4PH by handbook density; 82.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.758x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.758 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.371 (up axis z, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.242 (up axis y, height 62.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole plate at 0.7x on the T3 plate (56 x 43 x 10 mm), or one boss corner at full size on the D40 plate

## Printing it on FT-1

At about 80 x 62 x 14 mm the plate is wider than the T3 plate's 47 mm and taller than its 11 mm. Two pieces: the
whole plate at 0.7x (about 56 x 43 x 10 mm, T3) keeps the layout of bosses and holes, and a boss corner at full
size (about 25 x 25 x 14 mm, D40) tests a 6.5 mm boss wall around an 11 mm hole at its real size. The real part is
sintered 17-4PH paste; FT-1's 316L is the matching steel family.
