# A320ceo wingtip fence (hollow shell with ribs, envelope): reconstruction

Wingtip fence of the A320ceo, a small vertical fin that reduces wing-tip vortex drag; the first flying titanium AM spare supplied through Satair.

Catalog row `satair-a320ceo-wingtip-fence` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: S1 gives only that a titanium AM spare replaced a cast fence; no dimensions. The planform and size are estimates for the small fin at the A320ceo wing tip.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`satair-a320ceo-wingtip-fence.step`](satair-a320ceo-wingtip-fence.step), [`satair-a320ceo-wingtip-fence.stl`](satair-a320ceo-wingtip-fence.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Satair provided metal printed flying spare part](https://aircraft.airbus.com/en/newsroom/press-releases/2020-10-satair-provided-metal-printed-flying-spare-part) (Airbus / Satair, 2020-10-27) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Envelope only: a lofted lens-section fin 520 mm at the root tapering to 260 mm, 480 mm tall, as a 1.5 mm-skin shell with six internal ribs and a root plate. The printed spare's true size is not published.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chord_root` | 520 mm | est.: plausible, no published value | +-30 % |
| `chord_tip` | 260 mm | est.: plausible, no published value | +-30 % |
| `height` | 480 mm | est.: plausible, no published value | +-30 % |
| `thick_max` | 30 mm | est.: plausible, no published value; a fin of 6 % thickness ratio at the root | +-40 % |
| `skin` | 1.5 mm | est.: plausible, no published value | +-50 % |
| `rib_t` | 2 mm | est.: plausible, no published value | +-50 % |
| `ribs` | 6 mm | est.: plausible, no published value | +-30 % |
| `sweep` | 180 mm | est.: plausible, no published value | +-40 % |

## What the evidence pins down

- Satair and Airbus announced a titanium printed A320ceo wingtip fence as a flying spare for a cast part no longer supplied; printed at Airbus Reference Manufacturing in Filton (2020)

## Still guessed

- planform, thickness, internal structure, attachment pattern
- **Plausible, not from evidence:** planform (520 mm root chord, 260 mm tip chord, 480 mm high), thickness, skin 1.5 mm and rib layout; the cast original is solid or lightly cored and its drawing is not public

## Model and FT-1

- Bounding box 563.5 × 70.2 × 523.5 mm, volume 694.6 cm³ (3077.2 g in Ti-6Al-4V by handbook density; 1854.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0967x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0967 (up axis y, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0539 (up axis y, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0313 (up axis y, height 60.0 mm)
- Fine features: smallest wall 0.145 mm at 0.0967 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.774 mm at 0.0967 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 x 30 mm window of the shell's skin and one rib, 11 mm tall, at full size on T3

## Printing it on FT-1

At about 560 x 520 mm the fence needs about 0.1 scale on T3 (best bed), where the 1.5 mm skin becomes 0.15 mm, below FT-1's resolution. Print a window of skin plus one rib (about 100 mm of chord and 11 mm of height) at full size on T3 to test thin 1.5 mm walls and overhangs. Titanium is not an FT-1 alloy yet.
