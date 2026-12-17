# CuDED-1 controls and interlocks: subsystem Pareto study (issue 522)

Read 2026-12-17 (04:15-05:04 UTC). Prices are exact in `options.csv`; prose rounds to $500.

## Answer first

- **Controller: LinuxCNC on one Mesa 7I76EU (`K-LCNC-7I76EU`), about $2,000** (low $1,000, high $3,000), lead about 1 week. It
  does what the designed 7I96S + 7I84U pair does (5 step/dir axes, 32 in, 16 out, an isolated 0-10 V output for the
  laser's power command, RS-485), and one card is in stock (51) while both designed cards read "Out Of Stock" today.
  Runner-up: the designed pair (`K-LCNC-7I96S`), same price, but its lead is an estimate of about 4 weeks.
- **Safety chain: Banner SC10-2roe on both chains, a D4SL-N guard-locking switch plus an IDEM BPZ coded switch on the
  door, two mirrored contactors** (`S-ILK-SC10-LOCK`), $2,000 in all, about $630 more than the chain as designed ($1,000). It reaches PL d (PL e possible on the input and logic with validation), has no series fault
  masking (each device on its own input), and holds the door locked until emission is off (trip time 0 ms at the door).
  The chain as designed (two G9SE-201, two D4NS in series, one contactor) is credited only PL c here and has no guard
  locking, so it fails the safety study's asks (PL d, guard locking, EN and MOD dropped by a safety output).
- **Laser Class 1 kit: `S-LASER-K`, about $7,000** (low $6,000, high $12,000): that chain, a Thorlabs PDA20CS2 return-light
  monitor with a comparator and latch made at BYU (about 0.05 ms from return light to MOD and EN low, an estimate;
  the Raycus RFL-C1000 guide lists no back-reflection alarm), and the rest of the kit re-read part by part.
- **Net against the fast track: expected cost falls by about $3,000** (X-CONTROLS $1,000 and S-LASER $11,000 become
  $2,000 and $7,000: $12,000 to $9,000, a change of -$3,000). Lead stays 1 week; build hours rise (70 h against 30 h).
- Runner-up for the kit: `S-LASER-K2` (Dold LG5925 + G9SE-201, D4SL-N lock + INCH switch), about $6,500 expected, but its
  door switches share one series string (DCavg medium at best, ISO/TR 24119).

## The fast track's assumption: partly confirmed

The fast track charged `X-CONTROLS` $500/$1,000/$2,500, 1/1/2 weeks, 30 h, and `S-LASER` $6,500/$11,000/$15,000,
1/2/4 weeks, 30 h; all estimates (it passes S-LASER as "yes").

- **X-CONTROLS: refuted as too low.** Priced from BOM C01-C07 at today's listings it is $1,000/$2,000/$3,000 (Mesa 7I96S
  [$149.00](http://store.mesanet.com/index.php?route=product/product&product_id=374) and 7I84U
  [$79.00](http://store.mesanet.com/index.php?route=product/product&product_id=410), both out of stock at 05:04 UTC; N100 PC $299.99;
  24 V supply $59.66; cabinet $472 + $91). Build hours are 66-70, not 30 (scaled from PR 294's 106 h for 78 I/O points; estimate).
  Swapping to the in-stock [7I76EU ($219.00, 51)](http://store.mesanet.com/index.php?route=product/product&product_id=399) keeps
  the function at $2,000 and 1 week.
- **S-LASER: price refuted (too high), function refuted (too weak).** Part by part the kit is $5,500/$6,500/$12,000, below the
  fast track's $11,000. But the chain as designed gets only PL c and has no guard locking, so it is not the kit the safety
  study asks for. The compliant kit `S-LASER-K` is $7,000 expected.
- **Gap that stays an estimate:** build hours, the contactor price (the Digi-Key page showed specs, not a price), the BR
  comparator and latch design, and the high cases. LSO review is still needed before any of it counts as Class 1.
- Laser interface (Raycus guide, [RuStan.ru copy](https://RuStan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf)):
  one passive interlock loop on DB9 pins 6-7 (5 V, 20 mA, not latched), MOD at 24 V, modulation 50-50,000 Hz, no back-reflection
  alarm, so EN and MOD must be dropped by a safety output as well as the loop. MAX manuals were blocked (403, Anubis).

## Options and front

All 26 options (cost in USD expected, with low-high; lead weeks expected; `pl` is the ISO 13849-1 level from `pl.py`, an
IFA simplified-method estimate; `trip_ms` is door opening or return light to no emission):

| Option | Cost expected (low-high) | Lead wk | Hours | Metrics | Status |
|---|---|---|---|---|---|
| X-CONTROLS | $1,966 ($1,223-3,069) | 4 | 70 | - | listing + estimate |
| S-LASER | $6,368 ($5,491-11,852) | 1 | 32 | pl=c | listing (via lab Pi) + estimate |
| S-LASER-K | $6,997 ($6,130-12,164) | 1 | 36 | pl=d | listing (via lab Pi) + estimate |
| S-LASER-K2 | $6,656 ($5,790-11,998) | 1 | 34 | pl=d | listing (via lab Pi) + estimate |
| K-LCNC-7I96S | $1,966 ($1,223-3,069) | 4 | 70 | io_in=43, in_stock=False | listing + estimate |
| K-LCNC-7I76EU | $1,957 ($1,214-2,819) | 1 | 66 | io_in=32, in_stock=True | listing + estimate |
| K-LCNC-7I76EU-MODBUS | $2,077 ($1,254-3,039) | 1 | 72 | io_in=32, in_stock=True | listing + estimate |
| K-DUET-6XD | $2,246 ($1,488-3,188) | 1 | 80 | io_in=20, in_stock=True | listing + estimate |
| K-KLIPPER | $1,780 ($1,042-2,422) | 2 | 95 | io_in=12, in_stock=True | listing + estimate |
| K-GRBLHAL | $1,973 ($1,215-2,915) | 1.5 | 95 | io_in=8, in_stock=True | listing + estimate |
| K-LCNC-CLICK | $3,213 ($2,410-4,215) | 1 | 84 | io_in=48, in_stock=True | listing (via lab Pi) + estimate |
| K-LCNC-S71200 | $4,038 ($2,555-5,450) | 4 | 90 | io_in=46, in_stock=False | listing (via lab Pi) + estimate |
| K-BECKHOFF | $6,373 ($3,740-9,880) | 4 | 110 | io_in=32, in_stock=None | listing + quote only + estimate |
| S-ILK-ASDESIGNED | $1,216 ($998-1,757) | 1 | 15 | pl=c, trip_ms=25 | listing (via lab Pi) + estimate |
| S-ILK-G9SE401-2K | $1,471 ($1,253-1,888) | 1 | 20 | pl=d, trip_ms=20 | listing (via lab Pi) + estimate |
| S-ILK-LG5925-2K | $1,110 ($902-1,508) | 0.5 | 20 | pl=d, trip_ms=25 | listing (via lab Pi) + estimate |
| S-ILK-LG5925-LOCK | $1,505 ($1,297-1,902) | 1 | 24 | pl=d, trip_ms=0 | listing (via lab Pi) + estimate |
| S-ILK-SC10-LOCK | $1,845 ($1,637-2,068) | 1 | 26 | pl=d, trip_ms=0 | listing (via lab Pi) + estimate |
| S-ILK-SC10-CODED | $1,582 ($1,374-1,805) | 1 | 22 | pl=d, trip_ms=60 | listing (via lab Pi) + estimate |
| S-ILK-G9SP | $2,339 ($1,981-2,812) | 1 | 28 | pl=d, trip_ms=0 | listing (via lab Pi) + estimate |
| S-ILK-440C | $3,235 ($1,836-3,591) | 3 | 28 | pl=d, trip_ms=0 | listing (via lab Pi) + estimate |
| S-ILK-PNOZM2 | $2,720 ($2,081-3,440) | 1 | 28 | pl=d, trip_ms=0 | listing (via lab Pi) + estimate |
| S-ILK-SAFEPLC | $5,717 ($4,009-8,440) | 4 | 60 | pl=d, trip_ms=0 | listing (via lab Pi) + estimate |
| S-BR-PDA | $1,001 ($876-1,276) | 0.5 | 8 | trip_ms_fast=0.05 | listing (via lab Pi) + estimate |
| S-BR-FGA | $688 ($523-1,033) | 0.5 | 16 | trip_ms_fast=0.05 | listing (via lab Pi) + estimate |
| S-BR-NONE | $0 ($0-0) | 0 | 0 | trip_ms_fast=None | model |

`python3 front.py` (about 2 s) writes `out/front.csv` and `out/front.png`. Three groups, each with gates and objectives
(defined in front.py's header):

- **Controllers** (gate: fits the I/O list, coordinated motion): minimize cost, lead, hours; maximize a function score
  (native isolated analog output, HAL permissives, maturity). Front: `K-LCNC-7I76EU` alone (it dominates the designed pair on
  lead and hours at the same cost). Klipper and grblHAL fail the I/O gate; Duet 3, CLICK, S7-1200 and Beckhoff cost more
  and score no better.
- **Laser-enable chains** (gates: PL d or better, guard locking, EN and MOD on a safety output; objectives: cost, lead,
  hours, door trip time, PL): front `S-ILK-LG5925-LOCK` ($1,500) and `S-ILK-SC10-LOCK` ($2,000). The SC10 costs $341 more and has
  no series masking and PL e possible; picked for that. The G9SP, PNOZmulti 2, 440C and safety PLC chains pass but cost more.
- **Back-reflection monitors** (gate: hardware path within 1 ms): front `S-BR-FGA` ($688, more BYU design work) and
  `S-BR-PDA` ($1,000, 8 h against 16 h). Picked the PDA20CS2 for schedule and a calibrated detector. "No monitor" fails.

## Proposed BOM changes (for the integration step; `bom.csv` not edited)

| BOM line | Change | Old | New | Source |
|---|---|---|---|---|
| C01 | In-stock Mesa card | 7I96S ($149.00, out of stock) | 7I76EU ($219.00, 51 in stock) | store.mesanet.com product 399, 05:04 UTC |
| C02 | Drop the 7I84U (or keep as a later add) | 7I84U ($79.00, out of stock) | none; feeders on the RS-485 port | `K-LCNC-7I76EU-MODBUS` |
| S01 | Safety logic | two G9SE-201 | one Banner SC10-2roe | Digi-Key SC10-2ROE (In-Stock 397, 04:22 UTC) |
| S02 | Door switch | two D4NS in series | D4SL-N guard lock + IDEM BPZ coded switch, own inputs | Digi-Key D4SL-N4QFA-D; AutomationDirect BPZ-U-410101 |
| S07 / new | Laser contactor | one | two with mirror contacts read back | `S-ILK-SC10-LOCK` |
| new | Return-light monitor | none in the BOM | Thorlabs PDA20CS2 ($676.21) + comparator and latch | `S-BR-PDA` |

## Open questions

- Sterling: accept PL d with PL e as a validation goal (the output stays Cat 3), or ask the LSO for PL e on the laser loop?
- Facilities/LSO/EHS: does the LSO accept a guard-locked door with power-to-unlock, and the return-light monitor as the only
  back-reflection protection? What must the LSO review (ping 1's facility child is drafting the request; overlap to check)?
- Raycus: does the maker declare a Category or PL for the interlock loop? None is published; without it the loop is not credited.
- Back-reflection child: is 0.05 ms from return light to MOD low the budget it needs? (estimate; no measurement made)
- Motion/feeder children: the 7I76EU's 32 inputs leave little spare; if feeders 3-5 need more, add the 7I84U or the Modbus module.

## Done / not done

- Done: 26 options, 51 reads, ISO 13849 estimates (`pl.py`), front, README, pick.json.
- Not done: interlock matrix, trip-time budget and the LSO list (extensions); resume with `python3 front.py` after editing
  `options_build.py` (`python3 options_build.py` rewrites options.csv). Contactor price box not captured (Digi-Key LC1D09BD);
  MAX MFSC manual unread (blocked); Siemens F-CPU and 440C prices come from snippets and a distributor listing.

## Reads

51 reads: plain curl and WebFetch for Mesa, Thorlabs, AutomationDirect JSON, the lab Pi for Digi-Key, Thorlabs and
Siemens pages, 3 WebSearches. Blocked: manualmachine.com (403), manualshive (Anubis), Zoro (403), Galco (Cloudflare, not
retried). Details in `reads.csv`.
