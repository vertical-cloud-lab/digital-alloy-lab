# Titanium intraosseous transcutaneous limb implant (Tomsk Polytechnic / BEST clinic, cat; one limb, mean size): reconstruction

Replaces a cat's paw lost to frostbite: the stem is fixed in the leg bone and carries a transcutaneous post for an external paw, so the cat walks on the implant (S1).

Catalog row `tpu-best-clinic-dymka-cat-titanium-limb-implants` in [`../catalog.md`](../catalog.md). Process metal 3D printing (process not named), material titanium (drawn as Ti-6Al-4V). **Fidelity D**: stated: CT-based titanium implants fused to the bones with a calcium-phosphate coating, carrying an external paw (S1). No dimension was found; stem, flange and post are estimated for a cat.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tpu-best-clinic-dymka-cat-titanium-limb-implants.step`](tpu-best-clinic-dymka-cat-titanium-limb-implants.step), [`tpu-best-clinic-dymka-cat-titanium-limb-implants.stl`](tpu-best-clinic-dymka-cat-titanium-limb-implants.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Cat with 4 frostbitten paws gets new feet made of titanium](https://www.livescience.com/cat-titanium-prosthetic-paws.html) (Live Science (relaying Tomsk Polytechnic University), 2020-01-31) | copyrighted | read in full on 2026-12-18; quotes: 3D-printed prosthetics made from titanium / a coating made of calcium phosphate to help mount the titanium implants that were inserted and fused into her leg bones |
| S2 | [Frostbitten cat gets new lease on life thanks to titanium paws](https://www.foxnews.com/science/frostbitten-cat-gets-new-lease-on-life-thanks-to-titanium-feet) (Fox News, 2020-02-03) | copyrighted | read on 2026-12-18 in the Wayback copy of 2024-04-14: paws printed in titanium, calcium phosphate coating by micro-arc oxidation |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 only gives the concept, so a typical osseointegrated limb implant for a cat is drawn: a 5 mm stem 45 mm long with
   8 shallow ribs, a 16 x 2 mm skin flange with eight 1.5 mm holes, and an 8 x 22 mm post with a 2.5 mm cross-hole.
2. The solid is one revolved profile; the coating is not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `stem_d` | 5 mm | est.: stem diameter, a little under the canal of a cat tibia or radius (about 6-7 mm) | +-1.5 mm |
| `stem_len` | 45 mm | est.: intraosseous stem length | +-15 mm |
| `rib_pitch` | 5 mm | est.: pitch of the anchoring ribs | +-1.5 mm |
| `rib_h` | 0.8 mm | est.: rib height on each side | +-0.3 mm |
| `flange_d` | 16 mm | est.: skin-bone flange diameter | +-4 mm |
| `flange_t` | 2 mm | est.: flange thickness | +-0.5 mm |
| `n_flange_holes` | 8 count | est.: tissue-ingrowth holes in the flange | +-3 |
| `flange_hole` | 1.5 mm | est.: flange hole diameter | +-0.5 mm |
| `post_d` | 8 mm | est.: external post diameter | +-2 mm |
| `post_len` | 22 mm | est.: external post length carrying the paw | +-8 mm |
| `pin_hole` | 2.5 mm | est.: cross-hole for pinning the printed paw to the post | +-0.5 mm |

## What the evidence pins down

- titanium, CT-based, calcium-phosphate coating, stem in the bone with an external paw (S1)

## Still guessed

- every dimension
- **Plausible, not from evidence:** a round ribbed stem (the real stems follow each cat's canal from CT)
- **Plausible, not from evidence:** an 16 mm flange with eight 1.5 mm holes at the skin line
- **Plausible, not from evidence:** a plain post with one cross-pin hole for the printed paw
- **Plausible, not from evidence:** the micro-arc oxidation coating is a surface treatment and is not modeled

## Model and FT-1

- Bounding box 16.0 × 16.0 × 69.0 mm, volume 2.5 cm³ (None g in titanium (drawn as Ti-6Al-4V) by handbook density; 6.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.688x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis y, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.517 (up axis x, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.301 (up axis x, height 16.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole implant at full size

## Printing it on FT-1

About 16 x 16 x 69 mm; it does not fit FT-1 at full size, so print it at 0.69x on the T3 plate, or print the 35 mm post-and-flange end at full size. The 1.5 mm holes are above the 0.8 mm
line. Ti-6Al-4V is the real material class.
