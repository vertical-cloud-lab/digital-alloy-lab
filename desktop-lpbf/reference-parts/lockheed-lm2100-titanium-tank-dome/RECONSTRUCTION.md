# Lockheed Martin LM 2100 titanium propellant tank: one 46 in EBAM dome with weld land and polar boss: reconstruction

One of the two hemispherical-type end domes of Lockheed Martin's 46 in (1.16 m) titanium propellant tank, offered as a standard option on the LM 2100 satellite bus (S1). Two domes printed by EBAM on a Sciaky EBAM 110 in Denver and machined are welded at their equatorial lands to a conventionally made titanium cylinder of variable length (tank 94.8 in tall in S8); the polar bosses carry the propellant and pressurant ports. The printed dome replaced a 4 ft, 4 in thick forging with a year-plus lead time (S1).

Catalog row `lockheed-lm2100-titanium-tank-dome` in [`../catalog.md`](../catalog.md). Process DED-wire-EB (EBAM), material Ti-6Al-4V. **Fidelity C**: the diameter and the tank height are stated (S1, S8) and the dome volume is stated (S9); the dome depth follows from that volume and agrees with the photos (S10, S11) to about 2 in; the wall, land and boss are estimates or scaled from a stylized infographic.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lockheed-lm2100-titanium-tank-dome.step`](lockheed-lm2100-titanium-tank-dome.step), [`lockheed-lm2100-titanium-tank-dome.stl`](lockheed-lm2100-titanium-tank-dome.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Giant Satellite Fuel Tank Sets New Record for 3-D Printed Space Parts (press release, with its multimedia: two infographics and two photos)](https://news.lockheedmartin.com/2018-07-11-Giant-Satellite-Fuel-Tank-Sets-New-Record-for-3-D-Printed-Space-Parts) (Lockheed Martin, 2018-07-11) | copyrighted, cited only | 46 in (1.16 m) diameter; three welded parts (two printed domes, a variable-length machined cylinder); the conventional route used 4 ft diameter, 4 in thick forgings |
| S2 | [Sciaky's titanium satellite parts for Lockheed Martin save time, money and material](https://www.metal-am.com/sciakys-titanium-satellite-parts-lockheed-martin-save-time-money-material/) (Metal AM magazine, 2016-07-13) | copyrighted, cited only | alloy: Ti-6Al-4V (development started September 2012) |
| S8 | [Ti Tank infographic - height ('Big Tank, Big Value')](https://news.lockheedmartin.com/image/Ti+Tank+infographic+-+height.png) (Lockheed Martin (S1 multimedia), 2018-07-11) | copyrighted, cited only | tank 46.0 in diameter and 94.8 in tall; printed domes outlined; polar boss proportions (stylized) |
| S9 | [Ti Tank infographic - volume ('How Big Is It?')](https://news.lockheedmartin.com/file.php/178400/Ti+Tank+infographic+-+volume.png?thumbnail=modal) (Lockheed Martin (S1 multimedia), 2018-07-11) | copyrighted, cited only | one dome holds 74.4 gal (1191 8 oz cups); 46 in diameter |
| S10 | [Completed 46-inch dome exiting printer (photo)](https://mma.prnewswire.com/media/717338/Lockheed_Martin_Tank_Dome.jpg?p=original) (Lockheed Martin via PR Newswire (S1 multimedia), 2018-07-11) | copyrighted, cited only | as-deposited dome on the EBAM positioner, side view: skirt and depth |
| S11 | [Lockheed Martin Titanium Tank in Test (photo)](https://mma.prnewswire.com/media/717336/Lockheed_Martin_Titanium_Tank_in_Test.jpg?p=original) (Lockheed Martin via PR Newswire (S1 multimedia), 2018-07-11) | copyrighted, cited only | machined dome welded to a cylinder on a bolted test fixture: dome depth to the weld |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Diameter 46.0 in from S1 (text) and S8 (dimension line). S2 names the alloy, Ti-6Al-4V.
2. Head shape: S9 says one dome holds 74.4 gal (17,190 in^3). A sqrt 2 : 1 ellipsoidal head (depth R/sqrt 2 =
   16.3 in), the usual minimum-mass propellant-tank dome, holds 74 gal inside a 1.5 mm wall, so that shape is used.
   The S11 test photo (dome welded to a cylinder) gives about 18 in from the pole to the weld line, which is the head
   plus a 2 in weld land; S10's as-deposited bowl is about 21 in deep (machining stock and skirt). S8 draws a
   near-hemisphere, but it is a stylized infographic.
3. Weld land 2 in long, 3 mm wall, tapering over 25 mm to a 1.5 mm membrane: estimates (no pressure is published;
   the membrane follows from an assumed 300 psi MEOP with a 1.5 burst factor at the pole of the sqrt 2 head).
4. Polar boss 4.7 in OD, 2.5 in tall, scaled from S8 against the 46.0 in diameter; 1 in port bore and the bolt
   pattern are plausible only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dome_od` | 1168.4 mm | S1 text 'the 46-inch (1.16-meter) diameter' and S8 dimension line '46.0"' (stated) | +-0.05 in |
| `tank_height` | 2407.92 mm | S8 dimension line '94.8"' (stated), whole tank with two domes and a cylinder — not modeled; used only to check the boss height | +-0.05 in |
| `dome_volume` | 74.4 gal | S9 '1191 8oz cups of coffee (74.4 gallons)' (stated), read as the volume of one dome | +-0.1 gal |
| `head_depth` | 413.092 mm | derived: an ellipsoidal head of a/b = sqrt 2 (the usual minimum-mass propellant-tank dome) of 46 in OD holds 74 gal inside a 1.5 mm wall, matching S9; S11 photo gives about 18 in from the pole to the weld, which is this depth plus the land — S8 draws a near-hemisphere (21.7 in to the weld); the infographic is stylized | +-1.5 in |
| `land_length` | 50.8 mm | S11 photo: weld line about 2 in below the end of the dome's curvature; S10 photo shows a short vertical skirt at the rim | +-1 in |
| `land_wall` | 3 mm | est.: weld land about twice the membrane, typical of welded Ti tanks | +-1.5 |
| `land_taper` | 25 mm | est.: taper from land to membrane, length | +-15 |
| `membrane` | 1.5 mm | est.: p a^2/(2 b t) at the pole with MDP 450 psi (assumed MEOP 300 psi x 1.5) and 130 ksi Ti-6Al-4V gives 1.4 mm; tank pressure is not published ('high-pressure', S1) | +-0.7 |
| `boss_od` | 119.38 mm | S8 infographic, scaled from the 46.0 in diameter (stylized drawing) | +-30 % |
| `boss_height` | 63.5 mm | S8 infographic, scaled from the 46.0 in diameter (stylized drawing) | +-30 % |
| `boss_inner_proud` | 4 mm | est.: boss stands a little proud inside the dome for a PMD or diffuser joint | +-4 |
| `port_bore` | 25.4 mm | est.: propellant or pressurant port bore | +-0.5 in |
| `boss_bolts` | 8 count | plausible: bolt pattern for a port fitting, not published | unknown |
| `boss_bolt_circle` | 85 mm | plausible, not published | unknown |
| `boss_bolt_hole` | 5 mm | plausible: M6 tap drill, 15 mm deep | unknown |

## What the evidence pins down

- outer diameter 46.0 in (1168 mm) at the weld land (S1, S8)
- head depth 16.26 in (sqrt 2 ellipse): inside volume of the head 77.3 gal against 74.4 gal stated (S9); including the 2 in land it would be 91.6 gal
- dome height pole-boss top to weld face 20.8 in; S11 shows about 18 in from the pole to the weld, S10 about 21 in for the as-deposited bowl (with machining stock and skirt)
- three-part tank: two printed domes welded to a variable-length machined cylinder (S1)

## Still guessed

- membrane, weld-land thickness and taper (tank pressure not published)
- boss diameter and height (S8 is a stylized drawing), the port size and fitting interface
- whether the printed dome includes a longer cylindrical skirt (S10 shows about 5 in of near-vertical wall as deposited; S11 about 2 in after machining and welding)
- any internal propellant management device (not shown in any source)
- **Plausible, not from evidence:** 8 tapped holes on the boss face for a port fitting
- **Plausible, not from evidence:** the boss standing 4 mm proud inside the dome
- **Plausible, not from evidence:** the 25 mm land-to-membrane taper

## Model and FT-1

- Bounding box 1168.4 × 1168.4 × 527.4 mm, volume 3786.5 cm³ (16774.2 g in Ti-6Al-4V by handbook density; 10110.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0284x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0209 (up axis z, height 527.39 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0284 (up axis z, height 527.39 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0178 (up axis z, height 527.39 mm)
- Fine features: smallest wall 0.0426 mm at 0.0284 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.142 mm at 0.0284 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc of the equatorial weld land and taper (R 584 mm, 3 mm land to 1.5 mm membrane), 11 mm tall, standing on its weld face on the T3 plate

## Printing it on FT-1

The dome is 1168 mm across and 527 mm tall: about 0.04x on FT-1, which leaves a 0.06 mm membrane, so a whole-dome
print is only a shape model. Useful prints:
- **Weld-land coupon, full size:** a 100 mm arc of the land and taper (sagitta 2 mm over 100 mm), 11 mm tall, on the
  T3 plate, to check the thin-wall step from 3 mm to 1.5 mm.
- **Polar boss at 0.3x** (36 mm) with a patch of membrane, on the D40 plate.
EBAM deposits about 3-9 kg/h of wire (S2); FT-1 is a powder-bed machine, so the part tests geometry, not process.
