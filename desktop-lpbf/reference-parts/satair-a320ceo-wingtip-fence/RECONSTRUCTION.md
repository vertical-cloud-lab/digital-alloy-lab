# A320ceo wingtip fence tip, titanium AM spare (Satair; forked wedge, size estimated): reconstruction

The pointed tip piece of the A320ceo's wingtip fence, one each at the upper and lower ends of the left and right fences. The original was a casting that the supplier could no longer deliver; Satair and Airbus re-certified it as a titanium AM part in five weeks and supply it with an EASA Form 1, printing a shipset of four in one 26-hour build at Airbus Filton (S1). The fence's structure seats in the fork and its skins lap onto the recessed strip.

Catalog row `satair-a320ceo-wingtip-fence` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: the shape comes from Satair's press photo of the printed part (S2): a forked wedge, the fence's tip piece, not the whole fence as the first version assumed. No dimension or scale object is published, so the 220 mm length is an estimate bounded by S1's four parts per 26-hour build (+-40 %); the planform proportions are read from S2 (+-10 %), the thickness and lap depth are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`satair-a320ceo-wingtip-fence.step`](satair-a320ceo-wingtip-fence.step), [`satair-a320ceo-wingtip-fence.stl`](satair-a320ceo-wingtip-fence.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Satair provided metal printed flying spare part](https://aircraft.airbus.com/en/newsroom/press-releases/2020-10-satair-provided-metal-printed-flying-spare-part) (Airbus / Satair, 2020-10-27) | copyrighted, cited only | stated facts: a cast A320ceo wingtip fence part no longer procurable, re-certified in titanium AM within five weeks; four versions (starboard, port, upper, lower); four parts (one shipset) printed together in a 26-hour build at Airbus Filton; EASA Form 1 |
| S2 | [The first certified metal printed flying spare part for A320ceo by Satair (press photo, image via Airbus)](https://3dprintingindustry.com/app/uploads/2020/10/Satair-First-3D-Printed-Metal-Spare-Part-1536x1024.jpg) (Satair / Airbus (reproduced by 3D Printing Industry), 2020-10) | copyrighted, cited only (copy in the private vendor cache, not committed) | the part's shape: a flat wedge with a pointed end, forked at the wide end by a slot with as-built walls, a recessed lap strip along one edge and a stepped (thinned) end on the upper prong; no scale object |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2, Satair's press photo, shows the printed part nearly face-on: a flat wedge with a pointed end, forked at the
   wide end by a slot whose walls are left as built, with a recessed lap strip along the long edge and a thinned end
   on the upper prong. It is the tip piece of the fence, not the whole fence.
2. The planform outline is read off the photo (18 points) and used as a plan view; the overall length is 879 px.
3. No scale object is in the photo and no size is published. The length is set to 220 mm: S1's four parts per 26-hour
   build allows roughly 100-300 mm of build height at common titanium layer times (+-40 %).
4. The thickness (0.06 of the length), the 2 mm lap recess and the through slot are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 220 mm | est.: four parts (a full shipset) fit one 26-hour titanium LPBF build (S1); 26 h at 30-60 um layers and 10-40 s a layer allows about 100-300 mm of build height — sets the scale: 879 px in S2, so 0.25 mm/px | +-40 % |
| `thickness` | 13.2 mm | S2, the upper prong's edge face about 45 px wide, about 0.05-0.06 of the length | +-40 % |
| `lap_depth` | 2 mm | est.: recess for a fence skin of about 2 mm along the lap strip (S2 shows the step, not its depth) | +-1 mm |
| `lap_width` | 13.75 mm | S2, lap strip about 55 px wide along the long edge | +-40 % |
| `slot_w` | 26.4 mm | S2, slot about 105-130 px wide between the prongs | +-40 % |
| `slot_len` | 99 mm | S2, slot apex about 0.45 of the length from the base | +-40 % |

## What the evidence pins down

- the topology: a flat titanium wedge with a pointed end, forked at the wide end by a slot, with a recessed lap strip along the long edge and a stepped end on one prong (S2)
- the part is the tip piece of each of the four fences (upper and lower, left and right), small enough that a shipset of four prints in one 26-hour build (S1)

## Still guessed

- the absolute size (no scale in S2)
- thickness, the slot's depth and floor, fastener holes and how the fence structure seats in the fork
- Ti-6Al-4V (S1 says titanium)
- **Plausible, not from evidence:** the slot running through the full thickness (S2 shows as-built walls inside it; its floor is not visible)
- **Plausible, not from evidence:** a flat (untwisted, uncambered) wedge of constant thickness
- **Plausible, not from evidence:** the 2 mm lap recess depth

## Model and FT-1

- Bounding box 197.7 × 158.9 × 13.2 mm, volume 139.5 cm³ (617.9 g in Ti-6Al-4V by handbook density; 372.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.451x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.451 (up axis z, height 13.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.152 (up axis z, height 13.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0944 (up axis y, height 158.93 mm)
- Fine features: none flagged
- Full-size section that fits: the pointed tip, the first 100 mm of the wedge with the lap strip, laid flat on T3 at full size (13 mm thick: 11 mm builds need a 0.85x scale or a face-down slice)

## Printing it on FT-1

At an estimated 200 x 160 x 13 mm the tip piece is larger than FT-1's beds; laid flat it needs about 0.25x on T3. A
full-size section of the pointed end (about 100 x 45 mm of wedge with the recessed lap strip, cut to 11 mm thick)
fits T3 and tests the sharp tip and the lap step. Titanium is the real material; AlSi10Mg is a shape check only.
