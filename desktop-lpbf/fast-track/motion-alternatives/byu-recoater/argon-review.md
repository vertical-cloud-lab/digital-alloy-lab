# Argon and powder review of the BYU-built recoater, concept v1 (2026-12-19)

This checks concept v1 (two MGN12H rails on the back face of a vertical 6061 rail plate, a ball screw behind the
carriage, the motor outside the left wall through a sealed shaft, covers over the module) against Sterling's rules
for dry argon and AlSi10Mg powder. Each rule gets what the concept does, what still breaks it, and the fix.

Every number is labeled **published** (a maker's sheet, a paper or FT-1's own config; numbered sources at the end),
**model** (arithmetic on published numbers, in [`review_calcs.py`](review_calcs.py) and
[`purge_model.py`](purge_model.py), outputs in [`out/`](out/)) or **estimate** (no source). "Snippet" means the value
came from a search result, not a page read; check it before ordering.

## Where the final CAD stands against this review (added after commit 51b4812c)

The review was written against concept v1 while the CAD was being drawn. The CAD in [`cad/`](cad/) took most of its
fixes. Where the two differ, the CAD and this table are current; the sections below keep the concept's numbers.

| Finding | What the final CAD does | Still open |
|---|---|---|
| 1. Sweep the pocket | Purge branch G9t: a 1/8 in. 316 tube from a new bulkhead in the left wall (y 175, z −40) into the left end cover. The covered pocket measures 0.92 L of gas in the CAD (1.30 L gross less 0.38 L of parts), close to the 1.0 L modeled in §8 | The tee and needle valve outside the box (BOM rows), and setting 1.5 L/min on the bench |
| 2. Rail plate material and fixing | MK-41 is 416 stainless, 10 × 60.85 mm, its front face at y 76.5 (22.5 mm behind the T3 block, not 40). It is screwed to the 6061 base plate at its left end only; the other four foot screws run in x-slots in MK-40, and the right end plate's three screws in x-slots in MK-41 (Belleville washers on all seven). Bow in z: 1.0 µm/K over 300 mm as first drawn (case F1, 0.13 µm/K over the bed), 2.7 µm/K with the base plate screwed to the deck as well (F1d, an upper bound), about 0 with the slots (F2), if the Belleville washers let them slip; sideways 1.6 µm/K ([`out/review_calcs.md`](out/review_calcs.md)) | An FE of the plate's curl (§7) was not run |
| 3. Hidden polymers | The January build uses the MGN12H blocks, the SFU1610 nut, the BK12 and the DW-AS-623 sensors as bought: flush the grease, take the nut's wipers off, check each for plastic on arrival | THK RSR12M1N blocks, a full-metal sensor and PTFE cordsets need quotes. They are the "later" rows of the BOM, for the box version if T3 or the moisture reading asks for them |
| 4. Brushed vibration motor | Not changed: it belongs to the hopper, which the BYU design keeps as drawn. Flagged in the README; the bench tests dose AlSi10Mg by hand | A brushless vibrator for the hopper (a base-design change) |
| 5. Lead | SFU1610, 10 mm lead, is the default; the SFU1204 (4 mm) is the drawn fallback | – |
| 6. Lubricant | GPL 205 on the rails, screw and bearings, after a solvent flush; the same on the shaft lip seals and the face O-ring for January | Krytox LVP on the seals (2 oz, $159-218) is a later upgrade |
| Motor | Outside: a second CL42T on a 6061 plate below the gantry's side brace, driving the seal shaft through a 1:1 GT2 belt | – |
| Grounding | S17 braid (McMaster 69925K32, tinned copper, 229 mm) from the sensor holder bar to the carriage's back | A short jumper across the breakaway (not drawn); stainless braid instead of tinned copper if Sterling wants no Cu or Sn in the box |
| Powder | Bent 304 covers in two halves, PTFE 0.25 mm lips over the slot, FKM wipers in 304 retainers on both blocks' ends, a cover over the floating bearing | FKM lips (§5 prefers them to PTFE): try both in T2 |
| Thermal settling | – | A thermocouple on the rail plate (PTFE-insulated) and the rule "start the first layer when it holds within 0.5 K for 10 min" |

## Short answer: what changes the design

Already met: the guide is beside the bed (behind it on the deck), not under it; the motor and driver are outside;
home and over-travel are inductive; the carriage is strapped to the box; the rails sit behind a wall. The rest:

1. **Sweep the covered pocket with argon, or vent it.** As drawn (lips on the slot, fitted covers), the pocket holds
   about 1 L of air that leaks out for an hour or more (model).
   - The purge to 100 ppm takes 8-40 min instead of 4.4, depending on how tight the covers turn out. The worst is a
     pocket that empties in 20-50 min.
   - A tight pocket still adds about 58 ppm at 20 L/min an hour in. That is about 230 ppm at the 5 L/min idle and
     about 580 ppm at a 2 L/min loop bleed.
   - Fix: tee 1.5 L/min off the purge line into the pocket's left end plate. That gives 3.2 / 4.7 min to
     1000 / 100 ppm, and the outflow through the slot keeps fines out.
2. **Make the rail plate from 430 (or 410/416) stainless, not 6061, and fix it to the deck at one end only.**
   - Steel rails on a 6061 plate bow 9 µm per kelvin over 300 mm (model): 143 µm through the warm-up.
   - On a vertical face that bow goes sideways only if the plate is free. The concept bolts its foot to the deck,
     which holds the foot while the top curls (an FE should check this).
   - A 430 plate cuts the bow to 0.9 µm/K. Bolting it along its length to the 6061 deck would add 2.4 µm/K in z, so
     fix one end and let the other slide.
3. **Replace the hidden polymers.**
   - Swap the MGN12H for THK RSR12M1N (published). It is the high-temperature type, with SUS304 end plates and
     "high temperature rubber" seals, 150 °C, on the same 20 × 20 M3 pattern.
   - Swap the ball nut's plastic wipers and returns for a steel-tube-return nut, or use a lead screw with a PEEK nut.
   - Use stainless bearings with metal shields and steel cages, a full-metal sensor, PTFE-jacketed cordsets, and
     stainless glands with FKM seals.
   - As bought, the module's polymers and PVC cordsets add about 10 ppm H₂O at 20 L/min after 1 h (2.4 at 86 L/min),
     a little more than the powder's 7 (1.6) and about the used Zaber's 11. Substituted, under 0.1 ppm (model on
     estimates).
4. **The hopper's vibration motor is a PMDC motor inside the box** (snippet), and a 130-size PMDC motor is normally
   brushed (inference). That breaks the no-brushes rule, and graphite brushes wear fast in dry gas (published, GE
   patent). Flag it to the hopper's owner.
5. **Use the 10 mm lead.** The two FKM shaft lip seals need 0.03-0.10 N·m (estimate), 6-19 % of the motor's 0.52 N·m.
   On the 4 mm lead they turn 2.5 times faster: at a 104 mm/s return, 5-16 W of seal heat instead of 2-6.5 W
   (at the BYU stage's 40 mm/s return, 1.9-6.3 W instead of 0.8-2.5 W).
6. **Lubricant:**
   - Krytox LVP on the shaft seals and the face O-ring (1 × 10⁻¹³ torr at 20 °C, published).
   - Krytox GPL 205 or Braycote 601EF as a thin film on the rails, screw and bearings.
   - Watch for PFPE breakdown on fresh metal from worn-in powder (Nye).

## 1. Materials (rule: inside the box, metal, PTFE, PEEK and FKM only)

**The concept:** metal frame and covers, FKM wipers, shaft seals and O-ring, PTFE or FKM lip strips, PFPE grease, the motor and
driver outside.

**What still breaks the rule:** the bought parts' hidden polymers, the sensors' faces and cables, the glands, the
factory greases, and the hopper's vibration motor.

### 1.1 The BYU module, as bought

Water at saturation is immersion in water at 23 °C (ASTM D570 or ISO 62). It is the most a part could hold; at 50 % RH
it holds about a third of that (PA66 2.6 % against 8.5 %) or less (POM 0.3 % [23]). The purge model uses the 50 % RH values.

| Part | Material | Mass (g) | Water at saturation (%) | Water it could hold (mg) | Verdict | Substitute |
|---|---|---:|---:|---:|---|---|
| MGN12H end caps (4) | "end cap" plastic, not named by HIWIN [1]; POM likely (estimate) | 4 (estimate) | 0.9, POM [22] | 36 | breaks | THK RSR12M1N/V: SUS304 end plates, balls SUS440C, 150 °C [2] |
| MGN12H ball retainers (4) | "retainer" [1]; plastic or wire, not stated | 1.2 (estimate) | 0.9 if POM | 11 | check on arrival | as above |
| MGN12H end seals (4) | rubber on a steel plate; NBR likely (estimate) | 1.2 (estimate) | about 1, nitrile (snippet [29]); vacuum mass loss 1-3.5 % [30] | 12-42 | breaks | FKM wipers cut from sheet (concept), or RSR-M1's seals |
| MGN12 rail-hole caps (option) | plastic [1] | 1 | – | – | leave out | open holes vent the screws |
| SFU ball-nut wipers (2) | plastic, not published (PA or POM, estimate) | 3 (estimate) | 8.5 if PA66 [24] | 255 | breaks | no wipers, the covers keep powder off; or FKM |
| SFU ball-nut return parts | plastic end deflectors, not published (estimate) | 2 (estimate) | 8.5 if PA66 | 170 | breaks | a nut with steel return tubes, or a lead screw with a PEEK nut (0.45 % [27]) |
| BK10/FK10 bearings | angular-contact pair, preloaded [33]; cage and lip seals not published | 1.5 polymer (estimate) | 1-8.5 | 15-130 | check | stainless, metal-shielded (ZZ), steel cages; housing lip seals out or FKM |
| BF10/FF10 bearing | 6000ZZ or 608ZZ, metal shields [33] | 0 | 0 | 0 | OK if the cage is steel | – |
| Factory grease: blocks, nut, bearings | not stated by HIWIN; mineral oil and lithium soap (estimate) | 1-3 | – | – | breaks (lubricant rule) | flush, PFPE (§2) |
| Bellows coupling, inside | aluminum hubs, stainless bellows | 20 | 0 | 0 | OK | – |
| Jaw coupling, outside | aluminum, PU spider | – | – | – | outside: OK | – |
| Inductive M8 sensors (2), DW-AS-623-M8-001 | 304 housing, M8 plug [11]; face not confirmed (the M18 sibling's face is PEEK, snippet) | 3 polymer (estimate) | 0.5 if PBT [25], 0.45 if PEEK [27] | 15 | check the face | Contrinex DW-AS-703-M8-001 "Full Inox": one-piece stainless, face AISI 303 (snippet [12]) |
| M8 cordsets, 2 × 0.5 m inside | PVC jacket (AutomationDirect CD08-0A-020-A1, `bom.csv` B05) | 11 | about 1.5 (estimate; no source found) | 165 | breaks, and its core carries room air (§3) | PTFE-jacketed M8 cordsets: Turck HT-SKP3-2/S2430 [14], Escha 8039972 [15] (snippets) |
| Cable gland: none new; the cordsets use the box's existing M20 gland, in the box with either stage | nylon body, as the box's other glands in `parts.csv` E8; TPE or NBR insert (estimate) | 7 | 6.7-9, PA6 (snippet, BASF range) | 470-630 | breaks, but not added by the module | stainless gland, PVDF insert, FKM seal: HUMMEL HSK-INOX-PVDF 1676120051, M12, 2-5 mm (snippet [16]); or a potted M8 bulkhead [17] |
| Slot lip strips | PTFE or FKM | 10 | < 0.01, PTFE (24 h, snippet [26]) | ≤ 5 | OK | – |
| Shaft lip seals (2, `bom.csv` B08) and face O-ring | FKM | 2 | low; vacuum mass loss 0.07-0.09 % [30] | 2 | OK | – |
| Breakaway magnets (2) | NdFeB, Ni-Cu-Ni plating | 10 | 0 | 0 | OK; heat grade | SH/UH grade or SmCo (N grades are rated to about 80 °C, estimate; the box is 71 °C without its fan) |
| Breakaway balls and pins | 440C balls; 52100 pins (hardened steel, bare: a PFPE film keeps them from rusting in air) | – | 0 | 0 | OK | strap across it (§4) |
| On the arm, existing: vibration motor QFF-130DHVZ-12290 | PMDC (snippet [20]): brushes, plastic end bell (estimate) | 3 polymer (estimate) | – | 30-250 | breaks: brushes and polymer | a brushless vibrator or a coil-and-magnet actuator; outside this module |
| On the hopper, existing: 3 mm cord | silicone (VMQ) | 1 | not found | – | not on the list | FKM cord (`low-profile.md` lists both) |

**Total as bought:** about 35-40 g of polymer and grease, holding up to 1.2-1.7 g of water at saturation. With the
substitutions that drops to the FKM and PTFE parts, about 15 g, holding a few mg.

### 1.2 The used Zaber X-LSM150A, if it stays in the box (estimates unless marked)

Published: 2-phase stepper, built-in controller, "Locking 4-pin M8" data, 24-48 V on a "2-pin screw terminal",
0.41 kg, 0-50 °C, "Vacuum compatible: No" [21]. Zaber's vacuum version (X-LSM150A-SV1) uses "Teflon flying leads"
and is left un-anodized, since "the anodized layer creates a porous surface that traps gasses and moisture" [21].

| Part | Material | Mass (g) | Water at saturation (%) | Water it could hold (mg) | Verdict | Substitute |
|---|---|---:|---:|---:|---|---|
| Stepper: bobbins, slot liners, leads | PA66, PBT or PET, enamel | 4 | up to 8.5 [24] | up to 340 | breaks | none inside the stage |
| Built-in controller PCB | FR-4 with parts and solder mask | 12 | 0.15 at 24 h [28]; saturation higher | 18+ | breaks: electronics and polymer | none (whether -SV1 keeps it inside: not confirmed) |
| M8 data and power connectors | PBT or PA | 4 | 0.5-8.5 | 20-340 | breaks | -SV1's Teflon flying leads [21] |
| Cordset and power lead, about 0.5 m inside | PUR | 6-11 | about 1.5 (estimate) | 90-165 | breaks, and its core carries room air | PTFE leads to a potted bulkhead |
| Lead-screw nut and internal plastics | POM or PTFE-filled, not published | 3 | 0.9 if POM | 27 | breaks | none |
| Lead screw and guide grease | not published for the standard stage | 1-2 | – | – | breaks the lubricant rule | -SV1's "vacuum compatible lubricant" [21] |
| Body | aluminum; finish not confirmed, likely anodized | about 300 | – | – | Zaber's own vacuum note above | -SV1 is un-anodized [21] |

The Zaber puts about 30 g of polymer and electronics in the box. In the purge model it adds 11 ppm H₂O at
20 L/min after 1 h (2.6 at 86 L/min), against the substituted BYU module's 0.08.

## 2. Lubricant (rule: a thin film of low-outgassing grease, rated for the heat)

**The concept:** flush the factory grease, then PFPE.

**What still breaks the rule:** the grade isn't named, and PFPE has one known weakness here.

| Grease | Base oil and thickener | Range | Vapor pressure | Evaporation | Source |
|---|---|---|---|---|---|
| Krytox LVP | PFPE (MW 9500), fluorocarbon thickener | −15 to 300 °C | 1.0 × 10⁻¹³ torr at 20 °C; 1.0 × 10⁻⁵ at 200 °C | < 0.3 %, 22 h at 200 °C | [5], read |
| Krytox GPL 205 / 206 / 207 | PFPE, PTFE | −36 to 204 / −36 to 260 / −30 to 288 °C | not confirmed | not confirmed | snippets [6] |
| Braycote 601EF | Brayco 815Z PFPE, PTFE | −80 to 204 °C | 4 × 10⁻¹³ torr at 20 °C, 3 × 10⁻⁹ at 100 °C | 0.87 %, 22 h at 204 °C | [7], read; used on the Shuttle and satellites |
| Fomblin RT15 / Y VAC3 | PFPE, PTFE | −20 to 200 °C | not confirmed (an SDS bound only) | – | snippets [8] |

**The temperatures:**
- Every moving part sits in the box air: 35-39 °C with the fan and 71 °C without (requirements R12).
- The T3 block's back face (200 °C) is about 40 mm in front of the concept's rail plate (model: `ft_model.py` T3
  well at y −37..54; the plate's front face at y 95). The rails are behind 12.7 mm of plate.
- A bare 6061 face at that distance takes about 0.26 W from the block by radiation (model, ε 0.08; review_calcs
  §4). That warms the plate by about 0.13 K, so nothing in the mechanism comes near 100 °C.
- The final CAD's 416 plate is 22.5 mm from the block, with ε about 0.2: about 0.50 W, warming its middle by about
  0.33 K (model). Still nowhere near the greases' ratings, and steady through a build.
- Every grease above is rated over 200 °C. Their vapor pressures at 40-70 °C are many decades below a mineral-oil
  grease's (estimate for the mineral grease), so they shouldn't film the cover slide.

**Which grease where:**
- **The shaft lip seals and the face O-ring:** Krytox LVP, a smear. It has the lowest vapor pressure. A stiff grease suits
  a slow seal.
- **Rails, blocks, ball screw, bearings:** Krytox GPL 205 or Braycote 601EF, a thin film, not packed. Grease that
  stands proud collects powder into a paste.
- **Flush first.** Remove the factory grease with a solvent before applying PFPE: PFPE doesn't mix with hydrocarbon
  grease.

**The weakness: PFPE breaks down catalytically.** Nye: it is "caused by the Lewis acid sites that exist on metal
surfaces", is "more likely to occur under boundary lubrication conditions", and is driven by "elevated localized
temperatures at asperity contacts and wear debris" [9]. Nye doesn't name aluminum.
- The risk (inference): AlSi10Mg fines crushed in a ball contact are exactly fresh metal and wear debris under
  boundary lubrication.
- Keep powder out (§5), and look for darkened, thickened grease at each inspection.
- If it shows, a dry-film guide is the way out. THK SR-MS uses an "S-Compound Film … fully dry lubricant", to
  10⁻⁶ Pa and 150 °C, all stainless, but only in sizes 15 and 20 [3]; a size 15 fits the 60 mm plate. Sputtered MoS₂
  runs at 0.005-0.05 friction in vacuum or inert gas, against 0.15-0.30 in humid air [10], so dry argon suits it.

## 3. Electrical (rule: no brushes and no switch contacts inside; argon arcs more easily)

**The concept:** the motor and driver outside. Inside: two inductive M8 sensors at 24 V, their cables out through
the box's existing M20 gland.

**Why argon arcs more easily (Paschen):** the lowest DC voltage that can break down a gap is 327 V in air, at
pd = 7.5 × 10⁻⁶ m·atm, and 137 V in argon, at about 12 µm at 1 atm [18] (uncited on that page; Lieberman's table
wasn't read). In mm gaps at 1 atm argon breaks down at about 0.2 times air's voltage (snippet, not confirmed).

**The voltages in the box, and what they mean:** 24 V for the sensors, 12 V for the vibration motor and 24 V for the
heaters; the 48 V motor supply stays outside. None can break down any gap: all are under argon's 137 V minimum.
- What can still arc in argon:
  - **Inductive kicks.** A coil switched off without a clamp can ring to hundreds of volts. Between 137 and 327 V,
    a µm gap flashes over in argon but not in air. The piston and hopper board's drivers have TVS and fuses on their
    supplies.
  - **Drawn arcs** at contacts that open under current: switches, relays and brushes. Their minimum arc voltage is
    near 12 V for most metals (estimate).
- **The vibration motor is the one item that breaks this rule** (brushed by inference): its brushes draw an arc at
  every commutation. GE found graphite brushes "wear at a great rate producing the wear-dust" in vacuum, that nitrogen
  "show[s] no lubricant effect", and that brushes run with negligible wear only "at water vapor pressures above
  3 mm. Hg" [19]: about 4,000 ppm, against the box's 3-20 ppm (inference for argon). Metal brushes still arc.

**Sensors and cables:**
- **Full metal.** Contrinex DW-AS-703-M8-001 "Full Inox": one-piece stainless housing, face V2A/AISI 303, M8 3-pin,
  −25 to +70 °C (snippet [12]). The AutomationDirect DW-AS-713-M8-001 is also stainless, 6 mm non-flush (read [13]),
  but its face material isn't stated.
- The 70 °C rating is at the edge of the 71 °C no-fan box. The fan or the supervisor's 45 °C box-air hold covers it.
- **Cables.** Use PTFE or FEP jackets: Turck HT-SKP3-2/S2430, an M8 female cordset with a "PTFE sheath" [14]; Escha
  8039972, M8 to M8, PTFE, −20 to +150 °C [15] (both snippets).
- **Break the cable's core at the wall.** A gland on a continuous cable leaves the core open to room air, and water
  then permeates the jacket into the box: about 1.3 ppm at 20 L/min for 1 m of PVC (5 for PUR), 0.03 ppm for FEP
  (model). Use an FKM-sealed stainless gland (HUMMEL HSK-INOX-PVDF 1676120051, snippet [16]) on a PTFE cable, or a potted M8
  bulkhead: Binder 09 3403 00 03 is "potted", IP67/IP69K, −40 to 85 °C, but its contact body is "PA black" [17], so
  mount it with the PA insert facing out.
- **PVDF** (the HUMMEL gland's insert) is a fluoropolymer, but it isn't on Sterling's list. Ask him.

## 4. Grounding (S17)

**The concept:** a flexible ground strap from the carriage and hopper to the frame and box.

**The path:**
hopper (304) → arm and bracket (bare 6061) → kinematic breakaway (balls in V-grooves, magnet-held) → carriage plate
→ [blocks and nut: balls in grease, unreliable] → **strap** → rail plate → deck → box (304) → the box's PE stud.

**Target:** ≤ 0.1 Ω from the hopper to the box's PE stud, at both ends of travel. This is the vacuum SOP's bonding
check (`low-profile.md` §5). NFPA 77 would accept far more for static, but 0.1 Ω shows a bad joint.

**The strap:**
- A flat 304 or 316 stainless braid, about 10 mm², 300 mm long, in a rolling U-loop (bend radius 25 mm or more):
  about 0.02 Ω (model: 0.74 µΩ·m × 0.3 m / 10 mm²). Not tinned copper: no Cu or Sn near Al powder.
- Clamp it under stainless screws with toothed washers on bare metal: no anodize on a ground path.
- A second short braid across the breakaway, since magnet-held balls in grease are not a reliable contact.
- It flexes twice a layer: about 1,000-2,000 times a build (estimate). Check it at each powder change.
- **Measure** with a 4-wire meter at commissioning and after every hopper swap.

## 5. Powder (rule: a wiper or bellows on the rail, a cover on the screw)

**The concept:** the rail plate is a solid wall facing the bed; a bent 304 top cover has a slot lined with PTFE or
FKM lips; end plates and a 304 back cover close the rest; FKM wipers replace the blocks' NBR seals.

**What still breaks the rule:** the lipped pocket purges slowly (§8), and the lips leak fines at the bracket, where
they open around it.

**Fix: sweep the pocket.** 1.5 L/min through about 30 mm² of lip gap leaves the slot at about 0.8 m/s (model). A
20 µm Al grain settles at 0.026 m/s (model, Stokes: 2670 kg/m³, μ 2.27 × 10⁻⁵ Pa·s). So fines can't settle into the
slot while the sweep runs.
- The outflow is upward, 55 mm or more behind the bed's back edge, and weak against the 2.5 m/s cross-flow.
- If a bench test shows fines in the pocket anyway, leave the sweep on through the build from the always-on bleed.
- **FKM lips beat PTFE strips:** PTFE is stiff and doesn't follow the bracket.

**What fines do to recirculating ball guides:**
- NSK lists "Intrusion of foreign matter" as a cause of wear and of flaking, and the fix it gives is "Improve the
  sealing capability" [4].
- AlSi10Mg is soft, but each grain carries an oxide skin and hard Si (estimate). In grease the grains make a lapping
  paste that wears the end seals first, then the raceways. Agglomerates can jam the plastic return paths.
- The first sign is friction that changes stroke to stroke. That is blade height at the µm level (R5: 3-5 µm), so
  log the stroke current. The piston and hopper board measures the recoater's 48 V supply current on every stroke.
- **Inspect at each powder change:** wipe the rails and look at the wipers.

## 6. Heat (rule: the motor outside, or inside only if its few watts check out in argon)

**Motor outside (the concept): the seal is the heat source** (model, [`out/review_calcs.md`](out/review_calcs.md) §3).
- Two FKM lip seals (`bom.csv` B08) on the Ø10 shaft: 0.03-0.10 N·m (estimate, 3-10 N of drag each), against a stroke torque of
  0.0013 N·m (4 mm lead) or 0.0034 N·m (10 mm lead).
- **10 mm lead:** 4 rev/s at 40 mm/s, 0.13 m/s at the seal, 0.8-2.5 W. On the BYU stage that is both strokes,
  since it returns at 40 mm/s too (R6). At ftctl's 104 mm/s return it would be 10.4 rev/s and 2.0-6.5 W.
- **4 mm lead:** 10 and 26 rev/s, 0.31-0.82 m/s at the seal, 1.9-16.3 W.
- Averaged over a layer that is a watt or less. It goes into the seal housing and the wall.
- The motor's torque falls with speed: at 26 rev/s (1,560 rpm) the seal takes a large share of what a NEMA 17 has
  left (estimate). **Use the 10 mm lead.**
- Measure the seal torque on the bench with a spring scale on a lever before the drawing is final.

**Motor inside: its watts against argon** (model, §2 of `out/review_calcs.md`):
- The closed-loop CL42T cuts current at light load, so the case dissipates about 2-8 W (estimate).
- Worked case, 5 W in argon at 39 °C. Argon at about 333 K (NIST [32]): k = 0.0194 W/m·K, ν = 1.70 × 10⁻⁵ m²/s,
  α = 2.55 × 10⁻⁵ m²/s, Pr = 0.67. On the 42 mm faces at ΔT = 41 K, Ra = gβΔT L³/(να) = 2.1 × 10⁵; Churchill-Chu
  gives Nu = 11.6 and h = Nu k/L = 5.4 W/m²K (air: 7.4). Radiation (black paint, ε 0.85, estimate) adds 7.1 W/m²K
  in either gas. Over 98 cm², ΔT = 5 / ((5.4 + 7.1) × 0.0098) = 41 K: the case runs at 80 °C (air 74 °C), and at
  107 °C without the fan (71 °C box).
- **Conduction:** with the flange bolted to a 6061 end plate (about 1.5 W/K, estimate), the case runs only 3 K over
  the box. So conduction, not the gas, sets the case temperature, and argon costs about 6 K over air on a
  free-standing motor.
- **The heat checks out; the polymer rule doesn't.** Inside, the motor brings its encoder (PCB and plastic cover),
  leads and connector into the box. Keep it outside.

## 7. Thermal growth (rule: mount the rail so that growth moves the blade sideways)

**Model:** [`review_calcs.py`](review_calcs.py), plane sections in both directions, rails bonded to the plate (an
upper bound). Cases F1, F1d and F2 in [`out/review_calcs.md`](out/review_calcs.md) are the final CAD's plate (416,
10 × 60.85 mm, on the 6061 base plate, which F1d also screws to the deck); the table below is the concept's. 6061: E 68.9 GPa, CTE 23.2 µm/m·K [31]. Rails: CTE 11.8 µm/m·K (THK's rail steel [2]), E 200 GPa. 430
stainless: CTE 10.4 µm/m·K [31]. Rail 12 × 8 mm; plate 300 × 60 × 12.7 mm; rails centered 15 and 45 mm above the
plate's foot (estimates). "Over the bed" is the chord over the T3 plate's 112 mm (`ft_model.py`).

**Hand check (V1, per kelvin):** Δα = 11.4 µm/m·K; EA = 52.5 MN (plate) and 38.4 MN (two rails);
ΣEI = 9.1 × 10⁸ N·mm²; centroid spacing d = 10.35 mm. Rail force P = Δα / (1/EA₁ + 1/EA₂ + d²/ΣEI) = 70 N; curvature
κ = P d / ΣEI = 8.0 × 10⁻⁷ /mm; sagitta over 300 mm = κ L²/8 = 9.0 µm.

| Case | Bow sideways (y), 300 mm / over the bed, per K | Bow in z (the blade), 300 mm / over the bed, per K | Warm-up, 22 → 38 °C (16 K), 300 mm |
|---|---|---|---|
| V1 concept: 6061 on edge, rails on the back face, plate free | 9.0 / 1.25 µm | 0 (rails symmetric) | 143 µm sideways |
| V2 as V1, rails 3 mm off center | 8.9 / 1.25 µm | 0.1 / 0.01 µm | 1.5 µm in z |
| V3 as V1, foot bolted shear-tight to the 6061 deck | 0.1 / 0.01 µm | 1.0 / 0.14 µm | 16 µm in z |
| V4 as V1, 25.4 mm plate | 4.4 / 0.61 µm | 0 | 70 µm sideways |
| H1 6061 lying flat, rails on top, plate free | 0 | 9.0 / 1.25 µm | 143 µm in z |
| H2 as H1, bolted flat to the deck | 0 | 4.1 / 0.58 µm | 66 µm in z |
| S1 430 stainless on edge, plate free | 0.9 / 0.13 µm | 0 | 14 µm sideways |
| S2 430 on edge, foot bolted shear-tight to the 6061 deck | 0.3 / 0.04 µm | 2.4 / 0.33 µm | 38 µm in z |

**What it means:**
- **Horizontal face (H):** the bow goes straight into the blade: 0.6-1.25 µm/K over the bed (1.2-2.5 µm for a 2 K
  change in a build), and 9-20 µm through the warm-up. R4 says a steady bow cancels after the first layers; a
  changing one doesn't.
- **Vertical face (V):** the free bow goes sideways, which the blade doesn't see.
  - But the concept bolts the plate's foot to the deck. Shear-tight (V3), the deck holds the whole section: y bow
    about 0, and 0.14 µm/K in z over the bed.
  - In a real plate the foot is held and the top is not. The plate's ends then curl in y, the top rail more than the
    bottom one, and the carriage rolls near the ends of travel. A roll θ moves the blade, about 100 mm in front of
    the rails, by 100 mm × θ.
  - The beam model can't give this; an FE (CalculiX, as `struct.md`) should. A rough upper bound, from the top rail
    bowing freely while the bottom doesn't: 0.3 mrad/K of roll, or about 4 µm/K at the blade over the bed
    (estimate). The real curl sits near the ends of travel, so the bed should see less.
- **Screw slip:** bonding V1's rails needs 70 N/K at the screws, 1,120 N through the warm-up (model). The end M3
  screws may slip in the warm-up and leave a bow that differs from build to build.
- **Gradients:** 1 K from the foot to the top of the plate on edge bows it 4.3 µm in z over 300 mm (0.6 µm over the
  bed); 0.1 K through a flat plate gives 2.1 / 0.3 µm.

**Fix:**
- **430 (or 410/416) stainless for the rail plate,** CTE 10.4 against the rails' 11.8. The free bow drops tenfold
  (S1: 0.9 µm/K sideways, nothing in z).
- **Fix one end plate to the deck and let the other slide** (slotted holes under Belleville washers, or a flexure).
  Bolting a steel plate along its length to the 6061 deck (S2) brings back 2.4 µm/K in z.
  - The final CAD does this between the 416 rail plate and the 6061 base plate: round hole at the left end, x-slots
    elsewhere (F2). The base plate and the deck are both 6061, so they need no slots.
- **Start the first layer only once the frame is steady:** a thermocouple on the rail plate, within 0.5 K of its
  last 10 min. The X-VSR platform took 85 min to settle in `thermal.md`.
- **Keep the plate's front face bare** (ε about 0.08) so the block's radiation stays near 0.26 W.

## 8. Purge (rule: count the dead volume and crevices in the purge time)

**Model:** [`purge_model.py`](purge_model.py), output [`out/purge_model.md`](out/purge_model.md).
- **The box:** 23.6 L at 20 L/min with FT-1's purge mixing factor 0.48: 3.0 min to 1000 ppm (CFD 3.1); 4.4 min to
  100 ppm against the CFD's own tail of about 4.9. Each dead volume trades gas with its parent at V/τ.
- **The pocket:** about 1.0 L of gas (330 × 65 × 62 mm less its parts, estimate).
- **Its exchange** (estimates): tight lips and fitted covers 0.01 L/min, a round middle (diffusion alone through
  5-10 mm² of 5 mm long gaps gives 0.001-0.002 L/min, with D_O₂-Ar = 2 × 10⁻⁵ m²/s as `o2_budget.py`; a stack flow
  through the same gaps, argon in low and air out high, 0.1-0.2); loose covers 0.1 L/min; vented by a 5 mm gap
  under the back cover, 1 L/min (a guess; buoyant, 0.2-2.5 L/min, set by the top cover's lips once the argon
  layers); swept, 1.5 L/min off the purge line.
- **Crevices** (estimates): 40 blind tapped holes with screws, 1.2 cm³, τ 40 min (diffusion along the threads);
  voids in the blocks, nut and bearings, 4 cm³, τ 5 min.
- **The Zaber's body:** 15-50 cm³, τ 5-60 min (`o2_budget.py`'s X-LSM100B estimate, scaled up).

| Case | To 1000 ppm (min) | To 100 ppm (min) | The stage still adds, at 10 / 30 / 60 min (ppm at 20 L/min) |
|---|---:|---:|---|
| box alone | 3.0 | 4.4 | 0 |
| Zaber, 15 cm³, τ 5 min | 3.1 | 4.5 | 4.8 / 0.09 / 0 |
| Zaber, 50 cm³, τ 60 min | 3.1 | 4.5 | 7.5 / 5.3 / 3.2 |
| BYU, no covers (crevices only) | 3.0 | 4.3 | 1.5 / 0.17 / 0.07 |
| BYU, covered, tight lips (concept) | 2.9 | **7.8** | **95 / 78 / 58** |
| BYU, covered, loose covers | 3.7 | **25.0** | 408 / 57 / 3.0 |
| BYU, covered, vented under the back cover (1 L/min; buoyant through the top cover's lips, 3.7-4.4 min to 1000 ppm) | 3.9 | 6.5 | 4.2 / 0.20 / 0.08 |
| **BYU, covered, swept 1.5 L/min** | **3.2** | **4.7** | 1.8 / 0.18 / 0.07 |

**The pocket's exchange is the largest unknown.** Across 0.005-1 L/min, 100 ppm takes 4.5-39.5 min; the worst is
τ 20-50 min (the scan in `out/purge_model.md`). Only a sweep makes the answer independent of the covers: a vent's
buoyant flow still runs through the top cover's lips, and fails T3's 1.3 A mark at about 0.12-1 L/min of exchange.
Slower than that it meets the mark only because the pocket hardly joins the box, and then holds air: at 0.02-0.12
L/min, 100 ppm takes 23-39 min, and a tighter pocket holds tens of ppm for an hour (the same file).

**After the purge,** the flow drops and the same O₂ source divides into less gas: ×0.23 at the T3's 86 L/min, ×4 at
the 5 L/min idle, ×10 at a 2 L/min loop bleed. A tight pocket would keep the loop's boost (on above 100 ppm) running
for hours.

**Blind holes and the inter-seal space don't matter:** blind holes add under 0.2 ppm (use vented screws anyway,
`low-profile.md`), and the space between the shaft seals sits on the air side of the inner ring. What matters is a
semi-closed liter with τ between minutes and hours; a sweep makes it part of the box.

**H₂O** (model on estimates): at 20 L/min after 1 h (86 L/min in brackets), the as-bought BYU module adds 10 ppm
(2.4), still 2 a day later; the Zaber 11 (2.6); the powder 7 (1.6, `Gas.h2o_src_mL_min`); the substituted module
0.08. The cordsets are PVC (`bom.csv` B05), taken at PVC's upper end, and leave through the box's existing M20
gland. The loop's dryer would mask all of this; once-through, the as-bought module adds about half again to the
T3's 4-5 ppm.

## 9. What this review could not confirm

- The materials of HIWIN's MGN end caps, end seals and retainers, their rating and factory grease (the 2025 MG
  catalog lists the parts only [1]); of the SFU nut's wipers and returns; of BK10/FK10's cages and seals.
- The face material of the DW-AS-623-M8-001, and the sensing distance of the DW-AS-703-M8-001 (2 or 3 mm in
  snippets).
- The Turck, Escha and HUMMEL parts (snippets only); whether LAPP's SKINTOP INOX seal is FKM; an IP68 M8 bulkhead
  with FKM seals (none found).
- Krytox GPL 205/206/207 vapor pressures; Fomblin's sheet values; PFPE breakdown on aluminum specifically (Nye says
  "metal surfaces").
- Argon's Paschen minimum from a primary source; argon's 0.2 relative breakdown strength (snippet).
- The vibration motor's brush type and voltage. "PMDC" and ≤ 450 mA are from a snippet; 12 V is inferred from the
  part number and `parts.csv` C5.
- The water uptake of NBR, FKM, silicone, PUR and PVC. These used vacuum mass loss or estimates. The diffusivities in
  the H₂O model are order-of-magnitude estimates.
- The THK RSR12M1N's price and lead time (quote).

## Sources

Read 2026-12-18 or 2026-12-19 unless marked.

1. HIWIN, MG Series catalog 2025 (G99TE24-2410): https://s3.amazonaws.com/www.motionusa.com/hiwin/2025/MG%20Series-2025.pdf
2. THK, RSR-M1 high-temperature catalog (508-2E); RSR12M1V/N 13 × 27 × 35/47.7 mm, M3 on 20 × 15/20; end plates
   SUS304, balls SUS440C, 150 °C, 11.8 × 10⁻⁶/°C: https://cdn.shopify.com/s/files/1/1148/4670/files/RSR-M1_-_High_Temperature_Type_-_Catalog.pdf
3. THK SR-MS: https://www.thk.com/us/en/products/lm_guide/special_environment/sr-ms/
4. NSK, linear guide wear: https://www.nsk.com/eu-en/tools-resources/troubleshooting/linear-guides/wear-linear-guides/
5. DuPont Krytox LVP data sheet: https://www.ajvs.com/library/Krytox_Grease_Data_Sheet.pdf
6. Krytox GPL 205/206/207 ranges: search snippets (Labtech, Miller-Stephenson); pages returned 403.
7. Castrol Braycote 601EF: https://www.2spi.com/catalog/documents/Braycote%20Micronic%20601%20EF.pdf ; vapor pressure:
   https://2spi.com/item/z05116
8. Fomblin RT15 / Y VAC3: search snippets (Solvay sheet).
9. Nye, the brown sugar phenomenon: https://www.nyelubricants.com/brown-sugar-phenomenon
10. Domínguez-Meister et al., Sci. Technol. Adv. Mater. 18 (2017) 122: https://pmc.ncbi.nlm.nih.gov/articles/PMC5402748/
11. AutomationDirect DW-AS-623-M8-001: https://www.automationdirect.com/pn/DW-AS-623-M8-001
12. Contrinex Full Inox flyer and DW-Ax-70x-M8 sheet (snippets):
    https://cdn.shopify.com/s/files/1/0530/8196/4695/files/Flyer_INDU_Full_Inox_Basic_EN.pdf ,
    https://cdn.shopify.com/s/files/1/0613/7862/5729/files/DW-Ax-70x-M8-BAS.pdf
13. AutomationDirect DW-AS-713-M8-001: https://www.automationdirect.com/pn/DW-AS-713-M8-001
14. Turck HT-SKP3-2/S2430 (snippet): https://www.turck.de/en/product/8036605
15. Escha 8039972 (snippet): https://escha.net/8039972
16. HUMMEL HSK-INOX-PVDF 1676120051 (snippet): https://www.hummel.com/fileadmin/pim_import/Datenblaetter/1676120051_EN.pdf
17. Binder 09 3403 00 03: https://www.binder-connector.com/en/products/automation-technology/m8/male-panel-mount-connector-with-single-wires-6
18. Paschen's law: https://en.wikipedia.org/wiki/Paschen%27s_law
19. Savage (General Electric), US2626930A: https://patents.google.com/patent/US2626930A/en
20. LJ Device QFF-130DHVZ-12290 spec copy (snippet): https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/QFF_2D00_130DHVZ_2D00_12290.doc.pdf
21. Zaber: https://www.zaber.com/products/linear-stages/X-LSM/specs?part=X-LSM150A ;
    https://www.zaber.com/products/vacuum-compatible-stages/X-LSM-SV1/specs ;
    https://www.zaber.com/articles/motion-device-design-considerations-for-vacuum-applications
22. Acetron POM-H (MCAM): https://www.polymershapes.com/wp-content/uploads/2020/04/Polymershapes_MitsubishiChemicalAdvancedMaterials_DataSheet_Acetron-POM-H.pdf
23. Delrin 100P, 0.3 % at 50 % RH (snippet): https://salesplastics.com/wp-content/uploads/2025/09/DUPONT-Delrin%C2%AE-100P.pdf
24. Zytel 101L, 8.5 % saturated, 2.6 % at 50 % RH (snippet): https://Protolabs.com/media/tcebrq5j/zytel-101l.pdf
25. BASF Ultradur B4520, 0.5 % / 0.25 % (snippet): https://download.basf.com/p1/8a8081c57fd4b609017fd62e10475400/en/ULTRADUR%25C2%25AE_B4520_HIGH_SPEED
26. Professional Plastics, PTFE/FEP/PFA (snippet): https://www.professionalplastics.com/professionalplastics/content/downloads/PTFE_FEP_PFA.pdf
27. Victrex PEEK 450G, 0.45 % at saturation: https://www.victrex.com/en/downloads/datasheets/victrex-peek-450g
28. Isola 370HR, 0.15 % (snippet): https://www.isola-group.com/wp-content/uploads/data-sheets/370hr.pdf
29. DTIC AD0656173, nitrile water absorption (snippet): https://apps.dtic.mil/sti/pdfs/AD0656173.pdf
30. Parker O-Ring Handbook (vacuum mass loss, as cited in `desktop-lpbf/low-profile.md` §5):
    https://nfc.arizona.edu/sites/default/files/2022-02/parker_o-ring_handbook.pdf
31. AZoM, 6061 and 430: https://www.azom.com/article.aspx?ArticleID=6636 ; https://www.azom.com/article.aspx?ArticleID=996
32. NIST Chemistry WebBook, argon at 1 atm: https://webbook.nist.gov/chemistry/fluid/
33. Support units: https://www.thk.com/jp/en/products/ball_screw/support_unit/ek_bk_fk/bk/ ;
    https://www.aluflex.com/productcategory/bearing-unit-bf/
34. FT-1 (base branch): `control/ftctl/config.py` class Gas; `analysis/out/cfd/results.md` R3.3-R3.4;
    `analysis/cfd/o2_budget.py`; `analysis/out/fea/thermal.md`; `control/custom-pcbs/README.md`; `desktop-lpbf/low-profile.md` §5.
