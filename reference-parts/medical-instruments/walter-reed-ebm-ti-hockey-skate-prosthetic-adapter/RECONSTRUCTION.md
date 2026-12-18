# EBM titanium hockey-skate prosthetic adapter (Walter Reed; foot cradle, four posts, blade-mount plate; assembly): reconstruction

A custom attachment that lets a bilateral below-knee amputee skate: it replaces the foam prosthetic foot's contact with a rigid cradle that mates with the skate's blade holder, so the skater gets control and energy transfer and feels the skate through the prosthesis. Walter Reed designed it from a CT scan of the blade mount and printed it in EBM titanium.

Catalog row `walter-reed-ebm-ti-hockey-skate-prosthetic-adapter` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: S1's fig. 3 shows a three-part titanium assembly (articulating surfaces, connecting posts, parts fitted to the skate blade mount) but the paper gives no dimensions, and the CT-derived freeform surfaces are patient-specific. Every size here is an estimate for an adult foot and a typical hockey blade holder.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`walter-reed-ebm-ti-hockey-skate-prosthetic-adapter.step`](walter-reed-ebm-ti-hockey-skate-prosthetic-adapter.step), [`walter-reed-ebm-ti-hockey-skate-prosthetic-adapter.stl`](walter-reed-ebm-ti-hockey-skate-prosthetic-adapter.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Using computed tomography and 3D printing to construct custom prosthetics attachments and devices (3D Print Med 3:15)](https://doi.org/10.1186/s41205-017-0016-1) (Liacouras P, et al., Walter Reed National Military Medical Center, 2017) | CC BY 4.0 (cited only; no figure reproduced) | Example 2 and fig. 3: the skate's blade mount was CT scanned (0.625 mm slices); CAD freeform articulating surfaces were aligned with it, posts added between the parts; a three-part assembly made from titanium alloy on an electron beam melting machine; used for bilateral below-knee amputee skating and stand-up hockey. No numeric dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the concept (CT of the blade mount, freeform articulating surfaces, posts between the parts, three-part
   titanium assembly) and no dimensions.
2. A 120 x 32 x 4 mm mount plate with four 5 mm bolt holes, four 9 mm posts 30 mm tall, and a 110 x 70 mm cradle with a
   180 mm radius dish stand in for the three parts.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `foot_l` | 110 mm | est.: length of the foam-foot cradle (an adult prosthetic foot is 230-270 mm; the cradle covers the forefoot / arch only) | +-30 % |
| `foot_w` | 70 mm | est.: cradle width at the ball of the foot | +-25 % |
| `plate_t` | 4 mm | est.: EBM titanium plate thickness for a skating load | +-1.5 mm |
| `post_d` | 9 mm | est.: connecting post diameter ('posts' in S1) | +-3 mm |
| `post_h` | 30 mm | est.: gap between cradle and blade-mount plate | +-15 mm |
| `mount_l` | 120 mm | est.: blade-mount interface plate length, spanning the skate holder's two attachment points | +-25 % |
| `mount_w` | 32 mm | est.: interface plate width, about a skate blade holder's width | +-25 % |
| `bolt_d` | 5 mm | est.: M5 holder bolt holes (a typical skate-holder fastener is 5 mm or 1/4 in) | +-1 mm |
| `dish_r` | 180 mm | est.: radius of the cradle's freeform (here a spherical) articulating surface | +-50 % |

## What the evidence pins down

- a three-part Ti assembly with freeform articulating surfaces joined by posts, aligned to a CT scan of the skate's blade mount, built on an EBM machine (S1)

## Still guessed

- all dimensions
- the actual freeform surfaces (patient-specific)
- how the posts attach
- the titanium grade (S1: 'titanium alloy')
- **Plausible, not from evidence:** spherical dish instead of the freeform articulating surface
- **Plausible, not from evidence:** four vertical posts
- **Plausible, not from evidence:** a flat rectangular mount plate with four bolt holes
- **Plausible, not from evidence:** the three-part split (cradle / posts / plate)
- **Plausible, not from evidence:** all sizes

## Model and FT-1

- Bounding box 120.0 × 70.0 × 42.0 mm, volume 73.0 cm³ (323.4 g in Ti-6Al-4V by handbook density; 194.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.293x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.262 (up axis z, height 42.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.293 (up axis z, height 42.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.17 (up axis z, height 42.0 mm)
- Fine features: none flagged
- Full-size section that fits: the cradle and posts on a 47 mm wide cut of the mount plate, 38 mm tall: or the mount plate alone at full size on T3

## Printing it on FT-1

At about 120 x 70 x 42 mm it exceeds FT-1's beds in height. Print the mount plate (120 x 32 x 4 mm) flat on the T3 plate
at full size, or the cradle (110 x 70 x 8 mm) flat, as separate pieces as in S1. All feature sizes are far above FT-1's
0.4 mm line. Ti-6Al-4V EBM is the real route; FT-1 stand-ins are 316L or 17-4PH.
