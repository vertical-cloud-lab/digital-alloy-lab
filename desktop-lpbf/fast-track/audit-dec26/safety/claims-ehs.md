# Claim-by-claim check: FT-1 safety drafts (PR 505 at 59cf1d8) against the design files

> **Where this file comes from.** A helper agent wrote it for the FT-1 safety audit of Dec 26 (issue 664). It was given
> the six draft documents and the design files, and was not told the audit's findings. The auditor re-read the evidence
> for items 1 to 5 and 7 of section 1 (see the audit's README, "What the Laser Safety Officer and EHS are told"); the
> rest is as the helper left it.

Scope: `questions-ehs-lso.md` (Q), `06a-operating-sop.md` (A), `08c-incident-plan.md` (I), `06f-lockout-tagout.md` (F),
`07b-spill-response.md` (S), `07i-attendance.md` (T). 08a and 08b were read only as context.

Path legend: `ft/` = `desktop-lpbf/fast-track/`. `base:` = this repository at 499a3a4 (PR 294's head). `506:` = PR 506 (2837a3a),
`517:` = PR 517 (4395741), `500:` = PR 500 (7fdcf98), `510:` = PR 510 (bda5bdc), `562:` = PR 562 (85ab455),
`511:` = PR 511 (cc3a034), `505:` = PR 505 (59cf1d8, the drafts' own PR). Line numbers are those of the files at those commits.
No earlier review (`rubber-duck*`, `duck/`, `assumptions-audit/`, `ablation/`, `study-rev-a1/review/`) and none of the audit's own findings was opened.

Self-flagged items skipped in section 1: about 25 (things the drafts themselves mark as a *gap* or ask as an open
question, for example the missing PERMIT RESET and LASER START buttons, no HEPA gauge, the B570 not wall-mounted, no
confirmed eyewash or first-aid kit, the Nilfisk's two checks, no argon hose to the glove bag, nothing reading O2 in the
bag, the borrowed portable O2 meter, the room monitor going dark on a lockout or power cut, no manual valve command in
`ftctl`, no alarm reaching outside the room, no layer camera or extra thermocouples, PR 506's plug-lockout count).

## 1. Problems found (most serious for people first)

1. **INTERNALLY INCONSISTENT, and not in the design: "the box's exhaust to the building exhaust" (A:50; I:28).**
   The SOP's argon row states it as fact. Only intent backs it: `base:ft/README.md:947` ("a check valve to the
   building exhaust") and `:1077`. No duct, hose or Facilities hookup is drawn or bought: `base:ft/bom-full/lines/gas-water.csv:69`
   draws G-06 "facing the HEPA's discharge" at the bench; `base:ft/execution-plan.md:525` still lists "Exhaust
   connection | PF + EHS" as an approval to get; the Dec 17 Facilities walkthrough settled only the two circuits
   (`506:ft/day0/cb154-facility.md:36-44`). The drafts' own DHA says so for fines (08b:140-141 "outlet is open to the
   room ... no duct to the building exhaust drawn"; procedures `README.md:144`), but nothing carries it to the argon
   hazard or to EHS-O6, which treats argon in the enclosure as an accident only. The purge vent also ends in "a 50 mm
   tube stub to the side" (`506:ft/wiring/GAS.md:165`) and the box relief discharges "sideways" into the room
   (`GAS.md:131`, `:138-139`).
   My numbers, as drawn, 37 m3 enclosure, no fresh air, O2 = 20.9 % x exp(-V_argon / V_room): one first-coupon Ø40
   build uses 3.28 m3 (`base:ft/video/every-step/ch7/sim-15mm-d40.json`, `sim.argon_used_L` 3282.5) -> 19.1 %, under
   the 19.5 % alarm; at 27 L/min the alarm level comes in about 95 min; a T3 build at 86 L/min reaches it in about
   30 min, and its 15 std m3 (17.4 m3 at Provo) would end near 13 %. Whether the enclosure's 337-391 CFM
   (`base:ft/day0/cb154-facility.md:25`) is fresh air or recirculated is not in the files.
2. **CONTRADICTED by recomputation: "O2 would fall to about 17 %" (Q:68; A:251-252).** The stated formula
   20.9 x 37 / (37 + 9.5) gives 16.6 %. It counts 9.5 standard m3 as room m3. At Provo 9.5 std m3 is about 11.0 m3:
   16.1 % by the same formula, 15.5 % if the displaced gas leaves well mixed (20.9 x exp(-11.0/37)). The 37 m3 is the
   gross enclosure (`cb154-facility.md:25`), with nothing subtracted for the atomizer and benches. Only 2.6-2.7 m3 of
   argon (2.2-2.3 std m3, about a quarter of a cylinder) takes the enclosure to 19.5 %: about 23 min at the line's
   flow cap (96.7 std L/min, `506:ft/wiring/GAS.md:17`), about 2 min at a failed regulator seat (about 950 std L/min,
   `GAS.md:85-86`). The hose sits upstream of the flow cap (`GAS.md:28-29`).
3. **NOT FOUND IN THE DESIGN: what moves and meters the timed vent's air (Q:66; A:202-206 "open the slow vent ...
   set the vent's flowmeter").** The 19 min rests on 10 L/min of air (`base:ft/control/ftctl/config.py:42`). G-03 is a
   bare normally closed valve (`base:ft/control/io-list.csv:58`) teed in downstream of the only flowmeter
   (`506:ft/wiring/GAS.md:32`). `parts.csv` and `bom-full.csv` (base, 506, 517) have no inlet filter, vent flowmeter,
   pump or air feed (0 matches for "inlet filter"). With the argon off and a 0.1 psi check valve on the exhaust
   (`base:ft/parts.csv:78`), nothing drives air in. With G6 `later` (`base:ft/parts.csv:81`) the lid would open on a
   timer alone, plus a meter the lab doesn't own.
4. **CONTRADICTED: "at least the model's 19 min" (Q:66; A:204).** The number itself matches (sim `vent_s` 1134 s;
   mine 3.0 x 23.5 L / 10 L/min x ln(209460 / 14460) = 18.9 min; perfect mixing would be 6.3 min, the factor 3 is an
   estimate). But the newer supervisor's timed vent is 1.5 times that, 28.3 min (`562:ft/control/ftctl/config.py:54`,
   `:103-107`; `supervisor.py:994-1000`), so the drafts' floor is 9 min shorter than the code's.
5. **CONTRADICTED: the chiller (F:81 E5 "TEYU CW-6000DN ... up to 17.4 A"; T:72 "TEYU CW-6000DN chiller
   (budget-35k/adds.csv A06)").** A06 is now "S&A (TEYU) CW-5300DH ... 0.5-10.2 A" (`base:ft/budget-35k/adds.csv:4`;
   `base:ft/budget-35k/README.md:60`, `:67-68`: the CW-6000DN "isn't in stock"). It comes with a Procon booster pump
   on its own 1/4 hp 115 V, 5.0 A motor behind a 3.1 bar relief (`base:ft/cooling/series.md:29-30`, `:148`,
   `:171-173`, which says the motor may even go on the machine's circuit). The lockout table has one plug and one
   plug lockout for cooling and does not name the second motor (E5, E11).
6. **INTERNALLY INCONSISTENT: "the box is inert while anything is powered and hot" (Q:105, the basis for "not
   classified").** I:86 says a power cut closes the argon valves on a hot box and "air can leak in"; a room O2 alarm
   does the same with the plate at 200 °C (`base:ft/control/README.md:161`; `supervisor.py:917-919`). Heaters may also
   start at under 1 % O2, not the 1000 ppm layer limit (`base:ft/control/ftctl/config.py:34`).
7. **CONTRADICTED by PR 517: the cylinder is "changed between builds", "never during it", and a T3 build "waits for
   the second cylinder" (Q:67; A:73, A:80-81).** `517:ft/gas-monitoring/README.md:47-48`: "a T3 build (about 1.6
   cylinders) changes cylinders at about 60 % of the build"; `517:ft/supply/README.md:34-35` says the same.
8. **NOT FOUND IN THE DESIGN: "leaks stop the laser (flow switch)" (A:55; A:283).** The switches detect lost flow,
   not a leak: the head's H-03 (`base:ft/control/io-list.csv:26`) and the line's 0.5 gpm Gems switch, which "opens on a
   pump stop or a blocked line" at 1.9 L/min ±20 % in a 4.2 L/min line (`base:ft/cooling/series.md:151`, `:156-158`).
   No leak sensor or drip tray switch is in `parts.csv`.
9. **INTERNALLY INCONSISTENT: when the room O2 alarm may be reset.** A:255-256 and Q:63 say at least 20.5 % at every
   sensor and cite `safety.md` §5.2; that row reads "O2 ≥ 20.5 % for 5 minutes at every sensor"
   (`base:desktop-lpbf/safety.md:162`), which I:79 quotes in full.
10. **INTERNALLY INCONSISTENT: the argon lockout.** Q:97 says the HEPA change "locks FT-1's one cylinder shut
    (P-06f §3, E8)"; F:84 says E8 is "a tag on the valve: the kit has no valve lockout". F:84 also bleeds the line
    "through the ARGON and VENT valves", while F:125-126 bleeds through the argon valves into the box, and G-03 (VENT)
    is the air inlet downstream of the meter, not on the pressurized side (`io-list.csv:58`; `GAS.md:32`).
11. **CONTRADICTED (stale): "$29 is left under the cap" (F:216-217).** The base budget has $787 / $758 of headroom
    (`base:ft/budget-35k/README.md:20`, `:140`); the $29 is PR 505's own older copy (`505:ft/budget-35k/README.md:16`).
    Parts the drafts leave out for want of money (a valve lockout, a twist-lock lockout, a balance) are affected.
12. **INTERNALLY INCONSISTENT: "240 V laser circuit" (Q:77)** against F:77 "208 V single phase" and
    `506:ft/day0/cb154-facility.md:36-40` ("220/240 V would need a transformer, so FT-1 is designed to 208 V").
13. **INTERNALLY INCONSISTENT (design): how much powder is in the room (Q:34, Q:44).** Base budget: "The 1 kg
    bottle stays sealed in the atomizer's powder storage" (`base:ft/budget-35k/README.md:289`); PR 517: 10 kg in two
    5 kg containers (`517:ft/supply/README.md:77-78`). The drafts follow PR 517.
14. **CONTRADICTED (minor): S19 "(Class D agent, bronze dustpan, horsehair brushes, bags)" (Q:51).** S19 has three
    5 gal steel pails and no bags (`base:ft/parts.csv:124`). **NOT FOUND (minor):** the "dry sand from the spill kit"
    (S:87, S:105; I:49): S19 buys the sand's pail, and its note says "Sand: any clean dry sand".
15. **CONTRADICTED (minor): the cabinet's "14 AWG SJOOW cord" (F:78).** "The cabinet's cord is now 12/3 SJOOW"
    (`500:ft/install/power.md:42-43`).

## 2. Full table

Verdict words are exactly those asked for. "self-flagged" marks items the drafts already call a gap.

| ID | Doc:line | Claim (quoted, 25 words or fewer) | Verdict | Evidence, and my recomputation |
|---|---|---|---|---|
| C01 | Q:11-14; A:13-17 | "powder loaded in an argon-flushed glove bag (no glovebox yet), the room's Amerex B570 Class D, the lab's Nilfisk vacuum ... one argon cylinder" | SUPPORTED | `base:ft/budget-35k/README.md:247-266`, `:291`, `:317`; `base:ft/parts.csv:81` (G6 `later`), `:141` (P1 `later`) |
| C02 | Q:29 | "The lab has two full-face respirators, with two people fit-tested on them (... calls their filters P3)" | SUPPORTED | `base:ft/budget-35k/README.md:266`, `:294`; `base:desktop-lpbf/pareto/byu-built/inventory.csv:12` (adds: "both masks are in atomizer use") |
| C03 | Q:29 | "the parts list had a P100 half mask worn with goggles (parts.csv S13, S14)" | SUPPORTED | `base:ft/parts.csv:118-119` |
| C04 | Q:30 | "parts.csv S15, Nomex IIIA" | SUPPORTED | `base:ft/parts.csv:120` |
| C05 | Q:31 | "a wrist strap or heel grounder, S17's note" | SUPPORTED | `base:ft/parts.csv:122` |
| C06 | Q:33; A:108-110; S:57-59 | "the lab's Nilfisk CFM 118EXP, CB 154's explosion-proof vacuum ... McMaster 5572N116" | SUPPORTED | `inventory.csv:2` (owned, in the powder enclosure; its sheet gives Class II Group E with no division); `base:ft/parts.csv:125` |
| C07 | Q:34 | "one build's powder plus the recovered lot at the machine; the rest sealed in the atomizer's powder storage" | INTERNALLY INCONSISTENT | base plans a 1 kg bottle (`base:ft/budget-35k/README.md:289`); PR 517 plans 10 kg (`517:ft/supply/README.md:77-78`) |
| C08 | Q:35 | "PR 517, open, keeps its oven `later`" | SUPPORTED | `517:ft/supply/README.md:41` |
| C09 | Q:41 | "The cylinder supplier delivers straight to CB 154 ... S22's wall bracket" | SUPPORTED | `517:ft/supply/README.md:262`, `:297`; `base:ft/parts.csv:127` (`now`; "mounting hardware not included") |
| C10 | Q:42 | "the steel cabinet we found, rated for flammable liquids, S21 ... spent powder in sealed steel cans (B0500)" | SUPPORTED | `base:ft/parts.csv:126`; `base:ft/bom-full/bom-full.csv:501`; `base:ft/budget-35k/README.md:261`, `:289` |
| C11 | Q:44; I:40 | "10 kg (22 lb) in two sealed 5 kg containers, shipped as a hazmat parcel (UN 1309 or UN 1396)" | SUPPORTED | `517:ft/supply/README.md:77-78`, `:109`, `:263`. 10 kg = 22.05 lb, over 5 lb (2.27 kg): matches |
| C12 | Q:50; S:41 | "about 60 g (one Ø40 hopper load, *estimate*)" / "about 59 g on PR 511's 60 mm walls" | SUPPORTED | `511:ft/feed-piston/README.md:38`, `:406` (on PR 511 only; the drafts say the base hopper holds less) |
| C13 | Q:51 | "the kit in parts.csv S19 (Class D agent, bronze dustpan, horsehair brushes, bags)" | CONTRADICTED | `base:ft/parts.csv:124`: "Met-L-X, 50 lb pail ... a bronze dustpan, two horsehair brushes, three 5 gal steel pails"; no bags |
| C14 | Q:63 | "about 5 ft, as Macurco says, or 12–18 in. ... FT-1's bump-test kit (S23) waits until the first scheduled test" | SUPPORTED | `base:ft/parts.csv:128`; `base:ft/day0/safety-equipment.md:315`; `base:ft/budget-35k/README.md:260` |
| C15 | Q:63; A:255-256 | "The alarm is reset only once O₂ reads at least 20.5 % at every sensor (*source*: safety.md §5.2)" | INTERNALLY INCONSISTENT | `base:desktop-lpbf/safety.md:162` and I:79 say "for 5 minutes"; A and Q drop it |
| C16 | Q:66; A:175-177 | "until the exhaust's transmitter (G6) is fitted, the lid opens after a timed air purge" | SUPPORTED | `base:ft/budget-35k/decisions.csv:16`; `base:ft/parts.csv:81` |
| C17 | Q:66; A:204 | "at least the model's 19 min for the first coupon build" | CONTRADICTED | number matches the model (18.9 min, see section 1 item 4); `562:ft/control/ftctl/config.py:54`, `:103-107` vents 1.5 x that, 28.3 min |
| C18 | Q:66; A:205 | "at the model's 10 L/min vent flow, an *estimate*" / "assumes a 10 L/min air flow through the inlet filter" | NOT FOUND IN THE DESIGN | flow value: `base:ft/control/ftctl/config.py:42`. No inlet filter, air mover or meter in `base:ft/parts.csv`, `bom-full.csv` (base, 506, 517); `io-list.csv:58`; `506:ft/wiring/GAS.md:32` |
| C19 | Q:66; A:206-207 | "a portable O₂ meter read at the lid before it opens (borrowed from EHS, if you can lend one)" | NOT FOUND IN THE DESIGN | no portable or handheld O2 meter row in `base:ft/parts.csv` or `base:ft/budget-35k/adds.csv` (self-flagged as borrowed) |
| C20 | Q:67; A:80-83 | "FT-1's cylinders count toward the booth's two if they stand there; PR 517 (open) counts FT-1's one cylinder as a third in CB 154" | SUPPORTED | `base:ft/budget-35k/README.md:316-320`; `517:ft/gas-monitoring/README.md:45-46` |
| C21 | Q:67; A:73; A:80-81 | "one argon cylinder, changed between builds" / "never during it" / "A T3 build ... can't run on one cylinder: it waits" | CONTRADICTED | `517:ft/gas-monitoring/README.md:47-48`: "a T3 build (about 1.6 cylinders) changes cylinders at about 60 % of the build"; `517:ft/supply/README.md:34-35` |
| C22 | Q:68; A:249-251; A:50 | "The room monitor closes FT-1's argon solenoids, but the cylinder valve, the regulator and the line up to them stay pressurized" | SUPPORTED | `base:ft/control/README.md:161`, `:383-384`; `io-list.csv:56-57`, `:62-63`; `506:ft/wiring/out/wire-list.csv:96-97`; `506:ft/wiring/GAS.md:28-31` |
| C23 | Q:68; A:68-69 | "a full cylinder (about 9.5 std m³, parts.csv G2b)" | SUPPORTED | `base:ft/parts.csv:76` ("336 cu ft (9.5 std m3)"); 336 x 0.02832 = 9.51: matches |
| C24 | Q:68 | "the powder enclosure (about 1,300 ft³, 37 m³, from its dehumidifier's flow)" | SUPPORTED | `base:ft/day0/cb154-facility.md:25`. Mine: 337 x 60 / 15 = 1,348 and 391 x 60 / 18.5 = 1,268 ft3; 1,300 ft3 = 36.8 m3. Gross volume |
| C25 | Q:68; A:251-252 | "O₂ would fall to about 17 % (*model*: 20.9 % × 37 / (37 + 9.5))" | CONTRADICTED | mine: 16.6 % as written; 16.1 % with 9.5 std m3 = 11.0 m3 at Provo; 15.5 % by displacement. Section 1 item 2 |
| C26 | Q:68 | "mixed with no fresh air ... Is the enclosure's ventilation enough" | CANNOT BE CHECKED FROM FILES | `cb154-facility.md:25` gives 337-391 CFM "through a MERV 13 filter" from a dehumidifier; fresh or recirculated is not stated. Where the cylinder stands relative to the enclosure is not stated either |
| C27 | Q:69; A:62-66 | "budget-35k/README.md counts it as the room's, while day0/safety-equipment.md §3.4 still lists the room's Class D as unknown" | SUPPORTED | `base:ft/budget-35k/README.md:251`, `:309`; `base:ft/day0/safety-equipment.md:175` |
| C28 | Q:70; F:82; I:49-50 | "FT-1's room monitor (S4, a Macurco OX-6) runs on FT-1's cabinet supply ... the only O₂ monitor the repo knows of in CB 154" | SUPPORTED | `base:ft/control/power-budget.csv:6` ("2 x OX-6 6 W" on 24 V CTRL); `506:ft/wiring/README.md:249-250`; `base:ft/parts.csv:107`; `inventory.csv:5`; `safety-equipment.md:176`; `500:ft/install/ups.md:16-18` |
| C29 | Q:76; F:171 | "The kit (S26) has three keyed-alike padlocks" | SUPPORTED | `base:ft/bom-full/bom-full.csv:522`; `base:ft/parts.csv:131` |
| C30 | Q:77 | "FT-1's 120 V cabinet and 240 V laser circuit" | INTERNALLY INCONSISTENT | F:77 "208 V single phase"; `506:ft/day0/cb154-facility.md:36-40`; `500:ft/install/power.md:46` |
| C31 | Q:94 | "The `now` set has no glovebox (P1 is `later`) ... AtmosBag Z530212, `budget-35k/adds.csv` A01" | SUPPORTED | `base:ft/parts.csv:141`; `base:ft/budget-35k/adds.csv:2` (qty 1, 280 L; `README.md:277` calls it "single use") |
| C32 | Q:94; S:83-84 | "filter fines ignite below 3 mJ, condensate below 1 mJ" | SUPPORTED | `base:desktop-lpbf/safety.md:188` |
| C33 | Q:94 | "The bag evidence in `pareto/safety/options.csv` is for a different polyethylene bag, Thermo 092717.LK" | SUPPORTED | `base:desktop-lpbf/pareto/safety/options.csv:61`. The same row says "for occasional transfers ... insulating film, so not for routine sieving" (the drafts sieve in the bag, and 07f:75 notes the screen) |
| C34 | Q:94 | "CB 154's work order planned a glovebox circuit" | SUPPORTED | `base:ft/day0/cb154-facility.md:12`, `:26` (an LC Technology single-user glovebox in the utility specs) |
| C35 | Q:97 | "The HEPA change locks FT-1's one cylinder shut (P-06f §3, E8)" | INTERNALLY INCONSISTENT | F:84: "a tag on the valve (S26's tags): the kit has no valve lockout" |
| C36 | Q:97 | "Three fills of the 280 L bag take about 0.85 m³, about 9 % of a 9.5 std m³ cylinder" | SUPPORTED | mine: 3 x 280 L = 0.84 m3, 8.8 %. Room liters counted as standard: 0.84 m3 at Provo is 0.72 std m3, 7.6 % (errs to the safe side for supply). The same 0.84 m3 lands in the room |
| C37 | Q:105 | "not classified; the box is inert while anything is powered and hot" | INTERNALLY INCONSISTENT | I:86 (power cut: valves close, "air can leak in"); `base:ft/control/README.md:161`; `config.py:34` (heaters from 1 % O2) |
| C38 | Q:106 | "FT-1's HEPA is a dry media filter on an argon exhaust" | SUPPORTED | `base:ft/parts.csv:79`; `base:ft/README.md:946-947` |
| C39 | Q:107; A:154-156 | "FT-1 starts a layer below 1000 ppm O₂ and aborts above 1500 ppm" | SUPPORTED | `base:ft/control/ftctl/config.py:29-30` |
| C40 | Q:127; A:195-196; T:60-62 | "lists INTERLOCK_OPEN among them ... off by default" / "ends a hold after 10 h" | SUPPORTED | `510:ft/control/ftctl/config.py:442-446` (`enabled: bool = False`; `timeout_s` 36,000) |
| C41 | Q:129 | "three pairs of LG1 (S2, OD 7+ at 1070 nm)" | SUPPORTED | `base:ft/parts.csv:105` |
| C42 | Q:130; A:48 | "two watchdogs, an O₂ and sample-valve permit, a host heartbeat and a dwell limit, latched until a RESET" | SUPPORTED | `base:ft/control/scan-controller/design/spec.md:84-88`, `:103-105`, `:113-114` |
| C43 | Q:146 | "the sample valve opens only once G6 reads under 1.5 % O₂, and G6 is cut, so no closed-box task can fire" | SUPPORTED | `spec.md:103`; `base:ft/control/README.md:119`; `base:ft/control/ftctl/supervisor.py:469-470`. PR 562 would change it: the cell opens on time without G6 (`562:ft/control/ftctl/config.py:46-49`) |
| C44 | Q:147; A:129-133; F:105 | "SW2 inside the board's box (six screws), or a panel button on J9 that no BOM or station has yet ... 24 V at 4 W" | SUPPORTED | `spec.md:113`, `:211`, `:280`; `base:ft/control/scan-controller/enclosure/README.md:99`; `506:ft/wiring/out/bom-rows.csv:18` (five holes, none for PERMIT RESET) |
| C45 | Q:148 | "the board ends any single gate-on after about 100 ms (430 ms with JP2)" | SUPPORTED | `spec.md:105` |
| C46 | Q:153 | "S7 and S8, about $500 ... It isn't in the `now` set" | SUPPORTED | `base:ft/README.md:1110`; `base:ft/control/README.md:387` |
| C47 | Q:177-180; A:124-126; A:177 | "`ftctl` faults on G6's missing signal and opens the trace sample valve only on G6's reading, so the `now` machine can't purge" | SUPPORTED | `base:ft/control/ftctl/supervisor.py:289`, `:469-470`, `:891` (self-flagged). PR 562 adds `pct_fitted` and a timed vent (`562:ft/control/ftctl/supervisor.py:470`, `:994-1000`) |
| C48 | A:48 | "the lid and beam-tube switches through the G9SE-201 safety relay to the laser's two interlock loops; E-stop; key switch; stray-beam thermostats" | SUPPORTED | `base:ft/README.md:1028-1031`; `base:ft/control/README.md:371-376`; `io-list.csv:39` |
| C49 | A:49; A:51; F:85 | "vent only below 60 °C" / "the 240 °C latching limit controller on its own thermocouple" | SUPPORTED | `config.py:116`; `base:ft/control/README.md:123`, `:164`, `:381` |
| C50 | A:50; I:28 | "the box's exhaust to the building exhaust" | INTERNALLY INCONSISTENT | 08b:140-141 and procedures `README.md:144` say no duct is drawn; `gas-water.csv:69`; `execution-plan.md:525`. Section 1 item 1 |
| C51 | A:50 | "one cylinder, strapped at two heights (S22)" | SUPPORTED | `base:ft/parts.csv:127` |
| C52 | A:51 | "heaters only under argon" | SUPPORTED | `config.py:34` (heaters may start at under 1 % O2, during the purge) |
| C53 | A:55; A:283 | "leaks stop the laser (flow switch)" / "the laser stops on its flow switch" | NOT FOUND IN THE DESIGN | flow-loss switches only: `io-list.csv:26`; `base:ft/cooling/series.md:151`, `:156-158`. Looked in `parts.csv`, `cooling/series.md` for a leak sensor |
| C54 | A:61 | "The room O₂ monitor reads about 20.9 % and its self-test passes" | CANNOT BE CHECKED FROM FILES | no OX-6 manual text found in `base:ft/` or `pareto/safety/reads/` |
| C55 | A:70-72 | "A Ø40 build needs 1.6–3.0 m³ while building, about 0.4 m³ ... 0.06–0.18 m³ for the purge, so about 2–4 builds a cylinder" | SUPPORTED | `base:ft/README.md:948-952`. Mine: 2.06-3.58 m3 a build, 2.7-4.6 builds; the sim's 3.28 m3 gives 2.9. Flows are box liters (`config.py:17-19`), so in standard units a cylinder lasts about 15 % longer |
| C56 | A:77 | "fit the regulator (CGA 580)" | SUPPORTED | `base:ft/parts.csv:73` |
| C57 | A:88 | "a shut valve stops the cross-flow and pushes the box toward its relief" | SUPPORTED | `506:ft/wiring/GAS.md:19`, `:134` (pallet relief at 18.5 mbar; 52 mbar/s rise at 86 L/min). The pallet relief is PR 506's (W29); it says it replaces B0101's bought relief valve or bubbler |
| C58 | A:89-93 | "`chain_proof_test` asks you to open the E-stop, the key, the lid and the beam tube one at a time" | SUPPORTED | `base:ft/control/README.md:421-423` |
| C59 | A:154-155 | "holds before a layer above 1000 ppm O₂ or a box air above 45 °C (the Zaber stages are rated to 50 °C)" | SUPPORTED | `config.py:29`, `:109-111` |
| C60 | A:171-174; T:14-16 | "about 47 min of cooling and 19 min of venting" / "5 h 44 min from start to safe-to-open, 4 h 21 min of it layers" | SUPPORTED | `sim-15mm-d40.json`: `cooldown_s` 2798 (46.6 min), `vent_s` 1134 (18.9 min), `total_s` 20647 (5 h 44 min), `build_s` 15674 (4 h 21 min) |
| C61 | A:193-194 | "stops the scan, EMOFF, stops both stages where they are, vibrator off, heaters off, argon kept flowing unless the room's O₂ is low" | SUPPORTED | `base:ft/control/README.md:144-146`; `supervisor.py:917-919` |
| C62 | A:202-206 | "close the argon at the panel, open the slow vent ... set the vent's flowmeter to at least that" | NOT FOUND IN THE DESIGN | as C18: no vent flowmeter; the only meter (RMC-104) is upstream of G-03's tee (`GAS.md:32`), and its scale starts at 17.7 L/min (`GAS.md:56`) |
| C63 | A:236-237; S:20-21; F:47-48 | "It opens the laser's interlock loops and drops the heaters; `ftctl` then safe-stops the stages. It doesn't cut mains" | SUPPORTED | `base:ft/control/README.md:381`, `:448`; `500:ft/install/safety-pl.md:82` |
| C64 | A:254-255 | "no entry without SCBA and a second person, `safety.md` §12 item 9" | SUPPORTED | `base:desktop-lpbf/safety.md:295`. That item also says "close the supply from outside"; FT-1 has no outside shutoff in the files |
| C65 | A:285-291; I:86 | "the argon valves close because they are normally closed, and the room's O₂ monitor is dark until the mains return" | SUPPORTED | `500:ft/install/ups.md:16-21`; `io-list.csv:56-58`, `:71` |
| C66 | A:268; A:277; I:50-51 | "S28 waits until EHS asks" / "S27 waits until EHS asks" | SUPPORTED | `base:ft/parts.csv:132-133`; `base:ft/budget-35k/README.md:257` |
| C67 | I:46-48; S:29-33 | "the Amerex B570, in CB 154 since February 2026 ... no record says it is wall-mounted yet" | SUPPORTED | `base:ft/budget-35k/README.md:309`; `inventory.csv:3` ("on the floor; wall mount still open") |
| C68 | I:53-57 | "A drench hose in the connecting lab's sink was planned and the enclosure's eye-rinse sink was unfinished in Oct 2026" | SUPPORTED | `inventory.csv:47`; first aid: `inventory.csv:46` |
| C69 | I:66-67; I:79 | "the monitor closes only FT-1's argon, not the atomizer's" | SUPPORTED | `io-list.csv:63` (K4 feeds G-01 and G-02 only) |
| C70 | I:79 | "O₂ reads at least 20.5 % for 5 minutes at every sensor" | SUPPORTED | `base:desktop-lpbf/safety.md:162` |
| C71 | I:86 | "its gas shrinks and air can leak in (*model*: 2.87 mbar a kelvin)" | SUPPORTED | `506:ft/wiring/out/gas-calc.md:58`; `GAS.md:240`. Mine: p/T = 868 mbar / 302 K = 2.87 mbar/K at Provo: matches |
| C72 | I:97-98 | "`ftctl`'s build log and its HDF5 file ... (MON1 is `later`)" | SUPPORTED | `base:ft/control/README.md:49`, `:101` |
| C73 | I:113-114 | "a 400 W, 1070 nm fiber laser, IPG YLR-400-SM-EOS" | SUPPORTED | `base:ft/budget-35k/README.md:171`; `base:ft/control/README.md:434` |
| C74 | F:77 | "208 V single phase on a 20 A two-pole breaker ... `control/README.md` §3 still says 15 A. The label says 200–240 V, 10 A" | SUPPORTED | `500:ft/install/power.md:46-50`; `506:ft/day0/cb154-facility.md:36-44`; `base:ft/control/README.md:434` |
| C75 | F:78 | "Q1 inside is a 2-pole 20 A breaker ... PR 500 ... builds the cabinet for a NEMA 5-15P plug and changes Q1 to 15 A" | SUPPORTED | `base:ft/cad/ft_electrical.py:397`; `bom-full.csv:355`; `500:ft/install/power.md:37-43` |
| C76 | F:78 | "the cabinet's mains plug (14 AWG SJOOW cord)" | CONTRADICTED | `500:ft/install/power.md:42-43`: "The cabinet's cord is now 12/3 SJOOW" |
| C77 | F:79 | "24 V DC from the cabinet's control supply, 4 W at most" | SUPPORTED | `spec.md:280` |
| C78 | F:80 | "the Zaber supply's (PS14S-48V37) NEMA 5-15P plug ... 'Both 48 V feeds from the PS14S-48V37'" | SUPPORTED | `base:ft/cad/ft_electrical.py:209`; `base:ft/control/custom-pcbs/README.md:92` |
| C79 | F:81 | "120 V on its own 20 A circuit, up to 17.4 A (TEYU CW-6000DN ...)" | CONTRADICTED | `base:ft/budget-35k/adds.csv:4`; `base:ft/budget-35k/README.md:60`, `:67-68`; `base:ft/cooling/series.md:29-30`, `:171-173` (booster motor, 5.0 A). Section 1 item 5 |
| C80 | F:87 | "the loop's pressure, a few bar at most (*estimate*)" | SUPPORTED | `base:ft/cooling/series.md:30`, `:44` (relief at 3.1 bar) |
| C81 | F:84 | "the box at +5 to +10 mbar (*source*: README §3.4)" | SUPPORTED | `base:ft/README.md:941`. PR 506's model has the T3 bed lasing at 14.9-21.2 mbar, relief at 18.5 (`GAS.md:98-102`) |
| C82 | F:84 | "bleed the line through the ARGON and VENT valves ... (they are 24 V normally closed valves on the cabinet's supply)" | INTERNALLY INCONSISTENT | F:125-126 bleeds through the argon valves into the box; G-03 is the air inlet (`io-list.csv:58`; `GAS.md:32`). The valves being 24 V normally closed is right (`io-list.csv:56-58`) |
| C83 | F:39-41 | "X4:18 and X4:19, 'live with the cabinet off'" | SUPPORTED | `506:ft/wiring/out/wire-list.csv:141`, `:143` |
| C84 | F:204 | "Plug lockout, small ... **3** (was 2)" | SUPPORTED | only in PR 505's own BOM (`505:ft/bom-full/lines/monitoring-safety.csv:90`); base and PRs 500, 506, 517 have 2 (`bom-full.csv:523`); PR 506's W32 moves one to `later` (self-flagged) |
| C85 | F:216-217 | "$29 is left under the cap" | CONTRADICTED | `base:ft/budget-35k/README.md:20` ("leaves $787"), `:140` ("Headroom ... $758") |
| C86 | S:55-56 | "the horsehair brush into the bronze dustpan (S19) ... a 1 gal steel can (S21)" | SUPPORTED | `base:ft/parts.csv:124`, `:126` |
| C87 | S:62 | "hydrogen, 1.25 L per gram of aluminum" | SUPPORTED | `base:desktop-lpbf/safety.md:195`. Mine: 1.5 mol H2 per mol Al = 1.245 std L/g; about 1.56 L/g at Provo and 20 °C |
| C88 | S:87; S:105; I:49 | "the Class D agent or dry sand from the spill kit" | NOT FOUND IN THE DESIGN | `base:ft/parts.csv:124` buys a pail for sand, and "Sand: any clean dry sand"; no sand row |
| C89 | T:16-17 | "Three T3 bars take 4.1-6.2 h of layers ... 5.5-11.0 h with both at 200 °C" | SUPPORTED | `base:ft/README.md:347-349`, `:443-444` |
| C90 | T:27-28 | "the box, which has no viewing window" | SUPPORTED | `base:ft/README.md:1034` |
| C91 | T:29 | "S6's 75 °C bimetal switches on the tube and the ring stay in the chain" | SUPPORTED | `io-list.csv:39` |
| C92 | T:52 | "The `now` set rents one cylinder for the Ø40 bed (G2), with no switch-over mid-build" | SUPPORTED | `base:ft/parts.csv:75`; `517:ft/gas-monitoring/README.md:38` |
| C93 | T:72 | "a TEYU CW-6000DN chiller (`budget-35k/adds.csv` A06)" | CONTRADICTED | `base:ft/budget-35k/adds.csv:4`: "S&A (TEYU) CW-5300DH" |
| C94 | T:72 | "`ftctl`'s COOLING_FAULT on the head's flow switch, `control/io-list.csv` H-03, WATER_OK" | SUPPORTED | `io-list.csv:26`; `base:ft/control/README.md:156` |
| C95 | T:24-25; T:70-71 | "PR 517 (still open) adds the HEPA gauge (G4b), the cylinder transducers (G2d) and an automatic changeover (G2c)" | SUPPORTED | `517:ft/gas-monitoring/README.md:36-43` (all three `later`) |
| C96 | T:76 | "the UPS itself is not in parts.csv" | SUPPORTED | `500:ft/install/ups.md:12-14` (a `later` row on PR 500 only) |
| C97 | A:201-203; A:172-174 | "wait for the exhaust's percent-range O₂ transmitter (parts.csv G6) to read at least 19.5 %" | RELIES ON A DEFERRED PART | G6 is `later`, "after first coupons": `base:ft/parts.csv:81`; `base:ft/budget-35k/decisions.csv:16`; `base:ft/budget-35k/README.md:263` (self-flagged) |
| C98 | A:84-85 | "Read the HEPA's pressure drop and the last build's log" | RELIES ON A DEFERRED PART | the gauge G4b is `later` on PR 517 (`517:ft/gas-monitoring/README.md:41`) and absent from base `parts.csv`; PR 506's box gauge stands in (`506:ft/wiring/GAS.md:22`) (self-flagged) |
| C99 | Q:63 | "the first bump test within the first month" | RELIES ON A DEFERRED PART | S23 is `later`: `base:ft/parts.csv:128`; `base:ft/budget-35k/README.md:260` (self-flagged: borrow EHS's gas) |
| C100 | I:81; A:268; S:98 | "the plumbed eyewash confirmed in §2 step 4, 15 min (FT-1 has none of its own)" | RELIES ON A DEFERRED PART | S28 is `later`, "if EHS asks": `base:ft/parts.csv:133`; no working plumbed eyewash on record: `inventory.csv:47` (self-flagged) |

Counts: SUPPORTED 74, CONTRADICTED 8, NOT FOUND IN THE DESIGN 5, INTERNALLY INCONSISTENT 7, RELIES ON A DEFERRED
PART 4 (all four are dependencies the drafts already flag, so none is in section 1), CANNOT BE CHECKED FROM FILES 2.
Total 100.

## 3. Could not check

- Whether the enclosure's 337-391 CFM is fresh air, and whether FT-1's cylinder and bench stand inside the 37 m3
  enclosure (C26). This decides both EHS-O6 and section 1 item 1.
- The OX-6's self-test, and whether its alarm relay opens on loss of power or a sensor fault (C54): no manual in the files.
- "10 Ω and 1 MΩ targets" (Q:108): only 08b states them; I did not find them in `safety.md` or `parts.csv` (one grep, not a full search).
- "1.6-2.9 min" for the laser to stop when its water warms (T:72), and "low force" for the recoater and piston (A:54): not searched.
- F:87 "no flow at the flowmeter": I did not find which flowmeter the series cooling loop has.
- Anything about BYU's rooms and programs (the plumbed eyewash, the AED, the detector, the Nilfisk's nameplate, the fit tests): not in files.
- NFPA 660, ANSI Z136.1, Z358.1 and OSHA section numbers and quotes: no web, not checked.
- The LSO-only questions were checked only where they state hardware facts (C40-C47); LSO-O1 to O4, O6, R1, V1-V3, T1,
  A1, I1, L1-L3, L7, S1-S3, S5 were not checked.
- PR 556 and PR 653 were not opened beyond file listings; PR 510 only for `Hold`; PR 562 only for the timed vent.
