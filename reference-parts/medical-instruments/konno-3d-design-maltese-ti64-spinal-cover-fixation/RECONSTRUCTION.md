# Custom Ti-6Al-4V spinal covers for T6-T7 stabilization in a 2.78 kg Maltese (two pairs of hooked, porous lamina covers with rod blocks; rods and nuts not printed): reconstruction

A screw-free spinal fixation for a toy-breed dog whose malformed T6 and T7 vertebrae were too small for pedicle screws: each vertebra gets a pair of printed titanium covers that hook over its lamina and rib heads, and two pre-bent 3.0 mm rods with nuts join the T6 and T7 covers to hold the realigned spine (S1).

Catalog row `konno-3d-design-maltese-ti64-spinal-cover-fixation` in [`../catalog.md`](../catalog.md). Process metal powder-bed AM (EBM likely, not stated), material Ti-6Al-4V ELI. **Fidelity D**: stated in S1: the 1.5 mm plate, 1 mm pores, 3.0 mm rods, the T6 and T7 lengths that set each cover's length, and the 4.9 mm implant-to-canal-floor distance that sets the underside. The layout (a cover per side over the lamina and rib heads, hooks on the edges, a post and rod block) is from S1's text and Fig. 2, and the rod spacing, rod height and block size are scaled from Fig. 2 by the rod diameter (+-20-25 %). The arch shape, hook size, pore layout and the canal height are estimated, so most of the outline is plausible rather than measured: grade D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`konno-3d-design-maltese-ti64-spinal-cover-fixation.step`](konno-3d-design-maltese-ti64-spinal-cover-fixation.step), [`konno-3d-design-maltese-ti64-spinal-cover-fixation.stl`](konno-3d-design-maltese-ti64-spinal-cover-fixation.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Case report: spinal stabilization surgery using a novel custom-made titanium fixation system for the spinal instability caused by vertebral malformation in a dog (Front Vet Sci 8:755572)](https://doi.org/10.3389/fvets.2021.755572) (Kimura S, Nakata K, Nakano Y, Nozue Y, Konno N, Sugawara T, 2021-11-10) | CC BY 4.0 (cited only; no figure reproduced) | text: covers 'designed to cover the surface of the lamina and the heads of the ribs', hooks on the cranial or caudal edge of the lamina and the rib heads, a pair per vertebra pinching the dorsal lamina, 1.5 mm Ti-6Al-4V (grade 23, Arcam powder) plate with 1 mm pores, 3.0 mm rods between the covers' rod holes locked by titanium nuts; T6 7.3 x 6.4 x 8.4 mm and T7 7.4 x 6.1 x 9.4 mm (h x w x l); implant 4.9 mm above the canal floor after surgery. Fig. 2B-D (CAD renders of covers, rods and nuts): the layout scaled below |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the covers' 1.5 mm plate, 1 mm pores and the 3.0 mm rods, the vertebrae (T6 8.4 mm and T7 9.4 mm
   long), and that the implant sat 4.9 mm above the canal floor after surgery. Each cover is drawn as a 1.5 mm band
   on an elliptical arch over the lamina and down to the rib heads, as long as 0.8 of its vertebra (est.).
2. The arch's underside at the midline sits 4.9 mm above an estimated canal floor (canal about 4 mm tall); its half
   width at the rib heads (9 mm) and the rod spacing (12 mm), rod height and block size are scaled from S1 Fig. 2B
   and 2D using the 3.0 mm rod as the scale.
3. Hook lips (1.5 mm deep, 1 mm thick) are added at the cranial and caudal edges over the lamina and at the rib
   heads; a post carries a square block with a 3.2 mm rod hole along the spine; two rows of 1 mm pores pass through
   each arm along the local normal.
4. The right cover mirrors the left; the T6 and T7 pairs sit one vertebra apart with a 1 mm disc. Rods and nuts
   (bought or machined, not printed) are left out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_t` | 1.5 mm | S1 text (stated): 'a 1.5 mm-thick titanium plate' | exact |
| `pore_dia` | 1 mm | S1 text (stated): '1-mm pores for bone invasion' | exact |
| `rod_dia` | 3 mm | S1 text (stated): rods 'with a diameter of 3.0 mm' | exact |
| `rod_hole_dia` | 3.2 mm | est.: 3.0 mm rod (stated) plus 0.2 mm clearance; the rods are locked by nuts on each side, so the hole is plain | +-0.1 mm |
| `T6_len` | 8.4 mm | S1 text (stated): T6 length 8.4 mm | exact |
| `T7_len` | 9.4 mm | S1 text (stated): T7 length 9.4 mm | exact |
| `disc_gap` | 1 mm | est.: T6-T7 disc space in a 2.8 kg dog | +-0.5 mm |
| `lamina_frac` | 0.8 - | est.: the cover (lamina) runs over 0.8 of the vertebra's length, the rest being the interarcuate spaces | +-0.1 |
| `canal_floor_to_cover` | 4.9 mm | S1 text (stated): implant 4.9 mm above the canal floor at caudal T6 after surgery; sets the cover's underside at the midline | +-0.3 mm |
| `canal_half_h` | 2 mm | est.: canal of a 2.8 kg dog about 4 mm tall; places the arch center | +-0.7 mm |
| `arch_half_w` | 9 mm | S1 fig. 2D, the covers span about 7 rod diameters across (scaled from the stated 3 mm rod); mid-surface half width at the rib heads | +-25 % |
| `arch_a0` | 80 deg | est.: medial edge of each cover left just lateral to the spinous-process base (S1: the pair encloses the spinous process) | +-5 deg |
| `arch_a1` | -30 deg | S1 text: the covers reach down to the rib heads; the angle is est. | +-10 deg |
| `hook_depth` | 1.5 mm | est.: hook lip reaching 1.5 mm over the lamina edge and rib head (S1 states hooks, no size) | +-0.5 mm |
| `hook_t` | 1 mm | est.: hook lip thickness along the spine | +-0.3 mm |
| `rod_y` | 6 mm | S1 fig. 2D, rods about 4 rod diameters apart, so 12 mm center to center (scaled from the 3.0 mm rod; the rib pitch gives 11 mm) | +-20 % |
| `rod_z` | 8.5 mm | S1 fig. 2B, rod axis about 1.5 rod diameters above the cover's top surface, measured from the arch center | +-25 % |
| `block_len` | 3.5 mm | S1 fig. 2D, the rod block between the two nuts is about 1.2 rod diameters long | +-25 % |
| `block_w` | 6 mm | S1 fig. 2B/D, block about 2 rod diameters across (1.4 mm wall around the hole) | +-25 % |
| `post_w` | 3 mm | S1 fig. 2B, the post joining block and arm is about one rod diameter thick | +-30 % |

## What the evidence pins down

- four printed covers, a left and right one per vertebra, each 1.5 mm thick with 1 mm pores, carrying a block with a hole for a 3.0 mm rod; the rods join the T6 and T7 covers on each side and nuts on both sides of each block lock them (S1 text, Fig. 2)
- cover lengths from the stated 8.4 and 9.4 mm vertebrae; about 20 mm across and 13 mm tall per pair

## Still guessed

- the true outline, the hook count and shape, and where the covers meet the rib heads
- the printer and process (Arcam powder suggests EBM; S1 does not say)
- whether the rod holes are threaded
- **Plausible, not from evidence:** the elliptical arch standing in for the patient's lamina and rib-head surface (the real covers were fitted to the CT surface of the malformed vertebrae)
- **Plausible, not from evidence:** the pore layout (two rows of five 1 mm pores per cover; Fig. 2D shows a scatter of pores, count not stated)
- **Plausible, not from evidence:** hook lips 1.5 mm deep and 1 mm thick on the cranial and caudal edges
- **Plausible, not from evidence:** a square post and rod block

## Model and FT-1

- Bounding box 17.0 × 19.5 × 13.7 mm, volume 1.0 cm³ (4.3 g in Ti-6Al-4V ELI by handbook density; 2.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.803 (up axis z, height 13.7 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.09 (up axis z, height 13.7 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.881 (up axis x, height 17.02 mm)
- Fine features: none flagged
- Full-size section that fits: the whole set at full size: four covers, each pair about 20 x 7.5 x 13 mm, on the D40 plate

## Printing it on FT-1

Each pair of covers is about 20 mm across, 7-8 mm long and 13 mm tall, so the whole set of four fits FT-1 at full
size on the D40 plate (15 mm build height) or, lying on the rod blocks' sides, on the T3 plate. Print each cover
standing on its rod block's flat face or with the arch's open side down and supports under the hooks. The 1.5 mm
plate is well above FT-1's limits, and the 1 mm pores sit just above the 0.8 mm hole line, so clearing powder from
them is a fair test. Ti-6Al-4V is the real alloy; 316L or 17-4PH stand in until titanium powder is run.
