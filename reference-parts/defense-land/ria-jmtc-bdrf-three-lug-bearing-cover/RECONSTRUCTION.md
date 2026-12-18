# BDR&F bearing cover (cataloged as three-lug; the photo shows four lugs), a lugged flange with a machined stepped spigot, 3D printed in metal and machined at the RIA-JMTC Advanced Manufacturing Center of Excellence: reconstruction

Bearing cover or retainer for an Army ground vehicle (vehicle not named): it bolts to a housing through its lugs and its machined, stepped spigot pilots into the housing's bore. Rock Island Arsenal's AM Center of Excellence printed and machined it as a Battle Damage Repair and Fabrication part, a temporary-use spare for a long-lead or obsolete original (S1-S3).

Catalog row `ria-jmtc-bdrf-three-lug-bearing-cover` in [`../catalog.md`](../catalog.md). Process Metal powder bed fusion (est. from S4), spigot, bore and faces machined, material 17-4PH. **Fidelity C**: shape read from DVIDS's photo of the part in a soldier's hands (S2) and scaled from the thumb on its near edge (thumbnail and thumb width, +-20 %). Diameters are horizontal image widths; heights are silhouette extents corrected for the 29 deg view, measured from the lug holes' ellipses. The alloy is not published: 17-4PH is assumed for the mass (gray as-printed steel look).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ria-jmtc-bdrf-three-lug-bearing-cover.step`](ria-jmtc-bdrf-three-lug-bearing-cover.step), [`ria-jmtc-bdrf-three-lug-bearing-cover.stl`](ria-jmtc-bdrf-three-lug-bearing-cover.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success with BDR&F program](https://www.army.mil/article/276347/ria_jmtc_advanced_manufacturing_center_of_excellence_celebrates_five_years_of_success_with_bdrf_program) (US Army (army.mil), RIA-JMTC, 2024-05-15) | US-gov public domain | names bearing covers and battery tray mounting brackets among BDR&F parts; parts printed and made in hours or days, typically shipped within a week |
| S2 | [RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success as it transforms Army sustainment with BDR&F (image series; DVIDS image 8406695)](https://www.dvidshub.net/image/8406695) (RIA-JMTC (via DVIDS), 2024-02-27) | US-gov public domain | photo of the part held in two hands (1000 x 667 px thumbnail), looking down about 29 deg onto the spigot side: as-printed flange and lugs, machined stepped spigot and bore, '#3' in marker; every dimension is read from it, scaled from the thumb on its near edge |
| S3 | [Additive manufacturing advances support Army ground vehicle readiness, extend fight](https://www.army.mil/article/283566) (US Army DEVCOM Ground Vehicle Systems Center (army.mil), 2025-03-06) | US-gov public domain | BDR&F temporary-use approvals; some BDR&F parts outperformed the originals in tests (no geometry) |
| S4 | [RIA-JMTC Advanced Manufacturing Center of Excellence celebrates five years of success as it transforms Army sustainment with BDR&F (image series; DVIDS image 8406629)](https://www.dvidshub.net/image/8406629) (RIA-JMTC (via DVIDS), 2024-02-27) | US-gov public domain | another BDR&F part still on a powder-bed build plate beside witness rods: the AM CoE prints these parts by powder bed fusion (process context only) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 looks down about 29 deg onto the spigot side (the lug holes read as ellipses 0.46-0.50 as tall as they are
   wide). Diameters are taken as horizontal image widths: bore 332 px, top ring 368, second step 425, first step
   454, flange rim 529.
2. Scale: the thumb on the near edge has a nail about 60 px wide and is about 83 px across (15.5 and 21 mm for an
   adult, est.), about 0.255 mm/px; the spigot's center is a little farther away, so 0.27 mm/px is used there.
3. Lugs: undoing the 29 deg view, the three visible holes sit at about -28, 55 and 148 deg in plan, within 4 deg of
   a 90 deg pattern and nowhere near a 120 deg one; at the near left, under the thumb, the flange's outline turns out
   into a lug just like the visible ones. So four lugs are drawn, although the catalog row says three. The holes'
   horizontal spread gives a 165 mm bolt circle.
4. Heights from the spigot's left and right silhouettes over cos 29 deg: first step 9 mm, dark band 3 mm, second
   step 9 mm, top ring 10 mm, on an 8 mm flange; 39 mm overall.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 0.27 mm/px | S2: thumbnail about 60 px wide (15.5 mm, est.) and thumb about 83 px (21 mm, est.) at the near edge, about 0.255 mm/px, a little more at the spigot's center — sets every length below | +-20 % |
| `bore` | 90 mm | S2: the bore at the top of the spigot is 332 px across | +-20 % |
| `ring_od` | 99 mm | S2: the top ring is 368 px across | +-20 % |
| `step2_od` | 115 mm | S2: the second machined step is 425 px across | +-20 % |
| `groove_d` | 111 mm | S2: a dark, as-printed band between the two machined steps, drawn as a groove 2 mm deeper than the second step (est.) | +-20 % |
| `step1_od` | 123 mm | S2: the first machined step, on the flange, is 454 px across | +-20 % |
| `flange_od` | 143 mm | S2: the flange's rim between the lugs is 529 px across | +-20 % |
| `bolt_circle` | 165 mm | S2: the left and right holes are 529 px apart horizontally at about 148 and -28 deg in plan, a 612 px circle | +-22 % |
| `lug_end_r` | 13 mm | S2: the lugs' round ends are about twice as wide as their holes | +-25 % |
| `lug_hole` | 12.5 mm | S2: the lug holes are 43-50 px across (clearance for a 1/2 in or M12 bolt, est.) | +-25 % |
| `lug_fillet` | 10 mm | S2: the lugs blend into the rim with generous concave curves | +-40 % |
| `flange_t` | 8 mm | S2: the near edge's as-printed side face is 27 px tall at the thumb, over cos 29 deg | +-25 % |
| `step1_h` | 9 mm | S2: the first step reads about 29 px tall at the silhouettes, over cos 29 deg | +-30 % |
| `groove_h` | 3 mm | S2: the dark band reads about 9 px tall | +-40 % |
| `step2_h` | 9 mm | S2: the second step reads about 30 px tall | +-30 % |
| `ring_h` | 10 mm | S2: the top ring reads about 32 px tall (the spigot stands about 31 mm above the flange) | +-30 % |
| `chamfer` | 1 mm | S2: bright chamfers on the machined steps' top edges and the bore | +-0.5 mm |
| `lug_angle0` | 0 deg | S2: four lugs 90 deg apart (the visible holes sit at about -28, 55 and 148 deg in plan, within 4 deg of a 90 deg pattern; the fourth lug is under the thumb); the pattern's rotation is arbitrary in the model | +-5 deg |

## What the evidence pins down

- a flat, as-printed flange with ear lugs, each with one bolt hole, blended into the rim by concave curves (S2)
- a machined spigot rising from the flange in steps (a wide first step, a dark band, a second step, a thin top ring) around a large through bore (S2)
- the visible bolt holes sit about 90 deg apart in plan and the flange's outline turns out into a lug under the thumb, so four lugs (S2)
- made and machined at Rock Island Arsenal for BDR&F (S1, S2)

## Still guessed

- absolute size (thumb scale, +-20 %)
- the step heights and the groove
- the alloy
- the vehicle and the bearing it covers
- **Plausible, not from evidence:** the fourth lug's exact place (hidden under the thumb; drawn on the 90 deg pattern)
- **Plausible, not from evidence:** the dark band between the machined steps drawn as a 2 mm groove (it may be an unmachined band at the same diameter)
- **Plausible, not from evidence:** a plain through bore (the bore's lower part and any seat for a bearing or seal are not visible)
- **Plausible, not from evidence:** the flange's hidden outer face, drawn flat
- **Plausible, not from evidence:** the chamfers

## Model and FT-1

- Bounding box 191.0 × 191.0 × 39.0 mm, volume 200.9 cm³ (1567.2 g in 17-4PH by handbook density; 536.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.282x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.282 (up axis z, height 39.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.187 (up axis z, height 39.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.109 (up axis z, height 39.0 mm)
- Fine features: none flagged
- Full-size section that fits: a radial strip through one lug, 47 x 57 x 11 mm (x -23.5 to 23.5, y 36 to 97, z up to 11 mm: bore edge, foot of the spigot, flange, lug and bolt hole), full size, flat on T3

## Printing it on FT-1

At about 191 x 191 x 39 mm the cover fits FT-1 whole only at about 0.28x (the T3 plate's 11 mm build height
limits it). The useful full-size piece is a radial strip through one lug, 47 x 57 x 11 mm, flat on the T3 plate:
the bore's edge, the 8 mm flange with the foot of the machined spigot (3 of its 31 mm), and the lug with its
12.5 mm bolt hole and concave fillets.
The real part is machined after printing, so a test print should carry machining stock on the spigot and bore.
