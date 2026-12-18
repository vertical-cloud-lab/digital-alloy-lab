# Hinge arm, WAAM printed and machined by BAE Systems Hagglunds (Microfactory spare): reconstruction

Arm of a two-piece hinge (arm plus bracket) on a BAE Systems Hagglunds vehicle (the vehicle is not named). The arm bolts to the hinged hatch or door through the two holes in its foot and swings about a pin in the bracket through its bushed eye. It is one of the first spares BAE Systems Hagglunds developed as a 'technical data pack' (a qualified recipe for printing and machining) for the Microfactory it supplies to the Swedish Defence Materiel Administration (S1).

Catalog row `bae-hagglunds-microfactory-waam-hinge-arm` in [`../catalog.md`](../catalog.md). Process Wire arc DED (WAAM, six-axis robot and two-axis turntable), five-axis machined, painted, material HSLA steel. **Fidelity D**: outline and features read from EDR Magazine's uncaptioned photo of a part-machined and a finished arm (S1); the photo has no scale object, so the size is set by the stated 3.5 kg finished mass (+-20 %). The alloy is not published: a WAAM structural steel (HSLA) is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bae-hagglunds-microfactory-waam-hinge-arm.step`](bae-hagglunds-microfactory-waam-hinge-arm.step), [`bae-hagglunds-microfactory-waam-hinge-arm.stl`](bae-hagglunds-microfactory-waam-hinge-arm.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [BAE Systems Hagglunds Microfactory: a new way to fully support customers on the battlefield](https://www.edrmagazine.eu/bae-systems-hagglunds-microfactory-a-new-way-to-fully-support-customers-on-the-battlefield) (EDR Magazine, 2026-05-04) | copyrighted, cited only (photos kept out of the repo) | 'a hinge, made of an arm and a bracket. The arm required 14 hours print time, of which 5 hours active ... and 4 hours machining time, of which 2 hours active. After printing the mass was 8.75 kg, machining bringing it to a 3.5 kg finish mass.'; uncaptioned photo BSH_AM_05 beside that paragraph: a part-machined arm (as-deposited WAAM side faces, machined top strip, machined eye, two counterbored holes on a foot pad) and a finished olive-green arm marked 'WAAM 10' with its eye in a bushed clevis block |
| S2 | [BAE Systems Hagglunds and Saab: Additive Manufacturing, the future of spare parts](https://www.edrmagazine.eu/bae-systems-hagglunds-and-saab-additive-manufacturing-the-future-of-spare-parts) (EDR Magazine, 2024-11-07) | copyrighted, cited only | program context: generic AM capability for spares, lead time from about 30 weeks to four weeks |
| S3 | [3D printing: Sweden wants to produce spare parts close to the front line](https://militaeraktuell.at/en/3d-printing-sweden-wants-to-produce-spare-parts-close-to-the-front-line/) (Militaer Aktuell, 2026-02-21) | copyrighted, cited only | program context: the FMV microfactory (four joined containers, a six-axis metal printer for objects up to 1 m and 300 kg), an FMV test and trial project handed to the Swedish Armed Forces in 2026; no photo of this part |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo shows two arms: one part-machined (as-deposited WAAM side faces, machined top strip, eye and foot pad)
   and one finished. Their outline gives the ratios to the length: foot depth 0.24, beam depth 0.14, eye 0.17 across
   with a bore of 0.55 of that, plate thickness about 0.22 of the foot depth.
2. With no scale object, the length (about 355 mm) is set so the finished arm in steel weighs 3.5 kg (S1); the
   printed blank was 8.75 kg, so about 60 % of the deposit is machined away.
3. The foot pad with two counterbored holes stands out to one side at the foot's underside, as in S1.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 352.95 mm | sized so the finished arm in steel (7.85 g/cm3) weighs the stated 3.5 kg (S1); no scale object in S1's photo — sets the scale; every other length is a ratio of S1 photo BSH_AM_05 times the same factor | +-20 % |
| `foot_h` | 85.975 mm | S1 photo, the foot end is about 0.24 of the arm's length deep | +-20 % |
| `beam_h` | 49.775 mm | S1, the beam toward the eye is about 0.14 of the length deep | +-20 % |
| `keel_h` | 16.29 mm | S1, a lower step along the middle third (the weld-bead ridge in the part-machined arm) | +-30 % |
| `t` | 19.005 mm | S1, the machined top strip is about 0.22 of the foot depth wide | +-25 % |
| `eye_od` | 59.73 mm | S1, the eye ring is about 0.17 of the length across | +-20 % |
| `eye_bore` | 32.58 mm | S1, the bore (bushing seat) is about 0.55 of the eye's outside diameter | +-20 % |
| `bolt_d` | 13 mm | S1, two counterbored holes on the foot pad (M12 clearance, est.) | +-3 mm |
| `cbore_d` | 21 mm | S1, the holes are counterbored (est. 1.6x the hole) | +-4 mm |
| `pad_w` | 23.53 mm | S1, the foot pad stands out from the side face by about the plate thickness (est.) | +-30 % |

## What the evidence pins down

- the topology: a deep, flat arm with a pivot eye at one end and a foot with two counterbored bolt holes at the other (S1)
- 8.75 kg printed and 3.5 kg finished; 14 h printing (5 h active) and 4 h machining (2 h active) (S1)

## Still guessed

- absolute size (from the mass)
- the eye bore and the bushing
- the alloy
- which vehicle and which hatch or door the hinge carries
- **Plausible, not from evidence:** the exact side profile (the foot's corner chamfer, the lower step and its sloped end)
- **Plausible, not from evidence:** the foot pad standing out to one side, and the counterbore depth
- **Plausible, not from evidence:** the plate thickness (only the top strip shows it)

## Model and FT-1

- Bounding box 352.9 × 42.5 × 89.1 mm, volume 443.7 cm³ (3482.8 g in HSLA steel by handbook density; 1184.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.259x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.259 (up axis y, height 42.52 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.101 (up axis z, height 89.12 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0589 (up axis z, height 89.12 mm)
- Fine features: none flagged
- Full-size section that fits: the eye end: an 11 mm slice through the eye and the beam, about 100 x 50 mm, flat on T3

## Printing it on FT-1

At about 355 x 43 x 86 mm the arm needs about 0.3x to fit the T3 plate whole (11 mm build height). A full-size
11 mm slice of the eye end (about 100 x 50 mm) fits T3 and shows the eye and bushing seat. The real arm is WAAM steel;
any LPBF steel (17-4PH, 316L) is a stand-in.
