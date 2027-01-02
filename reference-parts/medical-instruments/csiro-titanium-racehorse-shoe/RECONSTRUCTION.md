# CSIRO 3D-printed titanium racehorse shoe (typical thoroughbred racing plate, representative size): reconstruction

A racing plate: it protects the hoof wall on a racehorse at speed. Titanium's strength-to-weight ratio let CSIRO and a racing stable print four lighter shoes (S2); any weight on the hoof costs the horse speed.

Catalog row `csiro-titanium-racehorse-shoe` in [`../catalog.md`](../catalog.md). Process LPBF (process not named), material Ti-6Al-4V. **Fidelity D**: no dimensions are published (S1-S3 give only that four custom titanium shoes were printed, from hoof scans, to weigh up to half an aluminum shoe). The outline is a typical thoroughbred front racing plate; every number is estimated. The shoes were custom-fit to one horse, so the size here is a mean, not that horse's.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`csiro-titanium-racehorse-shoe.step`](csiro-titanium-racehorse-shoe.step), [`csiro-titanium-racehorse-shoe.stl`](csiro-titanium-racehorse-shoe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printed horseshoe to improve racing performance](https://csiro.au/en/news/All/News/2013/October/3D-printed-horseshoe-to-improve-racing-performance) (CSIRO, 2013-10) | copyrighted, cited only | four custom titanium shoes printed for a racehorse (read through press copies) |
| S2 | [Racing powder: 3D printed titanium horse shoes](https://3dprintingindustry.com/news/racing-powder-3d-printed-titanium-horse-shoes-19147/) (3D Printing Industry, 2013) | copyrighted, cited only | aluminum shoes 'can weigh up to one kilogram'; titanium shoes could take up to half the weight off an aluminum shoe; titanium, 3D printed. No dimensions |
| S3 | [Australian researchers create custom titanium horseshoes](https://thehorse.com/116991/australian-researchers-create-custom-titanium-horseshoes/) (TheHorse.com, 2013) | copyrighted, cited only | custom-fit shoes from a scan of the horse's hooves; four shoes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. No dimensions are published, so the outline is a representative thoroughbred front racing plate: 125 mm long,
   118 mm wide, 12 mm web, 5 mm thick.
2. The web is an elliptical ring (outer minus inner ellipse) trimmed flat at the heels.
3. A 3 mm fuller groove 1.5 mm deep runs along the ground surface, with eight 4 mm nail holes and a 16 mm toe clip.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 125 mm | est.: typical adult thoroughbred front racing plate (about 5 in), no stated size | +-15 % |
| `width` | 118 mm | est.: typical front racing plate width, a little under its length | +-15 % |
| `web_w` | 12 mm | est.: racing plate web is narrow (about 12 mm) to save weight | +-30 % |
| `toe_web` | 14 mm | est.: the toe is a little wider than the quarters | +-30 % |
| `thick` | 5 mm | est.: racing plate thickness, thinner than a training shoe | +-40 % |
| `heel_cut` | 50 mm | est.: branches end 50 mm behind the center (heels about 2/3 of the way back) | +-15 % |
| `fuller_w` | 3 mm | est.: fuller groove width | +-1 mm |
| `fuller_d` | 1.5 mm | est.: fuller depth | +-0.5 mm |
| `nail_hole` | 4 mm | est.: racing nail hole opening | +-1 mm |
| `clip_h` | 9 mm | est.: toe clip height | +-3 mm |
| `clip_w` | 16 mm | est.: toe clip width | +-4 mm |
| `clip_t` | 2 mm | est.: toe clip thickness | +-0.8 mm |

## What the evidence pins down

- a printed titanium horseshoe, one of four custom shoes (S1-S3); weight aim up to half of an aluminum shoe (S2)

## Still guessed

- all dimensions
- the alloy
- whether holes, clips and fullers were printed in
- **Plausible, not from evidence:** the 125 x 118 mm outline, 12 mm web, 5 mm thickness
- **Plausible, not from evidence:** an eight-hole fullered ground surface and a toe clip (racing plate conventions)
- **Plausible, not from evidence:** an elliptical outline; the real shoes follow scans of the horse's hooves
- **Plausible, not from evidence:** Ti-6Al-4V (the alloy is not stated)

## Model and FT-1

- Bounding box 118.0 × 112.5 × 14.0 mm, volume 15.8 cm³ (70.2 g in Ti-6Al-4V by handbook density; 42.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.418x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.418 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.29 (up axis z, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.168 (up axis z, height 14.0 mm)
- Fine features: none flagged
- Full-size section that fits: a quarter of the shoe (toe to one quarter) at full size; the whole shoe is 118 x 112 mm

## Printing it on FT-1

The whole shoe (about 118 x 112 mm) does not fit FT-1 at full size; print a quarter (toe clip and the first four nail
holes, about 60 x 60 mm on the T3 plate) or the whole shoe at 0.4 scale on the D40. The 5 mm web and 3 mm fuller
are well above FT-1's limits, so scaling to 0.4 still leaves 2 mm webs.
