# Ti6Al4V tip jaws (active and return electrodes) of a 3D-printed 2-DOF steerable bipolar grasper (TU Delft): reconstruction

The two movable electrodes at the tip of a steerable bipolar electrosurgical grasper: each jaw grips tissue and carries current, and the electrode cables looped around the jaws open and close them.

Catalog row `tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity C**: Stated in S1: the 5 mm tip width, the 90 deg / 1 mm triangular grasping profile, the r 2.5 mm cable slot and the 180 deg opening. Scaled from the Fig. 3 renders against the 5 mm width: the jaw length (about 12 mm) and the blade taper. Estimated: layer thicknesses, axle bore, cable groove depth and the closed-jaw gap, because the renders carry no dimensions and the jaw is partly hidden by the polymer parts. The jaws are drawn closed (0 deg).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws.step`](tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws.step), [`tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws.stl`](tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of a novel three-dimensional-printed two degrees-of-freedom steerable electrosurgical grasper for minimally invasive surgery (J Med Devices 12(1):011007)](https://doi.org/10.1115/1.4038561) (Sakes A, Hovland K, Smit G, Geraedts J, Breedveld P (TU Delft), 2018) | copyrighted, cited only | sec. 3.1 and Fig. 3: 5 mm square tip, two movable metal jaws on a polymer axle, 90 deg x 1 mm triangular grasping profile, 180 deg opening (90 deg each), jaws printed on a ReaLizer SLM 125 in Ti6Al4V, cable slot radius 2.5 mm, 0.45 mm electrode cables looped around each jaw |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the 5 mm square tip, the 90 deg x 1 mm triangular grasping profile, the 2.5 mm cable-slot radius and the
   180 deg total opening. The jaw hub is a 2.5 mm radius disc about the axle (it fills the 5 mm tip height).
2. The blade outline (about 12 mm from axle to tip, tapering toward the tip) is scaled from the Fig. 3 renders against
   the 5 mm tip width. The grasping face carries 1 mm high 90 deg teeth (2 mm pitch, one tooth per 2 mm).
3. The return jaw is the active jaw mirrored in y and z, so the two close with a 0.3 mm gap, each in its own layer
   with the polymer insulating plate (not modeled) between the hubs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tip_width` | 5 mm | S1 sec. 3 (stated): tip and shaft are 5 mm square | +-0.1 mm |
| `hub_r` | 2.5 mm | S1 sec. 3.1 (stated): curved cable slots r = 2.5 mm, so the jaw hub is taken as r 2.5 mm (fills the 5 mm tip height) | +-0.3 mm |
| `jaw_len` | 12 mm | S1 Fig. 3, scaled against the 5 mm tip width (axle to jaw tip, about 12 mm) | +-1.5 mm |
| `tooth_h` | 1 mm | S1 sec. 3.1 (stated): triangular grasping profile 1 mm high | +-0.05 mm |
| `tooth_angle` | 90 deg | S1 sec. 3.1 (stated): 90 deg top angle | +-2 deg |
| `hub_t` | 1.4 mm | est.: 5 mm tip = two 1.4 mm jaw hubs + 0.6 mm polymer insulating plate + two 0.8 mm outer plates | +-0.3 mm |
| `blade_t` | 2 mm | est.: blade thickness across the tip, within the 2.5 mm half-width of the tip | +-0.4 mm |
| `axle_dia` | 1.5 mm | est.: polymer axle through the hub (not dimensioned in S1) | +-0.3 mm |
| `closed_gap` | 0.3 mm | est.: clearance between the closed jaw faces | +-0.15 mm |
| `slot_w` | 0.7 mm | S1 (stated): 0.45 mm cable in a slot; slot drawn 0.7 mm wide, est. | +-0.2 mm |

## What the evidence pins down

- the tip is 5 mm square, so the jaw pair is 5 mm across and about 12 mm long (S1)
- grasping faces carry 90 deg triangular teeth 1 mm high (S1)
- the jaws are metal Ti6Al4V, the rest of the tip is polymer (S1)

## Still guessed

- thicknesses along the axle
- the real cable-slot paths and cable anchor features
- the build orientation and supports (not stated)
- tooth pitch along the jaw
- **Plausible, not from evidence:** the split of the 5 mm tip into two 1.4 mm hub layers, a polymer plate and outer plates
- **Plausible, not from evidence:** the blade thickness and its offset layer (each jaw in its own z layer)
- **Plausible, not from evidence:** the 1.5 mm axle bore and a shallow cable groove (the real jaw has curved cable slots)
- **Plausible, not from evidence:** the blade taper in plan

## Model and FT-1

- Bounding box 12.0 × 5.0 × 4.6 mm, volume 0.1 cm³ (0.4 g in Ti-6Al-4V by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.39 (up axis z, height 4.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.92 (up axis z, height 4.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.7 (up axis z, height 4.6 mm)
- Fine features: none flagged
- Full-size section that fits: the whole jaw pair at full size (about 12 x 5 x 4.6 mm), or four pairs on the D25 sleeve

## Printing it on FT-1

Each jaw is about 12 x 5 x 2.3 mm, so a pair, or a whole plate of them, fits FT-1 at full size (D25 sleeve circle
20.8 mm holds one pair; the T3 plate holds many). The 1 mm teeth and the 0.4 mm-deep cable groove are near FT-1's 0.40 mm
limit, and the 1.5 mm axle bore is above its 0.8 mm hole line, so this tests tooth resolution on a real titanium
electrode. Print the blade standing on its back (teeth up) or flat; Ti-6Al-4V is the real alloy, 316L is the FT-1 stand-in.
