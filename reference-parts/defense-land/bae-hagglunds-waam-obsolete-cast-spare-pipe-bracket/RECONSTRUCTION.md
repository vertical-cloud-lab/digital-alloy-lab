# Obsolete cast spare of a BAE Systems Hägglunds tracked vehicle (seal plate, curved pipe, beam and boss wall), rebuilt in one piece by WAAM: reconstruction

A cast spare of a BAE Systems Hägglunds tracked vehicle that its supplier no longer makes. In a 2026 master's thesis, the company's WAAM cell rebuilt it in one continuous piece: a plate that seats on a seal, a pipe that rises and bends through about 90 degrees, a supporting beam and a wall with square mounting bosses. It weighs about 4 kg; the thesis does not say which vehicle uses it (S1).

Catalog row `bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket` in [`../catalog.md`](../catalog.md). Process Wire-arc DED (WAAM, cold metal transfer), Elgamatic 135 steel wire; sandblasted, material Carbon steel. **Fidelity D**: the thesis (S1) describes the features in words and gives the mass (about 4 kg), but none of its figures could be read here and it publishes no dimension; the layout is a plausible arrangement of the described features, and every size is an estimate chosen so the steel model weighs 4 kg.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket.step`](bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket.step), [`bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket.stl`](bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Evaluation of Additive Manufacturing Methods for Obsolete Components: A Comparison of WAAM, LPBF and Casting (master's thesis)](https://www.diva-portal.org/smash/get/diva2:2074484/FULLTEXT01.pdf) (Luleå University of Technology, with BAE Systems Hägglunds AB, 2026) | cited only (the repository copy sits behind a bot check; read through S3) | the part's features and redesign (section 4.2.1: foundation plate trimmed to the seal outline, supporting beam, wall section with the mounting bosses, bosses and plate corners changed from cylindrical to square, holes machined later, 5 mm machining stock); the pipe's build (experiments 4-7: lower part with inward and outward overhangs, a bend built on stepped planes until an approximately perpendicular surface, a final circular section); the build (one continuous part, about 5 h of deposition, 4 kg of Elgamatic 135 wire); Table 2 (4 kg cast, 4 kg WAAM, 3.3 kg LPBF); section 4.3.4 (three parts in a 280 x 280 x 350 mm LPBF chamber) |
| S2 | [Edison Scientific literature search: metal AM parts for non-US land forces (edison/allied-land-forces/, run 2026-12-18)](../edison/allied-land-forces/answer.md) (Edison Scientific (search output; e-mail addresses redacted), 2026-12-18) | search output | summary of the thesis (section 3) |
| S3 | [Edison Scientific literature search: vehicle programs and depots not yet covered (edison/vehicle-programs-gap/, run 2026-12-18)](../edison/vehicle-programs-gap/task_verbose.json) (Edison Scientific (search output; e-mail addresses redacted), 2026-12-18) | search output | the thesis text the search retrieved (pages 1-46), from which S1 was read |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's section 4.2.1 lists the features of the redesigned part: a foundation (bottom) plate trimmed to the outline
   of the seal it sits on, a supporting beam, a wall section where the mounting bosses are, bosses and plate corners
   changed from cylindrical to square for WAAM, and through-holes left to be machined. Experiments 4-7 show the
   pipe: a lower part with inward and outward overhangs, a bend built on stepped planes until its end face is about
   perpendicular to the plate, and a final circular section.
2. No figure or size could be read, so the model is one plausible arrangement: the pipe rises from a port in the
   plate, bends 90 degrees toward the plate's far end and ends in a short circular outlet; the beam supports the
   outlet; the boss wall stands at the plate's other end with a square boss at each corner.
3. The sizes are set together so that the steel model weighs about 4 kg (S1 Table 2), with walls in the range of
   S1's one- and two-bead WAAM walls. The model is the finished part: holes drilled, machining stock removed.
4. Check against S1's LPBF estimate: with the outlet stood upright (S1's LPBF orientation keeps the pipe
   perpendicular to the build plate), the model takes about 116 x 135 mm of floor and 184 mm of height, so three
   fit a 280 x 280 x 350 mm chamber, as S1 says.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 4 kg | S1 Table 2 (WAAM: 4 kg; the cast original also 4 kg) and section 4.2.4 (4 kg of wire used) — sets the overall size: all lengths below are chosen together so the steel model weighs about 4 kg | +-10 % |
| `plate_l` | 150 mm | est.: foundation plate length; S1 names the plate but gives no size | +-30 % |
| `plate_w` | 116 mm | est.: foundation plate width | +-30 % |
| `plate_t` | 10 mm | est.: plate thickness, about two WAAM layers of 5-8 mm beads (S1 Table 1) | +-40 % |
| `pipe_od` | 74 mm | est.: pipe outside diameter | +-30 % |
| `pipe_wall` | 7.5 mm | est.: between S1's single-bead walls (4-7 mm wide, Table 1) and its two-bead walls | +-40 % |
| `rise` | 34 mm | est.: straight rise of the pipe from the plate's underside before the bend | +-50 % |
| `bend_r` | 64 mm | est.: centerline radius of the bend | +-40 % |
| `bend_angle` | 90 deg | S1 experiment 6: the bend was built 'forming an approximately perpendicular surface in a different direction than the substrate', so the pipe turns about 90 degrees | +-20 deg |
| `outlet_len` | 40 mm | est.: straight circular outlet after the bend (S1: 'the final circular section of the pipe') | +-50 % |
| `beam_t` | 10 mm | est.: supporting beam thickness (S1 names the beam; WAAM removed some of its material) | +-40 % |
| `wall_t` | 10 mm | est.: thickness of the wall section that carries the bosses (S1: material added there for WAAM) | +-40 % |
| `wall_h` | 54 mm | est.: height of the boss wall | +-40 % |
| `boss_s` | 27 mm | est.: square boss side (S1: bosses changed from cylindrical to square for WAAM) | +-30 % |
| `boss_hole` | 13 mm | est.: through-hole drilled after the build (S1); clearance for an M12 bolt | +-3 mm |

## What the evidence pins down

- a cast original no longer available, 3D-scanned and rebuilt in CAD (S1)
- features: foundation plate, curved pipe ending in a circular section, supporting beam, wall with mounting bosses and through-holes (S1)
- WAAM changes: bosses and plate corners square, 5 mm stock on contact faces and holes, holes machined later (S1)
- a bend of about 90 degrees (S1 experiment 6)
- mass about 4 kg (S1 Table 2)

## Still guessed

- every dimension
- which vehicle (CV90 or BvS10) and where on it
- what flows in the pipe
- **Plausible, not from evidence:** the layout: where the pipe, the beam and the boss wall sit on the plate
- **Plausible, not from evidence:** the pipe's diameter, wall, rise, bend radius and outlet length
- **Plausible, not from evidence:** the plate's outline (a rectangle; S1 says it follows the seal's outline)
- **Plausible, not from evidence:** the low rib joining the boss wall to the pipe, and the window in the beam
- **Plausible, not from evidence:** two bosses (S1 does not give the number)

## Model and FT-1

- Bounding box 184.0 × 116.0 × 135.0 mm, volume 507.0 cm³ (3980.3 g in Carbon steel by handbook density; 1353.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.129x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0948 (up axis y, height 116.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.129 (up axis y, height 116.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0998 (up axis z, height 134.96 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size corner of the plate with one square boss, its hole and the foot of the wall: an 11 mm slice about 47 x 47 mm, on T3

## Printing it on FT-1

The part (about 184 x 116 x 135 mm) is far larger than FT-1's beds and FT-1 does not print plain carbon steel. A
full-size 11 mm slice of one plate corner with its square boss, hole and wall foot (`print/`) fits the T3 plate; it
tests the square boss and the thick-to-thin junctions that S1 changed for WAAM. In 316L or 17-4PH it is a geometry
and process proxy, not the part's alloy.
