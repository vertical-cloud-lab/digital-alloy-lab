# Norsk Titanium RPD Ti-6Al-4V space demonstrator bracket (ESA GSTP), as machined: reconstruction

Demonstrator part from an ESA General Support Technology Programme contract in which Norsk Titanium worked toward qualifying its Rapid Plasma Deposition (wire-fed plasma-arc DED) titanium process for space: a near-net RPD Ti-6Al-4V preform machined into a bracket-type structural fitting, showing the process's potential for space structures (S1).

Catalog row `esa-rpd-titanium-demonstrators-norsk` in [`../catalog.md`](../catalog.md). Process DED-wire-plasma (RPD), material Ti-6Al-4V. **Fidelity D**: the layout (base flange, windowed front frame, triangular gussets, rear web with round holes, top flange) is read off the one photo in S1, but nothing in it has a known size: the scale comes from reading the flange holes as M6 clearance, so every dimension carries about +-30 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`esa-rpd-titanium-demonstrators-norsk.step`](esa-rpd-titanium-demonstrators-norsk.step), [`esa-rpd-titanium-demonstrators-norsk.stl`](esa-rpd-titanium-demonstrators-norsk.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Direct metal deposition for titanium now feasible for space](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Shaping_the_Future/Direct_metal_deposition_for_titanium_now_feasible_for_space) (ESA (GSTP, with Norsk Titanium), 2022-04-08) | copyrighted, cited only | text: GSTP contract with Norsk Titanium on qualifying RPD titanium for space, demonstrator parts made; article photo of a machined RPD demonstrator bracket (layout and proportions used here) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives no part names or sizes; its photo shows one machined demonstrator bracket.
2. The base-flange holes are read as M6 clearance (6.6 mm), which scales the photo to about 0.47 mm/px and the base
   to about 400 mm; every other dimension is a proportion read off the photo (foreshortened), so all carry +-30 %.
3. The layout (base, windowed frame, gussets, rear web, top flange) follows the photo; hidden faces are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hole_ref` | 6.6 mm | est.: base-flange holes read as M6 clearance; sets the photo scale (about 0.47 mm/px) | +-30 % |
| `base_w` | 400 mm | S1 photo: base flange about 865 px wide at the front edge (scaled from the hole size) | +-30 % |
| `base_d` | 150 mm | S1 photo: base depth about 0.37x its width (scaled, foreshortened) | +-30 % |
| `base_t` | 6 mm | S1 photo (scaled) | +-3 |
| `frame_w` | 230 mm | S1 photo: front frame about 0.57x the base width | +-30 % |
| `frame_h` | 200 mm | S1 photo: frame height about 0.87x its width | +-30 % |
| `web_t` | 5 mm | S1 photo: machined webs (scaled) | +-2 |
| `window1` | 150 mm | S1 photo: upper window about 0.65x the frame width | +-30 % |
| `gusset_d` | 170 mm | S1 photo: side gussets run back about 1.1x the base depth | +-30 % |
| `back_holes` | 4 count | S1 photo: four round lightening holes in the rear web | +-0 |
| `back_hole_d` | 40 mm | S1 photo (scaled) | +-30 % |
| `flange_holes` | 8 count | S1 photo: holes along the base flange (about 8 visible) | +-2 |

## What the evidence pins down

- a machined RPD titanium demonstrator bracket from ESA's GSTP contract with Norsk Titanium, published 2022-04-08 (S1)
- layout: base flange with a row of holes and a central cutout, a front frame with two rounded windows, triangular gussets with triangular cut-outs, a rear web with four round holes (S1 photo)

## Still guessed

- all dimensions
- what the bracket mounts (not stated)
- wall thicknesses and hole sizes
- the deposition preform before machining
- **Plausible, not from evidence:** overall scale (from the assumed hole size)
- **Plausible, not from evidence:** the rear web's lean and the top flange
- **Plausible, not from evidence:** hidden faces

## Model and FT-1

- Bounding box 400.0 × 190.0 × 208.0 mm, volume 922.5 cm³ (4086.6 g in Ti-6Al-4V by handbook density; 2463.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0789x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0579 (up axis y, height 190.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0789 (up axis y, height 190.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0487 (up axis z, height 208.0 mm)
- Fine features: smallest wall 0.394 mm at 0.0789 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.521 mm at 0.0789 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one triangular gusset with its cut-out and a strip of base, 100 mm long and 11 mm thick, lying flat on the T3 plate

## Printing it on FT-1

At about 400 x 230 x 210 mm the bracket is about 0.05x on FT-1. RPD is a wire-plasma DED process with a machined
finish, so the useful FT-1 print is a geometry check of one gusset-and-web corner (5 mm webs, triangular cut-out,
filleted window corner) at full size on the T3 plate.
