"""Fold the independent recomputes and the Dec 17 merges into the register (issue 560, resume run of Dec 17-18).

    python method/fold_recomputes.py      # rewrites assumptions.csv in place; safe to re-run
    python check_register.py

What it does, in order:
1. For every check in recompute/comparison.csv, appends a short tag to the check_notes of each register row it names:
   "[C31 R07 disagree: 9.1 / 23.7 / 42.3 std m3]". A tag already present is not added again.
2. Applies the explicit changes in CHANGES below: a status, confidence, value, used_in, flip or open_prs change, each
   with its reason appended to check_notes as "[fold Dec 18: <reason>]". These are judgments, made row by row against
   recompute/COMPARISON.md; nothing here is a blanket rule.
3. Adds the rows in NEW (findings the register lacked), or rewrites them from their definitions.
4. Appends the open-PR reads of Dec 17-18 (out/open-prs-*.csv, written by two sub-agents from method/open-pr-brief.md)
   to each named row's open_prs, as "[read Dec 18: PR 539 @225cca5, running: <value>; current: <value>]".

The merges it accounts for: PRs 554 and 555 (custom PCBs, the scan controller board) reached
claude/desktop-lpbf-fast-track after the register was extracted. They moved budget-35k's now total from $34,746.27 to
$34,950.98 (headroom $253.73 to $49.02), cut the Windows PC to later, and made the Pico 2 XY2-100 controller board the
now scan path. Lines in budget-35k/README.md after its line 30 moved down by 14.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REG = HERE / "assumptions.csv"
CMP = HERE / "recompute" / "comparison.csv"
B = "desktop-lpbf/fast-track/budget-35k"

CHANGES: dict[str, dict[str, str]] = {
    # --- budget after PRs 554 and 555 ---
    "CST-01": dict(value="34950.98 (README: $34,951)",
                   used_in=f"{B}/README.md:16 | {B}/README.md:91 | {B}/out/summary.json:10",
                   flip_threshold="Headroom 49 USD (0.14 %): any miss above it breaks the cap, e.g. a Nilfisk fail "
                                  "(+3,190), the chiller path's relief and gauge (+125-160, THM-32), an eBay re-price.",
                   why="PRs 554 and 555 merged into the fast-track branch: the scan controller board and enclosure "
                       "($650.62) in, the Windows PC ($414.99) to later; now total 34,746.27 -> 34,950.98 "
                       "(summary.json)."),
    "CST-02": dict(value="49.02 (README: $49)",
                   used_in=f"{B}/README.md:16 | {B}/README.md:92 | {B}/out/summary.json:11",
                   flip_threshold="Over by 49 USD flips it; see CST-05, CST-06, CST-07, THM-32, CTL-35.",
                   why="35,000 - 34,950.98 = 49.02 after PRs 554 and 555 (was 253.73)."),
    "CST-03": dict(value="24946.23 (README: $24,946)",
                   used_in=f"{B}/README.md:44 | {B}/README.md:94 | {B}/out/summary.json:13",
                   why="later total after PRs 554 and 555: 24,531.24 -> 24,946.23 (the Windows PC and two "
                       "assembled-board options moved to later)."),
    "CST-04": dict(value="9460.97 (README: $9,461)",
                   used_in=f"{B}/README.md:86 | {B}/t3.md:25 | {B}/out/summary.json:5",
                   why="lines moved by the PR 554/555 merge."),
    "CST-06": dict(value="256.99 (README: $257)",
                   used_in=f"{B}/adds.csv:19 | {B}/t3.md:83 | {B}/README.md:40",
                   why="lines moved by the PR 554/555 merge."),
    "CST-07": dict(used_in=f"{B}/t3.md:111 | {B}/t3.md:63 | desktop-lpbf/fast-track/parts.csv:76",
                   why="the budget README no longer states the header's $480 after the PR 554/555 merge; t3.md's "
                       "row does."),
    "CST-05": dict(value="3189.78 (README: $3,190)",
                   used_in=f"{B}/README.md:123 | {B}/t3.md:175 | desktop-lpbf/fast-track/parts.csv:125",
                   flip_threshold="Any failure of either check flips: +3,190 against 49 of headroom.",
                   why="headroom is now 49 USD (CST-02). R19 (C67) agrees the Group E listing is conditional: get "
                       "Nilfisk's written approval for AlSi10Mg."),
    "CST-21": dict(used_in=f"{B}/README.md:90", why="line moved by the PR 554/555 merge."),
    "EHS-26": dict(used_in=f"{B}/README.md:123", why="line moved by the PR 554/555 merge; headroom now 49 USD."),
    "EHS-31": dict(used_in=f"{B}/README.md:188", why="line moved by the PR 554/555 merge."),
    "EHS-32": dict(used_in=f"{B}/README.md:133 | {B}/README.md:196", why="lines moved by the PR 554/555 merge."),
    "LAS-29": dict(used_in=f"{B}/README.md:228 | desktop-lpbf/fast-track/cooling/README.md:250",
                   why="line moved by the PR 554/555 merge."),
    "THM-27": dict(used_in=f"{B}/README.md:235", why="line moved by the PR 554/555 merge."),
    "CTL-18": dict(used_in="desktop-lpbf/fast-track/control/README.md:42", why="line moved by the PR 554/555 merge."),
    "CTL-10": dict(value="Pico 2 XY2-100 board is the now scan path; RTC4 card kept as fallback; PC later",
                   used_in=f"{B}/README.md:24 | {B}/README.md:31 | {B}/adds.csv:20",
                   check_status="unverified", consequence="H", confidence="L",
                   why="after PRs 554 and 555 the budget buys the scan controller board (A30, $552.69 for 5 "
                       "assembled) and its enclosure (A31) now, and moves the Windows PC (C1) to later. The board's "
                       "firmware and its README (control/xy2-100/, cited by decisions.csv:30) are still on open "
                       "PR 556, so the now plan rests on an unmerged, untested path; see CTL-35."),
    # --- recomputes: agreements that bound unverified values ---
    "LAS-11": dict(check_status="bounded", confidence="M",
                   why="R01 (C01) independently gets 345 W (321-362) at the plate for a clean uncoated slide."),
    "PW-07": dict(check_status="bounded", confidence="M", why="R01 (C02) gets 73 um (69-95)."),
    "LAS-18": dict(check_status="bounded",
                   why="R03 (C11) puts non-flat returns at 0.1 / 0.5 / 4.4 W; its high equals the design's 4.65 W "
                       "core case. IPG's limit is still unknown (LAS-19)."),
    "LAS-19": dict(why="R03 (C14) found the YLR-series user manual's STA bit 'High Back Reflection Level' (ManualsLib "
                       "copy, p. 63): the family has the monitor. The OEM unit's trip level is still unread; keep the "
                       "day-0 STA read."),
    "THM-22": dict(check_status="bounded",
                   why="the FE is of an older revision, but R05 (C20) independently bounds the hold at 42-183 W "
                       "(79 expected), which holds the 108.5 W and the 400 W heater sizing."),
    "THM-23": dict(check_status="bounded", why="R05 (C21) gets 8.8-10 min to 195 C (block), 10-15 min with soak."),
    "STR-02": dict(check_status="bounded", confidence="M", why="R06 (C26) bounds the allowed motion at 5 / 10 / 20 um."),
    "GAS-11": dict(check_status="bounded",
                   why="R08 (C33) puts the removal need at about 2 m/s 1-2 mm above the bed (0.5-3.5); 2.5 m/s "
                       "is above it. The VTT speeds are still from the Edison review."),
    "POW-09": dict(check_status="bounded", why="R17 (C63): 316L is marginal at 1.5 mm and probably flows by gravity: "
                                               "needs the shutter, as designed."),
    "CTL-06": dict(check_status="confirmed",
                   why="R16 (C59) re-read SCANLAB's hurrySCAN 25 data page: 0.8 m/s at f = 160 mm, so 1.27 m/s at "
                       "254.4 mm."),
    # --- recomputes: disagreements ---
    "LAS-13": dict(check_status="mismatch", confidence="L",
                   why="R02 (C06) expects A 0.35 (0.25-0.50) for AlSi10Mg in conduction mode, above this set's "
                       "keyhole flip (0.27). R02 worked from memory, and 0.20 was fitted mostly on Cu-bearing tracks "
                       "(PW-05), so neither is solid: the first cube ladder decides."),
    "GAS-12": dict(check_status="mismatch", confidence="L",
                   why="R08 (C32) puts the onset of powder lift for AlSi10Mg at 66 L/min (52-83), below the 86 L/min "
                       "in use; removal needs 63-92 L/min (C33). Best single flow 60-70 L/min. For 316L, 86 fits."),
    "GAS-14": dict(check_status="mismatch", confidence="L",
                   why="R08 (C32): friction velocity for lift is 0.19 m/s (0.07-0.24) for 20-63 um AlSi10Mg with "
                       "cohesion, so the leading edge of the plate lifts above 52-83 L/min."),
    "STR-17": dict(value="need <= 3 (10 % of layer); screw piston +-2 (1-5) per layer (R15b); X-VSR20A < 1 (later only)",
                   check_status="bounded", confidence="M",
                   why="the now plan builds the SFU1204 screw piston (adds.csv A07-A16); the X-VSR20A is later only. "
                       "R15b (C68, C69) gives +-1 / +-2 / +-5 um per 30 um layer at 8-16 microsteps and 2.5-10.5 um "
                       "of lead error over 15 mm; the high case fails the 3 um need, so the dial test decides."),
    "STR-18": dict(why="R15b (C70, C72): the screw piston's backlash is 20-150 um (harmless while every move is down; "
                       "approach from above after homing). Only the bed's ~22 N weight back-drives the screw; its "
                       "unpowered threshold is 25 / 45 / 85 N, so measure it and fit a brake only below 2x the weight."),
    "STR-19": dict(value="screw piston on MGN12 rails: 5 (H) / 20-25 (C) / 100-190 (unclassed) um tilt change across "
                         "112 mm over 15 mm (R15b); Zaber 0.12 deg is later only",
                   check_status="unverified", consequence="H", confidence="L",
                   why="R15b (C71): with the now plan's screw piston the plate's tilt change over a build comes from "
                       "the MGN12 rails' running parallelism (HIWIN Table 3.86: 14-15 um C, 8-9 um H, 3.5-4 um P "
                       "over 80-200 mm). The Amazon pair (adds.csv A08, $22.79) states no class. Pass <= 10 um, "
                       "fail above 20 um (then H-class rails or a tilt adjustment)."),
    # --- recomputes: notes on rows that keep their status ---
    "GAS-18": dict(why="R07 (C31) expects 23.7 std m3 (9.1-42.3), 3.1 size-300 cylinders; R14 19-21 m3 at box "
                       "conditions, about 16-18 std m3. Every estimate needs more than one cylinder; above ~17.4 two "
                       "manifolded cylinders run out. PR 562 (open) builds one bar at a time: 5.8-6.3 std m3 "
                       "(0.6-0.7 cylinder) only with the low flow between scans, which is off by default in "
                       "config.py on PRs 562 and 510 (GAS-19); 10.7-11.2 (1.1-1.2 cylinders) at ftctl's default."),
    "EHS-10": dict(why="R11 (C44): a focused stationary 400 W beam burns through 1.9 mm 304 in 5 ms (0.2-110), "
                       "100x faster than the 500-1,000 ms interlock stop. The wall's passive rating at a stray "
                       "beam's real spot size needs the burn test."),
    "PW-04": dict(why="R18 (C64, C65): the steady-state powder layer is 55 / 60 / 70 um for a 30 um step, so the "
                      "melt must reach about 70 um (55-85), not ~36."),
    "PW-15": dict(why="R14 (C51, C52): 18.5 h (7.3-62) with the block at set point and a +5 K band; 5.4 h "
                      "(4.6-20.5) with the block 20 K below. Where the block sits matters more than the band."),
    "POW-11": dict(why="R09 (C35): 198 g (157-255) per T3 build once the densification draw over the bars (71 % of "
                       "the plate) is counted, above the hopper's ~175 g brim fill. The design's own feed-piston "
                       "model needs 1.65x before margin, so DF 1.8 leaves ~9 %."),
    "POW-24": dict(why="R17 (C61): 0.1-0.2 mJ/m2 (0.06-0.3) fits published flow data; 1.0 is 5-10x high, so the "
                       "simulated hopper arches too readily. ORC 501 (PR 540) is calibrating it."),
    "POW-02": dict(why="PR 539 (real-size 3D spreading, running, @225cca5) lands 47-49 % of the dose on the plate with the "
                       "cord at 30 um, a dose factor of about 2.1, above the design's 1.8 and ftctl's 2.0 (the steel "
                       "blade would need ~2.6). With R09's densification draw (C35) the T3 hopper is short."),
    "POW-26": dict(why="PR 539 (final for this point): the real-size hopper runs 52 mg/mm/s once flowing against 40-41 at "
                       "l = 6, about 30 % more per stroke, so the hopper empties and the overflow fills about a quarter "
                       "sooner than the coarse-grain budgets say. Dose calibration on day 1 sets the strokes."),
    # --- open PRs read Dec 17 23:47-23:50 (out/open-prs-*.csv) that change a status ---
    "EHS-11": dict(check_status="mismatch", confidence="L",
                   why="PR 500 (open, @ad90239, install/safety-pl.md:19) finds the lid, beam-tube and E-stop "
                       "functions reach PL c as drawn and the key PL b; PLr may be e, not d. PL d needs one or two "
                       "Dold LG5925 ($143-286) or a Banner SC10 (~$340 more), none in the now total."),
    "CTL-12": dict(check_status="mismatch", confidence="L",
                   why="PR 500 (open): lid-open to emission-off is PL c as drawn, PL d only with the extra relay "
                       "($143-286), which isn't under the cap."),
    "STR-01": dict(check_status="inconsistent",
                   why="PR 562 (open, @5c2e10f) proposes >= 25 Hz by tap test and >= 15 % from any fan, pump or "
                       "compressor line; PR 500 (open) still tests the welded option against 60 Hz (81.9 Hz with a "
                       "pedestal). R06 (C25) says the floor's vibration, unmeasured (STR-27), decides between them."),
    "THM-04": dict(confidence="L",
                   why="PR 510 (open, @1d4e340, ftctl/config.py:598): the now set has no SHT45 room sensor, so the "
                       "DEW_POINT check has no room reading; at 22 C and 70 % RH the margin is 2 K. Add the sensor "
                       "or read the room by hand before arming."),
    "POW-16": dict(why="PR 481 (open on main, final, @214887e): 10 % of the bar charged lands in 15-63 um (5 low, "
                       "20 tuned, 30 high), from measured Al SEM shares of 1.6-11.7 %; the register's 17 % rests on "
                       "a copper-alloy run. R10's 50 % (C39) had no sources. Use 10 %."),
    "CST-16": dict(why="PRs 562 and 556 (open) put first coupons at about Jan 26-27 (first tracks about Jan 14), "
                       "against this row's Feb 4; the schedule hasn't been reconciled."),
    "CST-08": dict(why="PR 563 (open, @cffad51, shop/returns.md:26): OCO's eBay listing 366864369774 is $2,099.99 "
                       "plus freight, 30-day returns, seller pays return shipping; the store's own terms are buyer "
                       "pays LTL $300-600 each way and 10 % restocking. Ask OCO to start the 30 days at power-on. "
                       "Pi-rig read Dec 17 23:52 UTC: OCO's own page is live at $2,099.99, 1 in stock, 30-day "
                       "guarantee, 220 V single phase, freight not shown; the row's $2,399.99 is that plus $300 of "
                       "the $300-600 LTL freight (budget.py SHIPPING adds the other $300). Matches. eBay's page "
                       "errored twice."),
    "CST-11": dict(used_in=f"{B}/adds.csv:4 | {B}/adds.csv:18 | {B}/reads-2026-12-17.csv:4",
                   why="PR 563 (open): Cloudray gives no 30-day return on items of $1,000 or more (the DN is $999), "
                       "charges 15-20 % fees on returns, may ship from China, and lists it 'Not in Stock, Consult'. "
                       "Get a ship date and return terms in writing, or buy from a US TEYU dealer. "
                       "Pi-rig read Dec 17 23:54 UTC: still $999, 'Not in Stock, Consult before your purchase', "
                       "freight at checkout; no pump pressure, current or plug shown, and the DN variant's own price "
                       "couldn't be selected."),
    "THM-16": dict(why="PR 500 (open): 14.0 A warm-up, 10.8 A held by its model; with a UPS on circuit B, 15.0-15.5 A "
                       "at warm-up, over a 15 A receptacle's 12 A continuous and close to 16 A on a 20 A circuit."),
    "EHS-21": dict(why="PR 562 (open) puts the OX-6 room monitor (S4, $553.50) in its now total and asks the "
                       "hygienist; the base branch doesn't carry it now."),
    "EHS-19": dict(why="PR 562 (open) moves the header (G2b) and the second cylinder to later ($680) and builds the "
                       "T3 bars one at a time. That keeps FT-1 to one cylinder (0.6-0.7 per bar) only if the low "
                       "flow between scans passes its O2 check; at ftctl's default (full flow, GAS-19) a bar takes "
                       "1.1-1.2 cylinders. Either way FT-1's cylinder is the booth's third (EHS-18)."),
    # --- listings read through the lab's Pi rig, Dec 17 23:52-23:56 UTC (out/listing-reads-2026-12-18.csv) ---
    "CST-09": dict(why="Pi-rig read Dec 17 23:55 UTC: eBay 358291508540 returned eBay's error page twice (not a bot "
                       "check), so the listing's state is unknown; last read Dec 17 morning (PR 563)."),
    "CST-10": dict(value="1318 (999 + 199 expedited shipping + 120 import fee, estimate)",
                   used_in=f"{B}/adds.csv:15 | {B}/adds.csv:16 | {B}/adds.csv:17 | "
                           f"{B}/reads-2026-12-17.csv:13",
                   why="Pi-rig read Dec 17 23:53 UTC: eBay 257294464067 showed a bot check (not solved, not retried); "
                       "unread. adds.csv rows A17-A19 moved to lines 15-17 in the PR 554/555 merge."),
    "CTL-08": dict(why="Pi-rig read Dec 17 23:56 UTC: the RTC4 card (eBay 366737163447) is live at $340 with free "
                       "FedEx and 30-day returns (buyer pays), against the plan's $400 + $8.80 (about $69 lower before "
                       "tax). PR 556's 12-bit DAC would give 0.1 W steps in place of the RTC4's 0.39 W."),
    "THM-14": dict(why="R13 (C48) agrees: TEYU lists 7.5-17.4 A for the DN; ask for the nameplate MCA/MOP, or use "
                       "the 220-240 V BN model (2.8-8.8 A) on a 208/240 V circuit."),
}

NEW = [
    dict(id="THM-32", area="thermal, cooling and power",
         assumption="overpressure protection on the chiller-to-laser water path in the now plan",
         value="none bought now: relief valve (B0349), bypass (B0344) and gauges (B0315) are later with L10w",
         units="-", conditions="TEYU CW-6000DN pump feeding the IPG laser and the scan head directly",
         used_in=f"desktop-lpbf/fast-track/cooling/README.md:250 | {B}/out/plan-rows.csv:1 | {B}/README.md:231",
         decisions="Whether the laser's water inlet can exceed IPG's 3.5 bar; adding a relief and gauge now "
                   "(about $125-160) against $49 of headroom",
         stated_source="cooling/README.md:250 'up to 4 bar in the family (set a bypass under 3.5)'",
         type="vendor", citation_or_model="TEYU CW-6000 parameter table (R13); S&A CW-6000 manual via ManualsLib (R13)",
         check_status="mismatch",
         check_notes="R13 (C49): the DN's pump reaches 2.7 / 2.8-4 / 5.2 bar near shut-off against IPG's 3.5 bar "
                     "maximum (THM-07). The cooling README asks for a bypass under 3.5 bar, but the PR 547/557 cut "
                     "moved the loop's relief, bypass and gauges to later with L10w, and the chiller (A06) came in "
                     "without them. plan-rows.csv rows B0349, B0344, B0315 carry phase later.",
         open_prs="PR 500 (open, @ad90239, install/chilled-water.md:31): finds ~3.9 bar at the laser without a "
                  "bypass and adds a ball-valve bypass (B0345) set to 2.5 bar with the hookup ($231 in its now "
                  "total; headroom $20.99); no relief valve or laser-inlet gauge on the chiller path even there.",
         flip_threshold="If the chiller's dead-head pressure (a $10-35 gauge on day 0) reads under about 3.2 bar, "
                        "no relief is needed; above it, fit the relief or a pressure regulator before the laser is "
                        "connected.",
         consequence="H", confidence="M"),
    dict(id="STR-27", area="structure and motion", assumption="floor vibration velocity at the bench (VC class)",
         value="not measured (R06 assumed VC-A, 50 um/s, as expected)", units="um/s rms (1/3 octave, 8-80 Hz)",
         conditions="CB 154 slab at the bench, machines running",
         used_in="desktop-lpbf/fast-track/assumptions-audit/recompute/R06-stiffness-requirement/result.md:14",
         decisions="Whether the 60 Hz frame target (STR-01) or PR 562's >= 25 Hz bound holds; T-slot frame vs "
                   "welded stand; isolating the bench",
         stated_source="none stated", type="unsourced",
         citation_or_model="Gordon, VC curves (SPIE 1999), as used by R06",
         check_status="unverified",
         check_notes="R06 (C25): the floor, not the fans, sets the frame frequency the spot needs. At VC-A the spot "
                     "moves 12 um (3-sigma) at 34 Hz and 6.7 um at 60 Hz; under VC-C (12.5 um/s) the 34 Hz frame "
                     "passes. PR 562's bound does not include floor motion.",
         open_prs="PR 562 (bench stiffness, issue 544)",
         flip_threshold="Under 12 um/s: the as-drawn 34 Hz frame passes and 60 Hz is too strict. Over 50 um/s: even "
                        "60 Hz fails the 10 um limit; isolate the bench.",
         consequence="M", confidence="L"),
    dict(id="PW-24", area="process windows and build", assumption="first layer on the bare plate",
         value="30 um step from layer 1 (R18 advises 60-100 um)", units="um",
         conditions="AlSi10Mg 20-63 um on a bead-blasted 6061 plate",
         used_in="desktop-lpbf/fast-track/assumptions-audit/recompute/R18-layer-thickness-and-recoat/result.md:9",
         decisions="The first layers' powder step and power; whether the plate is leveled by feeler gauge",
         stated_source="none stated", type="estimate",
         citation_or_model="R18: mass balance H(n+1) = h + (1 - phi) H(n); NIST AMS 100-17 (about ten layers to settle)",
         check_status="unverified",
         check_notes="R18 (C66): with a 30 um first step the first layers are 30, 45, 52, 56, 58 um at phi 0.5 and "
                     "streak or jam on D50 37-45 um powder; a 60-100 um first layer reaches steady state at once and "
                     "anchors better.",
         open_prs="none", flip_threshold="If the first-layer test shows full coverage at 30 um, keep it.",
         consequence="M", confidence="M"),
    dict(id="GAS-32", area="gas and O2", assumption="time to 19.5 % O2 in the booth after a regulator or line failure",
         value="10-23 (7-39)", units="s", conditions="1/4 in. line broken at 2,200 psig, ~37 m3 booth",
         used_in="desktop-lpbf/fast-track/assumptions-audit/recompute/R12-room-o2/result.md:28",
         decisions="Where the cylinders stand (booth or open room); a flow-limiting orifice at the cylinder; whether "
                   "an alarm can protect anyone",
         stated_source="none stated", type="estimate",
         citation_or_model="R12: Fanno-limited flow through 0.152-0.180 in. ID line, well-mixed booth",
         check_status="unverified",
         check_notes="R12 (C47): a line break empties a cylinder in 1-5 min and takes the booth under 19.5 % in "
                     "10-40 s, faster than any alarm response; one full cylinder in the booth reaches ~16 % (C45).",
         open_prs="PR 517 (gas monitoring), PR 506 (gas panel)",
         flip_threshold="If the cylinders stand in the open room (~206-230 m3) a full dump stays near 20 % O2.",
         consequence="H", confidence="M"),
    dict(id="CTL-35", area="control and reliability",
         assumption="the XY2-100 controller board passes its Jan 12 bench gate",
         value="Jan 12; fallback a Windows PC ($414.99 refurbished, or CAEDM's at $0)", units="date; USD",
         conditions="the now plan after PRs 554 and 555",
         used_in=f"{B}/README.md:32 | {B}/README.md:141",
         decisions="Whether the RTC4 path (and a PC) is needed; with $49 of headroom the PC fits only as CAEDM's",
         stated_source="budget-35k README (issue 549's plan)", type="estimate", citation_or_model="",
         check_status="unverified",
         check_notes="Nothing has run on hardware; bench time 20-40 h to first traces plus 20-40 h to match RTC4 "
                     "behavior (CTL-10). The refurbished PC is $414.99 against $49 of headroom, so the fallback is "
                     "CAEDM's PC or a cut elsewhere.",
         open_prs="PR 556 (the controller's firmware and README, open)",
         flip_threshold="If the board misses Jan 12, the RTC4 card needs a Windows PC: $0 only if CAEDM lends one.",
         consequence="H", confidence="L"),
    dict(id="PW-25", area="process windows and build", assumption="plate bow, residual stress and part curl",
         value="not modeled (PR 535's distortion case writer is committed, no result)", units="um",
         conditions="three AlSi10Mg bars on the 112 x 51 x 6 mm 6061 plate at 200 C",
         used_in="desktop-lpbf/fast-track/assumptions-audit/out/open-prs-sims.csv:27",
         decisions="Whether a curled bar edge meets the recoater (crash torque against the piston's and recoater's "
                   "limits, STR-23); the plate thickness; supports",
         stated_source="none stated", type="unsourced", citation_or_model="PR 535 AUDIT.md:20-24 (open)",
         check_status="unverified",
         check_notes="PR 535's audit lists distortion as unmodeled anywhere. With the 6 mm plate and a 200 C preheat "
                     "curl is likely small, but nothing bounds it; a curled edge taller than the layer meets the "
                     "cord or blade.",
         open_prs="PR 535 (hifi, issue 503)",
         flip_threshold="Curl above about one layer (30-60 um) at a bar end: supports or a thicker plate.",
         consequence="M", confidence="L"),
]


def main() -> None:
    with open(REG, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames
        rows = list(reader)
    by_id = {r["id"]: r for r in rows}

    def add_note(r: dict, tag: str, prefix: str = "") -> None:
        """Append tag to check_notes once. With a prefix, an older tag that starts with it is replaced,
        so a corrected reason or a changed recompute doesn't leave the stale tag behind."""
        notes = r["check_notes"]
        if tag in notes:
            return
        if prefix and prefix in notes:
            i = notes.index(prefix)
            depth, j = 0, i
            for j in range(i, len(notes)):
                depth += {"[": 1, "]": -1}.get(notes[j], 0)
                if depth == 0:
                    break
            notes = (notes[:i].rstrip() + " " + notes[j + 1:].lstrip()).strip()
        r["check_notes"] = (notes.rstrip() + " " + tag).strip()

    with open(CMP, newline="", encoding="utf-8") as f:
        for c in csv.DictReader(f):
            nums = " / ".join(x if x else "-" for x in (c["low"], c["expected"], c["high"]))
            tag = f"[{c['id']} {c['recompute']} {c['verdict']}: {nums} {c['units']}]"
            for rid in [s.strip() for s in c["register_rows"].split(",") if s.strip()]:
                if rid in by_id:
                    add_note(by_id[rid], tag, prefix=f"[{c['id']} {c['recompute']} ")

    for rid, ch in CHANGES.items():
        r = by_id[rid]
        why = ch.get("why")
        for k, v in ch.items():
            if k != "why":
                r[k] = v
        if why:
            add_note(r, f"[fold Dec 18: {why}]", prefix="[fold Dec 18: ")

    for n in NEW:  # a NEW row is rewritten from its definition every run
        if n["id"] in by_id:
            by_id[n["id"]].update({k: n.get(k, "") for k in cols})
        else:
            rows.append({k: n.get(k, "") for k in cols})
            by_id[n["id"]] = rows[-1]

    for path in sorted((HERE / "out").glob("open-prs-*.csv")):
        with open(path, newline="", encoding="utf-8") as f:
            for o in csv.DictReader(f):
                rid = o["row_id"].strip()
                if rid not in by_id:
                    continue
                pr = o["pr"].replace("PR", "").replace("#", "").strip()
                val = o["value_on_pr"].strip()
                cur = o["current_value"].strip()
                tag = (f"[read Dec 18: PR {pr} @{o['pr_head'].strip()[:7]}, {o['status'].strip()}: "
                       f"{val[:220]}{'...' if len(val) > 220 else ''}; current: {cur[:160]}{'...' if len(cur) > 160 else ''}]")
                r = by_id[rid]
                if tag not in r["open_prs"]:
                    r["open_prs"] = (r["open_prs"].rstrip() + " " + tag).strip()

    with open(REG, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows written; {len(CHANGES)} rows changed; {len(NEW)} new rows defined")


if __name__ == "__main__":
    main()
