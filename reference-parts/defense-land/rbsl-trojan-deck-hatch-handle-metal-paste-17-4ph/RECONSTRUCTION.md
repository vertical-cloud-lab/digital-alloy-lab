# Trojan armored engineer vehicle deck hatch handle (locking lever), printed by Metal Paste Deposition in 17-4PH stainless steel: reconstruction

Handle that opens and locks a deck hatch on the British Army's Trojan armored engineer vehicle (Challenger 2 based): it turns on a pivot stud, its long arm's end block bears beside a stop block on the deck, and its short arm is the grip. Rheinmetall BAE Systems Land printed it in 17-4PH by Metal Paste Deposition, part of its printed-spares work for British Army vehicles (S1, S2).

Catalog row `rbsl-trojan-deck-hatch-handle-metal-paste-17-4ph` in [`../catalog.md`](../catalog.md). Process Metal Paste Deposition (Rapidia paste extrusion, then sintering), painted, material 17-4PH. **Fidelity D**: the shape is read from the one public photo (S1: the handle fitted on a vehicle deck, oblique), but nothing of known size is in the frame. The scale (about 0.11 mm/px, +-30 %) comes from the lanyard cable and its crimped ferrule, whose sizes are assumed, so every length is an estimate: the photo fixes proportions, not size. No dimension is published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rbsl-trojan-deck-hatch-handle-metal-paste-17-4ph.step`](rbsl-trojan-deck-hatch-handle-metal-paste-17-4ph.step), [`rbsl-trojan-deck-hatch-handle-metal-paste-17-4ph.stl`](rbsl-trojan-deck-hatch-handle-metal-paste-17-4ph.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Huge opportunities but no hype (fonmag, Formnext magazine)](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/huge-opportunities-but-no-hype.html) (Mesago Messe Frankfurt (Formnext); images from Rheinmetall BAE Systems Land, 2026-09-09) | copyrighted, cited only (photo kept out of the repo) | photo 'Trojan deck hatch handle manufactured using Metal Paste Deposition in 17-4PH Stainless Steel. Image: RBSL' (Media-06.jpg, 1900 x 1069 px): the orange-painted lever fitted over a pivot with a round cap and three washers on top, a lanyard cable with a crimped ferrule under the hub and a steel stop block beside the long arm's end; the shape, proportions and the assumed scale are read from it |
| S2 | [3D printing bolsters tank production amid new UK investments](https://3dprintingindustry.com/news/3d-printing-bolsters-tank-production-amid-new-uk-investments-235670/) (3D Printing Industry, 2025-01-15) | copyrighted, cited only | context: RBSL's printed spares fitted to Panther, Warrior, Challenger 2 and Titan vehicles; RBSL leads their design, testing and qualification (no geometry) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 is the only image: the lever fitted on the deck, seen from the front and about 30 deg above (the round cap's
   top reads as an ellipse 0.50 as tall as wide), turned about 22 deg so the long arm's end comes toward the camera.
2. Read from it: a round hub flush with the arms' tops and standing about 22 mm below the long arm; a flat long arm
   with a raised end block over its outer 68 mm; a short arm that thins from about 22 to 10 mm toward a flattened
   tip whose top tilts up toward the back.
3. Scale: about 0.11 mm/px from the lanyard (30 px, taken as a 3 mm coated wire rope) and its crimped ferrule
   (75 px, taken as 8 mm); the washers then read about 2.5 mm thick each. Plan lengths are divided by cos 22 deg,
   plan widths by sin 30 x cos 22 deg and heights by cos 30 deg. The lever comes out about 200 mm long with a
   54 mm hub, close to the catalog's earlier estimate (about 200 mm, 60 mm hub).
4. Built as a hub cylinder, a bar with a block for the long arm, and a ruled loft for the short arm, twisted
   12 deg at the tip; the tip's top is trimmed flat 2 mm above the hub's top plane.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 0.11 mm/px | S1: lanyard about 30 px thick (3 mm coated wire rope, est.) and its crimped ferrule about 75 px across (8 mm, est.); the washers then read about 2.5 mm thick each — sets every length below | +-30 % |
| `hub_od` | 54 mm | S1: hub 490 px across at 0.11 mm/px | +-30 % |
| `hub_h` | 33 mm | S1: hub's front silhouette 260 px tall, over cos 30 deg — the hub stands about 22 mm below the long arm's underside; the arms are flush with its top | +-35 % |
| `bore` | 30 mm | est.: pivot bore under the round cap (cap about 51 mm across in S1); not visible | +-30 % |
| `long_arm` | 113 mm | S1: 950 px from the hub's center to the long arm's end, over cos 22 deg | +-30 % |
| `arm_w` | 44 mm | S1: the long arm's top face reads 185 px deep, over sin 30 x cos 22 deg | +-35 % |
| `arm_t` | 11 mm | S1: the long arm's front face reads about 88 px tall below the end block, over cos 30 deg | +-35 % |
| `block_x0` | 45 mm | S1: the end block's inner face sits about 410 px out from the hub's center | +-30 % |
| `block_h` | 13 mm | S1: the end block's front face reads about 100 px tall above the arm's, over cos 30 deg; flush with the arm's front, back and end faces | +-35 % |
| `short_arm` | 86 mm | S1: 725 px from the hub's center to the short arm's tip, over cos 22 deg | +-30 % |
| `short_w_root` | 40 mm | S1: the short arm is a little narrower than the long arm at the hub | +-35 % |
| `short_w_tip` | 32 mm | S1: it tapers toward the tip | +-35 % |
| `short_t_root` | 22 mm | S1: the short arm's front face reads about 195 px tall at the hub, over cos 30 deg | +-35 % |
| `short_t_tip` | 10 mm | S1: about 90 px tall at the tip, over cos 30 deg | +-35 % |
| `tip_twist` | 12 deg | S1: the tip's flattened top face is tilted up toward the back (read by eye) | +-8 deg |
| `root_dip` | 0.5 mm | S1: the short arm's top dips a little below the hub's top beside it (read by eye; also keeps the twisted top face off the hub's top plane so the two fuse) | +-2 mm |
| `tip_top` | -1 mm | S1: the tip's top, on its center line, sits about level with the hub's top (read by eye) — relative to the hub's top | +-3 mm |
| `tip_trim` | 2 mm | S1: the tip's top face is flat; the twisted section is trimmed 2 mm above the hub's top (read by eye) — relative to the hub's top | +-3 mm |
| `edge_r` | 3 mm | est.: rounded vertical corners at the arm ends, as printed and painted | +-2 mm |

## What the evidence pins down

- a one-piece lever on a vertical pivot: a round hub under a round cap and three washers, a long flat arm with a raised end block that is flush with the arm's front, back and end faces, and a shorter arm that thins toward a flattened, upturned tip (S1)
- the long arm's end rests beside a steel stop block on the deck, and a lanyard loops under the hub (S1)
- 17-4PH stainless steel by Metal Paste Deposition, the first UK use of Rapidia's process (S1)

## Still guessed

- absolute size (the scale is from assumed cable and ferrule sizes)
- the bore and any key, flat or spring seat inside the hub
- the arm sections away from the photographed faces
- whether the lever is bent in plan
- **Plausible, not from evidence:** the bore (hidden under the cap and washers) and its size
- **Plausible, not from evidence:** the hub's underside and how far it stands below the arms (only its front is visible)
- **Plausible, not from evidence:** the short arm's twist and its sections, lofted between two rectangles
- **Plausible, not from evidence:** a straight lever (both arms on one line), read from the edge slopes
- **Plausible, not from evidence:** the end rounds

## Model and FT-1

- Bounding box 199.0 × 54.0 × 46.0 mm, volume 167.3 cm³ (1305.2 g in 17-4PH by handbook density; 446.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.239x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.239 (up axis z, height 46.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.178 (up axis y, height 53.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis y, height 53.99 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab of the hub and long arm, 108 x 47 x 11 mm (x -27.5 to 80.5, z 22 to 33 mm: the arm's full thickness, the bore and the hub-to-arm junction, the hub's sides clipped), flat on T3

## Printing it on FT-1

At about 199 x 54 x 46 mm (the hub 33 mm tall, the end block 13 mm above the arm) the lever fits FT-1 whole only at
about 0.24x, limited by the T3 plate's 11 mm build height. The useful full-size piece is an 11 mm slab through the hub
and the long arm, 108 x 47 x 11 mm (x -27.5 to 80.5 mm, z 22 to 33 mm): the arm's whole 11 mm thickness, the 30 mm
bore and the hub-to-arm junction, where a lever like this is loaded hardest, with the hub's sides clipped to the
plate's usable width. The real part is paste-extruded and sintered 17-4PH; an LPBF copy in 17-4PH tests the geometry,
not the process.
