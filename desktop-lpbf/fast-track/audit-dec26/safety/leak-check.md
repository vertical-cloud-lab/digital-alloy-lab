# Check of the lid leak-pressure test advice

**Where this file comes from.** Written by a helper agent at the end of the seventh pass (about 4:32 to 4:38
elapsed). Its brief quoted my advice for the lid leak test as it then stood (check 6 under "When the box arrives"
in the [`README.md`](README.md): the argon line through a needle valve, a 0.7 m water tube as "its own relief")
and asked it to check every number with its own calculation, to say whether the tube really is a relief, and to
name the smallest change that makes the test safe against a wrongly set valve. It did not see my own calculation
([`checks/leak_test_relief.py`](checks/leak_test_relief.py)), which I wrote while it ran. The two agree within a
few percent on what the tube passes and what the valve delivers (its tube figures are in standard L/min, mine in
room L/min). Its settling pressures above a few hundred millibar differ from mine, because it treats the gas as
compressible and I do not; both say the same thing, that a narrow tube is no relief. It is the helper's text,
unedited except for the script's path and this note. What it led to: correction 20 and the rewritten check 6.

**Verdict**
1. Safe as written only if the valve is set right. Every number in the advice checks out, but nothing in it limits the flow if the needle valve is opened wide: the box then rises 16 to 130 mbar a second, too fast to react to.
2. "Its own relief" is true only for a wide tube: 12.7 mm bore (any case tried), or 10 mm bore up to 1 m. It is false for 4 mm bore (box settles at 0.09 to 1.8 bar) and for 6 mm bore with any valve of Cv 0.2 or more.
3. One change: drive the test with a source that cannot outrun the tube (a small aquarium air pump or a hand bulb; the test does not need argon), and make the water tube 10 mm bore or more with no narrower fitting in its path.

Script: [`checks/leak_check/leak.py`](checks/leak_check/leak.py). Everything below is *calculated* unless marked.

## 1. The numbers in the advice

| Item | Advice | Mine | Formula and assumptions |
|---|---|---|---|
| Free volume | n/a | 25.1 L | outside dimensions, empty box (true volume a few % less) |
| Rise at 2 L/min | 1.2 mbar/s | 1.14 (room L/min); 1.34 to 1.44 (standard L/min); up to 1.9 if adiabatic argon | dp/dt = P Q / V, P = 85.7 kPa, isothermal |
| 0.7 m of water | about 70 mbar | 68.6 mbar | rho g h |
| Lid force at 60 mbar | 500 to 750 N | 496 N (inside collar), 743 N (whole door) | p A |
| Bow, 14 ga, 406 x 305 wall | 1 to 3 mm | 0.84 mm (clamped edges) to 2.85 mm (simply supported) | linear plate theory: Navier series (SS), Roark coefficient (clamped) |
| Bow, 16 ga | n/a | 1.7 to 5.8 mm linear | same |
| Stress at 60 mbar | "well inside" | 14 ga: 65 MPa; 16 ga: 105 MPa; 304 yield 205 MPa | beta q b^2 / t^2, beta 0.42 to 0.43 |

Small-deflection theory holds only to a bow of about half the thickness. The clamped 14 ga case (w/t 0.44) is valid; the simply supported one (w/t 1.5) and both 16 ga cases (w/t 1.1 to 3.9) are not. Adding membrane stretch (rough) gives 0.8 to 1.3 mm for 14 ga and 1.2 to 1.6 mm for 16 ga, with 40 to 80 MPa. So "1 to 3 mm" and "well inside what the box takes" stand at 60 mbar.

## 2. Is the tube its own relief?

Tube capacity once dry, at 68.6 mbar, in standard L/min (1 atm, 60 F; multiply by 1.2 for L/min at room conditions). Formula: isothermal pipe flow, mdot^2 = A^2 (p1^2 - p2^2) / (R T (f L/d + K + 2 ln(p1/p2))), Blasius f, K = 1.5 (entry 0.5, exit 1.0).

| Bore | Argon, 1 m | Argon, 2 m | Air, 1 m | Air, 2 m |
|---|---|---|---|---|
| 4 mm | 20 | 14 | 24 | 17 |
| 6 mm | 56 | 41 | 66 | 49 |
| 10 mm | 197 | 153 | 233 | 180 |
| 12.7 mm | 348 | 278 | 410 | 327 |

Supply with the valve wide open, 30 psig (2.925 bar abs in Provo), choked. Formula: q = 0.471 N2 Cv p1 sqrt(1/(Gg T1)), N2 = 6950 for std L/min, bar abs, K. This is the high-pressure-drop gas equation of Swagelok's valve sizing bulletin (MS-06-84), cited from memory. Cross-check against an ideal choked nozzle with Cd A taken from the definition of Cv: 52 against 48 (argon) and 58 against 56 (air) at Cv 0.1, so it agrees within 8%.

| Cv | 0.05 | 0.1 | 0.2 | 0.4 |
|---|---|---|---|---|
| Argon, std L/min | 24 | 48 | 95 | 190 |
| Air, std L/min | 28 | 56 | 112 | 224 |
| Box rise, mbar/s | 16 | 32 | 65 | 130 |

Pressure the box settles at, mbar gauge, argon, dry tube, no lid leak (air is within 1%). Bold = above 68.6 mbar, so the claim fails.

| Tube | Cv 0.05 | Cv 0.1 | Cv 0.2 | Cv 0.4 |
|---|---|---|---|---|
| 4 mm, 1 m | **93** | **303** | **888** | **1619** |
| 4 mm, 2 m | **164** | **496** | **1204** | **1779** |
| 6 mm, 1 m | 15 | 51 | **175** | **576** |
| 6 mm, 2 m | 26 | **88** | **285** | **834** |
| 10 mm, 1 m | 1 | 5 | 18 | 64 |
| 10 mm, 2 m | 2 | 9 | 29 | **102** |
| 12.7 mm, 1 m | 0 | 2 | 6 | 22 |
| 12.7 mm, 2 m | 1 | 3 | 10 | 35 |

The narrowest point in the relief path counts as the bore. A 4 mm fitting 30 mm long passes only 46 std L/min of argon at 68.6 mbar, so a wide tube on a 1/4 in. tee or barb behaves like the 4 to 6 mm rows.

## 3. What could hurt the person

| Box pressure | Lid force (collar to door) | Energy that can go into the lid (argon) | Largest 14 ga wall |
|---|---|---|---|
| 60 mbar | 0.5 to 0.74 kN | 3 J | 40 to 61 MPa, elastic |
| 345 mbar | 2.9 to 4.3 kN | 89 J | at about first yield at the edges; may keep a small bow |
| 1.0 bar | 8.3 to 12.4 kN | 590 J | yields at the edges, bulges |
| 1.6 to 1.8 bar (4 mm tube, Cv 0.4) | 13 to 22 kN | about 1.3 to 1.6 kJ (interpolated) | permanent bulge; no burst by this estimate |

- Energy is the net work on the lid (isentropic expansion minus the work against the room air). The usual vessel formulas give more: 92 J isentropic and 226 J Brode at 60 mbar.
- A door of about 2.3 kg (estimated) could leave at up to 1.6 m/s from 60 mbar and 9 m/s from 345 mbar if a clamp let go. Stand at the hinge side, never over the lid, and wear glasses.
- Yield: the linear formula puts first yield at 190 mbar (14 ga) and 115 to 120 mbar (16 ga). With membrane stretch it is about 310 to 325 mbar for clamped edges. Membrane-only burst is about 13 bar (14 ga) and 10 bar (16 ga). I am sure of these only to a factor of 2. Seams, hinge and clamps would fail before the sheet, and I have no rating for them.
- Clamps and hinge, if four clamps and the hinge share the load evenly: 100 to 150 N each at 60 mbar, 570 to 850 N at 345 mbar, 2.7 to 4.4 kN at 1.6 to 1.8 bar.
- Water: 9 mL (4 mm bore) to 89 mL (12.7 mm bore) leaves the tube in a spurt. Point the open end into a bucket, away from faces and electrics.
- Argon: 1.8 L takes the box to 60 mbar, and the whole test uses perhaps 10 to 20 L. A wide-open valve gives up to 190 L/min; ten minutes of that in a 50 m3 room (assumed size) lowers oxygen from 20.9% to about 20.1%. Not a hazard unless a cylinder empties unattended in a small closed room.

## 4. Making it safe against a wrong valve setting

| Option | Numbers | Comment |
|---|---|---|
| Aquarium air pump | 1 to 4 L/min free flow, 100 to 250 mbar dead-head (*typical, from memory, not a data sheet*) | cannot outrun even a 4 mm tube (20 std L/min) |
| Hand bulb | 30 to 50 mL a squeeze (*typical*), so 40 to 60 squeezes for 1.8 L | slowest and safest; can exceed 300 mbar, so keep the tube |
| Wider water tube | 12.7 mm bore, 1 m or less, including tee and barbs | settles at 22 mbar or less up to Cv 0.4 |
| Fixed orifice at the regulator | 0.5 mm (0.020 in.) passes 3.6 to 5.7 std L/min of argon at 30 psig (Cd 0.6 to 0.95); 0.6 mm passes 5 to 8 | choked-nozzle formula; keeps argon if argon is wanted |

My choice: run the test on air from a small aquarium pump or a hand bulb, and keep the 0.7 m water tube at 10 mm bore or more. The pump cannot push more than a few liters a minute or much more than 0.2 bar whatever anyone does with a valve, and the water tube is a second limit that does not depend on the pump. If it must be argon from the cylinder, fit a 0.5 mm orifice at the regulator outlet and use a 12.7 mm bore tube: two limits, neither of which needs a correct valve setting.

## 5. Other points in the advice

- Tee outside the box: fine for reading. At 2 L/min a 4 mm x 50 mm bulkhead drops 14 Pa (0.14 mbar, 1.4 mm of water). It also helps relief, because the tube vents the supply before the bulkhead. But the tee branch and barb are then part of the relief bore.
- "0.7 m tall" is ambiguous. A U-tube blows at the smaller of leg height and twice the fill height: fill it to at least 0.35 m, because 0.30 m of fill blows at 59 mbar, below the 60 mbar stop. A dip tube in a jar relieves at its immersion depth, not its height. A riser from a reservoir holds 68.6 mbar until the reservoir empties. A wide tube may bubble instead of blowing clear, which is still a relief.
- The advice does not say how to see "first leaks". At 2 L/min a leak smaller than 2 L/min only slows the rise. Close the valve at each step and watch the level for 30 to 60 s: a 0.1 L/min leak drops it 3.4 mbar (34 mm) a minute. Use soap solution on the gasket to find where.
- Temperature moves the reading 2.9 mbar (29 mm of water) per kelvin: keep hands and sun off the box during a hold.
- "Go in steps" is not a safeguard against a wide-open valve: 60 to 345 mbar takes 2 to 18 s.
- An air-calibrated flowmeter reads argon about 15% high (*from memory*: square root of the density ratio).

## Not checked, or taken from memory

- From memory: the Swagelok formula and N2 = 6950; Roark's clamped-plate coefficients (alpha 0.0213, beta 0.418 at a/b 1.33); Timoshenko's square-membrane coefficients (0.802, 0.396), used with the short half-side; 304 properties (E 193 GPa, yield 205 MPa, tensile 515 MPa); gas viscosities; pump, bulb and metering-valve figures.
- The large-deflection numbers are a one-term bending-plus-membrane estimate, not a nonlinear plate solution.
- Settle pressures above about 600 mbar are rough (isothermal pipe formula, exit capped at Mach 1, subcritical supply formula).
- The tube was modeled dry. While water is still leaving it passes less, and I did not model that.
- Not checked: PR 506's model, the real gauge of the box, clamp, hinge, gasket and weld strength, and the regulator's own flow limit (assumed not limiting).
