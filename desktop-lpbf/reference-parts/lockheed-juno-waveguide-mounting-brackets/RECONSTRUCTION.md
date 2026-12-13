# Juno waveguide bracket (plausible saddle bracket for WR-75, palm size): reconstruction

Mounting bracket that holds a rectangular waveguide to Juno's structure; Juno's printed titanium brackets were among the first flown printed metal parts.

Catalog row `lockheed-juno-waveguide-mounting-brackets` in [`../catalog.md`](../catalog.md). Process EBM in the original; LPBF here, material Ti-6Al-4V (titanium alloy; grade not stated). **Fidelity D**: the only published geometry is 'palm-size', titanium, holds a waveguide (S1, S2); everything drawn is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lockheed-juno-waveguide-mounting-brackets.step`](lockheed-juno-waveguide-mounting-brackets.step), [`lockheed-juno-waveguide-mounting-brackets.stl`](lockheed-juno-waveguide-mounting-brackets.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Juno launches with 3D-printed parts](https://www.digitalengineering247.com/article/juno-launches-with-3d-printed-parts) (Digital Engineering 24/7 (trade press), 2011) | copyrighted, cited only | Juno carries 3D-printed titanium brackets holding waveguides; printed by electron beam melting |
| S2 | [Juno spacecraft page](https://www.lockheedmartin.com/en-us/products/juno.html) (Lockheed Martin, n/a) | copyrighted, cited only | states a dozen printed waveguide brackets in titanium alloy; 'small enough to fit in the palm of your hand' (via search summaries) |
| S3 | [WR-75 rectangular waveguide: inner 19.05 x 9.525 mm, wall about 1.0 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | guide the bracket holds (assumed) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Size from 'palm-size' (80 mm). Guide assumed WR-75 (outer 21.1 x 11.6 mm).
2. Base plate with four M5 holes and lightening pockets, a saddle block with a channel for the guide, clamp lugs
   with M3 holes, two gusset webs. All plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `guide_w` | 21.1 mm | assumed WR-75 outer width (19.05 + 2 x 1.02 wall) | assumed |
| `guide_h` | 11.6 mm | assumed WR-75 outer height (9.525 + 2 x 1.02 wall) | assumed |
| `base_l` | 80 mm | S2 'fits in the palm of your hand' (palm about 85 mm) | +-15 |
| `base_w` | 44 mm | plausible | +-10 |
| `base_t` | 4 mm | plausible | +-1.5 |
| `cradle_l` | 34 mm | plausible length along the waveguide | +-10 |
| `wall` | 2.5 mm | plausible | +-1 |
| `bolt` | 5.5 mm | plausible: clearance for M5 screws on the base | +-1 |
| `clamp_screw` | 3.4 mm | plausible: M3 clearance for the clamp lugs | +-0.5 |

## What the evidence pins down

- titanium alloy, electron-beam-melted, holds a rectangular waveguide, palm size (about 85 mm) (S1, S2)

## Still guessed

- every dimension and the actual shape (the originals were topology-optimized for the printer)
- the alloy grade, mass
- **Plausible, not from evidence:** the whole shape: base 80 x 44 x 4 mm, a saddle for WR-75, clamp lugs, gussets, lightening pockets, holes

## Model and FT-1

- Bounding box 80.0 × 44.0 × 24.1 mm, volume 24.1 cm³ (None g in Ti-6Al-4V (titanium alloy; grade not stated) by handbook density; 64.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.456x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.456 (up axis z, height 24.1 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.411 (up axis z, height 24.1 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.26 (up axis y, height 44.0 mm)
- Fine features: none flagged
- Full-size section that fits: the saddle block and clamp lugs cut at 11 mm height (about 80 x 44 x 11 mm), full size on the T3 plate

## Printing it on FT-1

The bracket is 80 x 44 x 24 mm: it fits the T3 plate in plan (usable 108 x 47 mm) but at 24 mm tall exceeds the 11 mm
builds; the whole part fits the T3 plate at 0.45 scale, or the D40 plate only at 0.4. Full-size option: cut the bracket
at 11 mm height (base, lugs, the lower half of the saddle channel) to test the 2.5 mm walls, the M3 lug holes and the
channel. The original was electron-beam melted (Arcam), whose layer and feature size differ from FT-1's LPBF;
Ti-6Al-4V is not an FT-1 alloy yet, so use AlSi10Mg as a stand-in.
