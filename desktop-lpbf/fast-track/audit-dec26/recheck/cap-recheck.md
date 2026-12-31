# The Jan 4 list after the Dec 30 re-check: the merge, the $35,000 check re-added, and the cuts

Written Dec 30, 2026, between 20:15 and 21:00 UTC, after the re-check's rows were merged into `shop/jan4-final/ops.csv` and
the list was rebuilt (`shop/jan4_final.py`, `shop/jan4_cap.py`).

## 1. What went into the list

`merge_ops.py` appended 177 rows (ops 203 to 379) from eight files, in this order:

1. [`ops-audits-1-2.csv`](ops-audits-1-2.csv)
2. [`ops-audits-3-4.csv`](ops-audits-3-4.csv)
3. [`ops-audits-5-6.csv`](ops-audits-5-6.csv)
4. [`ops-audits-7-8.csv`](ops-audits-7-8.csv)
5. [`ops-fit.csv`](ops-fit.csv)
6. [`ops-picks-a.csv`](ops-picks-a.csv)
7. [`ops-picks-b.csv`](ops-picks-b.csv)
8. [`ops-lead.csv`](ops-lead.csv)

It left out 17 rows that another row carries, each with its reason in the script's `SKIP` list. Where two sources
disagreed:

- **The audit rows win on what is needed. The picks rows win on which part**, wherever the two agree on the need.
- **MON6.** Audit 7's split into five named lines stands, and the stage channel is MON6-TC's third patch. picks-a's
  bundle and its H2-STAGE-TC line are left out. picks-a found the type K extension cable on no line, so it is the new
  `MON6-EXT`.
- **C18.** Audit 7's four lines stand. picks-a's parts are put on them: the 5 A USB-C cable cut to a pigtail, the
  piston board's parts and the Pi's clock battery.
- **G-VENT.** Audits 4 G-2 and 5 F11 are one row, with picks-b's flowmeter, valves and pump.
- **The station reset.** Audits 6 S4 and 7 C-05 are one row (`C05-STATION-RESET`).

Three of picks-a's reads went with the rows they belonged to. They are kept in
[`picks-a-superseded-reads.csv`](picks-a-superseded-reads.csv).

A last pass ([`picks-c.md`](picks-c.md), ops 380 to 405) named parts for 20 of the 26 lines still at PICK or with no seller. Six live reads of my own followed, in `reads/dec30-lead.csv`: R6-FUSE-LINK, the three MON6 parts, MON6-EXT and C18-BUFFER.

**Two fixes to `jan4_final.py`:**

- **It applied reads in file-name order.** A Dec 29 read in `pages.csv` or `rig.csv` overrode a Dec 30 read of the same part in `dec30-*.csv`. It now applies them oldest first.
- **It dropped stale reads without a word.** It now prints them. All 15 are reads of parts that have since been replaced on their lines, so skipping them is right. Each line's new part has its own read.

The result is 565 lines:

| Status | Lines | Total |
|---|---:|---:|
| BUY | 377 | $21,312 |
| HOLD | 93 | $8,898 |
| PICK | 4 | $274 |
| ONLY IF | 42 | $12,304 |
| DROP | 37 | |
| STOCK | 12 | |

That compares with 349 BUY lines ($19,300) and 35 PICK lines ($2,341) before. 349 lines were read live in the last two
days, and every BUY line now has a seller.

**The four PICKs left:**

- `L402`: no US seller has a 12 V vibration motor in a 130-size can.
- `R-FIT-REG-END`: waits on where the orifice goes.
- `D1-KIT`: the stocked nonsparking tools are too wide.
- `F5-ELBOWS`: no BSPP elbow page could be read.

## 2. The $35,000 check, re-added from the lines

**Corrected Dec 31** ([`cap-fable-check.md`](cap-fable-check.md)): the scan board's duties were counted twice, so the
all-in figure is $42,455 to $43,732, and $1,004 to $2,431 over with the recommended cuts and supplies outside the cap.
The figures below are the Dec 30 ones.

[`cap_readd.py`](cap_readd.py) adds the plan straight from `jan4-final.csv` and `budget-35k/bought.csv`. It does not
call `jan4_cap.py`:

| | `cap_readd.py` | `jan4-cap.md` |
|---|---:|---:|
| paid, or due on delivery (bought.csv) | $8,608 | $8,498 |
| the Wiegmann box (ordered Dec 23) | $850 | $850 |
| BUY | $21,312 | $21,312 |
| HOLD (less `L019` and `E6-CORD-L615`, the alternatives to lines 267 and 22) | $8,716 | $8,716 |
| PICK, at estimates | $274 | $274 |
| ONLY IF counted in: one chiller (CW-5200) with freight, one window | $1,752 | $1,752 |
| **plan before shipping, tax and tariffs** | **$41,513** | **$41,403** |

The two agree line for line except for **$110: bought.csv row L6**, two HDR-150-15 supplies from Mouser marked
"pending, no order email through Dec 22". `jan4_cap.py` counts only rows marked bought, so it leaves them out of the
paid total.

The Jan 4 list also BUYs the same pair: `L011`, $75. If the December order went through, that was a double order.
**`L011` is now HOLD** until someone checks the Mouser account on Jan 4. The plan carries it either way, so the gap
is at most $40.

All in, the plan is $42,513 to $43,877: shipping on 52 vendor orders, 0 to 7.45 % tax on card and local carts, and a
10 to 25 % tariff allowance on flagged goods. That is about $2,500 more than on Dec 30 morning
($40,000 to $41,500). The largest adds:

- the T3 and tall-module parts the audits found missing, all on HOLD: `M-TALL-*`, `H1-T3-PROBES`, `G4-T3-EXHAUST`,
  `D1-T3-KIT` and PR 562's A43 bars, about $870;
- the monitoring thermocouples' named parts: union, probe, plugs, sockets and cable;
- the gas and cooling fittings from the fit check;
- the 24 x 24 in. plate (`L045`): $256 read, against a $150 estimate;
- the audits' small new lines, now at read prices. Stainless fittings for the panel's stainless tube cost more than the brass ones estimated: `A8-A54-PR-506` and `G5-VENT-LINE`, about $390 for the two, against $70 estimated (picks-c.md, item 1).

Twenty lines got cheaper or were dropped. Among them are the Zaber bracket fasteners and the floor anchors
(`L304`).

**Not in the plan, each with its own yes:**

- ONLY IF lines not counted in: $10,400. The biggest are the CW-6000 chiller ($1,645 with freight), the windows'
  fallbacks, the second OX-6, the sample pump, span gas, shop gauges and the balance.
- The vacuum: $3,190 if its nameplate fails (audit 8, Jan 3).
- Facilities' 208 V circuit: about $1,000.

## 3. The recommended cuts: what each costs us, and whether it is still right

Together they are $3,358 to $3,508, up from $3,104 because the tall-module cut now takes in the four tall-module
lines the audits added. With all of them the plan is $39,006 to $40,520 all in. Counting the $4,147 of powder,
gas and safety supplies outside the hardware cap, it is **$36,062 to $37,576: still $1,062 to $2,576 over**. Decision 1
on Dec 30 morning said $33,800 to $35,400.

| Cut | Saves | What it costs us | Still right? |
|---|---:|---|---|
| CB 154's own bench (`L102`) | $769, plus $150 to $300 freight | Nothing, **if a free bench exists**. `budget-35k/t3.md` records that the lab inventory found CB 154's tables in use by the atomizer. Audit 8 (B9) calls the cut not real until a free bench is found | **Not yet.** Count it only once someone names a free bench that passes PR 562's checks, by Jan 3 (decision 3). Otherwise add $920 to $1,070 and S1 waits for the freight |
| Two-cylinder header later (`L322`, `L329` to `L333`) | $474 | A three-bar T3 build needs a cylinder change partway through, and the first Ø40 builds don't need the header. The industrial hygienist has to approve a second cylinder in any case. The sellers' pages now show it about $320 dearer, so buying it later costs about $720 | **Yes.** Audit 8's "counted twice" is about PRs 517 and 562 each counting the same $680 in their own budgets. Here the header and the tall module are separate lines, so nothing is counted twice |
| The tall Ø40 module's parts later (now nine lines) | $531 | Nothing for the first coupons. The module isn't drawn, so these couldn't be ordered on Jan 4 anyway | **Yes** |
| A PVC offcut in place of McMaster-Carr's 2 ft of 12 in. pipe (`L028`, $199) | $150 | A call or a visit, and McMaster-Carr's next-day length if none turns up by Jan 8 | **Yes**, small |
| Ask EHS and the atomizer lab for the Class D agent, the coats, the scoop and the dustpan (`L342`, `L339`, `L369`, `L360`) | $1,203 | Nothing if they say yes. If they say no, all four ship in days: the dustpan is now McMaster-Carr's 6535A2, next day, since the Ampco D-50 is sold out | **Yes, as an ask.** The saving is only real if EHS says yes. Buy them if there is no answer by about Jan 8 |
| Door switches from Sager | $81 | One more vendor order. Sager's stock (4 on Dec 28) wasn't re-read. Only one switch (`L249`) is BUY now, since the two half-shell switches are HOLD, so the Jan 4 saving is about a third of this | **Yes**, small. It doesn't change the answer |

The non-recommended cuts ($1,513: glasses, glove bags, frame supports, the uncoated window, and the like) are
still wrong for the reasons in `jan4-cap.md`. **The plain answer for decision 1:**

- Even with every recommended cut, and with supplies counted outside the cap, the plan is $1,062 to $2,576 over.
- If no free bench is found, it is about $1,900 to $3,500 over. EHS's items are supplies, so a no from EHS adds $1,203 to the spend but nothing to this figure (corrected Dec 31; this said $3,200 to $4,850).
- The choice is a yes on going over, or cutting into what the audits asked for.

## 4. Duplicates, things already bought, and parts that fit together (from the merge and the two picks helpers)

- **Possible double buy, `L011`, HDR-150-15 x 2.** See §2. HOLD until the Mouser account is checked.
- **`C15-MODBUS` may be bought already.** The eletechsup 24DIA16 bought Dec 18 (bought.csv C3, due about Jan 6) is
  a 16-input RS-485 Modbus board with its own USB adapter. The joined program could read it in place of Waveshare's
  8-input module, so the dropped `L016` leaves nothing stranded. The line's note says to check this in request 1.
- **`A8-A30-round-6`, the round 6 board, $580.** Decision 7 orders it on a card now. If that happens, strike the
  Jan 4 line, as its item says.
- **`L108`** (M5 x 20, HOLD) may repeat port plate S's screws in `A8-A42-PR-562`.
- **`C3-PTEST`:** its port adapters are `L154`'s and its gauge can be one of `L201`'s.
- **`L305` and `L306`** (snap hook, chain) may repeat `L320`'s bracket and straps. Only one cylinder is bought now.
- **`L226`:** its hose repeated the 20 ft inside `L126`, which picks-b took out of `L126`.
- **`L210`:** its two barbs are `L270`'s part.
- **The KMTSS-062U-6 probe:** 5 were in stock Dec 29. The BUY lines take 4 (`L290`, `L303`, `MON6-PROBE`), and
  the HOLD lines would take 4 more. Read again at 20:38: 5 in stock, more in about 4 weeks. The BUY lines are covered if ordered together.
- **Thermocouple patches:** they have bare tails (maker's sheet), so `MON6-PLUG`'s plugs are needed, not spares.
  Digi-Key's "plug" field is wrong.
- **`S-O2-SUPPLY`:** a 24 VAC plug-in would put the room OX-6 above its 24 VAC limit at its 3 W load (Triad's
  sheet: up to 29.5 VAC at no load). It is now a 16 VAC Class 2 unit.
- **`P1-PARK`:** the park sensor's output is 24 V PNP. It goes to a 24 V input or through a divider, never straight
  onto a Pi pin.
- **`L210`:** a 1 gpm flow switch resets near 0.8 gpm. The 0.75 gpm switch the waits_on asked for would allow
  0.55 gpm. Check the trip at S2.
- **`G6B-PRESSURE`:** the Dwyer MSX-W23 isn't stocked (5 weeks), so it arrives in early February, after its Jan 19
  need. It also wants an MCC 128 channel that PR 562 claims.
- **`A8-A51-PR-506`:** no 40 psi ASME relief is made in 1/4 NPT. McMaster-Carr's are 1/2 NPT in and 3/4 NPT out, so
  the line needs a 1/2 NPT tee that no line buys. It is HOLD.
- **`L402`:** no US seller has a 12 V vibration motor in a 130-size can.
- **Bundle lines:** six lines price a bundle under one part number. Running `read_dk_mouser.py` again would re-price
  them at that part alone (picks-a.md, "Before the next list run").
- **A8-A54-PR-506 and G5-VENT-LINE:** GAS.md asks for brass tees and valves, but the panel's 3/8 in. runs are 304 stainless (`L357`, `L358`). Brass two-ferrule fittings shouldn't be made up on stainless tube, so stainless parts are named. `A8-A54` may also repeat `L235`'s three union tees: count the tees on the drawing before ordering either.
- **M13-LIDSTOP:** a chain can't hold the lid at 20 to 25 degrees. A friction stay (McMaster-Carr 1800A12) can, if the lid's torque falls in its range. HOLD until row B3.
- **M04-RIVETNUTS:** McMaster-Carr has no closed-end M4 stainless rivet nut. The open-end one named needs thread sealant.
- **O2-SAMPLE:** the rotameter that covers the range has a 3-week lead, so it misses Jan 12. It is HOLD until row O1.
