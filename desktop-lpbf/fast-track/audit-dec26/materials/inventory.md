# FT-1 materials inventory: counts and flags

Made by `inventory.py` from `fab/out/pieces.json` (79 made pieces) and `shop/out/jan4-final.csv` (549 lines that aren't dropped). Every row is in [`inventory.csv`](inventory.csv); the reasons are in [`README.md`](README.md).

| Verdict | Rows |
|---|---:|
| right | 528 |
| right, note | 37 |
| not stated | 35 |
| watch | 13 |
| flag | 9 |
| n/a | 4 |
| change | 2 |

## Change or watch

| Id | Kind | Material | Verdict | Note |
|---|---|---|---|---|
| MK-27a | made | 6061-T6511 | watch | 6061 is right. The joint isn't: the block under the PEEK grows 0.38-0.48 mm more than the body across the two M2 x 16 at x ±64, which bends each screw about 3-4.3 times past its elastic limit every heat, and the PEEK shears its RTV seal about 0.27 mm at the ends (calcs.md 9). Fit the screws at the inner edge of their holes and torque them lightly so the heads slide, or fix one end and slot the other; leave the RTV out |
| MK-27c | made | 6061-T6511 | watch | 6061 is right. The joint isn't: the block under the PEEK grows 0.38-0.48 mm more than the body across the two M2 x 16 at x ±64, which bends each screw about 3-4.3 times past its elastic limit every heat, and the PEEK shears its RTV seal about 0.27 mm at the ends (calcs.md 9). Fit the screws at the inner edge of their holes and torque them lightly so the heads slide, or fix one end and slot the other; leave the RTV out |
| MK-27b | made | PEEK, unfilled, 2.0 mm extruded sheet | watch | unfilled PEEK above its 143 °C Tg on the hot face creeps a little under the M2s (2-5 MPa): the slot moves 15 µm or less, but much of the clamp goes. Retighten once after the first heat; a conical spring washer holds it. GF30 PEEK helps only with a thin RTV film (calcs.md 4) |
| MK-27d | made | PEEK, unfilled, 2.0 mm extruded sheet | watch | unfilled PEEK above its 143 °C Tg on the hot face creeps a little under the M2s (2-5 MPa): the slot moves 15 µm or less, but much of the clamp goes. Retighten once after the first heat; a conical spring washer holds it. GF30 PEEK helps only with a thin RTV film (calcs.md 4) |
| MK-27f | made | 416 stainless dowel pin, hardened | watch | 416 hardened is the least corrosion-resistant stainless; a deflector needs no hardness: 316 or 18-8 when convenient |
| L338 | bought | PEEK, unfilled, 2 mm sheet | watch | see MK-27b |
| L363 | bought | 18-8 SHCS M2 x 6 | watch | see MK-27b |
| L364 | bought | 18-8 SHCS M2 x 16 | watch | see MK-27a: bent sideways each heat |
| L289 | bought | polyester lacing tape, wax finish (A-A-52081 finish B: 15-32 % microcrystalline wax) | change | the wax melts and can drip into the gap under the block (its vapor pressure is too low to fog the optics). Lace only 150 mm or more from the block, or use a waxless tape (Techflex LT4-S2-FD-NT750, fiberglass, PTFE finish, $121.87). Not Kapton 5413 (see L172) |
| L401 | bought | 2-core cable, mPPE jacket, -40 to 80 °C | watch | 71 °C still-air box is within 9 K of its rating: keep the box fan (or the 45 °C box-air hold) on |
| L378 | bought | Permatex 81630 Ultra Red RTV silicone, −54 to 343 °C intermittent (Fastenal); SDS: calcium carbonate and iron oxide fillers, 10-30 % each, mild odor (cure chemistry not stated) | watch | on MK-27b and d it lines the T3 nozzle's and collector's gas channels, so it is the largest silicone source in the gas that crosses the bed, and the PEEK shears it about 0.27 mm at the ends every heat (150-300 % strain), so it is also the joint's likely first failure (calcs.md 9). Leave it off that joint and let the 0.03 flat faces seal by clamp (a leak there is argon into argon); if it goes on, bake it at 200 °C before the first build and change the cover slide. Keep the tube for the hoppers, cord clamps and MK-29d, which run at box temperature; use the FKM gasket, not RTV, on MK-02a. Fastenal's text cites MIL-A-46106B (an acetic-acid cure), but that is the older Hi-Temp Red's; 81630's SDS lists no acetic acid |
| L287 | bought | E-glass fiber rope (binder not stated) | change | glass fibers shed into the powder (Freemelt US 11214004, Boeing US 11897032); the squeeze is light, so scoring is a lesser risk. PTFE is no sure fix (grows about 2 mm round the ring hot, charges against Al, leaves AlF3 if shed). Keep L287 and try a high-temperature felt and a PTFE braid beside it at FT-0 (MSC 88025515, aramid, 425 °F, $19.52; MSC 31939903 or 31951817, PTFE, $131.22 or $89.13; read Jan 2) |
| L361 | bought | 416 stainless dowel, hardened | watch | see MK-27f |
| L015 | bought | OptiShield II inhibitor (ONLY IF the laser's manual asks) | watch | the loop already mixes brass and bronze with stainless; if the laser's or the head's manual lists aluminum wetted parts, copper from the brass plates out on the aluminum and pits it even where they don't touch, so isolation doesn't help: buy it then, unless the manual forbids additives |
| L402 | bought | vibration motor (PICK) | watch | a small brushed motor's rating is often 60 °C: check its data against the 71 °C still-air box, or keep the fan on |

## Where the sources disagree, or the material isn't stated

| Id | Kind | Material (as stated) | Note |
|---|---|---|---|
| MK-10a | made | 6061-T6 tube 3-3/4 x 0.125 in. | pieces.json still says 3-3/4 x 0.125 in. tube; the list buys 4 x 0.250 in. (L043) and PR 680 redraws it for that |
| MK-17b | made | 5052-H32 aluminium sheet 0.080 in. (2.03) | printed in PC per the cut order and printed/README.md, but parts.py and its drawing still say 5052 sheet |
| MK-18a | made | 6061-T6511 | printed in PC per the cut order, but parts.py and its drawing still say 6061; label it 'guide laser only' |
| MK-20a | made | 6061-T6511 | printed per the cut order; parts.py and its drawing still say 6061 |
| MK-20c | made | 6061-T6511, black anodized | printed per the cut order; parts.py and its drawing still say 6061 black anodized |
| L293 | bought | brass solenoid valves (seal elastomer not stated) | seal material not stated (ASCO 8262 class is usually NBR or FKM); either is fine for dry argon at room temperature |
| L290 | bought | type K probe, 304 sheath | the model and PROCEDURE.md name KMTXL-062U-6 (Super OMEGACLAD XL sheath); the list buys KMTSS-062U-6 (304). Both suit 200 °C |
| L303 | bought | type K probes, 304 sheath | as L290 |
| L334 | bought | brass solenoid valve (seal not stated) | as L293 |

## Bought lines whose words don't name a material (35)

None of these touches powder, argon at temperature, the beam or the cooling water as far as the list says; each was read for that. Listed so none is missed.

| Id | Status | Line |
|---|---|---|
| A8-A64-PR-506 | BUY | BYU-built dead-weight pallet relief on the door's top: stock for the body, cap and pallet (drawings/relief-*)  |
| L259 | BUY | Emergency stop legend plate, yellow, for a 22 mm E-stop (behind the station's mushroom) |
| A8-A46-PR-506 | BUY | End plate for X4 (Phoenix D-UTTB 2,5, blue; the gray 3074376 is out of stock) (wiring W07, issue 488) |
| C14-RS422 | BUY | RS-422 line driver AM26C31IN (DIP), two: bench fallback for the XY2-100 link |
| MON6-SOCKET | BUY | Labfacility IM-K-FS miniature in-line socket, type K, IEC green: three (bom-full B0445's two, and one for the  |
| L207 | BUY | HARTING 09670090344 D-sub metal hood, 9 positions, with jackscrews |
| L208 | BUY | HARTING 09670250344 D-sub metal hood, 25 positions, with jackscrews |
| C14-RS422R | BUY | RS-422 line receiver AM26C32IN (DIP), two |
| L248 | BUY | Operation key for the D4NS, straight, Omron D4DS-K1 |
| L250 | BUY | Bimetal thermostat, 75 C, normally closed, TO-220, Sensata-Airpax 67L075 |
| L386 | BUY | Finger guard for 120 mm fans, ebm-papst LZ30-4 |
| R6-JACKPOST | BUY | Jack posts, 4-40 female screwlocks: J2's DB-25 shell to the box's wall |
| C18-BUFFER | BUY | Quad buffer 74AHCT125, DIP-14: the Teensy's STEP, DIR and ENA into the CL42T's opto inputs, powered from the T |
| L265 | BUY | Thermal (fax) paper roll or laser burn paper, for the low-power check of the beam's place on the lens holder a |
| L244 | BUY | BYU-built piston: closed-loop NEMA 17 kit, 52 N·cm, 1000-line encoder, CL42T driver (1-CL42T-S05-V41) |
| L399 | BUY | Heat-resistant gloves, Showa 8814 Charguard, to 500 F, large (pair) |
| A8-G6 | ONLY IF | Percent-range O2 transmitter for the box (a second OX-6) |
| A8-K11-tool | ONLY IF | Surface roughness comparator plate, 22 specimens: the seal faces' Ra |
| A8-P2-powder | HOLD | AlSi10Mg powder, 20-63 um, 10 kg (two 5 kg containers) |
| L374 | HOLD | BYU-built piston: SFU1204 C7 ball screw kit, 250 mm, end-machined, with nut housing, BK10/BF10 supports and co |
| L376 | HOLD | BYU-built piston: flexible jaw couplers, 2-pack |
| L221 | HOLD | Mates for the laser's INTERLOCK and RESET M12 receptacles |
| L263 | HOLD | A30's J3 (gate, 0-10 V) to the laser's DA-15 and MODULATION BNC |
| L339 | HOLD | Flame-resistant lab coat, Bulwark KNL2, Nomex IIIA, royal blue (size per person) |
| L329 | HOLD | Header wall bracket for the 9103310, with its U-bolt (Harris 9103308), bolted to the stand's panel |
| L333 | HOLD | Station valve, 1/2 NPT male x CGA 580, the 25GX's nut on its outlet (Harris 9005700) |
| M-TALL-HEATERS | HOLD | Tall Ø40 module: cartridge heaters, 24 V 50 W, Ø6 x 20 mm |
| L154 | HOLD | BSPP adapters from the laser's water fittings to the loop's 3/8 in. hose (thread and size read the working day |
| G4-T3-EXHAUST | HOLD | T3 exhaust at 86 L/min: a check valve cracking at 2 mbar or less, or a HEPA housing with 3/4 NPT ports, and mo |
| L214 | HOLD | Key L-bracket, 3 mm aluminum, 30 wide (ef_safety.key_bracket), for the lid or door key |
| L212 | HOLD | Laser safety glasses, Universal frame, OD 7+ and EN 207 D LB6 at >950-1080 nm, 59 % VLT |
| D1-KIT | PICK | Between-build kit: a non-sparking pan under 70 mm wide and a scoop under 18 mm wide (for the 80 mm block, the  |
| F5-ELBOWS | PICK | Elbow fittings for the Kentek dump's two 1/4 in. BSPP back ports, 10 mm push-in, so the dump stands low with i |
| P3-SHELF | STOCK | Shelf at block-top height under the T3 lasing park (x -64), from shop aluminum stock, on two tapped holes in t |
| M-BLANKS | STOCK | Opaque metal blanks with gaskets for any port bore cut before its window exists |
