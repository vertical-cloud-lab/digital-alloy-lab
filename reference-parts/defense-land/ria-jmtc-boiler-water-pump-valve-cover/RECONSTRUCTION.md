# Water pump valve cover (marked RIA158860, CAGE 19204) for an arsenal boiler (plating) system, 3D printed in metal, machined and tested by the RIA-JMTC Advanced Manufacturing Center of Excellence: reconstruction

End cover of a water pump valve in a boiler system that Rock Island Arsenal's production depends on (the story calls it a water pump for a critical plating system). The arsenal's AM Center of Excellence printed, machined and tested a replacement in under a week against a four-to-six-week lead time (S1, S2).

Catalog row `ria-jmtc-boiler-water-pump-valve-cover` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated; powder-bed texture), faces, bores and ports machined, material 316L. **Fidelity C**: the plan layout of both faces is read from DVIDS's two face-on photos (S2, S3) and scaled from the ports' thread, identified as 1-1/4 in NPT from its diameter-to-pitch ratio (+-20 %, including the perspective allowance; a metric M27 x 1.5 port would make the cover 0.7x as large). Neither photo shows heights: the flange, dome, rib, cavity and boss heights are estimates. The alloy is not published: 316L, a common printed stainless for water service, is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `ria-jmtc-boiler-water-pump-valve-cover.step` and `ria-jmtc-boiler-water-pump-valve-cover.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the industry](https://www.dvidshub.net/news/492379/ria-jmtcs-3d-printing-revolutionizes-military-readiness-uniting-best-and-brightest-industry) (Rock Island Arsenal-Joint Manufacturing and Technology Center (via DVIDS), 2025-03-06) | US-gov public domain | the story: a water pump for a critical plating system with a four-to-six-week lead time; printed, machined and tested in less than a week |
| S2 | [RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the industry [Image 3 of 4] (DVIDS image 8905900)](https://www.dvidshub.net/image/8905900) (RIA-JMTC (via DVIDS), 2025-01-15) | US-gov public domain | photo of the outer face from above (1000 x 1333 px thumbnail): flange with four bolt holes, domed face, a rib across it from a machined side port to a boss carrying a hex fitting with a plug, a machined center boss with a through bore; the outer layout is read from it |
| S3 | [RIA-JMTC's 3D printing revolutionizes military readiness, uniting the best and brightest in the industry (connected image; DVIDS image 8905896)](https://www.dvidshub.net/image/8905896) (RIA-JMTC (via DVIDS), 2025-03-10) | US-gov public domain | photo of the flange face, square on (1000 x 1333 px thumbnail): machined rim, four bolt holes on machined pads, recessed as-printed bands with raised 'RIA158860' and '19204', a wide machined spigot ring, the as-printed cavity with a machined center boss and the two threaded ports; the scale and the flange-face layout are read from it |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 shows the flange face square on (925 x 945 px). Inside the cavity, both threaded ports show their crests on
   their far walls: the brightness down six columns repeats every 5.0-5.2 px, and the threaded bore is about 96 px
   across (the crests' arcs say it is tilted about 16 deg, so the pitch is about 5.2 px along its axis). Diameter
   over pitch is about 18.5: 1-1/4 in NPT gives 19.1, 1 in NPT 15.1, 1-1/2 in 21.9, M27 x 1.5 18.0. US boiler
   piping is NPT, so 1-1/4 in: 2.209 mm = 5.2 px at the ports.
2. The ports' far walls lie deeper than the flange face; for a phone camera framing a 360 mm part (about 420 mm
   away) the face is about 10 % closer, so about 0.385 mm/px at the face and a 360 mm flange. S2's hex fitting
   (a 2 in hex) and its side port's opening (about 45 mm, the 1-1/4 NPT tap drill) agree once their height above
   the flange is allowed for. The catalog row's earlier estimate (130-200 mm, from the hex fitting) is too small.
3. Plan layout from S3: bolt circle 306 mm (four 20.8 mm holes on 42 mm machined pads), machined rim from r = 160
   mm, recessed bands from 128 to 160 mm with the raised lettering, spigot ring from 100 to 128 mm, cavity 200 mm
   across, inner boss 88 mm with a 60 mm counterbore and a 32 mm bore. From S2: the rib 70 mm wide across the
   outer face, ending in machined faces at r = 165 mm, the ports along it, the 58 mm center boss on top.
4. Heights are estimates (neither photo shows them): 18 mm flange, 30 mm dome, rib top 75 mm above the flange
   face, spigot ring 5 mm proud, cavity 24 mm deep at its wall with a sloped floor to 34 mm.
5. The render looks at the flange face (S3's side), from below the model.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 0.385 mm/px | S3: the ports' crests repeat every 5.0-5.2 px (autocorrelation down six columns of both ports) across about 96 px; diameter over pitch 18.5 fits 1-1/4 in NPT (19.1; 1 in NPT is 15.1, 1-1/2 in 21.9), so 2.209 mm = 5.2 px at the ports, about 0.385 mm/px at the flange face after the perspective allowance — a metric M27 x 1.5 port (18.0) would make the cover about 0.7x this size; the hex fitting and the side port's opening in S2 agree with 1-1/4 in NPT once their height above the flange is allowed for | +-20 % |
| `od` | 360 mm | S3: the flange is 925-945 px across | +-20 % |
| `flange_t` | 18 mm | est.: flange for 3/4 in bolts on a 360 mm cover (not visible in a face-on photo) | +-40 % |
| `bolt_circle` | 306 mm | S3: the four holes sit 385-407 px from the center (S2 agrees: four holes, 45 deg off the rib) | +-20 % |
| `bolt_hole` | 20.8 mm | S3: the holes are about 54 px across (13/16 in clearance for 3/4 in bolts, est.) | +-20 % |
| `pad_d` | 42 mm | S3: machined pads about 105-110 px across around each hole | +-20 % |
| `rim_r_in` | 160 mm | S3: the machined outer rim is about 50 px wide | +-20 % |
| `band_depth` | 3 mm | est.: the as-printed bands between the pads are recessed below the machined rim | +-2 mm |
| `ring_r_out` | 128 mm | S3: the wide machined spigot ring's outer edge is 327-335 px from the center | +-20 % |
| `ring_h` | 5 mm | est.: the spigot ring stands proud of the flange face to pilot into the pump body | +-3 mm |
| `cavity_r` | 100 mm | S3: the as-printed cavity's rim is 262-292 px from the center (an 8 mm chamfer drawn between) | +-20 % |
| `cavity_depth` | 24 mm | est.: depth of the cavity's wall below the flange face, before its sloped floor | +-40 % |
| `floor_z` | 34 mm | est.: the cavity's floor at the center, leaving about 9 mm of wall under the dome | +-40 % |
| `boss_in_d` | 88 mm | S3: the as-printed center boss inside the cavity is about 230 px across | +-20 % |
| `boss_in_z` | 12 mm | est.: the inner boss's machined face, below the flange face | +-40 % |
| `cbore_d` | 60 mm | S3: the machined counterbore in the inner boss is about 160 px across | +-20 % |
| `cbore_depth` | 8 mm | est.: counterbore depth | +-50 % |
| `bore_d` | 32 mm | S3: the through bore is about 85 px across (S2: about 35 mm) | +-20 % |
| `dome_h` | 30 mm | est.: the outer face rises as a shallow dome from the rim to the center (S2's shading) | +-50 % |
| `dome_r` | 140 mm | S2: the dome's foot is a faint ring just inside the bolt holes, about 0.8 of the flange's radius, leaving a flat rim for the bolts | +-20 % |
| `rib_w` | 70 mm | S2: the rib is about 185 px wide at its top, about 78 mm at the flange's scale, less for its height above the flange (est. 10 %) | +-25 % |
| `rib_top` | 75 mm | est.: the rib's top above the flange face, enough to carry the ports with about 8 mm of wall | +-30 % |
| `rib_len` | 165 mm | S2: the rib's end faces sit 0.91-0.95 of the flange's radius from the center | +-20 % |
| `rib_chamfer` | 10 mm | S2: the rib's top edges are broken by sloped faces | +-50 % |
| `boss_out_d` | 58 mm | S2: the machined center boss on the rib is about 125 px across | +-20 % |
| `boss_out_h` | 5 mm | est.: the center boss stands a little above the rib's top | +-3 mm |
| `port_d` | 44.5 mm | 1-1/4 in NPT tap drill (the thread identified above); S2's side port opening reads about 45 mm once its height above the flange is allowed for | +-20 % |
| `port_z` | 45 mm | est.: port axis above the flange face, low in the end boss (S2) so it breaks into the cavity's upper wall, where S3 shows the threads | +-30 % |
| `text_h` | 19 mm | S3: the raised characters are 50-55 px tall | +-20 % |
| `text_relief` | 1.5 mm | est.: raised lettering in the recessed bands, below the machined face | +-1 mm |

## What the evidence pins down

- a round flanged cover with four bolt holes on machined pads 45 deg off a diametral rib (S2, S3)
- on the flange face: a machined outer rim, recessed as-printed bands with raised 'RIA158860' and '19204', a wide machined spigot ring and an as-printed cavity with a machined center boss and bore (S3)
- on the outer face: a rib from a machined side port to a boss with a hex fitting and plug, and a machined center boss with a through bore (S2)
- two threaded ports into the cavity, about 1-1/4 in NPT (S3)
- printed, machined and tested in under a week, against a four-to-six-week lead time (S1, S2)

## Still guessed

- absolute size (thread identification and perspective, +-20 %)
- all heights
- the alloy and process
- what the bore and the hex fitting carry (valve stem, gland or plug)
- **Plausible, not from evidence:** every height (flange, dome, rib, cavity depth and floor, inner boss)
- **Plausible, not from evidence:** the dome's spherical shape and the cavity's sloped floor
- **Plausible, not from evidence:** horizontal ports at one height (S3 shows only where they break into the cavity)
- **Plausible, not from evidence:** the lettering's font and relief
- **Plausible, not from evidence:** solid rib and bosses (the real part may be cored)

## Model and FT-1

- Bounding box 359.7 × 359.8 × 85.0 mm, volume 2463.9 cm³ (19588.2 g in 316L by handbook density; 6578.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.129x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.129 (up axis z, height 85.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0994 (up axis z, height 85.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0578 (up axis z, height 85.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size strip of the flange face through the raised '19204' (x -43 to 65, y 131 to 178, z up to 10 mm: rim, recessed band and 1.5 mm raised characters), 108 x 47 x 10 mm, flat on T3

## Printing it on FT-1

At about 360 x 360 x 85 mm (and probably 20 kg in stainless) the cover is one of the largest parts in the catalog;
it fits FT-1 whole only at about an eighth of full size, which loses its features. The useful full-size piece is a
strip of the flange face through the raised '19204', 108 x 47 x 10 mm flat on the T3 plate: the machined rim, the
3 mm recessed band and the 19 mm raised characters. The real part's machined faces need stock on a print; the
lettering and recessed bands are left as printed.
