#!/usr/bin/env python3
"""FT-1's wiring and gas hardware (issue 488) as buy rows under the $35,000 cap.

One table, out/bom-rows.csv (and .md), holds every part the wire list (make_wiring.py) and the gas notes (GAS.md)
add or change, each marked `now` or `later`:

- `now` rows go into the cap through budget-35k: an added line in adds.csv (A42 to A68), a reads overlay when it's the same part
  from another seller, and for a row it replaces, a `sub`/`trim`/`later`/`drop` row in decisions.csv. `python3 bom_rows.py --append` appends the
  rows that aren't there yet (it never rewrites or re-sorts the files); then run budget-35k/budget.py and
  bom-full/check.py --cap.
- `later` rows are what the full machine still needs: they aren't in the cap's total.

Prices: `source` is a read named in `basis` (reads-2026-12-18.csv holds each read); `estimate` is ours. Prose rounds
prices over $1,000 to the nearest $500; these rows keep cents.
"""
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
ADDS = FT / "budget-35k" / "adds.csv"
DECISIONS = FT / "budget-35k" / "decisions.csv"
READS = FT / "budget-35k" / "reads-2026-12-17.csv"

AD = "https://www.automationdirect.com/pn/"
DK = "https://www.digikey.com/en/products/result?keywords="
FCH = "https://www.findchips.com/search/"
T_AD, T_DK, T_FC, T_WF = "2026-12-18T01:50Z", "2026-12-18T02:05Z", "2026-12-18T02:12Z", "2026-12-18T01:55Z"

# w_id, phase, what, vendor, part, qty, unit, unit_usd, basis kind, basis, read_utc, url, how, replaces, order_list,
# notes. how: "add" is an added line in adds.csv (A40 on, in this order; see MOVED); "overlay" is the same part as the order row
# `replaces` from another seller, a use_price row in reads-2026-12-17.csv; "later" isn't in the cap.
ROWS = [
    # ---- cables and glands the wire list adds (out/field-cables.csv) ----
    ("W01", "now", "18-core control cable, 20 AWG, unshielded, oil-resistant (Lapp OLFLEX 190 18C): the interlock "
     "station, the J1 gantry trunk and the lid switch, cut from one 24 ft length", "AutomationDirect", "L602018-1", 24,
     "ft", 5.26, "source", "AutomationDirect page: $105.20 for the 20 ft minimum, then by the foot; in stock", T_AD,
     AD + "L602018-1", "add", "B0425", "S1",
     "the station needs 17 cores + G/Y (tables.md); B0425's 12-core cable was short by 6"),
    ("W02", "now", "12-core shielded control cable, 20 AWG (LUTZE Silflex): laser status, room O2 monitor, AO3000 "
     "(with its alarm relay) and the scan controller's STATUS IN, 30 ft", "AutomationDirect", "A3092012-1", 30, "ft",
     3.84, "source", "AutomationDirect page: $76.80 for the 20 ft minimum, then by the foot; in stock", T_AD,
     AD + "A3092012-1", "add", "", "C6", "9.0 m needed (field-cables.csv) + ends"),
    ("W03", "now", "SJOOW 16/3 cord for the four valve cables G-01 to G-04 (DIN plugs), 40 ft", "AutomationDirect",
     "H11131603-1", 40, "ft", 0.91, "source",
     "AutomationDirect page: $18.20 for 20 ft, in stock (the 18/3 H11131803-1, $14.40, is on backorder)", T_AD,
     AD + "H11131603-1", "add", "", "C6",
     "11.5 m needed; check the valves' DIN plugs take 8.6 mm cable (Form A PG11 class: estimate)"),
    ("W04", "now", "M20 x 1.5 cable glands, 10-14 mm, locknut included (Bimed), 5/pk", "AutomationDirect", "BMSPX-23-W",
     2, "pack", 11.50, "source", "AutomationDirect page, in stock", T_AD, AD + "BMSPX-23-W", "add", "", "C6",
     "7 at the cabinet (station, J1 trunk, lid, laser status, room O2, AO3000, scan status) + 3 on the D4NS M20 entries"),
    ("W05", "now", "M16 x 1.5 cable glands, 5-10 mm, locknut included (Bimed), 5/pk: one more pack with B0384's two",
     "AutomationDirect", "BMSPX-21-W", 1, "pack", 6.25, "source", "AutomationDirect page, in stock", T_AD,
     AD + "BMSPX-21-W", "add", "", "C6", "13 M16 holes (holes-cabinet-body.csv); the vibrator's 4 mm cable takes "
     "the gland's reducing insert"),
    # ---- cabinet: X4 and the station ----
    ("W06", "now", "Double-level feed-through terminal block, 2.5 mm2 (Phoenix UTTB 2,5): X4, 32 positions on 16 "
     "blocks + 1 spare", "Digi-Key", "3044636", 17, "each", 2.88, "source", "Digi-Key API: 13,698 in stock", T_DK,
     DK + "3044636", "add", "", "C6", "X4 carries the safety chain, the laser's signals and the scan controller's "
     "STATUS IN (X4:27-32); 5.2 mm a block"),
    ("W07", "now", "End plate for X4 (Phoenix D-UTTB 2,5, blue; the gray 3074376 is out of stock)", "Digi-Key",
     "3047455", 2, "each", 1.13, "source", "Digi-Key API: 84 in stock", T_DK, DK + "3047455", "add", "", "C6", ""),
    ("W08", "now", "START push button, white, flush, 1 NO (IDEC HW1B-M1F10-W), the station's fifth hole", "RS",
     "HW1B-M1F10-W", 1, "each", 6.86, "source", "RS on findchips.com: 4 in stock (Newark: 15 at $10.46)", T_FC,
     FCH + "HW1B-M1F10-W", "add", "", "S1", "io-list S-14 and L-09: the laser's remote start"),
    ("W09", "now", "USB to RS-232 cable for the laser's serial port (FTDI US232R-100, 1 m, DB9 male) and a 6 ft DB9 "
     "M-F extension", "Digi-Key", "US232R-100-BULK", 1, "each", 34.80, "source",
     "Digi-Key API: $26.80, 576 in stock; the extension $8.00 (estimate)", T_DK, DK + "US232R-100-BULK", "add", "",
     "C3", "the Pi takes the PC's place on the serial link; IPG's external-control mode may need serial commands"),
    ("W10", "now", "NEMA L6-20P plug, 20 A 250 V, for the laser's cord (Facilities' new 208 V circuit; L6-20R "
     "suggested, Facilities picks)", "Digi-Key", "ASEL620P", 1, "each", 22.63, "source",
     "Digi-Key API: AC Works, 405 in stock", T_DK, DK + "ASEL620P", "add", "", "",
     "match it to the receptacle Facilities fits; the laser's cord is checked on arrival"),
    # ---- gas (GAS.md) ----
    ("W11", "now", "Flow cap: O'Keefe No. 81 metal orifice, E type (1/4 NPT male hex nipple), 303 SS, right after the "
     "regulator", "O'Keefe Controls", "E-81-SS (inferred)", 1, "each", 30.00, "estimate",
     "estimate; O'Keefe's site didn't answer the runner", "", "https://www.okcc.com/", "add", "", "G1b",
     "GAS.md section 2: 96.7 std L/min of argon at 30 psig"),
    ("W12", "now", "40 psig line relief after the regulator: brass 1/4 NPT ASME pop-safety valve, preset, for inert "
     "gas", "(class part, not chosen)", "", 1, "each", 40.00, "estimate", "estimate ($30-60, GAS.md section 2)", "", "",
     "add", "", "G1b", "caps the orifice at 119 std L/min and keeps G-01 under its 55 psi"),
    ("W13", "now", "Box pressure gauge: Dwyer Magnehelic 2010, 0-10 in. w.c., on the gas panel", "Global Test Supply",
     "2010", 1, "each", 79.00, "source", "Global Test Supply, read 2026-12-17 (GAS.md section 6; Instrumart $92)",
     "2026-12-17", "https://www.globaltestsupply.com/", "add", "", "G10",
     "PR 517 defers the G6b transmitter on the strength of this gauge"),
    ("W14", "now", "Box tap and gauge line: 1/8 NPT brass bulkhead with a 3/16 in. barb on the back wall, 5 ft of "
     "3/16 in. ID tubing (the Magnehelic ships with its 1/8 NPT tubing adapters)", "(not chosen)", "", 1, "set", 15.00,
     "estimate", "estimate", "", "", "add", "", "G10", "GAS.md section 6"),
    ("W15", "now", "Purge branch to the diffuser: a 3/8 in. brass compression union tee and a 3/8 in. brass ball "
     "valve (the GAS.md 3-way valve's job, split in two)", "(not chosen)", "", 1, "set", 30.00, "estimate",
     "estimate", "", "", "add", "", "G9", "GAS.md section 5"),
    # ---- substitutes for bom-full order rows ----
    ("W16", "now", "Key switch, 2 positions, maintained, key out in both (Schneider XB5AG21) + 2 x ZBE101 NO blocks: "
     "3 NO", "Digi-Key", "XB5AG21 + 2 x ZBE101", 1, "set", 114.51, "source",
     "Digi-Key API: XB5AG21 $90.41 (10 in stock), ZBE101 $12.05 (3,867)", T_DK, DK + "XB5AG21", "add", "B0435", "S1",
     "B0435's IDEC HW1K-2PB11 ($235.61): none in stock, 27 weeks"),
    ("W17", "now", "Station box, 5 holes for 22 mm operators (IDEC FB3W-512Z): E-stop, key, RESET, START, EMISSION",
     "RS", "FB3W-512Z", 1, "each", 57.59, "source", "RS on findchips.com: 19 in stock", T_FC, FCH + "FB3W-512Z", "add",
     "B0426", "S1", "B0426's 4-hole FB3W-413Z has no hole for START and none in stock"),
    ("W18", "now", "Safety relay Omron G9SE-201 (the same part)", "Newark", "G9SE-201 (Newark 44AC2478)", 1, "each",
     202.56, "source", "Newark on findchips.com: 25 in stock", T_FC, FCH + "G9SE-201", "overlay", "B0430", "S1",
     "Digi-Key $275.29"),
    ("W19", "now", "EMISSION pilot light IDEC HW1P-1FQD-R-24V (the same part)", "Newark", "HW1P-1FQD-R-24V", 1, "each",
     26.93, "source", "Newark on findchips.com: 571 in stock", T_FC, FCH + "HW1P-1FQD-R-24V", "overlay", "B0436", "S1",
     ""),
    ("W20", "now", "RESET push button IDEC HW1B-M1F10-S (the same part)", "RS", "HW1B-M1F10-S", 1, "each", 15.03,
     "source", "RS on findchips.com: 81 in stock", T_FC, FCH + "HW1B-M1F10-S", "overlay", "B0434", "S1", ""),
    ("W21", "now", "Safety door switch Omron D4NS-4CF (2NC/1NO, M20 entry) x 3: the lid and the beam tube's two "
     "half-shells", "Sager", "D4NS-4CF", 3, "each", 69.78, "source",
     "Sager on findchips.com: 4 in stock (Newark: 19 at $77.01; Digi-Key $96.91)", T_FC, FCH + "D4NS-4CF", "add",
     "B0433", "S5", "B0433 had two D4NS-2CF (G1/2 entry); the tube bracket carries two switches (drawings/README.md)"),
    ("W22", "now", "Operation key Omron D4DS-K1 x 2 (the same part)", "RS", "D4DS-K1", 2, "each", 12.59, "source",
     "RS on findchips.com: 209 in stock", T_FC, FCH + "D4DS-K1", "overlay", "B0432", "S5", "Digi-Key $13.93"),
    ("W23", "now", "Operation key Omron D4DS-K1, the third (the beam tube's second half-shell)", "RS", "D4DS-K1", 1,
     "each", 12.59, "source", "RS on findchips.com: 209 in stock", T_FC, FCH + "D4DS-K1", "add", "", "S5", ""),
    ("W24", "now", "DIN rail end bracket Phoenix CLIPFIX 35 x 10", "Digi-Key", "3022218", 10, "each", 1.23, "source",
     "Digi-Key API: 42,366 in stock", T_DK, DK + "3022218", "add", "B0370", "C6",
     "B0370 was a 50-pack ($79) for 8"),
    ("W25", "now", "DIN rail 35 x 7.5, perforated, 2 m (Phoenix NS 35/7.5): rails B, C, D (1.171 m)", "Digi-Key",
     "0801733", 1, "each", 13.94, "source", "Digi-Key API: 7,340 in stock", T_DK, DK + "0801733", "add", "B0372", "C6",
     "B0372 was a 10 m pack ($42.50)"),
    ("W26", "now", "DIN rail 35 x 15, perforated, 1.5 mm, 2 m (Phoenix NS 35/15): rail A (480 mm), as #408 asks",
     "RS", "1201730", 1, "each", 8.49, "source", "RS on findchips.com: 727 in stock, minimum 1", T_FC,
     FCH + "1201730", "add", "B0371", "C6", "B0371 was a 10 m pack ($71)"),
    ("W27", "now", "Terminal block jumpers DN-24J2Y, one pack of 5 (the 5 the strips need, no spares)",
     "AutomationDirect", "DN-24J2Y", 1, "pack", 33.00, "source", "AutomationDirect page", T_AD, AD + "DN-24J2Y", "add",
     "B0405", "C6", "B0405 was two packs"),
    ("W28", "now", "BYU-built Pi input board: 12 opto inputs (3 x Lite-On LTV-847, 4.7 kohm 0.5 W, 1N4148, LEDs), a "
     "2 x 20 header and ribbon to the Pi, screw terminals for the 12 inputs and the Pi's 8 outputs (X5), on perfboard "
     "and a printed DIN carrier", "Digi-Key (parts); BYU (build)", "LTV-847 + passives", 1, "set", 35.00, "estimate",
     "LTV-847 $1.80 (Digi-Key API, 19,806 in stock); the rest estimate", T_DK, DK + "LTV-847", "add", "B0369", "C3",
     "io-list P-04: each input on its own Pi pin (the drawn RS-485 Modbus board doesn't do that); replaces the "
     "Winford X5 breakout too"),
    ("W29", "now", "BYU-built dead-weight pallet relief on the door's top: stock for the body, cap and pallet "
     "(drawings/relief-*)", "(stock; BYU shop)", "", 1, "set", 30.00, "estimate", "estimate", "", "", "add", "B0101",
     "E6", "GAS.md section 3: lifts at 18.5 mbar, passes the capped flow"),
    # ---- later: not in the cap's total ----
    ("W30", "later", "Snap-in terminal tags DN-LA100 (B0385, backordered)", "AutomationDirect", "DN-LA100", 1, "each",
     66.00, "source", "AutomationDirect page (backordered)", T_AD, AD + "DN-LA100", "later", "B0385", "C6",
     "now: numbers printed on B0386's labels or the lab's label printer"),
    ("W31", "later", "Cat 6 S/FTP patch cable, the PC to the Pi (B0356)", "AutomationDirect", "C6A-STPBL-S7", 1, "each",
     19.50, "source", "bom-full B0356", "", "", "later", "B0356", "C2",
     "only with the PC (C1), if the XY2-100 controller's fallback is used"),
    ("W32", "later", "Second plug-cover lockout (B0522: two to one)", "Uline", "H-3435", 1, "each", 20.00, "source",
     "bom-full B0522", "", "", "later", "B0522", "S26", "the laser is locked out at Facilities' lockable disconnect"),
    ("W33", "later", "DIN-rail breakout for the Pi's 40-pin header (Winford BRKG2X20-L-DIN) and a ribbon, if the "
     "BYU board's terminals prove awkward", "Winford", "BRKG2X20-L-DIN", 1, "each", 44.50, "source",
     "Winford page: $39.50; ribbon $5.00 (estimate)", T_WF, "https://www.winford.com/products/brkg2x20.php", "later", "",
     "C3", ""),
    ("W34", "later", "Opto input modules Phoenix PLC-OSC- 24DC/ 48DC/100 x 10 (the BYU board's upgrade)", "Digi-Key",
     "2966728", 10, "each", 31.80, "source", "Digi-Key API, 2026-12-17: 77 in stock", "2026-12-17", DK + "2966728", "later",
     "", "C3", "or Finder 38.81.7.024.7048 ($33.26 at 10, none in stock)"),
    ("W35", "later", "Exhaust O2 transmitter cable (G6, the second OX-6): 4-core shielded, 20 ft", "AutomationDirect",
     "A3092004-1", 20, "ft", 1.89, "source", "AutomationDirect page", T_AD, AD + "A3092004-1", "later", "", "G6",
     "with G6, after first coupons"),
    ("W36", "later", "K3 to the RTC4's /STOP (Belden 8723 class, 2 m) and an M16 4-8 mm gland: the RTC4 fallback",
     "(not chosen)", "", 1, "set", 15.00, "estimate", "estimate", "", "", "later", "", "L7",
     "only if the XY2-100 controller's fallback is used"),
    ("W37", "later", "Monitoring cables: scope_A-F (RG58 BNC, MON8), led_trig (LED drivers), tc_ch2 and tc_ch3 (type K "
     "extension), the layer camera's link", "(not chosen)", "", 1, "set", 120.00, "estimate", "estimate", "", "", "later",
     "", "", "with MON2, MON8 and the camera, after first coupons"),
    # ---- now, found after the first pass (GAS.md section 9's gap) ----
    ("W38", "now", "Main needle valve on the T3's branch, between G-01 and tee B (GAS.md section 1): the same valve as "
     "the low-flow branch's B0263, Cv 0.42, held by its bonnet nut through the panel's hole P3", "McMaster-Carr",
     "7833K76", 1, "each", 41.68, "source", "bom-full B0263 (the same part)", "", "https://www.mcmaster.com/7833K76/",
     "add", "", "G1b", "parts.csv G1b names a needle valve; bom-full's G1b order rows had none. It sets the T3's "
     "86 L/min and the 20 L/min purge; Cv 0.19 is needed (model), so it works about half open"),
    ("W39", "now", "Hex nipple joining G-01's outlet to the main needle valve: brass, 1/4 NPT male x male",
     "(not chosen)", "", 1, "each", 4.00, "estimate", "estimate", "", "", "add", "", "G1b", "GAS.md section 1"),
]


# decisions.csv rows for the order rows these replace (cut label, key, action, new_qty, category, when, risk, gives_up,
# evidence)
C_ST = "Station and door switches (S1, S5; issue 488): in-stock parts, a 5-hole box for START, three D4NS"
C_CAB = "Cabinet rails, end brackets, jumpers and tags (C6; issue 488)"
C_PI = "Pi input board (C3; issue 488): a BYU-built opto board on the Pi's pins"
C_REL = "Box relief (E6; issue 488): the BYU-built dead-weight pallet"
C_PC = "PC link and the second plug lockout (C2, S26; issue 488)"
C_ADD = "Wiring and gas parts the wire list and the gas notes add (issue 488)"
EV = "wiring/out/bom-rows.csv"
# A replaced row whose parts.csv line stays in the build (S1, S5, E6) is a `drop`, so budget.py doesn't mark the whole
# line dropped; elsewhere a `sub` that never comes back. The added line names the row in `replaces`.
DECS = [
    (C_ST, "B0435", "bom", "drop", "", "substitute", "", 2,
     "IDEC's HW1K key switch (none in stock, 27 weeks): Schneider's XB5AG21 with two more ZBE101 blocks gives 3 NO in "
     "the same 22 mm hole; a fourth contact (the key-monitor input kept for the supervisor run) needs a second operator",
     "Digi-Key API 2026-12-18: HW1K-2PB11 none in stock, 27 weeks; XB5AG21 10 in stock"),
    (C_ST, "B0426", "bom", "drop", "", "substitute", "", 1, "nothing: the 5-hole box has a hole for START",
     "RS on findchips.com 2026-12-18: FB3W-512Z, 19 in stock"),
    (C_ST, "B0433", "bom", "drop", "", "substitute", "", 1,
     "nothing: three D4NS-4CF (M20 entry, for the Bimed glands without a G1/2 adapter) for the lid and the beam tube's "
     "two half-shells, in place of two D4NS-2CF", "Sager on findchips.com 2026-12-18; drawings/README.md, tube-switch-bracket"),
    (C_ST, "B0425", "bom", "drop", "", "substitute", "", 1,
     "nothing: an 18-core cable (the station needs 17 cores + G/Y), and the same reel feeds the J1 trunk and the lid",
     "wiring/out/tables.md, the station's core map"),
    (C_CAB, "B0370", "bom", "sub", "", "cheaper source", "never: 10 CLIPFIX 35", 1, "nothing: 8 brackets are needed",
     "Digi-Key API 2026-12-18"),
    (C_CAB, "B0372", "bom", "sub", "", "cheaper source", "never: one 2 m Phoenix rail", 1,
     "nothing: rails B, C, D take 1.171 m", "Digi-Key API 2026-12-18"),
    (C_CAB, "B0371", "bom", "sub", "", "cheaper source", "never: one 2 m Phoenix NS 35/15 rail", 1,
     "nothing: rail A takes 480 mm of a 1.5 mm rail, as #408 asks", "RS on findchips.com 2026-12-18"),
    (C_CAB, "B0405", "bom", "sub", "", "trim", "never: one pack", 1, "the two spare jumpers",
     "AutomationDirect 2026-12-18"),
    (C_CAB, "B0385", "bom", "later", "", "defer", "if printed labels won't do (DN-LA100 is backordered anyway)", 1,
     "snap-in tags: terminal numbers are printed on B0386's labels or the lab's label printer",
     "AutomationDirect page 2026-12-18: backordered"),
    (C_PI, "B0369", "bom", "sub", "", "substitute", "never: the BYU-built board replaces it", 2,
     "the RS-485 Modbus board: it polls inputs over a bus where io-list P-04 puts each input on its own Pi pin; BYU "
     "builds a 12-input LTV-847 board (about 2 h, labor)", "control/io-list.csv P-04"),
    (C_PI, "B0373", "bom", "drop", "", "substitute", "", 1,
     "the UM 72 carrier: it held the eletechsup board; the BYU board is on a printed carrier", "control/io-list.csv P-04"),
    (C_REL, "B0101", "bom", "drop", "", "substitute", "", 2,
     "a bought relief valve or bubbler: BYU makes the dead-weight pallet relief on the door's top (drawings/relief-*)",
     "wiring/GAS.md section 3"),
    (C_PC, "B0356", "bom", "later", "", "defer", "with the PC (C1), if the XY2-100 controller's fallback is used", 1,
     "nothing now: the PC moved to later (issue 551)", "issue 551"),
    (C_PC, "B0522", "bom", "trim", "1", "trim", "", 1,
     "the laser's plug cover: Facilities' lockable disconnect locks the laser out (walkthrough, Dec 17)", "issue 455"),
    (C_ADD, "W488", "token", "drop", "", "added", "", 1, "", "the wire list's and GAS.md's added parts"),
]


# PR 294's branch gave A40 and A41 to the booster loop's flow switch and fittings (issue L10w) after this list was
# numbered, so W01 and W02 take the next free ids after A66. The rest keep theirs: the Jan 4 list names PR 506's
# lines by them (A8-A42-PR-506 and so on; its A8-A40-PR-506 is W01, the station cable).
MOVED = {40: 67, 41: 68}


def row_dicts():
    out, n = [], 40
    for r in ROWS:
        (wid, ph, what, vend, pn, qty, unit, uusd, kind, basis, read, url, how, repl, ol, notes) = r
        add = ""
        if how == "add":
            add, n = f"A{MOVED.get(n, n)}", n + 1
        out.append(dict(w_id=wid, phase=ph, what=what, vendor=vend, part_number=pn, qty=qty, unit=unit,
                        unit_usd=f"{uusd:.2f}", ext_usd=f"{uusd * qty:.2f}", basis_kind=kind, basis=basis,
                        read_utc=read, url=url, budget_row=add or {"overlay": "reads overlay", "later": "later"}[how],
                        replaces=repl, order_list_id=ol, notes=notes))
    return out


FIELDS = ["w_id", "phase", "what", "vendor", "part_number", "qty", "unit", "unit_usd", "ext_usd", "basis_kind", "basis",
          "read_utc", "url", "budget_row", "replaces", "order_list_id", "notes"]


def write(rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / "bom-rows.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    now = [r for r in rows if r["phase"] == "now"]
    later = [r for r in rows if r["phase"] == "later"]
    lines = ["| id | phase | what | seller, part | qty | ext. | basis | budget row | replaces |",
             "|---|---|---|---|---:|---:|---|---|---|"]
    for r in rows:
        pn = f"{r['vendor']}, {r['part_number']}" if r["part_number"] else r["vendor"]
        lines.append(f"| {r['w_id']} | {r['phase']} | {r['what']} | {pn} | {r['qty']} {r['unit']} | "
                     f"${float(r['ext_usd']):,.2f} | {r['basis_kind']}: {r['basis']} | {r['budget_row']} | "
                     f"{r['replaces']} |")
    lines.append(f"| | **now** | | | | **${sum(float(r['ext_usd']) for r in now):,.2f}** | | | |")
    lines.append(f"| | **later** | | | | **${sum(float(r['ext_usd']) for r in later):,.2f}** | | | |")
    (OUT / "bom-rows.md").write_text("\n".join(lines) + "\n")


def _append(path, key, make):
    """Append the rows `make` gives whose key isn't in the file yet; `key` is a column or a tuple of columns."""
    k = (lambda r: tuple(r[c] for c in key)) if isinstance(key, tuple) else (lambda r: r[key])
    with open(path, newline="") as fh:
        rd = csv.DictReader(fh)
        fields, have = rd.fieldnames, {k(r) for r in rd}
    new = [r for r in make() if k(r) not in have]
    if new:
        with open(path, "a", newline="") as fh:
            csv.DictWriter(fh, fieldnames=fields, lineterminator="\n").writerows(new)
    return len(new)


def append_budget(rows):
    wid = {r["replaces"]: r["w_id"] for r in rows if r["replaces"]}

    def adds():
        return [dict(add_id=r["budget_row"], replaces=r["replaces"] or "W488",
                     item=f"{r['what']} (wiring {r['w_id']}, issue 488)", vendor=r["vendor"],
                     part_number=r["part_number"], url=r["url"], qty=r["qty"], unit_usd=r["unit_usd"],
                     ext_usd=r["ext_usd"], via="ME Orders", taxable="no",
                     price_basis=f"{r['basis_kind']}: {r['basis']}", read_utc=r["read_utc"],
                     returns="custom build, no returns" if "BYU-built" in r["what"] else "", notes=r["notes"],
                     order_list_id=r["order_list_id"], group="now")
                for r in rows if r["budget_row"].startswith("A")]

    def overlays():
        return [dict(read_utc=r["read_utc"], item=f"{r['what']} (wiring {r['w_id']}, issue 488)",
                     vendor=f"{r['vendor']} (via Findchips)", part=r["part_number"], url=r["url"],
                     price_usd=r["unit_usd"], stock=r["basis"].split(": ", 1)[-1], delivery="", returns="",
                     status="read (aggregator)", bom_id=r["replaces"], add_id="", use_price="yes",
                     note=f"{EV} {r['w_id']}: {r['notes']}".rstrip(": "))
                for r in rows if r["budget_row"] == "reads overlay"]

    def decs():
        return [dict(cut=c, key=k, match=m, action=a, new_qty=q, category=cat, when=wh, risk=rk, gives_up=g,
                     evidence=f"{ev} ({EV} {wid[k]})" if k in wid else f"{ev} ({EV})", later_usd="")
                for (c, k, m, a, q, cat, wh, rk, g, ev) in DECS]

    n1 = _append(ADDS, "add_id", adds)
    n2 = _append(READS, ("bom_id", "read_utc"), overlays)
    n3 = _append(DECISIONS, "key", decs)
    print(f"appended {n1} adds, {n2} reads overlays and {n3} decisions")


if __name__ == "__main__":
    rows = row_dicts()
    write(rows)
    print(f"now ${sum(float(r['ext_usd']) for r in rows if r['phase'] == 'now'):,.2f}, "
          f"later ${sum(float(r['ext_usd']) for r in rows if r['phase'] == 'later'):,.2f}")
    if "--append" in sys.argv:
        append_budget(rows)
