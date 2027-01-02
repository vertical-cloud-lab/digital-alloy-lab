# Two-thirds-scale SMR reactor pressure vessel lower head (PM-HIP halves, EB-welded; laser-clad interior planned): reconstruction

Pressure-boundary bottom head of a 2/3-scale integral PWR SMR vessel, a demonstration of near-net-shape PM-HIP plus EB welding and laser cladding aimed at cutting reactor vessel cost by up to 40 % [S1]

Catalog row `epri-nuscale-pm-hip-smr-rpv-lower-head-diode-laser-clad` in [`../catalog.md`](../catalog.md). Process PM-HIP (not AM) halves, EB-welded; diode laser cladding (DED overlay) planned, material SA508 Grade 3 Class 1 (PM-HIP low-alloy steel). **Fidelity D**: Only masses (2,950 kg per finished half), the HIP furnace limit and the 1.82 m lower flange shell it welds to are stated (S1); the profile is scaled from the small HIP-model cross section and photos in the same slides, and the walls are closed on the stated mass. Envelope and a plausible shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`epri-nuscale-pm-hip-smr-rpv-lower-head-diode-laser-clad.step`](epri-nuscale-pm-hip-smr-rpv-lower-head-diode-laser-clad.step), [`epri-nuscale-pm-hip-smr-rpv-lower-head-diode-laser-clad.stl`](epri-nuscale-pm-hip-smr-rpv-lower-head-diode-laser-clad.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SMR Pressure Vessel Manufacturing and Fabrication (DOE-NE Advanced Methods for Manufacturing review webinar slides; project DE-NE0008629)](https://www.energy.gov/sites/default/files/2020/05/f74/ne-smr-pressure-vessel-manuf-042320.pdf) (Electric Power Research Institute (EPRI), photos courtesy of EPRI and NuScale Power, 2019-12-18) | copyrighted, cited only | Lower Head Article 1 HIP model; capsule and custom frame for the one-half lower head; one-half lower head HIP'd and dimensioned (deviation color maps vs design); 44%-scale A508 top head (27 penetrations, 1,270 mm); EB weld of lower flange shell mockup (~1.82 m, 47 min); Charpy of PM-HIP A508 test blocks; status through November 2019 |
| S2 | [Demonstration of Advanced Manufacturing to Enable an Alternative US Supply Chain for SMR Components (DOE-NE award abstract FKD-22-28731)](https://www.energy.gov/sites/default/files/2023-05/ne-abstract-FKD-22-28731.pdf) (EPRI with NuScale Power, Dubose National Energy, Synertech PM, Lincoln Electric (US DOE Office of Nuclear Energy), 2023-05) | copyrighted, cited only | follow-on plan: PM-HIP inlet/outlet header and a GMA-DED 316L main steam isolation branch reducer for a NuScale reactor, ASME Section III Class 1 qualification with material upgrading under NQA-1 |
| S3 | [SMR Reactor Vessel Manufacture/Fabrication Demonstration Project (DOE workshop slides)](https://www.energy.gov/sites/prod/files/2016/10/f34/02%20-%20EPRI%20SMR%20Reactor%20Vessel%20Manufacture-Fabrication-Demonstration%20Project_0.pdf) (EPRI, 2016-10) | copyrighted, cited only | project plan: 2/3-scale NuScale RPV via PM-HIP, EB welding and diode laser cladding; up to 40% RPV cost and <12 month schedule goals (not read in full; cited for the plan) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Revolved profile (dome down, as in service): a central boss, an ellipsoidal dome and a straight skirt up to the weld land, with the diameter taken from the 1.82 m lower flange shell it is welded to. Skirt, dome rise and boss are scaled from the HIP-model cross section in S1. The walls (150 mm skirt, 170 mm at the apex) are set so the model weighs about 5,650 kg whole, about 2,830 kg per half against the stated 2,950 kg. The part is PM-HIP, not AM; it is in the set as the context for the planned laser-clad (DED) interior.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `lower_head_outer_diameter` | 1820 mm | est.: must fit a 1.67 m (66 in) diameter US HIP furnace standing upright as a half section [S1]; check S1 dimension maps; refined: the head is EB-welded to the lower flange shell, whose mockup S1 gives as about 6 ft (1.82 m) in diameter, and a half head of that size stands upright within the 1.67 m furnace (its plan is a half ring about 0.91 m deep) — lower head outer diameter (2/3 scale) | +-100 |
| `one_half_head_mass` | 2950 kg | S1 (stated) — one-half head mass (final) | +-50 |
| `44_scale_top_head_diameter` | 1270 mm | S1 (stated) — 44%-scale top head diameter (companion part) | +-5 |
| `head_wall_thickness` | 150 mm | est.: 2,950 kg for half a ~1.6 m dome at 7.85 g/cm3; refined: with the skirt and boss proportions of the S1 HIP model, a 150 mm skirt wall and 170 mm at the apex bring the model within about 5 % of the stated half-head mass — head wall thickness | +-40 |
| `skirt_h` | 470 mm | S1 slide "Lower Head - Article 1" (HIP model cross section), scaled against the 1.82 m diameter: straight skirt about 0.26x the diameter — straight skirt height above the dome equator | +-80 |
| `dome_rise` | 250 mm | S1 HIP model cross section, scaled: shallow dome rising about 0.14x the diameter from the skirt to the boss — outer dome rise (equator to apex) | +-60 |
| `apex_wall` | 170 mm | est.: thicker toward the apex in the S1 HIP model section; closes the mass with the skirt wall — wall thickness at the dome apex | +-40 |
| `boss_d` | 360 mm | S1 HIP model and the HIP-ed half-head photo: central boss about 0.2x the diameter — central boss diameter | +-60 |
| `boss_h` | 135 mm | S1 HIP model cross section, scaled — central boss height | +-40 |

## What the evidence pins down

- one-half lower head at 2/3 scale, about 2,950 kg finished, 3,134 kg as HIP-ed and dimensioned (S1)
- stood upright in a custom frame to fit a 1.67 m diameter HIP furnace (S1)
- EB girth weld to a lower flange shell about 1.82 m in diameter (S1 mockup)
- SA508 Grade 3 Class 1 powder, PM-HIP; two halves EB-welded (S1)

## Still guessed

- diameter (+-100 mm), skirt height, dome rise and boss size (scaled from small slide figures)
- wall thicknesses (closed on mass)
- non-symmetric features of each half
- **Plausible, not from evidence:** ellipsoidal dome with a straight skirt and a central boss, revolved (the real halves are non-symmetric, S1)
- **Plausible, not from evidence:** walls 150 mm in the skirt and 170 mm at the apex, chosen to match the stated mass
- **Plausible, not from evidence:** the EB weld between the halves, the thicker lower band seen in the HIP-ed photo and the laser-clad overlay are not modeled

## Model and FT-1

- Bounding box 1818.9 × 1819.4 × 855.0 mm, volume 720790.1 cm³ (5658202.4 g in SA508 Grade 3 Class 1 (PM-HIP low-alloy steel) by handbook density; 1924509.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0175x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0129 (up axis z, height 855.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0175 (up axis z, height 855.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0114 (up axis z, height 855.0 mm)
- Fine features: none flagged
- Full-size section that fits: none at full size (150 mm walls); a 0.02x model fits D40, which shows only the form

## Printing it on FT-1

This is a 1.8 m PM-HIP forging substitute, not an AM part, and FT-1 can only print it as a tiny form model (about 0.02x on D40). A more useful FT-1 coupon is a laser-clad overlay sample: stainless (308L/309L class) on a low-alloy steel disc, standing in for the planned diode-laser-clad interior.
