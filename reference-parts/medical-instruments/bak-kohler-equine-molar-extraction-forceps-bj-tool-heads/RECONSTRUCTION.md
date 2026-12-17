# Equine molar extraction forceps, grasping tool head #1 (BAK Kohler Medical; binder-jet 17-4PH insert): reconstruction

One interchangeable jaw insert of a 38 cm equine molar extraction forceps. A pair grips a horse's molar so the veterinarian can lever it from its socket; the pyramid teeth bite the tooth and the stub locks the insert in the handle's pocket. Binder jetting prints the toothed shape that took up to 70 % machining from bar.

Catalog row `bak-kohler-equine-molar-extraction-forceps-bj-tool-heads` in [`../catalog.md`](../catalog.md). Process binder jet, material 17-4PH. **Fidelity D**: the case study states only the 38 cm forceps length, 17-4PH, and the printed-then-milled process; the head's shape comes from unscaled photos (an L-shaped insert, a pyramid-toothed grip pad, a rectangular connection stub), and its size is estimated against a hand in one photo. Every head dimension is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.step`](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.step), [`bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.stl`](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hybrid Manufacturing of Surgical Instruments: BAK Kohler Medical combines metal binder jetting and CNC machining (case study DM_CST_BAK_240712)](https://desktopmetal.com/uploads/240712_DM_CST_BAK-Kohler-Medical.pdf) (Desktop Metal, Inc., 2024-07) | copyrighted, cited only | photos of the raw printed tool heads (pyramid-toothed grip circled blue, connection geometry circled red, p. 7), a head held in a hand (p. 7), the head in its handle pocket (p. 6); 38 cm forceps; 17-4PH; heads printed on the Shop System, connection milled afterwards |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the forceps length (38 cm) but no head dimensions. The photos (p. 7) show an L-shaped insert: a long arm
   with a pyramid-toothed end, and a rectangular stub for the handle pocket.
2. Size: the head held in a palm (p. 7) is about 3 cm, so the arm is drawn 32 mm long, 14 mm wide, 7 mm thick, with an
   11 mm stub.
3. Pyramid teeth: crossed 2 mm pitch V-grooves 0.9 mm deep over 13 mm of the arm's top face; the tip is chamfered.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arm_len` | 32 mm | S1 p. 7 photos, scaled from a head held in a palm (heads are about 3 cm); est. — no scale bar in the photos | +-30 % |
| `arm_w` | 14 mm | est.: head about as wide as the forceps handle's pocket (a 38 cm forceps has ~15 mm jaws), from the photo's aspect ratio (arm about 2.3 times as long as wide) | +-30 % |
| `arm_t` | 7 mm | est.: photo aspect ratio, arm about half as thick as wide | +-30 % |
| `stub_len` | 11 mm | est.: connection stub projection, photo ratio to the arm length | +-30 % |
| `stub_x` | 10 mm | est.: stub length along the arm | +-30 % |
| `tooth_pitch` | 2 mm | est.: about 6 teeth across the pad in the photos (p. 7) | +-0.6 mm |
| `tooth_depth` | 0.9 mm | est.: 90 deg pyramid teeth, depth half the pitch less a flat | +-0.3 mm |
| `pad_len` | 13 mm | est.: toothed length, about 40 % of the arm (blue circle, p. 7) | +-4 mm |
| `forceps_length` | 380 mm | S1 p. 5 caption (stated): forceps 38 cm long (context only, not drawn) | +-5 mm |

## What the evidence pins down

- an L-shaped insert with a pyramid-toothed grip and a rectangular connection stub (S1 photos)
- 17-4PH by binder jetting, with the connection milled after sintering (S1)

## Still guessed

- all head dimensions
- the exact tooth form
- the connection fit and its milled tolerances
- the handle (not drawn; only its length, 38 cm, is stated)
- the other three grasping heads and the cutting-pliers head
- **Plausible, not from evidence:** head 32 x 14 mm x 7 mm arm with an 11 mm stub (photo proportions, not scaled)
- **Plausible, not from evidence:** square pyramid teeth, 2 mm pitch, 0.9 mm deep, over 13 mm of the arm
- **Plausible, not from evidence:** a plain rectangular stub; the real connection geometry is milled to a tight fit in the handle pocket and is not shown
- **Plausible, not from evidence:** the tip chamfer

## Model and FT-1

- Bounding box 32.0 × 18.0 × 14.0 mm, volume 4.5 cm³ (35.4 g in 17-4PH by handbook density; 12.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.993x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.993 (up axis z, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.596 (up axis y, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: the toothed arm end, cut at 22 mm from the tip, with the stub left off, on the D40 plate (the whole head is 0.993x on D40)

## Printing it on FT-1

The head fits FT-1 whole at full size. Print it lying on its side (32 x 18 x 14 mm as modeled), toothed face sideways, so it is just inside the D40 plate (0.993x by the 3D diagonal; a 22 mm cut of the arm fits at full size) and
needs only light supports under the teeth. The 0.9 mm deep teeth with a 2 mm pitch are above FT-1's feature limits. 17-4PH
is the real alloy (FT-1 can print it by LPBF, which will not match binder jetting's surface).
