# Juno waveguide bracket (plausible saddle bracket for X-band WR-112, palm size): reconstruction

Mounting bracket that holds a rectangular waveguide to Juno's structure; Juno's printed titanium brackets were among the first flown printed metal parts.

Catalog row `lockheed-juno-waveguide-mounting-brackets` in [`../catalog.md`](../catalog.md). Process EBM in the original; LPBF here, material Ti-6Al-4V (titanium alloy; grade not stated). **Fidelity D**: published: 'palm-size', titanium, eight brackets that attach the waveguide (S2, S3); the waveguide plumbing is X band (S4), so the saddle is sized for the standard WR-112 guide (S5). The bracket's own shape is not published, so everything else is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lockheed-juno-waveguide-mounting-brackets.step`](lockheed-juno-waveguide-mounting-brackets.step), [`lockheed-juno-waveguide-mounting-brackets.stl`](lockheed-juno-waveguide-mounting-brackets.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S2 | [Juno launches with 3D-printed parts](https://www.digitalengineering247.com/article/juno-launches-with-3d-printed-parts) (Digital Engineering 24/7 (trade press), 2011) | copyrighted, cited only | Lockheed Martin quoted: 'a set of eight titanium waveguide brackets' used 'to attach the waveguide'; flown 1.7 billion miles; the article does not name the process |
| S3 | [Juno spacecraft page](https://www.lockheedmartin.com/en-us/products/juno.html) (Lockheed Martin, n/a) | copyrighted, cited only | states a dozen printed waveguide brackets in titanium alloy; 'small enough to fit in the palm of your hand' (via search summaries) |
| S4 | [Juno host catalog: telecommunications subsystem](https://pds.nasa.gov/data/pds3/releases/latest/2024/202402-juno/zzold/HOST.CAT) (NASA Planetary Data System, 2024) | US-gov public domain | X-band uplink and downlink (Ka-band carrier only) through a 2.5 m HGA and other antennas; two 25 W X-band TWTAs, five waveguide transfer switches and two X-band diplexers: the waveguide plumbing is X band |
| S5 | [WR-112 rectangular waveguide (7.05-10 GHz): inner 28.50 x 12.62 mm, wall 1.63 mm (0.064 in)](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard (EIA WR-112 / WG15), n/a) | standard dimensions (cited only) | guide the bracket holds (assumed from the band, S4) |
| S6 | [Juno's 3D printed parts survive trip to Jupiter](https://www.fabbaloo.com/2016/07/junos-3d-printed-parts-survive-trip-to-jupiter) (Fabbaloo, 2016-07) | copyrighted, cited only | the brackets were made on an Arcam electron beam melting machine (search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Size from 'palm-size' (80 mm). Juno's waveguide plumbing is X band (S4), so the guide is taken as WR-112
   (outer 31.75 x 15.88 mm), the standard size for 7.2/8.4 GHz (S5).
2. Base plate with four M5 holes and lightening pockets, a saddle block with a channel for the guide, clamp lugs
   with M3 holes, two gusset webs. All plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `guide_w` | 31.75 mm | WR-112 outer width (28.50 + 2 x 1.63 wall), assumed from Juno's X-band telecom (S5, S4) | assumed |
| `guide_h` | 15.88 mm | WR-112 outer height (12.62 + 2 x 1.63 wall) (S5, S4) | assumed |
| `base_l` | 80 mm | S3 'fits in the palm of your hand' (palm about 85 mm) | +-15 |
| `base_w` | 52 mm | plausible: saddle for WR-112 plus 8 mm each side | +-10 |
| `base_t` | 4 mm | plausible | +-1.5 |
| `cradle_l` | 34 mm | plausible length along the waveguide | +-10 |
| `wall` | 2.5 mm | plausible | +-1 |
| `bolt` | 5.5 mm | plausible: clearance for M5 screws on the base | +-1 |
| `clamp_screw` | 3.4 mm | plausible: M3 clearance for the clamp lugs | +-0.5 |

## What the evidence pins down

- titanium alloy, holds a rectangular waveguide, palm size (about 85 mm) (S2, S3); electron beam melted on an Arcam machine (S6)
- eight such brackets on Juno, per Lockheed Martin quoted in S2
- Juno's waveguide runs are X band (TWTAs, transfer switches and diplexers feeding five antennas; S4)

## Still guessed

- every dimension and the actual shape (the originals were topology-optimized for the printer)
- the alloy grade, mass
- **Plausible, not from evidence:** the whole shape: base 80 x 52 x 4 mm, a saddle for WR-112, clamp lugs, gussets, lightening pockets, holes
- **Plausible, not from evidence:** WR-112 itself (X band is stated; the guide size is the standard one for 7.2/8.4 GHz)

## Model and FT-1

- Bounding box 80.0 × 52.0 × 28.4 mm, volume 29.7 cm³ (None g in Ti-6Al-4V (titanium alloy; grade not stated) by handbook density; 79.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.394x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.388 (up axis z, height 28.38 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.394 (up axis z, height 28.38 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.26 (up axis y, height 52.0 mm)
- Fine features: none flagged
- Full-size section that fits: the base, lugs and lower saddle cut at 11 mm height (about 80 x 52 x 11 mm), full size on the T3 plate

## Printing it on FT-1

The bracket is about 80 x 52 x 28 mm: wider than the T3 plate's usable 47 mm unless turned diagonally, and at 28 mm
tall above the 11 mm builds; the whole part fits only at about 0.4 scale. Full-size option: cut the bracket
at 11 mm height (base, lugs, the lower half of the saddle channel) to test the 2.5 mm walls, the M3 lug holes and the
channel. The original was electron-beam melted (Arcam), whose layer and feature size differ from FT-1's LPBF;
Ti-6Al-4V is not an FT-1 alloy yet, so use AlSi10Mg as a stand-in.
