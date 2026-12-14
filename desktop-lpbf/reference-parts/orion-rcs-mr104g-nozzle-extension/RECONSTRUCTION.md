# Orion crew module RCS: MR-104G (160 lbf hydrazine) printed nozzle extension, scarfed flush with the backshell: reconstruction

Nozzle extension of one of the twelve MR-104G 160 lbf hydrazine monopropellant thrusters of the Orion crew module's reaction control system, the only attitude control after service-module separation and through reentry (S1). Each thruster sits inside the backshell and its nozzle is extended and scarfed so the exit lies flush with the outer mold line (S2). Aerojet Rocketdyne printed the extensions; twelve were built in three weeks on one machine for EM-1 (Artemis I), which flew in 2022.

Catalog row `orion-rcs-mr104g-nozzle-extension` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity D**: only the thrust (S1) and the scarfed, flush-mounted topology (S2) are published for the G model; the throat is derived from thrust and an assumed chamber pressure, the cone from heritage MR-104 data (S3), and the alloy, scarf angle, flange and wall are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`orion-rcs-mr104g-nozzle-extension.step`](orion-rcs-mr104g-nozzle-extension.step), [`orion-rcs-mr104g-nozzle-extension.stl`](orion-rcs-mr104g-nozzle-extension.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Thrusters with additively manufactured components qualified to fly humans on Orion spacecraft](https://www.spacedaily.com/reports/Thrusters_with_additively_manufactured_components_qualified_to_fly_humans_on_Orion_spacecraft_999.html) (Aerojet Rocketdyne via SpaceDaily (text read through the lab network), 2018-10-29) | copyrighted, cited only | 12 MR-104G hydrazine thrusters of 160 lbf; the nozzle extensions are printed; qual: 962 s, 619 lb of propellant, shock and vibration above EM-1 levels |
| S2 | [Plume-free stream interaction heating effects during Orion crew module reentry](https://ntrs.nasa.gov/citations/20120007843) (Jacobs Technology / NASA JSC (Marichalar, Lumpkin, Boyles), 2012) | US-gov public domain (NASA work) | RCS nozzles are extended to be flush with the outer mold line, i.e. scarfed; 12 thrusters, 4 distinct scarf geometries (roll, yaw, pitch-up, pitch-down); MR104 modeled as a conical chamber and C-D nozzle |
| S3 | [MR-104 (Encyclopedia Astronautica entry, mirror)](https://www.fplib.org/partners/mwade/engines/mr104.htm) (Encyclopedia Astronautica, 2001) | copyrighted, cited only | heritage MR-104: chamber pressure 3.8-19 atm, expansion ratio 53:1, nozzle length 17.8 cm, max diameter 15.2 cm, engine 46 cm long, 1.86 kg, 205-572 N |
| S4 | [Design, Integration, Certification and Testing of the Orion Crew Module Propulsion System (abstract)](https://ntrs.nasa.gov/citations/20140006053) (Lockheed Martin / NASA JSC, 2014) | US-gov public domain (NASA co-authors) | MR-104G developed and qualified for the CM; complex thruster mounting system; operation at vacuum and sea level |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 160 lbf (712 N) from S1. The throat is an estimate: At = F / (Cf Pc) with Pc = 19 atm (top of S3's heritage
   MR-104 range) and Cf = 1.8 gives about 16 mm.
2. Cone: S3 gives the heritage MR-104 a 53:1 nozzle 17.8 cm long; from a 16 mm throat that is a cone of about 15 deg,
   so the extension is drawn as a 15 deg cone to a mean exit plane 178 mm from the throat (area ratio about 47).
3. Topology from S2: the nozzles are extended to the outer mold line and cut flush with it (scarfed), with four
   distinct scarf geometries among the twelve thrusters. One is drawn with a plausible 30 deg scarf.
4. The printed piece is assumed to start at area ratio 6 with a 6-bolt flange; wall 0.8 mm and two stiffener rings
   are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 711.716 N | S1 '160 pounds of thrust' (stated) | +-0 |
| `chamber_pressure` | 1.93 MPa | S3: top of the heritage MR-104 range (19 atm), assumed for the G model | +-0.5 |
| `thrust_coeff` | 1.8 - | est.: vacuum Cf of hydrazine products (gamma about 1.27) at area ratio 40-50 | +-0.1 |
| `throat_dia` | 16.15 mm | derived: At = F/(Cf Pc) (estimate) | +-15 % |
| `half_angle` | 15 deg | est.: conical nozzle; S3's 53:1 exit reached in 17.8 cm from this throat implies about 15 deg | +-3 |
| `nozzle_length` | 178 mm | S3 heritage nozzle length 17.8 cm, taken throat to mean exit plane | +-25 |
| `attach_area_ratio` | 6 - | plausible: extension joins the machined throat section at area ratio 6 | unknown |
| `scarf_angle` | 30 deg | plausible: one of S2's four scarf geometries; angles not published | +-20 |
| `wall` | 0.8 mm | est.: radiation-cooled thin extension | +-0.3 |
| `flange_od` | 64 mm | plausible, not published | unknown |
| `flange_thk` | 3 mm | plausible, not published | unknown |
| `flange_bolts` | 6 count | plausible, not published | unknown |
| `bolt_hole` | 3.4 mm | plausible: M3 clearance | unknown |
| `stiffener_rings` | 2 count | plausible: two rings stiffen the long thin cone | unknown |

## What the evidence pins down

- 160 lbf thrust, hydrazine, 12 per crew module (S1)
- the extension reaches the backshell outer mold line and is cut (scarfed) flush with it (S2)
- throat about 16.2 mm from At = F/(Cf Pc) with Pc 19 atm and Cf 1.8 (estimate)
- heritage conical nozzle 178 mm long at about 15 deg: mean exit 112 mm, area ratio 48 (S3 states 53 for the MR-104)

## Still guessed

- chamber pressure and area ratio of the G model
- where the printed extension starts (attach plane)
- scarf angles of the four nozzle types
- flange, wall, stiffeners and alloy
- whether the extension is a cone or a bell
- **Plausible, not from evidence:** alloy (drawn as IN625; Aerojet does not name it)
- **Plausible, not from evidence:** the 6-bolt flange at area ratio 6
- **Plausible, not from evidence:** the 30 deg scarf (S2 gives four distinct scarfs, no angles)
- **Plausible, not from evidence:** two stiffener rings
- **Plausible, not from evidence:** 0.8 mm wall

## Model and FT-1

- Bounding box 114.6 × 115.5 × 171.3 mm, volume 34.5 cm³ (291.1 g in IN625 by handbook density; 92.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.131x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.096 (up axis x, height 114.56 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.131 (up axis x, height 114.56 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis y, height 115.52 mm)
- Fine features: smallest wall 0.105 mm at 0.131 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.445 mm at 0.131 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 100 x 40 mm patch of the 0.8 mm cone wall with one stiffener ring, 11 mm tall, on the T3 plate

## Printing it on FT-1

The extension is 172 mm tall with a 112 mm mean exit: the best whole-part scale is about 0.13x (D40 plate),
where the 0.8 mm wall would be 0.1 mm, below FT-1's resolution, so a whole-part print is only a shape check. Better:
a full-size coupon of the cone wall with one stiffener ring (100 x 40 mm patch, 11 mm tall) on the T3 plate, to check
a 0.8 mm wall leaning 15 deg off vertical, the overhang a vertical build of the real extension would see.
