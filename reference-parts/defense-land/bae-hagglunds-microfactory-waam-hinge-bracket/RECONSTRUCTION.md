# Hinge bracket, WAAM printed and machined by BAE Systems Hagglunds (Microfactory spare): reconstruction

Fixed half of a two-piece hinge (arm plus bracket) on a BAE Systems Hagglunds vehicle (not named): it bolts to the hull and holds the pin the arm swings on. Like the arm, it is a Microfactory spare with an OEM technical data pack (S1); 60 % of the printed blank is machined away.

Catalog row `bae-hagglunds-microfactory-waam-hinge-bracket` in [`../catalog.md`](../catalog.md). Process Wire arc DED (WAAM, six-axis robot and two-axis turntable), five-axis machined, painted, material HSLA steel. **Fidelity D**: a plausible clevis bracket for the arm (S1 gives only the masses and times; no photo is identified as the bracket), sized so the finished part in steel weighs the stated 1.5 kg. The alloy is not published: a WAAM structural steel (HSLA) is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bae-hagglunds-microfactory-waam-hinge-bracket.step`](bae-hagglunds-microfactory-waam-hinge-bracket.step), [`bae-hagglunds-microfactory-waam-hinge-bracket.stl`](bae-hagglunds-microfactory-waam-hinge-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [BAE Systems Hagglunds Microfactory: a new way to fully support customers on the battlefield](https://www.edrmagazine.eu/bae-systems-hagglunds-microfactory-a-new-way-to-fully-support-customers-on-the-battlefield) (EDR Magazine, 2026-05-04) | copyrighted, cited only (photos kept out of the repo) | 'a hinge, made of an arm and a bracket ... The bracket took 8 hours for printing, 2.25 hours active, 2 hours machining, and mass was 3.7 kg after printing and 1.5 kg finished.'; in the uncaptioned hinge photo (BSH_AM_05) the finished arm's eye sits in a green block with a pressed-in bushing and a two-hole foot, which we read as the bracket |
| S2 | [BAE Systems Hagglunds and Saab: Additive Manufacturing, the future of spare parts](https://www.edrmagazine.eu/bae-systems-hagglunds-and-saab-additive-manufacturing-the-future-of-spare-parts) (EDR Magazine, 2024-11-07) | copyrighted, cited only | program context only |
| S3 | [3D printing: Sweden wants to produce spare parts close to the front line](https://militaeraktuell.at/en/3d-printing-sweden-wants-to-produce-spare-parts-close-to-the-front-line/) (Militaer Aktuell, 2026-02-21) | copyrighted, cited only | program context: the FMV microfactory (four joined containers, a six-axis metal printer for objects up to 1 m and 300 kg), an FMV test and trial project handed to the Swedish Armed Forces in 2026; no photo of this part |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the bracket's masses (3.7 kg printed, 1.5 kg finished) and times, and no dimension. Its hinge photo
   shows the finished arm's eye in a green block with a bushing and a two-hole foot, read here as the bracket.
2. A clevis on a two-bolt base is drawn to take the arm reconstruction's eye (gap 21 mm, bore 33 mm), with the base
   length chosen so the steel part weighs 1.5 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 108 mm | est.: a base long enough for two M12 bolts either side of the clevis; with the other sizes it gives the stated 1.5 kg finished mass in steel (S1) — sets the scale (mass-matched) | +-25 % |
| `base_w` | 68 mm | est.: about the clevis width plus a margin | +-25 % |
| `base_t` | 16 mm | est. | +-30 % |
| `gap` | 21 mm | est.: the arm's plate thickness (about 19 mm in the arm reconstruction) plus 2 mm clearance | +-25 % |
| `cheek_t` | 16 mm | est. | +-30 % |
| `cheek_w` | 62 mm | est.: about the arm's eye diameter (60 mm in the arm reconstruction) | +-25 % |
| `pin_h` | 48 mm | est.: pin axis height above the base underside | +-30 % |
| `pin_bore` | 33 mm | est.: the arm reconstruction's eye bore, which takes the bushing | +-25 % |
| `bolt_d` | 13 mm | est.: M12 clearance, as on the arm's foot | +-3 mm |

## What the evidence pins down

- it is the fixed half of a two-piece hinge with the printed arm (S1)
- 3.7 kg printed and 1.5 kg finished; 8 h printing (2.25 h active) and 2 h machining (S1)

## Still guessed

- every dimension
- single lug or clevis
- the alloy
- the vehicle
- **Plausible, not from evidence:** the whole shape: a base with two bolt holes and a two-cheek clevis around the arm's eye
- **Plausible, not from evidence:** the bolt hole direction (S1's photo suggests a foot with two holes)

## Model and FT-1

- Bounding box 108.0 × 68.0 × 79.0 mm, volume 195.3 cm³ (1533.0 g in HSLA steel by handbook density; 521.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.221x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.162 (up axis y, height 68.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.221 (up axis y, height 68.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.179 (up axis y, height 68.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bracket at about 0.22x on D40, or a full-size 11 mm slice through one cheek and the pin bore

## Printing it on FT-1

At about 108 x 68 x 79 mm the bracket needs about 0.22x to fit FT-1 whole (D40 plate, 15 mm build height); a
full-size 11 mm slice through a cheek and the pin bore (about 62 x 80 mm) fits the T3 plate's length
but not its width, so cut it to 47 mm. The real part is WAAM steel.
