# Heat at the scan board as installed

Part of the [installed review](../README.md). Everything here is **simulated** unless marked: the Dec 17
board model ([`sim/thermal/`](../../../../sim/thermal/README.md)), imported unchanged, with a wider
box-to-room model added in [`installed_thermal.py`](installed_thermal.py). Numbers are in
[`out/installed_thermal.json`](out/installed_thermal.json). Nothing was measured.

## Short answer

- **Keep the air around the box at or below 35 °C.** That holds for the board as it will be built
  (no W5500), flat on the bench, lid clear, out of direct sun, at its worst-case electrical load, with
  7 K to spare, or 1 to 2 K if the model's convection is 30 % too generous.
- **Use 30 °C** if the W5500 is fitted, or if the lid may end up covered.
- **Keep it out of direct sun, or paint the lid white.** Full sun through a window puts 5.4 W into a
  bare lid, more than twice the board's own 2.2 W, and costs 13 K of limit. White paint wins all of it
  back. Black paint is no better than bare metal in sun.
- **Do not move it into the cabinet** without a rerun: at the cabinet's estimated 44 °C the worst-case
  load is 1 to 4 K over.
- **The room decides whether 35 °C holds, not the box.** A chiller puts 1.9 to 2.5 kW into a room of
  about 36 to 38 m³ whose design temperature is still an open question to Facilities.
- **The electrolytic capacitor sets the board's life:** about 54,000 h at the 35 °C limit and typical
  load. The optocouplers are not expected to limit it.

## 1. The Dec 17 run no longer reproduces as checked in

`board_thermal.py` looks for a copper map whose hash matches the routed board. The stored map
(`sim/thermal/out/copper_raster.npz`) is for the Dec 17 board: 1115 tracks, 343 vias. Rev A as ordered
has 1122 tracks (edits on Dec 17 and Dec 21), and round 2 has 1662 tracks and 351 vias. With no match,
the script prints a warning and falls back to a per-domain estimate, which runs 3 K hotter (59.8 °C
against 56.7 °C at 25 °C). The runner has no KiCad, so I could not make a new map.

What I did: load the stored map directly. That reproduces the three Dec 17 headline numbers to better
than 0.01 K (56.72, 74.89 and 89.49 °C), which the script asserts on every run. So:

- the numbers below are for **rev A's copper as of Dec 17**, seven tracks short of the ordered board;
- **round 2 could not be rerun here.** The study's README (Dec 25) reports the same temperatures for
  round 2 as for rev A (57 °C and 75 °C, typical load), but the copper map behind that run is not in
  the repository. Check in round 2's `copper_raster.npz`, and the installed cases below can be
  rerun on it in a few minutes. Until then they are rev A's.

## 2. What the wider model adds

The Dec 17 model has the box in still 25 °C air with every face but the floor free. Added here:

- sun absorbed on chosen faces, by finish (absorptance and emissivity from NASA RP-1121 and a general
  table, FACTS.md §21: bare 0.40 / 0.10, bare aged 0.50 / 0.30, white paint 0.25 / 0.90, black paint
  0.95 / 0.90; the casting's own values were not found);
- faces blocked one by one (convection and radiation scaled per face);
- surroundings at a different temperature from the air (a warm wall or cabinet facing the box);
- a conduction path through the floor;
- a search for the air temperature at which the first rated part has no margin left.

## 3. Hottest parts

Lid clear, bare box, no sun.

| Part | Limit | 25 °C air, typical | 35 °C air, typical | 35 °C, worst-case load | 35 °C, worst case with W5500 |
|---|---|---|---|---|---|
| U22, 78L05 regulator on the laser side | 125 °C junction | 61 °C | 71 °C | 84 °C | 87 °C |
| **PS2, 12 V isolated converter** | 85 °C at full load | 56 °C | 66 °C | 78 °C | 81 °C |
| **U20, gate optocoupler** | 85 °C | 56 °C | 66 °C | 77 °C | 80 °C |
| U1, LM5164 buck | 150 °C junction | 53 °C | 62 °C | 75 °C | 83 °C |
| A1, Pico 2 | 85 °C with self-heating | 49 °C | 59 °C | 69 °C | 74 °C |
| U41, status optocoupler | 110 °C | 50 °C | 59 °C | 69 °C | 72 °C |
| PS1, 5 V isolated converter | 85 °C | 48 °C | 58 °C | 65 °C | 69 °C |
| C1, electrolytic | 105 °C | 48 °C | 57 °C | 66 °C | 72 °C |
| Box wall | | 32.5 °C | 42.5 °C | 45 °C | 47 °C |
| Air inside the box | | 38 °C | 48 °C | 52 °C | 56 °C |

- The regulator is the hottest part and the least worried: it has 38 K left at the worst column.
- **PS2 and U20 set the limit.** PS2 reaches 85 °C first, but its maker (EVISUN, FACTS.md §8) allows
  105 °C with derating and it runs at about 40 % load. U20 follows half a degree behind, and 85 °C is
  the end of its operating range. So the limits below are real, not the product of a cautious converter
  rating.
- PS1 is an RLT part rated to 85 °C with no derating curve in its sheet; it runs cool enough not to
  matter.
- The Pico 2's data sheet also recommends 70 °C as the highest ambient. Its ambient is the air inside
  the box, 56 °C at the worst column.

## 4. The limit, by setup

![Air temperature at which the first part reaches its rating, by setup and load](img/air_limit.png)

| Bare box flat on the bench | Typical load, 2.2 W | Worst-case load, 3.1 W | Worst case with W5500, 4.0 W |
|---|---|---|---|
| Lid clear, no sun | 55 °C | 43 °C | 39 °C |
| Same, box aged or matte (emissivity 0.3) | 61 °C | 51 °C | 48 °C |
| Same, painted white | 59 °C | 48 °C | 45 °C |
| Same, convection 30 % weaker (model error) | 51 °C | 37 °C | not run |
| Lid covered (a binder, a laptop, a cloth) | 51 °C | 37 °C | 33 °C |
| 300 W/m² of sun on the lid | 48 °C | 36 °C | 33 °C |
| 600 W/m² of sun on the lid | 42 °C | 30 °C | 27 °C |
| 600 W/m², lid painted white | 54 °C | 43 °C | 40 °C |
| 600 W/m², lid painted black | 42 °C | 30 °C | 27 °C |

"Worst-case load" is the Dec 17 power model's maximum: every rail at its data-sheet maximum current at
once. "Typical" is its typical column. The board will sit between the two.

**Why 35 °C.** The default build's worst-case column says 43 °C with a clear lid. Take off the model's
error (37 °C with convection 30 % weaker) and a covered lid (37 °C), and 35 °C is the highest round
number that survives each of them alone. With the W5500 the same reasoning gives 30 °C.

## 5. The cases asked for

| Case, 25 °C air unless said | Typical load | Worst-case load | Note |
|---|---|---|---|
| Nothing on or against the box | PS2 56 °C | 68 °C | the Dec 17 case |
| Lid covered | 60 °C | 73 °C | |
| Lid covered and both long sides against other gear | 73 °C | **91 °C, over** | 99 °C with W5500 |
| In a closed, still pocket (all convection halved) | 61 °C | 74 °C | |
| Sun, 600 W/m² on a bare lid | 69 °C | 80 °C | wall at 46 °C |
| Sun, 600 W/m², white lid | 58 °C | 69 °C | |
| Sun, 600 W/m², black lid | 70 °C | 81 °C | |
| Air 25 °C, surroundings at 45 °C (a warm cabinet face) | 58 °C | 70 °C | 2 K: a bare box hardly sees radiant heat |
| Air 35 °C (a chiller's exhaust, a warm room) | 66 °C | 78 °C | |
| Air 40 °C | 71 °C | 82 °C | 86 °C with W5500, over |
| Air 44 °C (inside the cabinet, Dec 17 estimate) | 74 °C | **86 °C, over** | 89 °C with W5500 |
| On a 30 mm wood top that conducts (0.11 W/K, estimate) | 54 °C | 66 °C | 2 K better than the insulated floor assumed |
| Screwed to a metal plate (1 W/K, estimate) | 51 °C | 61 °C | 5 to 7 K better |
| Argon inside and around the box | 61 °C | 74 °C | 5 to 6 K worse; cannot happen outside the chamber |

The temperatures are the board's hottest rated part against its own limit (PS2 in every row).

- **Neighbors.** The cabinet is 325 mm above the box and sheds 79 to 139 W from sealed steel walls. Warm
  air rises away from the box, and a bare aluminum box absorbs little radiant heat: 2 K for surroundings
  20 K warmer than the air. The HRP-600-24 has its own fan (data sheet) and is 402 mm away; where its
  exhaust points is not drawn. The chiller is not chosen or placed. **Keep fan and chiller exhausts
  from blowing at the box**; the 35 °C row is what that costs.
- **Feet.** Raising the box on feet is worth about what the conducting wood top is, 1 to 2 K. Screwing
  it to a metal plate is worth 5 to 7 K. Neither changes the limit much; feet are worth it for spills
  and powder, not for heat.
- **Paint.** White paint raises the limit by 5 K out of the sun (it radiates better) and by 13 K in
  it. The Hammond box as bought is "natural", and its emissivity is the least certain input: an aged or
  matte casting at 0.3 is worth 8 K over the 0.10 assumed on Dec 17. The 0.10 is the cautious end.

## 6. The room

The 35 °C limit is about the air at the box. Whether the room stays there is a facilities question the
repo already asks (`day0/chilled-water-questions.md`), and this board now has a number to put to it:

- heat into the room with a chiller: 1.9 to 2.5 kW, 2.6 to 3.2 kW at peak (`cooling/README.md`);
- room: about 36 to 38 m³, from the dehumidifier's 337 to 391 CFM at 15 to 18.5 air changes an hour (my
  arithmetic). The
  dehumidifier recirculates, so it removes no heat and adds its own;
- **each 100 CFM of supply air carries 0.48 kW per 10 K of rise at this altitude** (model: 85.5 kPa,
  1.01 kg/m³). Holding the room 10 K above the supply air with 2.5 kW takes about 520 CFM.

Windows and sun are "not stated" in the room notes. If the bench is near a window, the sun rows apply.

## 7. Life

- **C1** (Honor RVT, 33 µF 100 V): 2000 h at 105 °C with rated ripple (data sheet). With life doubling
  per 10 K (Nichicon's general note; Honor gives no formula):

  | Air around the box | Typical load | Worst-case load | Worst case with W5500 |
  |---|---|---|---|
  | 25 °C | 106,000 h | 57,000 h | 39,000 h |
  | 35 °C | 54,000 h | 29,000 h | 20,000 h |
  | 44 °C | 30,000 h | 16,000 h | 11,000 h |

  Nichicon calls 15 years (131,000 h) the most such a formula should be trusted for. Its ripple is
  small: the two ceramics beside it carry about nine tenths of the buck's input ripple, leaving roughly
  26 mA rms in C1 against 204 mA rated at this frequency (model). At 8 h a day, 54,000 h is more than
  those 15 years.
- **Gate optocouplers (U20, U21).** What wears is the LED. The drive is 7.3 to 11.8 mA against a 5 mA
  maximum threshold, so the worst part still switches with 32 % of its light gone. Broadcom's published
  model for its own LEDs gives a few percent of loss in 100,000 h at 12 mA and 80 °C (model from
  FACTS.md §2; Everlight publishes no aging data for this part). Not expected to limit life. The arm
  optocoupler's LED is on whenever the machine is armed, so it ages fastest.
- **Status optocouplers (U41 to U44).** 4.4 mA at 24 V and about 50 to 60 °C, with nine times the
  current the pull-up needs. Not a limit.
- **PS1, PS2.** Their sheets give 2 to 3.5 million hours MTBF at 25 °C; no wear-out part is named.

## 8. Checked a second way

- **Wall temperature by hand.** 2.23 W leaving 0.057 m² of lid and sides (floor insulated) at about
  5.2 W/m²K (natural convection at 85.5 kPa plus radiation at emissivity 0.1) gives a 7.5 K rise; the
  model gives 7.5 K (32.5 °C wall in 25 °C air).
- **Sun by hand.** 600 W/m² × 0.0224 m² × 0.40 = 5.4 W absorbed; 7.6 W out of the same area at the
  higher coefficient that a 20 K rise brings gives a 20.5 K rise; the model gives 20.6 K.
- **C1's life by hand.** 57.7 °C at 35 °C air: 2000 h × 2^((105 − 57.7)/10) = 53,000 h; the model
  gives 54,000 h.
- **Energy balance** closes in every run (the solver reports it).

## 9. What this does not cover

- No measurement. The bench list has the thermocouple check that would replace the model's weakest
  input, the casting's emissivity and the inside air's coupling to the lid.
- Round 2's copper (section 1).
- The box anywhere but flat on a bench: on its side, or on a wall, the convection changes.
- Sun on the sides as well as the lid, and sun through the USB cutout onto the board.
