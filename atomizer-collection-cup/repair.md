# Repairing the stock glass cup (#269)

The Nov 13 run burned three EPDM seals in AMAZEMET's glass cup and cracked its borosilicate tube. The steel parts
(KF flange, reducer, valve body, plates, tie rods, guard, splash plate) can be reused. This page lists the steps in
[`cad/img/repair_stock.gif`](cad/img/repair_stock.gif) (full size: `repair_stock.mp4`). Parts, links and prices are
in [`BOM.md`](BOM.md), section "Repairing the stock glass cup" ($260.33 in generic parts, once the measurements
below match).

The repaired cup is the same design that failed on Nov 13: its valve seat and glass seals still sit where hot
metal lands. Use it with the shields in, the splash plate the right way round, and the plate stop rule from the
Nov 13 analysis, or use B′ (`README.md`) for copper alloys.

## What has to be replaced

| Part | Damage | Where the new one comes from |
|---|---|---|
| Glass tube, borosilicate, about 96–100 mm OD × 5–6 mm wall × about 110 mm, ground ends | cracked; a piece broke out of the top rim | the spares kit first (training video 9, 36:58: "You have spare glass ... and the seal under the glass"); else AMAZEMET, or tube from `BOM.md` cut and ground to the old one's length |
| Top and bottom glass seals (EPDM, per AMAZEMET) | burnt to a white crust | the spares kit (at least the seal under the glass); else AMAZEMET; generic options in `BOM.md` once the grooves are measured |
| Valve seat (EPDM) of the sanitary butterfly valve | burnt first: it sits right under the inlet | AMAZEMET, or a standard seat in `BOM.md` once the valve's size is known |
| KF-50 centring ring and O-ring at the cone joint | not reported damaged; check it | replace if the O-ring is hard, flattened or cracked (`BOM.md`) |

AMAZEMET offered replacement seals and a whole glass container (Sterling's comment in #269, 2026-12-05).

## Measure first (with calipers on the old parts)

Generic parts only fit if these match. Write the numbers in the issue before ordering:
1. **Glass:** OD, wall and length, and whether the ends are ground flat.
2. **Glass seals:** ID, OD and thickness of a new one from the spares kit (or what's left of the old ones), and each
   plate's groove ID, OD and depth.
3. **Valve:** any size marking on the body (DN50 / DN65, 2 in / 2-1/2 in) or a maker's name; the seat's ID, OD and
   height; the stem's diameter; the body's face-to-face.
4. **Splash plate:** mark which way it faces in the bore (Gage, 2026-11-19: it was in 180° from where it should
   be), so it only goes back one way.

## Steps

1. **Take it apart** on a bench, with gloves (sharp glass, and the white residue: wipe it wet and wear a P3
   respirator, as in the Nov 13 analysis):
   - undo the four acorn nuts on the tie rods;
   - lift the top plate, valve and reducer off the tie rods in one piece;
   - lift off the perforated guard, then the cracked glass;
   - pick the burnt seals out of both grooves. Clean the grooves without scratching them.
2. **Replace the valve seat.** Undo the bolts that hold the valve body's two halves together and lift the upper
   half; the disc and stem come out with the seat. Work the burnt seat off, fit the new one over the disc and
   stem (soapy water helps) with the stem holes lined up, close the halves and tighten the bolts evenly. The lever
   must turn freely and the closed valve must seal. If the seat isn't a standard size, replace the whole valve
   (`BOM.md`, fallback line).
3. **New seals and glass.** Seat the new seals in both grooves, clean and dry. Stand the new glass in the bottom
   seal, centred: the glass must not touch metal anywhere. Put the guard back on.
4. **Splash plate** turned the way Gage's comment says, then lower the top assembly over the tie rods onto the glass.
5. **Tighten** the acorn nuts in a cross pattern (1, 3, 2, 4 around the circle, so each nut is followed by the one
   opposite), a quarter turn at a time, until the seals are just compressed. Uneven tie-rod torque after the
   Nov 11 reassembly is one of the suspects for how the glass cracked. If AMAZEMET gives a torque, use theirs.
6. **Install:** shields in the cone's mouth (one for aluminium, more for copper alloys), a centring ring on the
   cone's flange, then lift the cup and clamp at the same time (two people), finger-tight.
7. **Leak-test before the next run:** pump down, valve the pump off and log the gauge for 5 minutes against the
   baseline (`procedure.md`, tests: a Nov 13-size leak climbs about 25–30 mbar/min), then soap the joints at
   +150 mbar. The cup's top joint was never leak-checked after the Nov 11 reassembly.
