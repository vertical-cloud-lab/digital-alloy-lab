# Before the next run: the atomizer after its port sat open (#668)

One page for the person at the atomizer. The reasons and sources are in [`README.md`](README.md). "SOP" means the
draft in PR #325 (`SOP/atomizer-sop.md`); the later drafts on #251 keep its section 6 step numbers. The leak targets
come from [`atomizer-collection-cup/procedure.md`](../atomizer-collection-cup/procedure.md#4-pressure-and-leak-tests).
Wear the P3 respirator, gloves and a lab coat. **Keep the chilled water off while the chamber is open.**

## 1. Inspect before touching anything
- [ ] Photograph the inside through the port and the door: the back wall (Nov 13's bronze blackened it), the cone
      and its bore, the catch bowl, plate, view port and door seal. No record says the chamber was cleaned after Nov 13.
- [ ] Note what else was open (door? furnace lid?) and anything inside: powder, splashes, shot, white residue, lint,
      insects, rust or damp spots.
- [ ] The cone's KF-50 face has no dent or scratch across the O-ring land. The door, furnace-lid and cone seals have no
      cuts, flat spots or grit.

## 2. Clean, without compressed air
- [ ] Ground wire on. Use the ATEX vacuum first, then the anti-static brushes. Don't use synthetic brushes or plastic
      scoops, which charge up in dry air.
- [ ] Wipe the chamber, the cone and its bore, the view port and the catch bowl with lint-free wipes damp with IPA,
      then every seal and the face it closes on (SOP section 8). Don't use water on aluminum fines (it makes hydrogen).
- [ ] Bag and label what comes out, by alloy. If there's copper residue and the next run is aluminum, do the SOP's
      full clean (about 1 h, SOP section 9). If bronze is fused to a wall, photograph it and ask before scraping.

## 3. Close it
- [ ] Put the cup on the cone (the repaired stock cup, `repair.md`, or B′, `procedure.md` §6), or a KF-50 blank. Use a
      clean centering ring with an FKM O-ring (a new O-ring if the old one is hard, flat or cracked), the clamp
      finger-tight, and the wing nut away from the side port and the water couplings. If a cup goes on for a run,
      put the shields in the cone's mouth.
- [ ] Close the door. Close and latch the furnace lid so nothing hisses. Lower the sealing rod onto the nozzle.

## 4. Pump down and time the 5-minute rise
- [ ] Start up as in SOP 3 (the heat exchanger stays off until SOP 6 step 11, as usual). Then run SOP 6 steps 1–7:
      the furnace's Gas Wash, then the chamber pumped until Chamber Pressure stops falling. Note the reading (about
      −850 mbar; −840 to −860 depending on the weather).
- [ ] `SCREEN`: turn off **Vacuum Valve**, then **Vacuum Pump**. For 5 minutes, film the screen or write down Chamber
      Pressure every 30 s. Rise per minute = (last reading − first) / 5. Compare the first minute with the last.

| The 5 minutes show | Meaning | Next |
|---|---|---|
| A rise of about 0.04 mbar/min or less (0.2 mbar in 5 min, which a whole-mbar display won't show) | tight | **Go** to step 5. Record it as the baseline |
| A bigger rise that slows down: the last minute rises much less than the first | mostly water coming off | Pump 15 min more and repeat. If it's smaller and still slowing, **go** |
| A straight line, over 0.04 mbar/min but well below 25 | a small leak, or the furnace-to-chamber path through the graphite seals, which is normal. With no baseline yet, you can't tell which | Record it as the baseline, soap the joints in step 5 and let the O₂ decide |
| About 25–30 mbar/min, or the gauge won't get near −850 mbar | a leak the size of Nov 13's | **Stop and find the leak.** Don't purge or heat |

## 5. Purge and wash: SOP 6 from step 8 to step 24
- [ ] At step 10 (refilled to +150 mbar), with the sensor bleed flowing (blue cabinet), O₂ falls below 1000 ppm within
      a minute and keeps falling (AMAZEMET's one-minute rule). If it doesn't, **stop and find the leak.**
- [ ] At +150 mbar, soap every joint that was opened (the cone's KF joint, door, lid). No bubbles. Wipe dry.
- [ ] Heat exchanger on (step 11), now that the chamber is closed and under argon. Then the 250 °C wash
      (steps 13–18) and the 500 °C wash (steps 19–24). Write down Oxygen Accurate after each.

| After the 500 °C wash | Next |
|---|---|
| O₂ is at or under 29 ppm (low 20s is ideal) and holds steady at +150 mbar | **Go**: melt as the SOP says |
| O₂ is above 29 ppm but lower after each extra 500 °C wash (steps 20–24) | Still drying out. Keep washing: the first run after weeks idle may need more washes than usual |
| O₂ comes back to the same value after every wash, or climbs while the chamber holds at +150 mbar | **Stop and find the leak.** What was trapped inside falls wash by wash; a leak refills |

Post the photos, the 5-minute readings and the O₂ after each wash in #668, and log the run in #159.
