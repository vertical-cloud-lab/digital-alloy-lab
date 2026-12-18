"""Compare each independent recompute (R01-R19, R15b) with the design value the register carries (issue 560).

    python comparison.py      # writes comparison.csv and the table block of COMPARISON.md

Each row: one quantity, the register rows that carry the design's value, the design value as the repo states it, the
recompute's low / expected / high, a verdict, and a note. The recomputes were run by fresh sub-agents that saw only
their brief (the question and the design facts), never the repo's analysis; each folder holds the brief, the script and
the result. Verdicts:

- agree:        the design value sits inside the recompute's low-high range (or within about 25 % of its expected);
- disagree:     the design value is outside the recompute's range, or the recompute moves a decision;
- new:          the recompute raises something the design and the register don't carry;
- not-comparable: the brief or the recompute answered a different case than the design uses (named in the note).

`ratio` is the recompute's expected value over the design's (blank where that isn't meaningful).
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (id, recompute, quantity, register rows, design value, low, expected, high, units, verdict, ratio, note)
ROWS = [
    # R01 power and spot
    ("C01", "R01", "laser power at the plate, 400 W set, clean uncoated slide", "LAS-11, PW-17", "340-370 (0.87 of 400 = 348)",
     "321", "345", "362", "W", "agree", "0.99",
     "AR-coated slide 340/367/387 W. A sooted slide costs 10-30 % in transmission alone."),
    ("C02", "R01", "1/e2 spot diameter at focus", "LAS-05, PW-07", "76",
     "69", "73", "95", "um", "agree", "0.96", "95 um is a worn laser at M2 1.3."),
    ("C03", "R01", "focus shift from the window and cover slide", "LAS-07", "1.86",
     "1.86", "1.86", "1.86", "mm", "agree", "1.00",
     "Exact match (t(1-1/n), 5 mm window + 1 mm slide). It exceeds the +-1.19 mm 5 % depth of focus, so it is a set-up offset."),
    ("C04", "R01", "thermal-lens focus shift, clean window and slide", "LAS-22",
     "0.05-0.25 scanning; 1.9-8.8 parked", "0.15", "0.95", "6.5", "mm", "not-comparable", "",
     "R01 modeled a parked (stationary, steady-state) beam; its 0.15-6.5 mm sits at or under the design's parked "
     "1.9-8.8 mm. The scanning case, the one a build runs, was not recomputed."),
    ("C05", "R01", "soot on the slide that moves focus out of the 5 % band", "LAS-23",
     "about 4 % absorbed (scanning) passes z_R", "", "0.013", "", "% absorbed (parked)", "not-comparable", "",
     "Parked beam again. Both say a parked beam on a sooted slide is out of focus at once (design: 1 % soot gives "
     "34 mm parked). Agreed rule: inspect the slide every build, and never park the beam on the work for a check."),
    # R02 absorptivity and window
    ("C06", "R02", "AlSi10Mg melt-pool absorptivity (effective, conduction)", "LAS-13, PW-05", "0.20 (0.175-0.24 fit)",
     "0.25", "0.35", "0.50", "-", "disagree", "1.75",
     "R02 worked from memory (no web). Its expected 0.35 is above the design's own keyhole flip for the 255 W set "
     "(King > 30 above A 0.27). The design's 0.20 was fitted mostly on AlSi10Mg + 4 % Cu tracks (register PW-05)."),
    ("C07", "R02", "keyhole-free ceiling, set power, 30 um, 75 um spot, 1.0 m/s", "PW-01, PW-06", "255 W at 1.25 m/s (King 22.3)",
     "180", "265", "380", "W at 1.0 m/s", "agree", "",
     "Scaled to 1.25 m/s (ceiling ~ sqrt(v)) the expected ceiling is ~296 W, so 255 W keeps ~14 % margin; in R02's "
     "low case (~200 W at 1.25 m/s) the set keyholes."),
    ("C08", "R02", "least set power with no lack of fusion, 30 um layer, 1.0 m/s", "PW-01, PW-04", "255 W at 1.25 m/s",
     "50", "70", "230", "W", "agree", "",
     "For a 30 um layer. With the 60 um effective layer (C64) the floor rises; R02's pessimistic case (230 W at "
     "1.0 m/s, 270 W at 1.5 m/s) already crowds 255 W."),
    ("C09", "R02", "316L melt-pool absorptivity (conduction)", "LAS-15", "0.32",
     "0.30", "0.38", "0.45", "-", "agree", "1.19", "Both note the powder bed's own absorptivity is about 0.65."),
    ("C10", "R02", "laser to buy (400 vs 300 vs 200 W)", "PW-18", "400 W bought; 200 W fallback (L1b)",
     "", "", "", "-", "agree", "",
     "300 W covers the expected window to ~2 m/s; 400 W buys margin against low absorption; 200 W fails at 1.0 m/s "
     "in the pessimistic case (needs 230 W). Supports buying the 400 W unit and treating 200 W as a real downgrade."),
    # R03 back reflection
    ("C11", "R03", "worst return into the fiber (non-flat surfaces)", "LAS-18", "4.65 core / 18 cladding",
     "0.1", "0.5", "4.4", "W (depression envelope)", "agree", "",
     "Keyhole 0.007/0.05/2 W, rippled pool 0.003/0.1-0.3/1.4 W, diffuse 0.01-0.1 W. R03's high equals the design's "
     "core worst case."),
    ("C12", "R03", "flat plate return 15 mm or more off the lens axis", "LAS-17", "keep-off 15 mm",
     "0", "0", "0", "W", "agree", "",
     "Rejection is complete about 6 mm off axis, so the 15 mm keep-off has margin. On the axis: 280/340/370 W."),
    ("C13", "R03", "pool tilted by exactly the chief-ray angle (within 0.26 deg)", "LAS-17, LAS-18", "not modeled",
     "", "340", "370", "W", "new", "",
     "A statistical, not a design, case: a slope spread puts it at 1e-4 to 1e-2 of the reflected power (0.03-4 W). "
     "It is why the laser's own back-reflection alarm (C14) matters."),
    ("C14", "R03", "IPG's allowed back-reflected power, and an alarm", "LAS-19", "unknown; STA bit assumed",
     "", "", "", "-", "agree", "",
     "Limit not found by either. New evidence: the YLR-series user manual (ManualsLib copy, p. 63) lists STA "
     "'High Back Reflection Level', so the family has the monitor; the EOS OEM unit's trip level is still unknown."),
    # R04 laser cooling
    ("C15", "R04", "IPG inlet water window", "THM-06, LAS-29", "21-25 (22 typ)",
     "21", "22", "25", "degC", "agree", "1.00",
     "From IPG's YLR-1000-K spec (G22-29704), the closest sheet found. 'Always above dew point.'"),
    ("C16", "R04", "laser water flow", "THM-07", "3.5",
     "2.7", "4.0", "6.7", "L/min (3 K rise)", "agree", "1.14",
     "The 1 kW sheet says 8 L/min minimum; the 400 W unit's own minimum is unread. Its label gives only 3.5 bar."),
    ("C17", "R04", "laser heat to water at 400 W", "THM-11, LAS-30", "1,000 typ / 1,600 high",
     "540", "840", "1,400", "W", "agree", "0.84", ""),
    ("C18", "R04", "dew point on a hot humid day, and the set point", "THM-04, THM-05, CTL-25", "22 degC set; arm only 2 K above dew point",
     "", "20.1", "", "degC dew point at 26 degC / 70 % RH", "agree", "",
     "At 26 degC / 70 % RH the 2 K arming margin refuses to arm at a 22 degC set point; the set point must never "
     "follow the building water down."),
    ("C19", "R04", "low-temperature trip", "THM-05", "20.5",
     "19", "19.5", "21", "degC", "agree", "0.95", ""),
    # R05 heater and circuit B
    ("C20", "R05", "bed heater hold power at 200 degC, argon flowing", "THM-22", "108.5",
     "42", "79", "183", "W", "agree", "0.73", ""),
    ("C21", "R05", "warm-up to 195 degC (block / plate)", "THM-23", "8.9 substrate / 15.1 block TC",
     "8.8", "9.3", "10.0", "min (block)", "agree", "", "10-15 min with soak, as the plan states."),
    ("C22", "R05", "heater bus current, eight cartridges", "THM-18", "16.7",
     "15.8", "16.7", "18.3", "A at 24 V", "agree", "1.00",
     "A 350 W supply (14.6 A) can't run all eight; the 600 W class the design uses can."),
    ("C23", "R05", "circuit B peak (apparent)", "THM-16, THM-17", "15.2",
     "11.1", "14.0", "18.9", "A at 120 V", "agree", "0.92",
     "Passes in the expected case; fails at 18.9 A if the small supplies lack power-factor correction. Nobody has "
     "measured the power factor (a clamp meter settles it)."),
    ("C24", "R05", "dwell needed (laser heat against losses)", "PW-13, CTL-20", "dwell rule in ftctl",
     "-121", "+40", "+150", "W excess", "agree", "", "Yes, a dwell is needed in the expected and high cases."),
    # R06 stiffness
    ("C25", "R06", "frame stiffness requirement (head against bed)", "STR-01", "60 (100 goal), unsourced",
     "", "", "", "Hz", "disagree", "",
     "R06: 60 Hz is reasonable, not sharp; the floor sets it. At VC-A floor velocity the spot moves 12 um (3-sigma) "
     "at 34 Hz, 6.7 um at 60 Hz. PR 562's bound ('any frame >= 25 Hz holds') leaves the floor out, so it is too "
     "lenient if the floor is VC-A or worse. Settled by a floor-velocity reading at the bench."),
    ("C26", "R06", "allowed spot motion", "STR-02", "8-11 (10 % of spot)",
     "5", "10", "20", "um peak", "agree", "1.0", ""),
    ("C27", "R06", "forcing lines against the modes", "STR-03, STR-05, STR-11, STR-12, STR-13", "fans 33.3 and 48.3 Hz; pump 28.75 Hz",
     "", "", "", "-", "new", "",
     "The NF-F12 at full speed (33.3 Hz) sits on the 34 Hz bench mode (r 0.98) and the 4414F (48.3 Hz) on the "
     "46 Hz rigid-base mode (r 1.05). Keep fans and pump off the frame, or fix their speeds 25 % or more off a mode."),
    # R07 purge and O2
    ("C28", "R07", "purge time to 1000 ppm", "GAS-02", "3.1 (CFD, Ø40 box v2: stale)",
     "4.8", "8", "7.5", "min", "disagree", "2.58",
     "Perfect mixing gives 6.3 min. R07 worked from memory (no web), and its high (7.5) is below its expected (8); "
     "both are kept as R07 wrote them. No decision flips: the start is at 1000 ppm and the purge timeout is 60 min."),
    ("C29", "R07", "purge time to 100 ppm", "GAS-03", "4.9 (extrapolated)",
     "9.5", "21", "73", "min", "disagree", "4.29",
     "R07's high case passes ftctl's 3,600 s purge timeout (CTL-16), but 100 ppm is a goal, not the start rule."),
    ("C30", "R07", "box O2 floor at 2 L/min (leaks, permeation)", "GAS-08", "150 (ftctl) vs 2-50 (0-D budget)",
     "2", "16", "185", "ppm", "agree", "",
     "Agrees with the 0-D budget; ftctl's 150 ppm sits at R07's high end (conservative)."),
    ("C31", "R07", "argon per T3 build (three bars)", "GAS-18, EHS-20, GAS-20", "15.1 (14.9-15.3); 18.4-18.8 at ftctl's default",
     "9.1", "23.7", "42.3", "std m3", "disagree", "1.57",
     "1.1/3.1/6.1 size-300 cylinders. R14 got 19-21 m3 at box conditions, about 16-18 std m3 (x0.843; lasing "
     "time alone is 15.4 std m3). Every estimate needs "
     "more than one cylinder, and above ~17.4 std m3 two manifolded cylinders run out mid-build, against EHS's "
     "'at most two, not manifolded' (EHS-18)."),
    # R08 cross-flow
    ("C32", "R08", "flow at which the leading edge starts to lift AlSi10Mg", "GAS-14, GAS-12", "86 L/min in use; CFD shear over the pick-up band on 0.4-0.5 % of the plate",
     "52", "66", "83", "L/min", "disagree", "0.77",
     "86 L/min is above the whole lift range. Best single flow for AlSi10Mg: 60-70 L/min (2.1-2.4 m/s at the slot). "
     "For 316L the lift onset is 73/87/110 L/min, so 86 L/min fits."),
    ("C33", "R08", "flow at which the trailing-edge speed meets the 2 m/s removal need", "GAS-11, GAS-12", "2.5 m/s mean at 3 mm (72 L/min x 1.2 = 86)",
     "63", "77", "92", "L/min", "agree", "0.90",
     "The overlap of 'enough to remove' and 'below lift' is 63-83 L/min at best and may be empty."),
    ("C34", "R08", "slot exit speed at 86 L/min (120 x 4 mm)", "GAS-12", "3.0",
     "2.99", "2.99", "3.79", "m/s", "agree", "1.00",
     "3.53-3.79 m/s if the 86 is standard L/min: the flowmeter's units (SCFH air on the RMC-104) need converting."),
    # R09 powder per build
    ("C35", "R09", "powder per T3 build (three bars)", "POW-11, POW-02", "164 (DF 1.8) - 174 (DF 2.0)",
     "157", "198", "255", "g", "disagree", "1.21",
     "R09 adds the densification draw: the bars fill 71 % of the plate and the melted layer over them needs ~2x "
     "the nominal powder. The design's own feed-piston model needs 1.65x before margin, so DF 1.8 leaves ~9 %. "
     "198 g exceeds the T3 hopper's ~175 g brim fill: plan a mid-build refill (a box opening and a purge) or a "
     "taller hopper."),
    ("C36", "R09", "powder per Ø40 build (cubes)", "POW-01, POW-05", "30 / 45 (10 / 15 mm), 33 / 50 at DF 2.0",
     "31", "56", "87", "g", "disagree", "1.24",
     "R09 assumed four or three cubes 10-15 mm on a 3 mm base. 56 g is over the Ø40 hopper's ~27.5 g usable fill "
     "(POW-05), so a Ø40 15 mm build needs refills too, or hand dosing."),
    ("C37", "R09", "hopper: 42 g against ~125 cm3", "POW-05, POW-11", "Ø40 hopper ~30 cm3 (42 g); T3 hopper ~125 cm3 (175 g)",
     "", "", "", "-", "not-comparable", "",
     "Brief error: the brief merged the Ø40 hopper's 42 g with the T3 hopper's 125 cm3, so R09's 'badly undersized "
     "for its volume' is an artifact. Its numbers are still usable per bed (C35, C36)."),
    ("C38", "R09", "powder to buy for 5 Ø40 + 3 T3 builds", "POW-15", "10 kg bought",
     "0.7", "0.8", "1.0", "kg with reuse (1.3 kg without)", "agree", "", "The bought lot covers it many times over."),
    # R10 atomizer
    ("C39", "R10", "atomizer yield, share of charge (design: 15-63 um cut; R10: 20-63 um)", "POW-16", "17 (8-30); PR 481: 5-30",
     "25", "50", "80", "% (35 kHz)", "disagree", "2.94",
     "The cuts differ: the design's 17 % and PR 481's 10 % (5-30) are for 15-63 um, R10's for 20-63 um at 35 kHz, "
     "so R10's would be a little higher on the design's cut. "
     "R10 had no web access and no measured Al size distribution; 20 kHz gives 13/26/69 %. The lab's measured Al "
     "SEM fractions (1.6-12 %) favor the design's lower figure. No decision flips: FT-1's powder is bought."),
    # R11 laser safety
    ("C40", "R11", "eye MPE at 1070 nm, 10 s and longer", "EHS-03", "5.0",
     "", "5.06", "", "mW/cm2", "agree", "1.01", "ANSI Z136.1 and IEC 60825-1 give the same value."),
    ("C41", "R11", "NOHD, collimated 5 mm beam", "EHS-08", "10.6",
     "10.6", "15", "21", "km", "agree", "1.42", "The design's figure is R11's low (top-hat average vs Gaussian peak)."),
    ("C42", "R11", "eyewear OD for the direct collimated beam", "EHS-06", ">= 5.3",
     "5.3", "5.9", "5.9", "OD", "agree", "",
     "R11's expected uses the Gaussian peak. The LG1's OD 7+ covers both."),
    ("C43", "R11", "eyewear OD at the focus", "EHS-01, EHS-07", "not stated (Class 1 by housing)",
     "7.3", "9.5", "9.5", "OD", "agree", "",
     "No eyewear rating covers a focused hit, so Class 1 rests entirely on the housing and the interlock."),
    ("C44", "R11", "burn-through of a 1.9 mm 304 wall at focus", "EHS-10, CTL-02", "stop in 500 ms (1,000 ms one channel failed); 200-400 J",
     "0.2", "5", "110", "ms", "new", "",
     "A focused stationary beam goes through 1.9 mm stainless 5-100x faster than the laser's interlock removes "
     "power. The wall's passive rating at the spot size a stray beam actually has there needs a burn test "
     "(IEC 60825-4 style), as the register's EHS-10 flip says."),
    # R12 room O2
    ("C45", "R12", "booth O2 after one size-300 cylinder (~37 m3)", "EHS-23, GAS-30", "16.2",
     "15.5", "16.0", "16.3", "% O2", "agree", "0.99", "Two cylinders: 11.4/12.2/12.7 % (design 12.5 %)."),
    ("C46", "R12", "room O2 alarm set point", "GAS-28, EHS-22", "19.5",
     "", "19.5", "", "% O2", "agree", "1.00",
     "A slow 86 L/min leak stays above 19.5 % only above 2.2 air changes an hour (5.2 for 200 L/min)."),
    ("C47", "R12", "time to 19.5 % after a broken 1/4 in. line at 2,200 psig", "GAS-31, EHS-21", "72-86 L/min leak scenario",
     "7", "10-23", "39", "s", "new", "",
     "No alarm response time helps at that speed: only a source that can't reach the booth does (cylinders outside "
     "it, or a flow-limiting orifice at the cylinder)."),
    # R13 chiller
    ("C48", "R13", "chiller current on a 120 V 20 A circuit", "THM-13, THM-14", "17.4 max vs 16 (80 % rule)",
     "7.5", "15.4", "17.4", "A", "agree", "",
     "Both flag it. TEYU lists only a range; ask for the nameplate MCA/MOP. The 220-240 V model (2.8-8.8 A) on a "
     "208/240 V circuit is the safe choice."),
    ("C49", "R13", "chiller pump pressure against IPG's 3.5 bar", "THM-07, LAS-29", "'set a bypass under 3.5' (cooling README:250)",
     "2.7", "2.8-4", "5.2", "bar", "new", "",
     "In the now plan the chiller (A06) is bought, but the loop's relief valve (B0349, $90), bypass (B0344, $92) "
     "and gauges (B0315, $70) went to later with L10w, so nothing on the chiller path holds the laser under "
     "3.5 bar. Open PR 500 finds the same (~3.9 bar at the laser) and adds a ball-valve bypass set to 2.5 bar "
     "($231 with the hookup; its headroom $20.99), but no relief valve or laser-inlet gauge."),
    ("C50", "R13", "heat into the room with the chiller beside the machine", "THM-27", "1.9-2.5",
     "2.0", "2.6", "3.3", "kW", "agree", "1.16",
     "If the chiller stands inside the ~37 m3 booth, the booth rises 13-21 K at 100 CFM; holding +3 K takes about "
     "1,000-1,800 CFM. Outside the booth it adds 50-160 W."),
    # R14 build time and dwell
    ("C51", "R14", "T3 build time, block at set point, +5 K band", "PW-15, PW-14, CTL-20", "5.5-11.0",
     "7.3", "18.5", "62", "h", "disagree", "2.2",
     "1.7-3.4x the design's range in the expected case: an overnight, unattended run. Driven by the absorbed "
     "fraction (0.3-0.6) and the conductance, neither measured."),
    ("C52", "R14", "T3 build time, block 20 K below set point", "PW-15", "4.1-6.2",
     "4.6", "5.4", "20.5", "h", "agree", "1.05",
     "Where the block sits matters more than the band: this is the way to a one-day build."),
    ("C53", "R14", "plate-to-block conductance, T3", "CTL-21", "2.0 (T3 FE); 0.9 Ø40 default",
     "1.0", "2.5", "5.0", "W/K", "agree", "1.25", "ftctl's Ø40 default (0.9) would overstate the T3's dwell."),
    ("C54", "R14", "scan time per layer, three bars", "PW-15", "34.3",
     "33.7", "34.6", "44.3", "s", "agree", "1.01", ""),
    ("C55", "R14", "recoat time per layer at 26 mm/s", "PW-16", "11.8 (PR 562); 5.6 (process README, X-LSM150B)",
     "11.5", "12.5", "14.5", "s", "agree", "1.06",
     "Agrees with PR 562's 11.8 s on the used X-LSM150A; the process README's 5.6 s is stale."),
    # R15 motion (Zaber), recoater part still current
    ("C56", "R15", "recoater flatness of travel against a 30 um layer", "STR-20, STR-21", "< 20 (Zaber spec)",
     "5", "10", "20", "um needed", "agree", "",
     "Both: 20 um is 67 % of a layer, so a bare rigid blade on the stage won't do; the silicone cord is compliant, "
     "and the blade's stroke-to-stroke height needs a dial-indicator test."),
    ("C57", "R15", "recoat speed for AlSi10Mg 20-63 um", "STR-22, PW-16", "26 (X-LSM150A)",
     "20", "50", "150", "mm/s", "agree", "", "26 mm/s is on the slow, safe side."),
    ("C58", "R15", "build piston precision", "STR-17, STR-18, STR-19", "X-VSR20A specs",
     "", "", "", "-", "not-comparable", "",
     "R15's brief described a Zaber piston; the now plan builds an SFU1204 screw piston, so R15b re-asks it."),
    # R16 scan head
    ("C59", "R16", "hurrySCAN 25 marking speed at f = 254.4 mm", "LAS-26, CTL-06, PW-02", "1.27 (1.25 used)",
     "1.27", "1.27", "1.27", "m/s", "agree", "1.00",
     "Exact match (0.8 m/s at 160 mm scaled by f). 1.25 m/s keeps 2 % margin; the process README's 1.75 and "
     "2.5 m/s rungs are beyond the rated speed."),
    ("C60", "R16", "layer time, fully hatched 104 x 45 mm at 1.25 m/s", "PW-15", "34.3 s for the three bars",
     "38.9", "40.3", "42.8", "s", "agree", "", "Consistent: the bars cover less than the full 104 x 45 mm."),
    # R17 hopper slit and DEM
    ("C61", "R17", "DEM work of adhesion (JKR)", "POW-24", "1.0 base (0.5-3 explored)",
     "0.06", "0.1-0.2", "0.3", "mJ/m2", "disagree", "0.15",
     "5-10x too high against published flow data: the simulated hopper arches hard, so its 'stops when the vibrator "
     "stops' result leans optimistic. ORC session 501 (DEM calibration) is the place to settle it."),
    ("C62", "R17", "AlSi10Mg through the 1.5 mm slit", "POW-06, POW-14", "flows only with vibration",
     "4.0", "4.5", "5.6", "g/s when flowing", "agree", "",
     "Arches without vibration (slot Bc ~1.7 mm, 0.8-5 mm). Lot dependent: a coarse, dry lot could leak; a poor lot "
     "may not flow even with vibration."),
    ("C63", "R17", "316L through the 1.5 mm slit", "POW-09", "pours freely; shutter needed",
     "", "", "", "-", "agree", "", "Marginal, probably flows by gravity: needs the shutter."),
    # R18 layer and recoat
    ("C64", "R18", "effective powder layer at steady state, 30 um step", "PW-04, POW-19, POW-03", "30 (lack-of-fusion test)",
     "55", "60", "70", "um", "disagree", "2.0",
     "The design's own powder-spreading notes say 60 um at 50 % packing, but the process model tests lack of fusion "
     "at 30 um; its Tang sum reaches 1.0 at about 66 um for the 255 W set, so the set has little margin."),
    ("C65", "R18", "melt depth needed", "PW-04", "~36 implied (30 um x 1.2)",
     "55-65", "70", "85", "um", "disagree", "1.94",
     "Re-check the window at a 60 um effective layer; together with C06 (higher A) it narrows from both sides."),
    ("C66", "R18", "first layer on the bare plate", "", "30 um step from layer 1",
     "60", "", "100", "um advised", "new", "",
     "A 60-100 um first layer (2-3x) reaches steady state at once and anchors better; layers 2-5 are thinner "
     "(30, 45, 52, 56, 58 um)."),
    # R19 vacuum
    ("C67", "R19", "Nilfisk CFM 118 EXP as the NFPA 484 Group E vacuum", "EHS-26, CST-05", "$0 if it passes; $3,190 if not",
     "", "", "", "-", "agree", "",
     "Conditional: Group E carries an asterisk sending metal alloys to Nilfisk's application engineer. Get the "
     "approval in writing. If it fails: $3,190 (or a $1,500-3,500 separator retrofit) against $49 of headroom."),
    # R15b the BYU screw piston (the now plan's piston)
    ("C68", "R15b", "screw piston: per-layer thickness error, 30 um layer", "STR-17, CST-12", "set by the steps; encoder 1 um; need <= 3 um",
     "1", "2", "5", "um (+-)", "agree", "",
     "Use 8 or 16 microsteps (30 um is 1.5 full steps). Microstep angle error under load sets it, not the 1 um "
     "encoder; the high case (+-5 um) fails the 10 % budget, so the dial test decides."),
    ("C69", "R15b", "screw piston: cumulative lead error over a 15 mm build", "STR-17", "C7 +-50 um / 300 mm: 8.3 um over 50 mm",
     "2.5", "5", "10.5", "um", "agree", "",
     "C7 / twice C7 / C10 (JIS B 1192 via THK). The kit's 'C7' is the seller's claim; budget C10."),
    ("C70", "R15b", "screw piston: backlash", "STR-18", "harmless while every move is down; approach from above",
     "20", "50-100", "150", "um", "agree", "",
     "From memory (seller numbers). Matters only on first approach after homing and after an upward move."),
    ("C71", "R15b", "screw piston: plate tilt change across 112 mm over a 15 mm build", "STR-19", "not checked for the screw piston (STR-19's bound is the Zaber's)",
     "5", "20-25", "100-190", "um", "new", "",
     "The main open risk of the BYU piston: class C MGN12 rails give 20-25 um, close to one 30 um layer; unclassed "
     "rails (the $22.79 Amazon pair is likely unclassed) are unbounded by any catalog. Pass at <= 10 um, fail "
     "above 20 um (then H-class rails or a tilt adjustment)."),
    ("C72", "R15b", "screw piston: back-drive threshold, motor unpowered", "STR-18", "keep the motor energized; the O-ring holds at rest",
     "25", "45", "85", "N", "agree", "",
     "Only the bed's weight back-drives (about 22 N of plate stack); the O-ring drag opposes motion either way. "
     "The low threshold (25 N) is close to the weight: a brake only if the measured force is under 2x the weight."),
]

COLUMNS = ["id", "recompute", "quantity", "register_rows", "design_value", "low", "expected", "high", "units", "verdict",
           "ratio", "note"]


def main() -> None:
    with open(HERE / "comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows(ROWS)
    counts: dict[str, int] = {}
    for r in ROWS:
        counts[r[9]] = counts.get(r[9], 0) + 1
    lines = ["<!-- BEGIN table (written by comparison.py) -->",
             f"{len(ROWS)} checks: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + ".", "",
             "| id | rc | quantity | register | design | low / expected / high | verdict | note |",
             "|---|---|---|---|---|---|---|---|"]
    for r in ROWS:
        lohi = " / ".join(x if x else "-" for x in r[5:8])
        lines.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {lohi} {r[8]} | **{r[9]}** | {r[11]} |")
    lines.append("<!-- END table -->")
    md = HERE / "COMPARISON.md"
    text = md.read_text(encoding="utf-8") if md.exists() else "<!-- BEGIN table (written by comparison.py) -->\n<!-- END table -->\n"
    text = re.sub(r"<!-- BEGIN table.*?<!-- END table -->", "\n".join(lines), text, flags=re.S)
    md.write_text(text, encoding="utf-8")
    print(f"{len(ROWS)} rows; " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
