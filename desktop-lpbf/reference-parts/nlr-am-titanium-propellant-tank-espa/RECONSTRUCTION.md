# Dawn Aerospace / NLR additively manufactured titanium propellant tank for ESPA-class satellites (qual tank): reconstruction

Propellant tank for Dawn Aerospace's propulsion systems on ESPA and ESPA Grande class satellites, which use self-pressurizing propellants (nitrous oxide and propene), so the tank needs no helium pressurant and no propellant management device; developed 2021-2023 by Dawn Aerospace with Royal NLR and TNO under a Netherlands Space Office SBIR to replace hydrazine systems and save mass (S1).

Catalog row `nlr-am-titanium-propellant-tank-espa` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: shape and proportions are read off one published photo of the qualification tank and scaled from its 1/4 in plumbing (S1); about +-20 %. The alloy grade, wall, pressure and process are not stated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nlr-am-titanium-propellant-tank-espa.step`](nlr-am-titanium-propellant-tank-espa.step), [`nlr-am-titanium-propellant-tank-espa.stl`](nlr-am-titanium-propellant-tank-espa.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [R&D case: Development of AM-propellant tanks for use in satellites](https://www.nlr.org/newsroom/case/development-of-am-propellant-tanks-for-use-in-satellites) (Royal NLR, 2024-11-27) | copyrighted, cited only | text: Dawn Aerospace (lead), NLR, TNO, 2021-2023, NSO SBIR; titanium AM tanks for ESPA and ESPA Grande satellites; self-pressurizing propellants, no PMD; proof, cyclic, burst, sine and random vibration while pressurized, leak-before-burst coupons. Photo 'VLAM-1 propellant tank on shaker' (scaled here) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo of the qualification tank on the shaker is the only geometry evidence. The plumbing loop is 1/4 in tube
   (its Swagelok nut hex is about 2.3x the tube), which scales the photo at about 0.71 mm/px at full resolution.
2. The near end measures about 270 px across, giving about 190 mm diameter; the length/diameter ratio reads about 2.0
   in the oblique view, about 2.1 corrected, giving about 395 mm overall. Shallow domed ends drawn as 2:1 ellipsoids.
3. Ports (vapor near the top, liquid near the bottom of one end dome) and four integral feet as in the photo; the wall
   is an estimate from an assumed nitrous-oxide MEOP.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_ref` | 6.35 mm | S1 photo: the plumbing loop is 1/4 in tube (nut hex about 2.3x the tube, as for 1/4 in Swagelok); used as the scale — scale about 0.71 mm/px at full resolution | +-0 |
| `diameter` | 190 mm | S1 photo: about 270 px across the near end at 0.71 mm/px | +-20 % |
| `overall_length` | 395 mm | S1 photo: length/diameter about 2.0 seen obliquely, about 2.1 corrected (est.) | +-25 % |
| `dome_depth` | 47.5 mm | S1 photo: shallow end domes read as 2:1 ellipsoidal heads (depth D/4) | +-15 |
| `wall` | 2 mm | est.: N2O at a 7.5 MPa MEOP x 1.5 on a 95 mm radius needs 1.2 mm of 900 MPa Ti-6Al-4V; 2 mm with AM knock-down (pressure not published) | +-0.7 |
| `port_boss_od` | 22 mm | S1 photo: bosses about 1.5x the fitting hex | +-5 |
| `port_boss_h` | 12 mm | S1 photo | +-5 |
| `port_bore` | 4.6 mm | est.: bore of a 1/4 in tube stub | +-1 |
| `port_offset` | 55 mm | S1 photo: vapor port near the top and liquid port near the bottom of the same end dome | +-15 |
| `foot_count` | 4 count | S1 photo: integral feet bolted to the shaker fixture (two seen on the near side) | +-0 |
| `foot_l` | 30 mm | S1 photo | +-10 |
| `foot_w` | 18 mm | S1 photo | +-6 |
| `foot_t` | 8 mm | S1 photo | +-4 |
| `foot_hole` | 6.6 mm | est.: M6 clearance | +-1 |
| `foot_spacing` | 240 mm | S1 photo: feet near the ends of the cylinder | +-40 |

## What the evidence pins down

- capsule tank lying horizontal: cylinder with shallow domed ends, two ports on one end (vapor top, liquid bottom), four integral bolted feet, as-printed surface (S1 photo)
- about 190 mm diameter and 395 mm long, about 9.8 L inside (scaled from the 1/4 in tube)
- titanium, for self-pressurizing propellants (no PMD, no helium), qualified to proof, cyclic and burst pressure and pressurized sine and random vibration with no anomaly (S1)

## Still guessed

- exact size (single oblique photo)
- wall and MEOP (Dawn's N2O/propene would put MEOP near 6-8 MPa, est.)
- AM process and alloy grade (S1 says titanium and metal AM only)
- inner features
- **Plausible, not from evidence:** 2 mm wall
- **Plausible, not from evidence:** port bores
- **Plausible, not from evidence:** foot web shape

## Model and FT-1

- Bounding box 398.2 × 190.0 × 200.0 mm, volume 553.6 cm³ (2452.5 g in Ti-6Al-4V by handbook density; 1478.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0789x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0579 (up axis y, height 190.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0789 (up axis y, height 190.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0522 (up axis z, height 199.99 mm)
- Fine features: smallest wall 0.158 mm at 0.0789 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.363 mm at 0.0789 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 x 45 mm patch of the 2 mm cylinder wall with one foot and its web, 11 mm tall, on the T3 plate

## Printing it on FT-1

At about 395 x 190 x 210 mm the tank is far beyond FT-1 (whole-part scale about 0.07x). Print a full-size patch of
the cylinder wall with one integral foot (the load path that the pressurized vibration test checked) on the T3 plate,
or the port boss with a dome patch on the D40 plate.
