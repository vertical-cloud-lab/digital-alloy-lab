# Equine molar extraction forceps, grasping tool head #1 (BAK Kohler Medical; binder-jet 17-4PH insert): reconstruction

One interchangeable jaw insert of a 38 cm equine molar extraction forceps. A pair grips a horse's molar so the veterinarian can lever it from its socket; the pyramid teeth bite the tooth and the stub locks the insert in the handle's pocket. Binder jetting prints the toothed shape that took up to 70 % machining from bar.

Catalog row `bak-kohler-equine-molar-extraction-forceps-bj-tool-heads` in [`../catalog.md`](../catalog.md). Process binder jet, material 17-4PH. **Fidelity C**: The case study states the 38 cm forceps length, 17-4PH and the printed-then-milled process. Its photo of the forceps on a centimeter ruler (p. 5) scales the head's side profile: 22.9 mm of jaw beyond the handle, 12.1 mm from the outer edge to the toothed face, a 14.3 mm toothed face; its close-up of head #1 (p. 7) gives about 13 rows of teeth and the obround stub. The width, the block inside the handle and the stub's size are estimated from the close-up's proportions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.step`](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.step), [`bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.stl`](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hybrid Manufacturing of Surgical Instruments: BAK Kohler Medical combines metal binder jetting and CNC machining (case study DM_CST_BAK_240712)](https://desktopmetal.com/uploads/240712_DM_CST_BAK-Kohler-Medical.pdf) (Desktop Metal, Inc., 2024-07) | copyrighted, cited only | p. 5: the 38 cm forceps lying on a centimeter ruler (scales the jaws); p. 6: the interchangeable heads in and out of the handles; p. 7: close-ups of grasping tool head #1 (pyramid-toothed face circled blue, connection geometry circled red), the full set of heads, and heads held in a palm; 17-4PH; heads printed on the Shop System, connection milled afterwards |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo of the forceps on a centimeter ruler (p. 5), zoomed on the jaws, has 77 px per centimeter mark. Each
   head shows 22.9 mm of jaw beyond the handle's front end, 12.1 mm deep from the outer edge (flush with the handle)
   to the toothed face; the toothed face is 14.3 mm long and ends at the tip, the face behind it steps back 3.7 mm,
   and the outer front corner is rounded over about 6 mm.
2. S1's close-up of head #1 (p. 7) shows about 13 transverse rows of pyramid teeth (so a 1.1 mm pitch), a block at
   the back, and an obround connection stub at right angles to the jaw. The width (8 mm), the 8 mm block and the
   8 x 6 x 9 mm stub are scaled from the close-up's proportions against the 14.3 mm toothed face.
3. The teeth are crossed V-grooves: transverse, 90 deg and 0.55 mm deep, and lengthwise on a 1.6 mm pitch, a little
   shallower.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `jaw_len` | 22.9 mm | S1 p. 5 ruler photo, scaled: 176 px from the handle's front end to the tip | +-1 mm |
| `jaw_depth` | 12.1 mm | S1 p. 5 ruler photo, scaled: 93 px from the outer edge (flush with the handle) to the toothed face | +-0.7 mm |
| `tooth_len` | 14.3 mm | S1 p. 5 ruler photo, scaled: the toothed face is 110 px long, ending at the tip | +-0.7 mm |
| `relief` | 3.7 mm | S1 p. 5 ruler photo, scaled: behind the teeth the inner face steps back 28 px | +-0.7 mm |
| `tip_r` | 6 mm | S1 p. 5 ruler photo, scaled: the outer front corner is rounded over about 46 px | +-1.5 mm |
| `n_ridges` | 13 count | S1 p. 7 close-up of head #1: 13 to 14 transverse rows of teeth | +-1 |
| `tooth_pitch` | 1.1 mm | 14.3 mm toothed face / 13 rows | +-0.1 mm |
| `tooth_depth` | 0.55 mm | est.: 90 deg V-grooves at the 1.1 mm pitch | +-0.2 mm |
| `col_pitch` | 1.6 mm | est.: about five pyramids along each row in the close-up (p. 7) | +-0.4 mm |
| `width` | 8 mm | S1 p. 7 close-up, scaled from the 14.3 mm toothed face: each row of teeth is about 0.54 of its length (perspective not corrected) | +-2 mm |
| `block_len` | 8.1 mm | est.: the block behind the visible jaw, inside the handle's pocket, so the head is about 31 mm long (close-up proportions; the palm photo suggests about 3 cm) | +-3 mm |
| `stub_out` | 9 mm | S1 p. 7 close-up proportions, scaled from the toothed face: the obround connection stub stands out sideways about 1.1 widths (est.) | +-3 mm |
| `stub_long` | 8 mm | S1 p. 7 close-up proportions: obround stub section about 8 x 6 mm (est.) | +-2 mm |
| `stub_short` | 6 mm | S1 p. 7 close-up proportions (est.) | +-2 mm |
| `forceps_length` | 380 mm | S1 p. 5 caption (stated): forceps 38 cm long (context only, not drawn) | +-5 mm |

## What the evidence pins down

- a toothed jaw 22.9 mm long beyond the handle, 12.1 mm deep, with a 14.3 mm toothed face ending at a rounded tip and a 3.7 mm step behind the teeth (S1 p. 5, scaled from the ruler)
- about 13 rows of pyramid teeth on a 1.1 mm pitch (S1 p. 7)
- an obround connection stub at right angles to the jaw (S1 p. 7)
- 17-4PH by binder jetting, with the connection milled after sintering (S1)

## Still guessed

- the width and the block inside the handle
- the stub's size and its milled fit
- the exact tooth form
- the handle (not drawn; only its length, 38 cm, is stated)
- the other three grasping heads and the cutting-pliers head
- **Plausible, not from evidence:** 8 mm width (close-up proportions)
- **Plausible, not from evidence:** a 31 mm overall length, with 8 mm of block inside the handle's pocket
- **Plausible, not from evidence:** an 8 x 6 mm obround stub standing out 9 mm sideways, flush with the outer face
- **Plausible, not from evidence:** 90 deg transverse V-grooves with shallower lengthwise ones (about five pyramids per row)

## Model and FT-1

- Bounding box 31.0 × 17.0 × 12.1 mm, volume 2.8 cm³ (21.8 g in 17-4PH by handbook density; 7.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.909 (up axis z, height 12.1 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.01 (up axis z, height 12.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.629 (up axis y, height 17.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole head (31 x 17 x 12.1 mm) on D40, teeth up

## Printing it on FT-1

The head fits FT-1 whole at full size on the D40 plate (31 x 17 mm across, 12.1 mm tall), standing on its outer face with
the teeth up, so the pyramids need no supports. The 1.1 mm pyramid pitch with 0.55 mm deep grooves is above FT-1's
feature limits. 17-4PH is the real alloy (FT-1 can print it by LPBF, which will not match binder jetting's surface).
