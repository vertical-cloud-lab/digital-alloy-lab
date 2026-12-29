> **Where this file comes from.** A helper agent wrote it on Dec 29, 2026 for the FT-1 safety audit (issue 664), as
> the second, independent check of the claim F2 rests on: where the beam can land. It was told to build its own
> geometry from the CAD at 499a3a4 and to write down its own numbers before opening the audit's check
> (`checks/fullfield.py`), which it compares against only in its section 8. Its scripts and their outputs are in
> [`checks/reach/`](checks/reach/); I re-ran them there and they reproduce the outputs byte for byte. I did not
> re-derive its scene (the parts on the deck) myself. Paths are repo paths at 499a3a4 unless a PR is named.
> What it found against my check is acted on in [`README.md`](README.md): the stale lid height, the x limit, the
> stainless parts in reach, and the gasket.
>
> **One label below is wrong** (found by the second re-read, [`reread2.md`](reread2.md), row 2): case C3 is called
> "the README's power-step setup". The README's S2 layout takes out the window and the cover slide and keeps the
> holder in, so the direct beam's reach at S2 is case C1's. C3's numbers stand for what they are: the stack with
> the glass and the holder out. My own check carried the same wrong label, and both are corrected in the README.

# FT-1 direct-beam reach: independent check

Scope: FT-1 in the stainless box, T3 bed, design at `the repo at 499a3a4` (commit 499a3a4). Units mm. Origin at the bed center
on the powder plane, +y to the back, z up. Scripts (kept): `checks/reach/reach.py` (reach, SLSQP on a
convex problem) and `checks/reach/scene.py` (ray cast onto the parts, reflection). Outputs next to them:
`reach_out_pivot.txt`, `reach_out_line.txt`, `reach_pivot.json`, `reach_line.json`, `scene_out.txt`.

Sections 1 to 7 were written before I opened the audit's check. Section 8 is the comparison.

## 1. Inputs I read (file:line under `desktop-lpbf/fast-track/`)

| Item | Value | Source |
|---|---|---|
| Lens axis (x, y) | (0, -30) | `cad/ft_model.py:149` `axis_off` |
| Pivot (entrance pupil) above the focus | 394.3 (design range 296 to 439, k 0.86 to 0.58) | `cad/ft_model.py:138`; `process/optics_t3.py` `K_LO, K_HI` |
| Lens EFL; beam at the lens; M² | 254.4; 5 mm 1/e²; 1.1 | `cad/ft_model.py:133,158`; `day0/lso_numbers.py:21-23` |
| Lens bottom above the bed | 296.2 + 6.1 x (1 - 1/1.4496) = 298.09 | `cad/ft_model.py:309-315,558` (calculated) |
| Pivot's real height | 298.09 + (394.3 - 296.2) = 396.19 | calculated; fixed to the head |
| Lens exit opening | Ø70 bore as drawn, Ø104 ring opening in the bottom 2 mm | `cad/vendor/laser-optics/lo_parts.py:744,765-767` |
| Floor (inside), deck top | z -62.7, z -52.7 | `ft_model.py:85-88,201,543-544` (10 + 12.7 + 40) |
| Lid underside, lid top | z 163.82, z 165.725 | `ft_model.py:555-556`; `cad/vendor/enclosure-frame/ef_saginaw.py:37,45,226` (LID_IN 226.52) |
| Box inside (304, 1.905 thick) | x -229.3 to 173.3, y -105.5 to 195.5 | `ft_model.py:119,121,202,1386` (center (-28, 45)) |
| Body opening (trough collar inside) | x -199.5 to 143.5, y -75.65 to 165.65, top z 159.2 | `ef_saginaw.py:34-35` |
| Door gasket, front run | y -85.05 to -69.55, z 156.7 to 163.8 | `ef_saginaw.py:38` |
| Deck MK-01 (6061-T651, 306 x 245 x 10) | x -181 to 125, y -77.5 to 167.5, R3 corners | `ft_model.py:278,1307-1311`; `fab/parts.py:417,442-450` |
| Collar floor ring and upper spigot | Ø80 about (0, -10), z 285.09 to 294.09 | `ft_model.py:300,1560-1563` |
| Beam tube bore | Ø88 about (0, -10), z 179.225 to 288.09 | `ft_model.py:281-288,1558-1566` |
| Window flange and its spigot | Ø88 about (0, -10), z 173.225 to 182.225 | `ft_model.py:292-294,1521-1530` |
| Window (Ø100 x 5 fused silica) | z 167.725 to 172.725 | `ft_model.py:282,1519` |
| Window ring | Ø90 about (0, -6.5), z 165.725 to 167.725 | `ft_model.py:281-283,1516-1517`; `fab/parts.py:706-712` |
| Door bore (304 edge) | Ø94 about (0, -6.5), z 163.82 to 165.725 | `ft_model.py:283,1420` |
| Inner clamp ring | Ø90 about (0, -6.5), z 157.82 to 163.82 | `ft_model.py:1459-1460`; `fab/parts.py:776-782` |
| Cover-slide holder | Ø92 opening about (0, -3), z 125.5 to 157.82 (fab: 125.6) | `ft_model.py:284,1540-1548`; `fab/parts.py:794-808` |
| Cover slide (Ø101.6 x 1.0) | z 130 to 131 | `ft_model.py:156,284` |
| Head limit | ±0.35 rad optical (brochure, typical) | `control/ftctl/config.py:254` |
| Head limit, the repo's other figure | ±0.26 rad (galvo 1, x), ±0.40 rad (galvo 2, y) | `process/optics.py:48`; `process/README.md:416` |
| Lens rated field | ±17.7° (0.309 rad) per axis, 157 x 157 | `process/optics.py:41-42` |

The repo states two different head limits. I give ±0.35 rad as the main head-limited case, and note where ±0.40 rad on
y changes the answer.

## 2. Method

- **Pivot model (main).** A chief ray is a straight line from the pivot (0, -30, z 396.19) to the focal point
  F = axis + f x theta. Each aperture's top and bottom edge must pass it. Glass (window 5, slide 1) shifts a ray
  sideways by t x tan u x (1 - cos u / sqrt(n² - sin² u)); I apply that exactly. The landing point at height z is
  F + slope x h(z), continued below the focus. Maximum along a direction is a convex problem; solved with SLSQP, checked
  by hand: the holder gives a disc at the deck plane with center (0, -30 + 27 x 447.03/268.83) = (0, 14.9) and
  radius 46 x 447.03/268.83 = 76.5.
- **Beam width.** Rays of one beam meet at F and spread ±(2.5/254.4) = ±9.83 mrad (1/e²). "To 2w" lets a ray be up
  to 19.7 mrad off the chief ray: the far wing, about 3e-5 of the power (about 13 mW of 400 W) at exactly 2w.
- **Head-limited:** |F - axis| <= 254.4 x 0.35 = 89.0 mm on each of x and y. **Unlimited:** no such limit.
- **Pivot range.** The same with the pivot at 296 and 439 above the focus (the repo's k 0.86 and 0.58).
- **Any straight line (upper bound).** Any line through every opening, starting anywhere in the lens exit (Ø70 as drawn,
  or Ø104). No lens model. This includes rays that cross from one side of the lens to the other, which one 5 mm beam
  from the mirrors cannot do. I treat it as a geometric bound only.
- **What it lands on.** `scene.py` casts the passing rays (0.5 mm grid of focal points) onto boxes typed from
  `ft_model.py` and `fab/parts.py`: bed, well block, nozzle, collector, hopper, shield, tubes, deck, floor, walls.
  Rays that hit bare deck top are mirrored and cast upward.

Cases: **C1** window, holder and slide in. **C2** holder (and slide) off, window in. **C3** window glass and holder
out, rings and flange still bolted on (the README's power-step setup, `README.md:752`). **C4** (extra) the whole
MK-02 stack off the lid, tube on, door bore bare.

## 3. Question 1: window and holder fitted (C1)

Farthest point from the lens axis, pivot 394.3:

| Case | At deck top (z -52.7) | At floor height (z -62.7) | Clipped by |
|---|---|---|---|
| Chief ray, unlimited deflection | 121.4 at (0, 91.4) | 124.1 at (0, 94.1) | holder's Ø92 opening, lower edge z 125.5 |
| Chief ray, head ±0.35 rad | 113.6 at (±52.1, 70.9) | 116.1 at (±53.3, 73.2) | holder, and the head limit on +y |
| To 2w, unlimited | 126.6 | 129.6 | holder |
| To 2w, head ±0.35 rad | 117.4 | 120.2 | holder, head limit on +y |

- The holder's lower edge is the only stop that clips, in every direction. The lens bore, collar, tube, flange,
  window ring, door bore and clamp ring are all slack in the pivot model.
- Extent at deck top, chief ray: y -61.6 to 91.4 (to 70.9 at ±0.35 rad, 85.4 at ±0.40 rad on y); x ±76.5.

Margin from the farthest reachable point to the deck edge, at deck top:

| | Front (y -77.5) | Back (y 167.5) | Left (x -181) | Right (x 125) |
|---|---|---|---|---|
| Chief ray, unlimited, pivot 394.3 | 15.9 | 76.1 | 104.5 | 48.5 |
| Chief ray, head ±0.35 rad | 15.9 | 96.6 | 104.5 | 48.5 |
| To 2w, unlimited | 10.8 | 71.0 | 99.4 | 43.4 |
| Chief ray, pivot 296 (k 0.86) | 8.6 | 48.1 | 86.9 | 30.9 |
| To 2w, pivot 296 | 2.6 | 42.0 | 80.8 | 24.8 |
| Chief ray, pivot 439 (k 0.58) | 17.7 | 83.0 | 108.9 | 52.9 |

- **Floor, walls, lid underside: not reachable** in the pivot model, at any pivot in the repo's range, even to 2w.
  The beam stays inside the deck outline by at least 2.6 mm (front, pivot 296, 2w).
- **But it does not always land on the bed or on aluminum.** See section 6: a 416 stainless pin end in the nozzle
  top, the 304 stage shield (only beyond 0.372 rad on +y), and the 304 hopper when it is not at the right park.
- Any-straight-line bound: 172.6 from the axis at deck top, at (0, 142.6). It passes the deck's front edge by 27.4
  (Ø70 lens exit) to 45.7 (Ø104), reaching the floor strip and the front wall, and the right edge by 4.9 to 13.1.
  Clipped by the lens exit or the collar's Ø80 at the top and the holder at the bottom. I do not think one
  beam can do this (section 2).

## 4. Question 2: holder off, and window and holder both out

Pivot 394.3, deck top; floor-height figure in brackets.

| Case | Farthest from axis | Extent y | Extent x | Margin F / B / L / R | Clipped by |
|---|---|---|---|---|---|
| C2 chief, unlimited | 128.4 at (0, 98.4) [131.3] | -70.6 to 98.4 | ±85.0 | 6.9 / 69.1 / 96.0 / 40.0 | clamp ring Ø90 lower edge z 157.8 (front, sides); window flange Ø88 lower edge z 173.2 (back) |
| C2 chief, ±0.35 rad | 119.3 at (±63.4, 71.0) [121.9] | -70.6 to 71.0 | ±85.0 | 6.9 / 96.5 / 96.0 / 40.0 | same; head limit on +y |
| C2 to 2w, unlimited | 136.2 [139.4] | -77.5 to 106.2 | ±91.9 | 0.0 / 61.3 / 89.1 / 33.1 | same |
| C3 chief, unlimited | 128.9 at (0, 98.9) [131.7] | -70.5 to 98.9 | ±84.7 | 7.0 / 68.7 / 96.3 / 40.3 | same as C2 |
| C3 chief, ±0.35 rad | 119.1 at (±62.6, 71.4) [121.8] | -70.5 to 71.4 | ±84.7 | 7.0 / 96.1 / 96.3 / 40.3 | same; head limit on +y |
| C3 to 2w, unlimited | 135.8 [139.0] | -77.3 to 105.8 | ±91.6 | 0.2 / 61.7 / 89.4 / 33.4 | same |
| C4 chief, unlimited | 132.4 at (0, 102.4) [135.4] | -75.4 to 102.4 | ±90.8 | 2.1 / 65.1 / 90.2 / 34.2 | door bore Ø94, a 304 edge (front, sides); tube lower end (back) |
| C4 to 2w, unlimited | 140.7 [144.0] | -82.6 to 110.7 | ±98.0 | -5.1 / 56.8 / 83.0 / 27.0 | same |

- C2 and C3, pivot 394.3: the chief ray stays on the deck, 6.9 to 7.0 mm inside the front edge. The 2w wing just
  reaches the front edge (0.0 to 0.2 mm), so milliwatts can pass onto the floor strip in front.
- C2 and C3, pivot 296: the chief ray lands 6.3 to 6.7 mm **past** the deck's front edge (y -83.8 to -84.2), on the
  304 floor; to 2w, 15 mm past, and within 2.7 to 3.6 mm of the right edge. At pivot 439 the front margin is 9.9 to 10.0.
- So with the holder off, whether the floor in front of the deck is reachable depends on the lens's exit pupil,
  which the repo only brackets (296 to 439). Walls and lid underside: not reachable in the pivot model.
- C4: the beam clips on the door's bare 304 bore edge. The 2w wing passes the front edge by 5.1 mm.
- Any-straight-line bound, C2: 207.1 from the axis; past the front edge by 58.9 (it meets the front wall), past the back
  edge by 9.6, past the right edge by 40.4. C3: 205.2. C4: 220.9.

## 5. Question 3: mirror reflection off the bare deck

Assumptions: deck top flat and horizontal at z -52.7; raw beam 5 mm 1/e² at the lens, M² 1.1, focus on the powder
plane. Past the focus the 1/e² diameter is 5 x L / 254.4, L the height traveled since the focus. The Gaussian
formula gives the same (w0 38 µm, zR 3.9 mm). On the deck: 1.04 mm. With a 7.5 mm collimator, multiply by 1.5.

The reflected ray continues outward: lid-height point = axis + (F - axis) x (394.3 + 52.7 + 216.5) / 394.3 = 1.683 x.

With the parts on the deck (FT-1, hopper at the right park), chief rays:

| Case | Bare deck the beam can reach | Reflection lands on | From window center (0, -6.5) | 1/e² diameter |
|---|---|---|---|---|
| C1 (same at ±0.35 rad) | only a strip in front of the nozzle: x ±28.3, y -60.6 to -56.1 | door gasket, front run (67 % of those rays); lid underside just behind it (33 %) | 63.5 to 75.1 | 5.2 to 5.3 mm |
| C1 to 2w | adds slivers left of the block (x to -81.5) | also lid underside out to x -124.8, the body flange's underside at the front (z 136.7), the clamp ring's rim | up to 139.7 | 4.8 to 5.3 mm |
| C2, C3 | front strip to y -70.3, and both sides of the block (x -84.5 to 77.7) | gasket front run 34 %, lid underside 30 %, flange underside at the front 28 %, heater leads 4 %, left exhaust union 3 % | lid: up to 141.4; front: up to 93.5 | 4.8 to 5.3 mm on the lid and flange |

- It never goes back up through the window from bare deck in FT-1: the deck near the axis is under the block and
  nozzle. It never reaches a wall.
- The lid underside (304), the front flange (304) and the door gasket (rubber) are the targets. A 5.3 mm spot with
  0.9 x 400 W has a peak of about 3.3 kW/cm².
- Bound with nothing on the deck (bare plate, as before the cassette goes in): lid-height landing up to 156.7 from
  the window center at (-5.9, 150.0) for C1 (147.8 at ±0.35 rad; 167.6 to 2w); 166.9 for C2 and 167.4 for C3 (182 to
  2w). Then points within about 29 mm of the axis do return up through the holder's opening.

## 6. Question 4: what the direct beam can hit that is not aluminum or the bed

Pivot 394.3, chief ray unless said. "r" is the distance from the lens axis.

| What | Material | Where | When |
|---|---|---|---|
| Deflector pin end MK-27f, flush in the nozzle's top | 416 stainless dowel Ø4 (`fab/parts.py:3019`) | (0, -44.5), z 14; r 14.5 | every case, well inside ±0.35 rad |
| Stage shield MK-12: foot, skirt, front edge of the top | 304 sheet 0.91 (`fab/parts.py:2058-2070`) | foot y 77.5 to 80 on the deck, skirt y 80, z -52.7 to -22.8, top y 81 to 81.7; x ±44 (C1), ±56 (C2); r up to 117 to 122 | only beyond 0.372 rad on +y (the ray must clear the collector's back edge). Not at ±0.35 rad; yes at the repo's ±0.40 rad for galvo 2, and unlimited |
| Hopper MK-28, wall and open top | 304 sheet 0.79 | left park (x -64): x -55.5 to -49, z 19 to 95. Right park (76.5): x 61.5 to 62.7, z 36 to 69 | left park: C1 on (5.6 % of the fan). Right park: C2 and C3 only (C1 only the 2w wing). Mid-stroke it covers the plate |
| Argon feed tube, 3/8 in., in front of the nozzle boss | 304, 0.89 wall | x ±4.4, y -64.5 to -60, top z 12.8; r 30 to 35 | C2, C3. In C1 it is 3.0 mm out of reach (0.3 mm to 2w); reached in C1 if the pivot is below about 320 |
| Well-block thermocouple sheath | stainless, 1/16 in. | (-74 to -68, 8.5), z -8; r 81 to 84 | C2, C3; C1 only the 2w wing |
| Well-block heater and TC leads | insulated cable | x 73 to 79 and y 42 to 44, z -20 | C2, C3 (few rays) |
| Silicone cord blade; PEEK base edges of nozzle and collector | silicone; PEEK | x 58 to 61, z 0 to 3; y -24 and y 41, z 0 to 2 | a few rays in every case |
| Zaber stage through the shield's slot | anodized Al (body) | y 84.5 to 92.6, z -31.7 | unlimited only |
| Door bore edge | 304 | Ø94 about (0, -6.5), z 163.8 | C4 only |

Not reached in the pivot model: exhaust stubs, unions and tubes, panel-stud nuts, floor and walls (C1), the lid
underside. The cord clamp MK-28c is hit in every case; `fab/parts.py:3133` makes it 6061, though `ft_model.py:1769`
colors it as dark steel. The overflow cup MK-30 is 6061 and is not reached (the slot wall is in the way).

## 7. The earlier safety-gate reach table (`desktop-lpbf/pareto/safety/`)

`nhz.py:37,92` takes the window's front edge as 45 + 11 = 56 mm in front of the lens axis and gets 86 to 89 mm of
front reach at the powder plane, 96 to 105 mm at the deck (`README.md:613-616`). I think that is wrong twice. The
(0, -11) it read is a world position, not an offset from the lens axis at y -30; and the T3 stack's window is at
(0, -6.5), so the Ø90 ring's front edge is only 21.5 mm in front of the axis. It also left out the cover-slide holder
(front edge 19 mm in front of the axis, 40 mm lower). My front reach from the axis at deck top is 31.6 mm with the
holder (29.8 to 38.9 over the pivot range) and 40.6 mm without (37.6 to 54.2). The deck's front edge is 47.5 mm from
the axis. Its conclusion (feed tube and floor in front reachable) survives only with the holder off.

## What I could not determine

- The lens's real exit pupil and its behavior beyond ±17.7°. The repo brackets the pupil at 296 to 439 mm; several
  answers above flip inside that range.
- The head's hard-stop angle. ±0.35 rad is a typical working range, not a stop. The repo also carries ±0.26 / ±0.40.
- The real lens's exit clear aperture (Ø70 is the CAD's bore; Ø104 the ring opening).
- The shield, leads and tubes are typed as boxes; edges are good to about 1 mm.

## 8. Compared with the audit's check

Read after sections 1 to 7: `checks/fullfield.py` and
`checks/out/fullfield.md`. It uses the same kind of model as my pivot model (chief rays, k 0.58 and 0.86, i.e. pivot
439 and 296), a 1 mm grid, head limits ±0.26 rad (x) and ±0.40 rad (y). To attribute differences I re-typed its logic
in `checks/reach/audit_replay.py` (output `audit_replay_out.txt`). The replay reproduces its numbers
(margins 18.1 / 8.9 / 11.9, lid hits 132.9 / 197.3 / 204.9 / 206.0) and, with the CAD's heights and no head limit at
k 0.645, reproduces mine (front -61.2, back 91.3, farthest 121.3, lid 156.6).

| Quantity | Audit | Mine | Difference | Cause, and who I think is right |
|---|---|---|---|---|
| A (window + holder), front margin of the beam center to the deck edge, k 0.58 / 0.86 | 18.6 / 8.9 | 17.7 / 8.6 (pivot 439 / 296); 15.9 at the CAD's 394.3 | 0.9 / 0.3 | agree; the 0.9 is its 1 mm grid |
| A, floor or wall hit | 0 / 0 | none | none | agree: the holder's lip clips, the beam stays on the deck |
| A, x reach at deck top, k 0.86 | 77.9 (replay; not in its table) | 94.1 | 16 | it caps galvo 1 at ±0.26 rad (`fullfield.py:49`). The repo also says ±0.35 (`config.py:254`), and a failed mirror is bound by neither. Mine is the safer reading. The right margin stays positive either way (30.9) |
| B (holder off), front margin, k 0.58 | 11.9 | 9.9 | 2.0 | lid height, below. Mine |
| B, front, k 0.86 | 0.7 on the deck, and 19 mm² of field on the floor (center 1.1 past the edge in the replay) | 6.7 past the edge | 5.6 | lid height. Same conclusion (304 floor in front reachable), but mine starts at k about 0.77 (pivot 331), not about 0.84 |
| C (window out too), front margin, k 0.58 / 0.86 | 11.9 / 0.7 with 107 mm² on the floor | 10.0 / 6.3 past (my C3 keeps the clamp ring); 9.1 / 10.0 past with its own case definition | 2 to 9 | lid height; and it takes the clamp ring off, which shares the flange's screws (`fab/parts.py:716`), so I keep it |
| Lid underside height | 148.12 (`fullfield.py:44`) | 163.82 | 15.7 | it took the stack from `process/out/ft1t3-optics.json`, which is stale. The CAD at 499a3a4 has 163.82: `cad/ft_model.py:555`, `ef_saginaw.py:226`, `cad/README.md:299-300` ("163.8 / 165.7 ... 148.1 / 150.0 before"), `cad/out/checks.md:214`. Mine |
| Beam 1/e² on the deck / on the lid after the deck | Ø1.04 / Ø4.98 | Ø1.04 / Ø5.29 | 0 / 0.3 | lid height |
| Farthest lid hit from the window center, A, k 0.58 / 0.86 | 133 / 197 | with nothing on the deck and its head limits: 141 / 204 (replay, CAD heights). With FT-1's parts on the deck: 63.5 to 75 (chief ray), 140 (2w wing) | +8 / +7, or much less | lid height adds 6 to 8. Its larger figure counts rays landing behind the block as bare deck; the collector, the 304 stage shield and the stage are there |
| Reflection onto a wall | 0 | none | none | agree |
| Reflection back into the window stack, T3 bed | 0 | none | none | agree |

Disagreements about stainless:

1. **Direct beam on stainless parts (it has none; I have several).** Its header (`fullfield.py:18-19`) says the parts
   it leaves out are thick aluminum or openings onto aluminum. The hopper is 0.79 mm 304 sheet
   (`fab/parts.py:3031-3108`). It also leaves out, without saying so, the stage shield MK-12 (0.91 mm 304,
   `fab/parts.py:2058`), the 416 pin end in the nozzle top (`fab/parts.py:3019`) and the 304 feed tube. With its own
   ±0.40 rad limit on y, the direct beam lands on the shield's foot and skirt (deflection above 0.372 rad on +y,
   case A). With the holder off it lands on the feed tube before it gets to the deck's front edge. I think mine is
   right; these are in the CAD and fab files.
2. **Floor in front of the deck, holder off.** Both say reachable at k 0.86. With the right lid height it is reachable
   from k about 0.77 and by 6.7 mm, not 1.1 mm.
3. **Where the reflection lands.** It calls everything inside the box outline "lid underside (stainless)". At the
   front the reflection lands partly on the door gasket (rubber, y -85 to -69.5) and, with the holder off, on the
   body flange's underside (304, z 136.7), 27 mm below the lid.

Verdict: **agree** on question 1's floor, walls and front margin (within 1 mm). **Disagree** on question 2 by 2 to
6 mm (stale lid height in the audit's check), on the lid spot size and lid-hit distances (same cause), on the x reach
(its ±0.26 rad cap), and on whether the direct beam can land on stainless parts (it can: shield, pin, hopper, feed tube).
