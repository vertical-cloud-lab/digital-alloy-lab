# M1A1 Abrams air-cleaner dust-scavenge impeller, metal 3D printed in stainless steel (USMC, 2018-2019): reconstruction

Impeller of the blower that scavenges the dust separated by the Abrams engine air cleaner's precleaner and blows it overboard, keeping the filters clean; a worn impeller may not pull enough air (S1). OEM spares took six to 10 months to reach the Marines; the printed stainless impeller ran about 100 hours on M1A1 tanks at Twentynine Palms in December 2018 and January 2019 and showed no unusual wear when torn down, and MCSC wrote a technical data package so units, depots or manufacturers could print it (S1). The Assault Breacher Vehicle, on the same hull, field tested an earlier metal-printed impeller fan in 2017 (S5).

Catalog row `usmc-m1a1-abv-air-cleaner-impeller` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated; LPBF est.), stainless steel, material 316L. **Fidelity C**: shape, blade count and size read from the public-domain DVIDS photo of the team holding two printed impellers (S2), scaled from the holders' heads (about 230 mm crown to chin, so about 1.3 mm/px, +-20 %). The photo is low resolution at the parts (about 90 px across), so the blade shape, wrap and hub taper are approximate. S2 states stainless steel; the grade is not given, so 316L is assumed for the mass estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `usmc-m1a1-abv-air-cleaner-impeller.step` and `usmc-m1a1-abv-air-cleaner-impeller.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed impeller enhances readiness of Corps' main battle tank](https://www.dvidshub.net/news/printable/316878) (Marine Corps Systems Command (DVIDS), 2019-04-04) | US-gov public domain | function ('expels dust from the tank engine to keep the filters clean'), lead time six to 10 months versus under a week, about 100 hours on Abrams tanks with no unusual wear, a technical data package for qualification |
| S2 | [3D-printed impeller enhances readiness of Corps' main battle tank (photo 190115-M-ZZ999-010)](https://www.dvidshub.net/image/5237335/3d-printed-impeller-enhances-readiness-corps-main-battle-tank) (US Marine Corps (DVIDS image 5237335), 2019-01-15) | US-gov public domain (photo kept out of the repo anyway) | caption 'pose with a stainless-steel 3D-printed impeller'; the 2000 x 1333 px photo shows two printed impellers held at chest height (one tilted to show the back disc and hub, one cradled in a palm to show the helical blades); shape, blade count and size are read from it, scaled from the people's heads |
| S4 | [3D-printed impeller enhances readiness of Corps' main battle tank](https://www.dvidshub.net/news/316878/3d-printed-impeller-enhances-readiness-corps-main-battle-tank) (US Marine Corps Systems Command (via DVIDS), 2019-04-04) | US-gov public domain | 'We plan to continue to collect operational hours on three 3D-printed impellers' |
| S5 | [Shaping the future of 3-D printing](https://www.dvidshub.net/news/256573/shaping-future-3-d-printing) (1st Marine Logistics Group (via DVIDS), 2017-11-27) | US-gov public domain | the earlier metal-printed impeller fan for the Assault Breacher Vehicle, which 'proved to meet the standard' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 (public domain, 2000 x 1333 px) shows two printed impellers: one tilted to show the back disc, its boss and
   nut and the blade ends overhanging the disc; one cradled in a palm to show the long helical blades.
2. Scale from the holders' heads (175-180 px crown to chin, about 230 mm): about 1.3 mm/px. The blade tips span
   81-96 px (about 110 mm) and the bladed length is about 0.7-0.75 of that (about 80 mm).
3. Ten blades (six visible on the near half), each a straight radial plate twisted about 70 deg over its length, on
   a hub tapering from about 50 to 40 mm; a back disc 0.9 of the tip diameter with a raised boss round the bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tip_d` | 110 mm | S2, the blade tips span about 81-96 px across the two impellers at about 1.3 mm/px — sets the scale of the rest | +-20 % |
| `length` | 80 mm | S2, the bladed length reads about 0.7-0.75 of the tip diameter (both views) | +-25 % |
| `disc_d` | 99 mm | S2, the back disc is a little smaller than the blade tips (the blade ends overhang it in the tilted view) | +-10 % |
| `disc_t` | 5 mm | est.: back disc thickness (seen edge-on only at low resolution) | +-50 % |
| `hub_d0` | 50 mm | S2, the blade roots sit on a hub about 0.45 of the tip diameter at the disc | +-25 % |
| `hub_d1` | 40 mm | S2, the hub narrows toward the free end (est. taper) | +-25 % |
| `n_blades` | 10 count | S2, six blades visible on the near half of the tilted impeller | +-2 |
| `blade_t` | 3 mm | est.: blade thickness, thin sheet-like blades in S2 | +-1 mm |
| `wrap` | 70 deg | S2, each blade's tip edge wraps roughly 60-80 deg round the axis over the bladed length | +-20 deg |
| `bore` | 19 mm | est.: shaft bore (3/4 in), with a nut on the hub's back face in S2 | +-4 mm |
| `boss_d` | 34 mm | S2, a raised boss round the bore on the back face | +-25 % |

## What the evidence pins down

- an open impeller: a back disc with a central boss and nut, a hub and about ten long helical blades (S2)
- about 110 mm across the blade tips (S2, scaled from people)
- stainless steel (S2)
- about 100 hours on M1A1 tanks with no unusual wear (S1)

## Still guessed

- every size to +-20 % or worse
- blade count (10 from six on the near half)
- blade angle and wrap
- the stainless grade and the printing process
- **Plausible, not from evidence:** blade thickness and the straight radial blade section
- **Plausible, not from evidence:** the hub taper
- **Plausible, not from evidence:** bore and keyway
- **Plausible, not from evidence:** the blades' free ends cut square (S2 shows them sawtooth-cut at an angle)

## Model and FT-1

- Bounding box 110.0 × 106.5 × 91.0 mm, volume 227.1 cm³ (1805.5 g in 316L by handbook density; 606.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.165x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.121 (up axis z, height 91.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.165 (up axis z, height 91.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.165 (up axis z, height 91.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice across the bladed section, trimmed to a 47 mm-wide strip from the bore to the blade tips (about 60 x 47 mm), flat on the T3 plate

## Printing it on FT-1

At about 110 mm across and 91 mm long the impeller does not fit FT-1's beds at full size; the whole impeller fits
only at about 0.17x on the D40 plate (15 mm build height). The useful full-size piece is an 11 mm slice across the
bladed section, trimmed to a 47 mm-wide strip from the bore to the blade tips (about 60 x 47 mm), which carries the
hub wall and three thin (3 mm) twisted blade sections, flat on the T3 plate. 316L is a common LPBF alloy, so the
print is like for like in process as well as geometry.
