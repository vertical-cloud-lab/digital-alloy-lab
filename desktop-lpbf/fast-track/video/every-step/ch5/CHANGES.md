# Chapter 5, Installation in CB 154: what changed since v1

v1 (`4582bad`, 2026-12-13) had 71 beats and ran 13.2 min. v2 follows the design as of 2026-12-18: the base (`169c14bc`)
and the open PRs pinned in `es.OPEN_PRS`. It has 61 beats and about 16 min of narration (`es.py check 5`). 38 beats
(62 %) show an image and 27 carry a gap banner. Beat numbers below are v2's unless marked v1.

## Removed

- **The building chilled-water loop** (v1 5.0036–5.0058: the tie-in, the line to the skid, the skid, the building and
  loop sides, the trip relay, leak check, fill and bleed, flow and temperature checks, plant shutdowns, the chiller as
  fallback). FT-1 now gets a TEYU CW-6000DN chiller (parts.csv L10, phase now). The loop (L10w) is now a later
  option, and v2 gives it one row in 5.0040.
- **The day-0 request beats** (v1 5.0004–5.0013: four requests, the LSO's hazard numbers, EHS and the Fire Marshal,
  R4939's plan, three ways to get the laser's circuit, the chilled-water questions, the gates). They are replaced by
  what has happened since: Facilities' Dec 17 walkthrough and its work order (5.0005–5.0006), the industrial
  hygienist's cylinder rule (5.0007) and the LSO's Dec 16 requests (5.0008).
- **B6, the argon stand** (v1 5.0035). The one cylinder is strapped to the wall in the booth's third spot instead (S22).
- **The 60 Hz minimum** (v1 5.0030, "Stiffness on this bench: under 60 Hz") and **the mast as first drawn** (v1 5.0031).
  The mast's first draft is now one bar in 5.0031's chart.
- **Moving in** (v1 5.0014–5.0015), folded into the plan (5.0004) and the lift (5.0024–5.0029).
- **The machine's labels, the O2 monitor's kit and the safety-kit cost table** (v1 5.0066–5.0068). The O2 monitor's
  height and power are now 5.0055. The signs and the kit are now two beats (5.0057–5.0058), read from parts.csv.

## Added

- **Which bench** (PR 562 §D): CB 154's own bench if it passes eight checks, otherwise the bought 72 × 36 in. bench
  (5.0010). Also the floor-based target for the frame (5.0011–5.0012), and the drive's 141 × 117 mm opening, how deep
  each part hangs, and cutting it (5.0013–5.0015).
- **The bought bench's assembly, torques and three level checks** (PR 500, `install/bench-assembly.md`; 5.0016–5.0018).
- **The lift plan** (PR 500, `install/laser-lift.md`): the NIOSH lifting index, a lift cart, steps 0–8 (5.0024–5.0028).
- **Power** (PR 500, `install/power.md`): circuit A at 208 V on a 20 A two-pole breaker (5.0033), the 4 % voltage margin
  (5.0034), cord, disconnect and lockout (5.0035, with PR 505's P-06f), GFCI, leakage and fault current (5.0036),
  circuit B's loads (5.0037), commissioning the circuits (5.0038).
- **The chiller** (PR 500, `install/chilled-water.md` §0): capacity, where it stands, hookup, bypass, the scan head's
  tube, fill, connect and bleed, the bucket flow check, the cooling string, the set point and dew point (5.0040–5.0050).
- **Argon**: argon per build against one cylinder (PR 562), the cylinder in the booth (PR 517 §9.2), the regulator, relief
  and flow cap (PR 506, `wiring/GAS.md`), a full dump into the booth (PR 561, EHS-23 and GAS-32), the O2 monitor's height
  and its supply under lockout (PR 505, PR 561), the exhaust (5.0051–5.0056).

## Changed numbers

| | v1 | v2 | From |
|---|---|---|---|
| Laser circuit | 208/240 V, 15 A, requested | 208 V single-phase, 20 A two-pole, Facilities adding it | PR 500 `power.md` §2a (Dec 17 walkthrough) |
| Cabinet breaker Q1, cord | 20 A, 14 AWG | 15 A two-pole C curve, 12/3 | PR 500 (PR 505's P-06f still says 20 A, 14 AWG; PR 500 is newer) |
| Frame target | first mode ≥ 60 Hz | 25 / 33 / 40 Hz on a floor under 60 / 80 / 100 µm/s | PR 562 §D (the base and PR 500 still say 60 Hz; PR 562 is newer and floor-based) |
| Cooling | building loop, about $3,500 of parts plus the tie-in | CW-6000DN, about $1,000 with freight | budget-35k A06, A21, L10w |
| Argon | two cylinders on a stand (B6) | one size-300 cylinder, the booth's third spot | PR 517 §9.2, PR 562 |
| Room O2 monitor (S4) | parts.csv's range | PR 562's price, with parts.csv's shown beside it | PR 562 README |

## v1 gaps that an open PR now answers

| v1 gap | Answer | PR |
|---|---|---|
| 5.0014, 5.0028: how the 50 kg laser is lifted onto the bench | lift cart, three people, steps 0–8 | 500 |
| 5.0017: the bench's assembly sheet, torques, level tolerance | order, torques, three checks | 500 |
| 5.0019: drill size and depth for B7 | 3/8 in. carbide bit, at least 2-3/4 in. deep | 500 |
| 5.0030: under the 60 Hz minimum | the target is set by the floor; 33.7 Hz is fine up to about 80 µm/s | 562 |
| 5.0034: damping the reel or moving it to the wall | modeled: the reel on the wall lifts the mode to about 294 Hz (still not decided) | 500 |
| 5.0038: the loop's tie-in, chiller as fallback | the chiller now, the loop later | 500 (and the base's budget) |
| 5.0048, 5.0053: the loop's bypass range, bleed and vent | moot with the chiller; its bypass is set by `chiller_calc.py` | 500 |
| 5.0050: whether the 1.0 gpm switch opens above 3.5 L/min | no; the laser branch has no switch for now, a bucket check instead | 500 |
| 5.0051: the trip relay not in ftctl or io-list.csv | the cooling string uses WATER_OK: no new input, no new code | 500 |
| 5.0008, 5.0010: the laser's 208/240 V circuit | 208 V, 20 A two-pole, Facilities adding it | 500 |
| 5.0063: is a locked plug enough? | the two-pole disconnect is the laser's lockout point | 500, 505 |
| 5.0035: B6, wall brackets or R4939's racks? | one cylinder strapped to the wall (S22) | 517 |

## Gaps still open in v2

The room isn't measured (wall, slab, grade, the chiller's spot, the booth's third spot), and neither is the floor's
vibration. The eight bench checks aren't done, and nothing says yet how the opening is cut or who may cut CB 154's
bench. Still open with EHS: the third cylinder, the O2 sensor's height and a supply no lockout cuts, and the slab and
who drills it. Still open with Facilities: circuit A's receptacle, its voltage under load, which circuits carry B and C,
the panel's fault current, GFCI, and where the exhaust joins. The building ground point isn't found and the wall's
material is unknown. Nobody has decided on moving the reel. The chiller's dead-head pressure isn't measured and no relief
is in the now set. There is no room humidity sensor, no lift cart has been arranged, and the chiller's ship date isn't
confirmed. Class 1 in operation is still with the LSO, and so is the sign's wording. The plug lockout matters only if no
disconnect is fitted. EHS still has to say whether a Class D extinguisher is within 75 ft and where the powder is stored.

## Open PRs the chapter rests on

- **PR 500** (install): power, the chiller, the lift, the bench's assembly, the mast's runs.
- **PR 505** (procedures): P-06f lockout, the O2 monitor's supply, the LSO's documents.
- **PR 506** (gas panel): the regulator, line relief and flow cap.
- **PR 517** (gas monitoring and supply): the cylinder in the booth.
- **PR 561** (assumptions audit): the dump model, the chiller's recomputed shutoff, risks, day-0 measurements.
- **PR 562** (build modules): the bench checks, the opening, the floor target, argon per build, the schedule.

## Where the PRs disagree

- **Frame target.** PR 562's floor-based target wins over the 60 Hz figure in the base and PR 500, and 5.0012 says so.
- **The chiller's pump.** PR 500 draws both catalog pumps (0.6 kW, 4 bar and 0.37 kW, 2.7 bar), and PR 561 recomputes 2.7
  to 5.2 bar at shutoff. 5.0044 shows both, and the gap asks for the dead-head pressure to be measured on day 0.
- **Relief on the chiller path.** PR 561 notes that the now set has none, while PR 500 relies on the chiller's
  front-panel gauge. The open-items table keeps it as a budget question.
- **Cabinet cord and Q1.** PR 505's P-06f says 14 AWG and 20 A, and PR 500 says 12/3 and 15 A. v2 uses PR 500's.
- **Fault current.** PR 500's `power.md` gives at most 2.8 kA, and the footer of its one-line PNG says 2.2 kA. v2 uses
  `power.md`.
- **The laser's crate.** The seller lists it at 100 lb, too light for a 50 kg laser. The lift plan takes the larger figure.
