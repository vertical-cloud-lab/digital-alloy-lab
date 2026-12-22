| Piece | State | Now | Shop h (exp.) | Scatter, MK's max (W/cm²) | Verdict | Why | How |
|---|---|---|---:|---:|---|---|---|
| MK-01 | S1 | CNC mill | 5.2 | 0.05 | **flat (metal)** | carries the X-LSM150B (its mounting face sets the recoater's straightness), the block's standoffs and the overflow cups; 306 x 245, 0.07 m2 of surface in the argon; a printed plate this size warps and holds water | waterjet or laser-cut 10 mm 6061, tap and counterbore by hand (the flat-parts request) |
| MK-02a | S2 | CNC mill | 4.6 | 0.41 | **keep metal** | window seat and O-ring seal; part of the Class 1 beam enclosure; a polished plate's specular return lands on the stack (process README: holder 36-39 %, clamp ring 22-29 %, ring and flange 13-17 %, up to ~340 W) | 6061, black-anodized as the process README suggests |
| MK-02b | S2 | CNC mill | 3.9 | 0.41 | **keep metal** | closes the light path at the tube (2.1 mm beam margin); catches returns and ghosts | 6061 |
| MK-02c | S2 | CNC mill | 2.5 | 0.41 | **keep metal** | takes 22-29 % of a polished plate's return (up to ~340 W, kW/cm2 at the 5 mm beam) | 6061, black-anodized |
| MK-02d | S2 | CNC mill | 2.5 | 0.41 | **keep metal** | takes 36-39 % of a polished plate's return; 2.2 mm from the beam's 2w envelope; fume and spatter | 6061, black-anodized |
| MK-02e | S2 | CNC mill | 2.4 | 0.41 | **keep metal** | as MK-02d | 6061, black-anodized |
| MK-03 | FT-0 | CNC mill | 5.4 | 0.05 | **keep metal** | 200 C, H7 bore, heater holes | 6061 |
| MK-03s | FT-0 | lathe (carbide, slow) or diamond saw + drill | 2.2 | 0.05 | **keep metal** | an M3 clamps the block down through each standoff: ~25 MPa at the hot end; a polymer above its Tg creeps and loosens | Macor (or a bought ceramic spacer) |
| MK-04 | FT-0 | lathe + CNC mill | 7.0 | 0.05 | **keep metal** | 200 C, cartridge bores, rod socket | 6061 |
| MK-05 | FT-0 | lathe + CNC mill | 5.1 | 0.05 | **keep metal** | the alloy is melted onto it | 6061 |
| MK-06a | FT-0 | cut-off saw + lathe + CNC mill | 6.2 | 0.05 | **keep metal** | sliding O-ring seal, carries 2.5 W from the plate, straightness | 304 tube |
| MK-06c | FT-1T3 | cut-off saw + lathe + CNC mill | 6.3 | 0.05 | **keep metal** | as MK-06a | 304 tube |
| MK-06d | FT-1T3 | cut-off saw + lathe + CNC mill | 4.7 | 0.05 | **keep metal** | as MK-06a | 304 tube |
| MK-07 | FT-0 | CNC mill + lathe (4-jaw) | 6.1 | 0.05 | **keep metal** | two O-ring glands on a sliding rod, rated for rough vacuum so it moves to FT-1V unchanged; printed FDM leaks, SLA outgasses in vacuum | 6061 |
| MK-08a | FT-1 | sheet: laser-cut and bent (SendCutSend) | 1.1 | 3.86 | **flat (metal)** | already bent 304 sheet; holds Al powder (conductive and grounded, NFPA 484) | bent sheet as drawn |
| MK-08b | FT-1 | sheet: laser-cut and bent (SendCutSend) | 1.1 | 3.86 | **flat (metal)** | as MK-08a | bent sheet as drawn |
| MK-08c | FT-1 | CNC mill | 4.9 | 3.86 | **keep metal** | touches powder; holds the blade cord; faces the scan field | 6061 (or a bent 304 strip) |
| MK-08d | FT-1 | CNC mill | 4.9 | 3.86 | **flat (metal)** | FEA on the T3 pair (MK-28d/e, the same section): printed, the blade moves 8-104x as far as in 6061 for the same drag (Rigid 10K 8x, PPA-CF 18x, PC 38x, MJF PA12 104x) and the first mode falls from 78 Hz to 8-27 Hz; parked beside the bed, black printed grades average 76-100 C | laser-cut 6061 (8 mm plate), or keep milled |
| MK-08e | FT-1 | CNC mill | 5.0 | 3.86 | **flat (metal)** | as MK-08d: the 8 mm upright is the soft spot even in 6061 | laser-cut 6061 upright and foot, screwed, or keep milled |
| MK-09a | S1 | CNC mill | 7.0 | 0.00 | **flat (metal)** | the gantry's first mode is 61.6 Hz against a 60 Hz minimum; the head weighs 5.8 kg; next to the beam's entrance | waterjet 12 mm 6061 (the flat-parts request) |
| MK-09c | S1 | saw + CNC mill | 3.7 | 0.00 | **keep metal** | joint stiffness sets the 61.6 Hz | 6061 angle |
| MK-09d | S1 | CNC mill | 5.3 | 0.00 | **flat (metal)** | as MK-09a | waterjet 6061 |
| MK-09e | S1 | CNC mill | 5.1 | 0.00 | **flat (metal)** | as MK-09a | waterjet 6061 |
| MK-09f | S1 | CNC mill | 4.8 | 0.00 | **flat (metal)** | as MK-09a | waterjet 6061 |
| MK-10a | S2 | saw + lathe + CNC mill + slitting saw | 6.6 | 0.00 | **keep metal** | the beam enclosure; the slide's ghosts focus on its wall (44 kW/cm2 per watt of ghost); 9-10 % of a polished plate's return; carries the stray-beam thermostats | 6061 tube |
| MK-10c | S2 | CNC mill | 5.4 | 0.00 | **keep metal** | clamps the lens; ghosts at the lens's nose; beam enclosure | 6061 |
| MK-11a | FT-0 | CNC mill | 6.4 | 2.79 | **keep metal** | on the 200 C block 10 mm from the build area: scatter, spatter, plume; the slot's 4 mm sets the gas sheet | 6061 as drawn; or DMLS AlSi10Mg from a service, $60-82 and 7-17 business days (Craftcloud, 2026-12-11), leaving ~1 h of shop (face the base, ream, tap; estimate), but FT-0 needs it by working day 9: only the fastest offer, ordered on day 0, makes it |
| MK-11b | FT-0 | CNC mill | 6.4 | 2.79 | **keep metal** | as MK-11a, and it swallows the fume and spatter | 6061 as drawn; or DMLS AlSi10Mg, as MK-11a |
| MK-12 | FT-1 | sheet: laser-cut and bent (SendCutSend) | 0.8 | 0.05 | **flat (metal)** | already bent 304; powder falls on it | bent sheet as drawn |
| MK-15a | FT-1 | CNC mill | 4.8 | 0.05 | **flat (metal)** | a 180 x 297 x 10 plate: as a flat part it is a cut profile; printed it is ~530 cm3 and 1-2 days | waterjet 10 mm 6061 |
| MK-15b | FT-1 | CNC mill | 3.6 | 0.05 | **keep metal** | FEA: printed plate and riser move 6-33 um under 10 N on the riser, against 0.8 um in 6061 (7.5-40x softer); the rod's O-ring friction (estimated 5-20 N) would move the plate by a fifth of a 30 um layer to more than one, and the screws' preload creeps out of a polymer | 6061 (or a stack of waterjet plates) |
| MK-15c | FT-1 | CNC mill + saw slit | 6.7 | 0.05 | **keep metal** | the acoustic-emission sensor needs a metal path; rod clamp square to 0.02 mm | 6061 |
| MK-16 | FT-0 | CNC mill | 3.5 | 0.05 | **flat (metal)** | hot powder and spatter from the recoater; Al powder (conductive) | bent 304 or 6061 sheet |
| MK-17 | FT-0 | buy | 0.1 | 0.00 | **buy** | bought | bought collar |
| MK-17b | FT-0 | sheet: laser-cut and bent (SendCutSend) | 0.8 | 0.00 | **print** | outside the box, holds the heater leads' terminal block; ~41-50 C beside the gland; light load; FT-0 only | PC (or PETG), 3 walls, heat-set M3 inserts; in-house |
| MK-18a | S1 | CNC mill | 3.7 | 0.00 | **print** | S1 has only the guide laser (no full power, no box); holds the target plate at the focal plane to ~0.2 mm | PETG or PC, in-house; a ribbed shell, not the solid block; label it 'guide laser only' |
| MK-18b | S1 | sheet: laser-cut (SendCutSend) or bandsaw + mill; anodise outside | 0.8 | 0.00 | **keep metal** | the anodized target itself | 6061 sheet, black-anodized (laser-cut) |
| MK-19 | FT-0 | CNC mill | 4.7 | 0.00 | **flat (metal)** | window seat and seal in the enclosure wall; diffuse 1070 nm on the inner face; little to gain (4.7 h for 3) | laser-cut 6061 ring and a flat gasket, or keep milled; SLA would work but adds the outgassing and laser-guard questions |
| MK-20a | FT-0 | lathe | 1.6 | 0.00 | **print** | outside the box; ~40 C; holds a 12 mm post (camera ~0.2-0.3 kg); bonded with epoxy | PC or PETG with an M6 heat-set insert (or a printed M6 boss and a bought insert); in-house |
| MK-20c | FT-0 | lathe + sine vise | 3.4 | 0.00 | **print** | outside the box, behind the lens; light load; needs to be opaque and hold 1.42 / 2.87 / 2.48 deg to +-0.2 deg (fab MK-20c) | black PC or PETG on a 0.2 mm nozzle with the C-mount threads printed and chased, or SLA black resin; saves the lathe and the outside anodizing |
| MK-22a | S1 | CNC mill | 3.7 | 0.00 | **keep metal** | the dichroic leaks some 1070 nm into this branch; alignment of the photodiode on the head | 6061 (Thorlabs cage parts bought) |
| MK-22b | S1 | CNC mill + saw slit | 6.6 | 0.00 | **keep metal** | holds the 400 W collimator: pointing stability and heat | 6061 |
| MK-24 | FT-1T3 | CNC mill + wire EDM (outside service, estimate) | 7.3 | 0.05 | **keep metal** | 200 C, the bore by wire EDM | 6061 |
| MK-24s | FT-1T3 | lathe (carbide, slow) or diamond saw + drill | 2.2 | 0.05 | **keep metal** | as MK-03s | Macor |
| MK-25 | FT-1T3 | CNC mill | 5.6 | 0.05 | **keep metal** | 200 C | 6061 |
| MK-26 | FT-1T3 | CNC mill | 3.9 | 0.05 | **keep metal** | the alloy is melted onto them | 6061 |
| MK-27a | FT-1T3 | CNC mill | 7.0 | 1.30 | **keep metal** | FEA: a printed body's exit face, 10 mm from the near blank, reaches 131-187 C against 54 C in 6061 (150-222 C in the bounding case), and its lowest 2 mm about 74 C; spatter lands on that face, what it outgasses crosses the melt pool next, and FDM won't hold the 30 Ø1.5 holes | 6061 as drawn; or DMLS AlSi10Mg from a service, $60-84 and 7-17 business days (Craftcloud, 2026-12-11), well before the T3 bars in weeks 6-7, leaving ~1 h of shop (face the base that seals on the PEEK, ream the 30 holes, tap; estimate) instead of 7.0 h. Print an SLA or FDM copy for a cold-flow anemometer check |
| MK-27b | FT-1T3 | CNC mill | 2.5 | 1.30 | **keep metal** | already a polymer: 197-199 C on the block; a 2 mm printed plate is porous and not flat enough | PEEK sheet, milled (or waterjet) |
| MK-27c | FT-1T3 | CNC mill | 8.1 | 1.30 | **keep metal** | as MK-27a, and it takes the fume and spatter | 6061 as drawn; or DMLS AlSi10Mg, as MK-27a (8.1 h machined); a printed copy for the cold-flow check |
| MK-27d | FT-1T3 | CNC mill | 2.4 | 1.30 | **keep metal** | as MK-27b | PEEK sheet |
| MK-27e | FT-1T3 | hand: cut from bought wire cloth | 0.8 | 1.30 | **buy** | woven wire cloth, cut by hand | bought cloth |
| MK-27f | FT-1T3 | buy | 0.1 | 1.30 | **buy** | a dowel | bought |
| MK-28a | FT-1T3 | sheet: laser-cut and bent (SendCutSend) | 1.3 | 1.31 | **flat (metal)** | bent 304; Al powder | bent sheet as drawn |
| MK-28b | FT-1T3 | sheet: laser-cut and bent (SendCutSend) | 0.8 | 1.31 | **flat (metal)** | bent 304; Al powder | bent sheet as drawn |
| MK-28c | FT-1T3 | CNC mill | 4.9 | 1.31 | **keep metal** | the brightest scatter of any recoater part (the first bounce at grazing range); touches powder; holds the blade cord | 6061 (or a bent 304 strip) |
| MK-28d | FT-1T3 | CNC mill | 4.9 | 1.31 | **flat (metal)** | FEA: printed, the blade moves 8-104x as far as in 6061 for the same drag, 12-157 um per newton against 1.5, and the first mode falls from 78 Hz to 8-27 Hz; black printed grades average 76-100 C parked beside the bed | laser-cut 8 mm 6061, or keep milled |
| MK-28e | FT-1T3 | CNC mill | 5.2 | 1.31 | **flat (metal)** | as MK-28d | laser-cut 6061 upright and foot, or keep milled |
| MK-29a | FT-1T3 | lathe + CNC mill | 4.4 | 0.00 | **keep metal** | 200 C, H7 fits both ways | 6061 |
| MK-29b | FT-1T3 | lathe + CNC mill | 4.9 | 0.00 | **keep metal** | the alloy is melted onto them | 6061 |
| MK-29c | FT-1T3 | lathe + CNC mill | 6.9 | 0.00 | **keep metal** | 200 C | 6061 |
| MK-29d | FT-1T3 | CNC mill | 2.3 | 0.00 | **keep metal** | inside the hopper in the powder: conductive and grounded (NFPA 484); set the 30 mm dose width | 6061 (or bent 304) |
| MK-30 | FT-1T3 | CNC mill | 3.5 | 0.05 | **flat (metal)** | hot powder and spatter; Al powder | bent 304 or 6061 sheet |

| Verdict | Pieces | Shop h now, low / expected / high |
|---|---:|---|
| keep metal | 37 | 85.1 / 176.0 / 277.9 |
| flat (metal) | 18 | 32.0 / 68.9 / 94.5 |
| print | 4 | 7.6 / 9.4 / 13.9 |
| buy | 3 | 0.8 / 1.0 / 1.3 |
