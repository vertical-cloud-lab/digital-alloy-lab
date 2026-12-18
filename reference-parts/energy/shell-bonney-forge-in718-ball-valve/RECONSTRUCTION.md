# Shell / B.F.E. Bonney Forge floating ball valve: printed Inconel 718 body, closure, ball and stem (PEKK seats not modeled): reconstruction

Sour-service isolation valve for oil and gas and chemicals plants: Shell's printed Inconel 718 floating ball valve, with a hollow body and closure about 40% lighter than forged, built with B.F.E. Bonney Forge as a step toward an IOGP specification for printed valves and NACE acceptance of printed 718 (S1).

Catalog row `shell-bonney-forge-in718-ball-valve` in [`../catalog.md`](../catalog.md). Process LPBF (powder bed fusion) for the metal parts; FDM PEKK seats, material IN718. **Fidelity C**: S1's photos fix the size: four-bolt raised-face flanges and a face-to-face of 1.14 flange diameters make it an NPS 2 Class 150 valve (1.17 by B16.10 and B16.5; NPS 1-1/2 would be 1.30 and NPS 3 1.07). The flanges and face-to-face are standard values (S2, S3), and the outside profile of the body and closure (hubs, barrel, shoulder, bolted joint collar, stem position and height) is measured from S1's side photo and scaled to the 152.4 mm flange. The ball cavity, seats, studs and the hollows S1 mentions are not visible and are estimates; the model's body and closure come out lighter than S1's printed masses (see the dimension table).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`shell-bonney-forge-in718-ball-valve.step`](shell-bonney-forge-in718-ball-valve.step), [`shell-bonney-forge-in718-ball-valve.stl`](shell-bonney-forge-in718-ball-valve.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AM Demand Signals: What a Ball Valve From Shell, Bonney Forge Says About 3DP in Oil and Gas](https://3dprint.com/322157/am-demand-signals-what-a-ball-valve-from-shell-bonney-forge-says-about-3dp-in-the-oil-gas-industry/) (3DPrint.com, 2025-12-02) | copyrighted, cited only | floating ball valve; body, closure, stem and ball PBF in Inconel 718, seats FDM in PEKK; body 11.2 kg forged vs 6.3 kg printed (hollow), closure 7.5 kg forged vs 4.7 kg printed (about 40% lighter); not yet NACE certified; IOGP Joint Industry Sprint 2 writing an AM valve specification; no size or class stated. Three photos: the valve from the side, flanges up and down (817 x 1080 px; read for the profile), the valve in an isometric view (four bolt holes per flange, raised faces, the bore) and the 2023 gate valves |
| S2 | [ASME B16.10, Face-to-Face and End-to-End Dimensions of Valves (as tabulated by Wermac)](https://www.wermac.org/valves/dim_valves_ff.html) (ASME, 2022) | copyrighted, cited only | Class 150 raised-face ball valves, long and short pattern: NPS 1-1/2 165 mm, NPS 2 178 mm, NPS 3 203 mm |
| S3 | [ASME B16.5, Pipe Flanges and Flanged Fittings (NPS 1/2 through NPS 24)](https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard) (ASME, 2020) | copyrighted, cited only | Class 150 NPS 2 flange: OD 152.4 mm (6.00 in), minimum thickness 17.5 mm (0.69 in, raised face included), bolt circle 120.7 mm (4.75 in), 4 holes of 19.1 mm (3/4 in) for 5/8 in bolts, raised face 92.1 mm (3.62 in), 1.6 mm high; Class 150 NPS 1-1/2 is 127 mm across and NPS 3 190.5 mm, all with four bolts (Class 300 NPS 2 has eight) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the type (floating ball), the printed parts and alloys, and the masses: body 6.3 kg printed vs 11.2 kg forged,
   closure 4.7 kg vs 7.5 kg. Its isometric photo shows four bolt holes on each flange and raised faces.
2. Size: in S1's side photo the flanges are 437 px across and their faces 500 px apart (1.14). Among four-bolt flanges,
   B16.10 and B16.5 give 1.30 for NPS 1-1/2 Class 150, 1.17 for NPS 2 and 1.07 for NPS 3, so the valve is NPS 2 Class
   150: 178 mm face to face, 152.4 mm flanges 17.5 mm thick with four 19.1 mm holes on 120.7 mm and a 92.1 mm raised
   face (S2, S3).
3. The side photo, scaled to the 152.4 mm flange, gives the outside profile: an 81.6 mm hub behind the body flange, a
   cone to a 104.6 mm barrel, a shoulder to the 135 mm bolted joint collar (28 mm wide), an 80 mm hub in front of the
   closure flange, and the stem axis 79 mm from the body flange face, with the stem top 84 mm above the bore axis.
4. Inside (not visible): a spherical cavity for an 86 mm ball, a cylindrical cavity to the joint, a seat pocket in the
   closure and thin annular hollows in both hubs with 2 mm drains. The ball (full 50.8 mm bore, open position) and stem
   are separate solids. The PEKK seats and the lever are not modeled. The model's masses in IN718 are in the dimension
   table.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ff` | 177.8 mm | S2 (B16.10 Class 150 ball valve, NPS 2); NPS 2 Class 150 from S1's photos (four-bolt flanges; face to face 1.14 x the flange OD measured, against 1.17 for NPS 2, 1.30 for NPS 1-1/2 and 1.07 for NPS 3) | 0 |
| `fl_od` | 152.4 mm | S3 (B16.5 Class 150 NPS 2) | +-0.5 |
| `fl_t` | 17.5 mm | S3 (minimum, raised face included); the side photo reads 15-16 mm | +-1.5 |
| `bolt_pcd` | 120.7 mm | S3 | +-0.3 |
| `bolt_n` | 4 count | S3; four holes on each flange in S1's isometric photo | 0 |
| `bolt_dia` | 19.1 mm | S3 | +-0.3 |
| `rf_dia` | 92.1 mm | S3; S1's isometric photo shows raised faces about 0.6 of the flange OD | +-0.3 |
| `rf_h` | 1.6 mm | S3 | +-0.1 |
| `bore` | 50.8 mm | S1 isometric photo: the bore is about 0.33 of the flange OD (50 mm); full-port NPS 2 | +-2 |
| `body_hub_r` | 40.8 mm | S1 side photo: 117 px from the axis behind the body flange | +-1.5 |
| `body_hub_x` | -58.3 mm | S1 side photo: hub ends 150 px from the body flange face | +-2 |
| `barrel_r` | 52.3 mm | S1 side photo: 150 px from the axis, 142 to 182 px from the body flange face | +-1.5 |
| `barrel_x0` | -38.4 mm | S1 side photo | +-2 |
| `barrel_x1` | -24.2 mm | S1 side photo | +-2 |
| `shoulder_r` | 63.5 mm | S1 side photo: 182 px, 242 px from the body flange face | +-1.5 |
| `collar_r` | 67.6 mm | S1 side photo: the bolted joint collar, 194 px from the axis | +-1.5 |
| `collar_x0` | 4.3 mm | S1 side photo: collar from 262 to 342 px below the body flange face (28.4 mm wide) | +-2 |
| `collar_x1` | 32.7 mm | S1 side photo | +-2 |
| `joint_x` | 18.5 mm | S1 side photo: the joint taken at the collar's middle | +-4 |
| `clos_hub_r` | 40 mm | S1 side photo: 115 px from the axis in front of the closure flange | +-1.5 |
| `clos_hub_x` | 46.9 mm | S1 side photo: the closure hub starts 382 px from the body flange face | +-2 |
| `ball_x` | -10.4 mm | S1 side photo: the stem axis 222 px from the body flange face (the ball center sits on it) | +-3 |
| `neck_r` | 19 mm | S1 side photo: the stem boss is about 37 mm wide along the bore | +-3 |
| `neck_h` | 72 mm | est.: boss top; S1's side photo puts the stem top with the lever hub 84 mm from the bore axis | +-6 |
| `stem_top` | 84 mm | S1 side photo: 242 px from the axis | +-3 |
| `ball_d` | 86 mm | est.: about 1.7 x bore for a floating ball | +-6 |
| `cavity_r` | 46 mm | est.: ball plus 3 mm clearance (spherical toward the body flange, cylindrical to the joint) | +-3 |
| `seat_r` | 40 mm | est.: seat pocket in the closure | +-3 |
| `stem_r` | 8.5 mm | est.: 17 mm stem | +-2 |
| `void_t` | 4 mm | est.: radial thickness of the hub hollows (3-4 mm skins). S1 says only that the printed body is hollow; the photo-scaled profile is already lighter than S1's printed masses when solid (about 5.5 and 4.4 kg against 6.3 and 4.7 kg), so the hollows are kept thin | +-2 |
| `stud_n` | 6 count | est.: joint studs | +-2 |
| `stud_d` | 11 mm | est.: M10 studs | +-2 |
| `drain_d` | 2 mm | est.: powder-removal hole into each hollow, plugged after build | +-1 |
| `model_body_mass` | 5.29 kg | computed from the model in IN718 (8.19 g/cm3); S1 states 6.3 kg printed |  |
| `model_closure_mass` | 4.24 kg | computed from the model in IN718; S1 states 4.7 kg printed |  |

## What the evidence pins down

- floating ball valve; IN718 body, closure, ball and stem by powder bed fusion; PEKK seats by FDM (S1)
- printed body 6.3 kg (forged 11.2 kg) and printed closure 4.7 kg (forged 7.5 kg) (S1)
- NPS 2 Class 150 from S1's photos, so 178 mm face to face and 152.4 mm four-bolt raised-face flanges (S2, S3)
- the body and closure outside profile, the joint position and the stem height, from S1's side photo

## Still guessed

- the ball cavity and seat pockets
- the shape and placement of the hollows (S1 says only 'hollow')
- the joint studs and the stem seal
- what makes the real parts heavier than the photo-scaled profile
- **Plausible, not from evidence:** spherical ball cavity, 86 mm ball with 3 mm clearance, and a cylindrical cavity to the joint
- **Plausible, not from evidence:** thin annular hollows in both hubs with 2 mm powder drains (S1 says only 'hollow')
- **Plausible, not from evidence:** six M10 studs through the joint collar
- **Plausible, not from evidence:** a 17 mm stem with a tang in the ball slot; no lever or seat modeled

## Model and FT-1

- Bounding box 177.8 × 152.3 × 160.2 mm, volume 1347.5 cm³ (11035.7 g in IN718 by handbook density; 3597.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0985x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0722 (up axis y, height 152.31 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0985 (up axis y, height 152.31 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0898 (up axis z, height 160.18 mm)
- Fine features: smallest wall 0.295 mm at 0.0985 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.197 mm at 0.0985 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 104 x 40 mm slab through one flange, the hub hollow and the bore (10 mm thick) on T3 at full size; or the closure's hub hollow and drain on D40

## Printing it on FT-1

The valve is 178 mm face to face with 152 mm flanges, far larger than FT-1's beds. A full-size slab through one flange, its
hub hollow and the bore fits T3 and tests the closed internal hollow with its 2 mm powder drain, which is the feature S1
credits for the 40% mass saving: an enclosed void in a pressure wall has to come out clean of powder and be inspected (CT)
before the drain is plugged.
