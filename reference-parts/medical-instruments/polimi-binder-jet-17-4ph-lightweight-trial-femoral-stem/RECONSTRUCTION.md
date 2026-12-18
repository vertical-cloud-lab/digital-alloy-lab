# Lightweight hollow trial femoral stem, 18 mm size, shorter of the two printed (binder-jet 17-4PH, Politecnico di Milano study): reconstruction

A femoral trial (sizing) stem in a hip instrument set: the surgeon seats it in the broached canal to pick the stem size. It carries no load, so the study hollowed it to save weight, with ribs to keep it from sagging in the sintering furnace and openings in the tip to let the loose powder out.

Catalog row `polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem` in [`../catalog.md`](../catalog.md). Process binder jet, material 17-4PH. **Fidelity C**: S1 states the 18 mm diameter, the 2 mm wall, the three ribs and the three tip openings; the length (52.5 mm for the shorter stem), the ogive tip, the openings and the forked proximal block are scaled from S1's close-up photo (fig. 15a) using that 18 mm diameter, and the rib layout comes from the fig. 5a cross-section. The fork's depth and the window's exact shape are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.step`](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.step), [`polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.stl`](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Manufacturing of surgical instruments by Binder Jetting 3D printing: a feasibility study (Prog Addit Manuf)](https://doi.org/10.1007/s40964-025-01259-2) (Candidori S, Cocchi L, Mariani M, Bestetti M, Vigano R, Graziosi S, Lecis N (Politecnico di Milano; parts printed by Aidro on a Desktop Metal Shop System), 2025) | copyrighted, cited only (read through the lab's browser rig) | sec. 3.3.2: 18 mm diameter of a 13-24 mm range, body hollowed to 2 mm, three internal ribs, three openings in the distal tip, about 43 % lighter (longest sample), printed horizontally; fig. 5a: original and lightweight design renders with the cross-section (three ribs meeting on the axis); fig. 15a: photos of the two printed stems and a close-up of the shorter one from above |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's text gives the 18 mm diameter, the 2 mm wall, three internal ribs, three openings in the rounded tip and a
   proximal interface; fig. 5a's cross-section shows the three ribs meeting on the axis.
2. S1 fig. 15a has a close-up of the shorter printed stem from above. Its body is 360 px across, the stated 18 mm, so
   the photo is 20.0 px/mm: the stem is 1050 px (52.5 mm) long, the ogive tip 12.7 mm, each opening about 11.5 x 4 mm,
   and the proximal block 13 mm across from 37.8 mm, with a 3.2 mm transverse window and a 4.5 mm fork channel.
3. The tip is a tangent ogive down to a 4 mm flat; the body is hollowed to 2 mm; the ribs run from the tip cavity to
   the proximal cap; the openings are cut between the ribs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 18 mm | S1 sec. 3.3.2 (stated): size 18 mm, one of 13-24 mm | +-0.1 mm |
| `wall` | 2 mm | S1 sec. 3.3.2 (stated): body hollowed to a thickness of 2 mm | design |
| `rib_n` | 3 count | S1 sec. 3.3.2 (stated): three internal ribs; fig. 5a cross-section: they meet on the axis | exact |
| `rib_t` | 1.6 mm | S1 fig. 5a cross-section, scaled from the 18 mm ring | +-0.4 mm |
| `length` | 52.5 mm | S1 fig. 15a close-up, scaled: 1050 px apex to proximal end at 20.0 px/mm (shorter sample) | +-2 mm |
| `long_length` | 74 mm | S1 fig. 15a photo of both stems: the longer is about 1.41 times the shorter (est.) | +-7 mm |
| `tip_len` | 12.7 mm | S1 fig. 15a, scaled: ogive tip 255 px from the apex to the cylinder | +-1 mm |
| `tip_flat` | 4 mm | S1 fig. 5a and 15a: small flat at the apex, about 4 mm across | +-1 mm |
| `open_len` | 11.5 mm | S1 fig. 15a, scaled: each opening about 230 px long along the tip | +-1.5 mm |
| `open_w` | 4 mm | S1 fig. 15a, scaled: openings about 80 px wide | +-1 mm |
| `prox_start` | 37.8 mm | S1 fig. 15a, scaled: the proximal interface begins 755 px from the apex | +-1 mm |
| `prox_w` | 13 mm | S1 fig. 15a, scaled: proximal block 260 px across (narrower than the body) | +-1 mm |
| `window` | 3.2 mm | S1 fig. 15a, scaled: transverse window 64 px long (and 8 mm across, 160 px) | +-0.5 mm |
| `channel_w` | 4.5 mm | S1 fig. 15a, scaled: the fork's channel 90 px wide between two prongs | +-0.7 mm |

## What the evidence pins down

- 18 mm OD, 2 mm wall, three ribs meeting on the axis, three tip openings (S1)
- the shorter printed stem is about 52.5 mm long with a 12.7 mm ogive tip (S1 fig. 15a, scaled)
- the longer printed stem is about 74 mm (fig. 15a, ratio of the two)

## Still guessed

- the longer stem (not drawn)
- fork depth and window shape
- the separate Live Sinter supports
- **Plausible, not from evidence:** the fork and window depth through the block
- **Plausible, not from evidence:** a 13 mm square proximal block with 1.5 mm rounded edges
- **Plausible, not from evidence:** slot-shaped openings 60 deg off each rib
- **Plausible, not from evidence:** the tip wall as thick as the body wall

## Model and FT-1

- Bounding box 52.5 × 18.0 × 18.0 mm, volume 5.6 cm³ (44.0 g in 17-4PH by handbook density; 15.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.671x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis z, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.671 (up axis z, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.39 (up axis z, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: the distal 14 mm (tip, openings and ribs) standing on its cut face on the D25 sleeve

## Printing it on FT-1

The stem is 18 mm across, more than the T3 plate's 11 mm build height and the D40 plate's 15 mm, so it cannot print
whole on FT-1 in any direction. Print the distal 14 mm standing on its cut face on the D25 sleeve (the 18 mm circle fits
its 20.8 mm): the ogive tip, the three openings and the rib junction, which are what the study's sintering supports and
powder removal were about. The 2 mm wall, 1.6 mm ribs and 4 mm openings are well above FT-1's limits. 17-4PH is one
of FT-1's steels; the original was binder jetted and sintered.
