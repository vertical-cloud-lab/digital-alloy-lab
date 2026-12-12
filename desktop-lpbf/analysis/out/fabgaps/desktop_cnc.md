# A desktop CNC mill in the lab: what it could make, and what that saves

Written by [`analysis/fabgaps/desktop_cnc.py`](../../fabgaps/desktop_cnc.py) for issue #344 (item 3). Inputs: D7's `hours.csv`, `dfm.json` and `setup_plan.json` at e68482d (76 parts), `route_calcs.py` imported for its prices and hybrid route (not re-run: its CSVs are untouched), and FT-1's `fab/out/hours.csv` on PR 294's branch at 6b02246. Machine data are the makers' pages read 2026-12-09. Hours on a desktop mill are ESTIMATES: nobody has cut these parts on one.

## The hybrid route on today's 76 parts (route_calcs re-evaluated in memory)

| Route | Lab hours | Outside $ | $ with labor free | Ready (weeks) | Critical path |
|---|---|---|---|---|---|
| Hybrid: make the seal and module parts, buy 12 catalog swaps, outsource the rest to JLCCNC | 148.0 | $5,677 | $12,054 | 7.0–12.0 | honing loop |
| Hybrid with US instant quotes (SendCutSend etc.) | 148.0 | $16,456 | $22,833 | 7.0–12.0 | honing loop |

The hybrid makes 12 parts at BYU, buys 12 as catalog parts and sends 52 out (32.0 h of drawings and 16.0 h of receiving for them).

## Full machine: what each mill could take off the outside list

| | Carvera | Carvera Air | Langmuir MR-1 |
|---|---|---|---|
| Parts it can make that the hybrid sends out | 33 | 33 | 35 |
| ... and more after turning on the lab's manual lathe | 3 | 3 | 9 |
| Their hours on BYU's VMC (hours.csv) | 121.4 h | 121.4 h | 132.9 h |
| Lab person-hours on the desktop mill | 122.4–135.8 h | 124.6–144.4 h | 129.7–134.6 h |
| Machine hours (cutting, probing) | 32.4–60.4 h | 32.4–60.4 h | 24.5–29.8 h |
| Drawing and receiving hours no longer needed | 24.8 h | 24.8 h | 26.2 h |
| Vendor $ saved: JLCCNC (with its share of shipping) | $1,223 | $1,223 | $1,968 |
| Vendor $ saved: US instant quotes | $5,644 | $5,644 | $7,789 |
| Machine + tooling | $5,999–$7,299 | $2,999–$4,199 | $6,695–$9,765 |
| Net $ on this machine's parts at $65/h, vs JLCCNC | -$5,995 to -$5,124 | -$6,554 to -$5,267 | -$5,074 to -$4,756 |
| Net $ at $65/h, vs US quotes | -$1,575 to -$704 | -$2,134 to -$846 | $746 to $1,065 |
| One person's weeks at 8 h a day | 3.1–3.4 | 3.1–3.6 | 3.2–3.4 |
| Where it goes | enclosed, 6-tool changer and probe: runs in a lab room; 200 W allows light cuts only | enclosed, manual tool changes: a person stays for every tool | open gantry, flood or mist coolant: needs a shop corner, not a lab bench |

Net $ is the vendor money saved less the extra lab hours at $65/h (before buying the machine). With student labor free the vendor $ saved is the whole saving; the machine and tooling are a separate, one-time cost.

- **Makera Carvera** makes: Chamber legs; Z mounting flange; Z bracket + fold-back belt housing; Z lift arm; Module M50 handle; Port insert; Overflow bin cam brackets; Overflow bin shaft front support; Overflow-bin sensor bracket; Zero-point module plates; Zero-point posts; Zero-point valve bracket; Recoater carriage block; Recoater arm; Blade holder; Reservoir M lid with robot handle; Reservoir M pull tab; Door balance cranks; Door balance housing, right; Draw-latch brackets on the door's ears; Galvo riser plate; Door balance spring seat, left; Door drive bracket; Blade-cartridge grip fin; AprilTag plates; Overflow bin grip fin; PB1 stand; Z sensor bracket; Recoater sensor clamps; LW window clamp ring; BW window clamp frame; Layer light clamp; Layer light bracket.
  - After turning on the lab's manual lathe: Overflow bin crank grip, left; Overflow bin crank grip, right; Layer light heat sink.
  - Of the parts the hybrid makes at BYU, it could also cut: Build plate M50 (turned first); Heater block M50 (turned first); Piston head M50 (turned first). They stay at BYU in this comparison: they are the module parts that change in thermal testing.
- **Makera Carvera Air** makes: Chamber legs; Z mounting flange; Z bracket + fold-back belt housing; Z lift arm; Module M50 handle; Port insert; Overflow bin cam brackets; Overflow bin shaft front support; Overflow-bin sensor bracket; Zero-point module plates; Zero-point posts; Zero-point valve bracket; Recoater carriage block; Recoater arm; Blade holder; Reservoir M lid with robot handle; Reservoir M pull tab; Door balance cranks; Door balance housing, right; Draw-latch brackets on the door's ears; Galvo riser plate; Door balance spring seat, left; Door drive bracket; Blade-cartridge grip fin; AprilTag plates; Overflow bin grip fin; PB1 stand; Z sensor bracket; Recoater sensor clamps; LW window clamp ring; BW window clamp frame; Layer light clamp; Layer light bracket.
  - After turning on the lab's manual lathe: Overflow bin crank grip, left; Overflow bin crank grip, right; Layer light heat sink.
  - Of the parts the hybrid makes at BYU, it could also cut: Build plate M50 (turned first); Heater block M50 (turned first); Piston head M50 (turned first). They stay at BYU in this comparison: they are the module parts that change in thermal testing.
- **Langmuir MR-1** makes: Chamber legs; Z mounting flange; Z bracket + fold-back belt housing; Z lift arm; Module M50 handle; Zero-point arms M50; Port insert; Overflow bin cam brackets; Overflow bin shaft front support; Overflow-bin sensor bracket; Zero-point module plates; Zero-point posts; Zero-point valve bracket; Recoater carriage block; Recoater arm; Blade holder; Reservoir M lid with robot handle; Reservoir M pull tab; Door balance cranks; Door balance housing, right; Draw-latch brackets on the door's ears; Optics bridge posts; Galvo riser plate; Door balance spring seat, left; Door drive bracket; Blade-cartridge grip fin; AprilTag plates; Overflow bin grip fin; PB1 stand; Z sensor bracket; Recoater sensor clamps; LW window clamp ring; BW window clamp frame; Layer light clamp; Layer light bracket.
  - After turning on the lab's manual lathe: Overflow bin cam shafts; Overflow bin cam crank, left; Overflow bin crank grip, left; Overflow bin cam crank, right; Overflow bin crank grip, right; Overflow bin cam lobes, front; Overflow bin cam lobes, back; Door balance shaft, right; Layer light heat sink.
  - Of the parts the hybrid makes at BYU, it could also cut: Build plate M50 (turned first); Heater block M50 (turned first); Piston head M50 (turned first); Hollow piston rod M50 (turned first); Rod end M50: 316L feedthrough block, rod welded into its top, 81 x 16 (turned first). They stay at BYU in this comparison: they are the module parts that change in thermal testing.

## FT-1: the shop hours set the date

FT-1's pieces to FT-1 (S1, S2, FT-0, FT-1) are 165.4 h expected (81.3–248.2 h). PR 294's shop calendar: one person finishes them on working day 20.7, two people on day 10.6. Here one person stays in BYU's shop and a second runs the desktop mill in the lab (high hours on the mill, expected hours in the shop):

| | Carvera | Carvera Air | Langmuir MR-1 |
|---|---|---|---|
| FT-1 pieces it can make (to FT-1) | 18 | 18 | 23 |
| ... given to it to balance the two people | 18 | 17 | 16 |
| Their shop hours (expected) | 80.8 h (48.9 %) | 78.4 h (47.4 %) | 82.2 h (49.7 %) |
| Person-hours on the mill (high) | 85.9 h | 87.1 h | 82.4 h |
| Person-hours left in BYU's shop (expected) | 84.6 h | 87.0 h | 83.2 h |
| Machine hours (high) | 33.3 h | 31.3 h | 17.4 h |
| FT-1's pieces done on working day | 10.7 | 10.9 | 10.4 |
| FT-1T3 pieces it can make (later) | 11 (50.2 h) | 11 (50.2 h) | 11 (50.2 h) |

The mill has to be delivered, set up and learned before FT-1's shop days start: the Carvera ships in 7 business days (byu-vcl #424), then 1-2 weeks to set up and learn (ESTIMATE). FT-1 was chosen on 2026-12-09 (decisions.md item 1), so a mill ordered with its day-0 orders cuts from about working day 12-17 and misses most of FT-1's own pieces; it is in time for FT-1T3's, which are made while FT-1 is commissioned.

- Makera Carvera can make MK-02b, MK-02c, MK-02d, MK-02e, MK-08c, MK-08d, MK-08e, MK-09c, MK-09e, MK-10c, MK-11a, MK-11b, MK-15b, MK-15c, MK-16, MK-18a, MK-22a, MK-22b; given MK-15c, MK-22b, MK-11a, MK-11b, MK-10c, MK-09e, MK-08e, MK-08c, MK-08d, MK-02b, MK-18a, MK-22a, MK-09c, MK-15b, MK-16, MK-02c, MK-02d, MK-02e
- Makera Carvera Air can make MK-02b, MK-02c, MK-02d, MK-02e, MK-08c, MK-08d, MK-08e, MK-09c, MK-09e, MK-10c, MK-11a, MK-11b, MK-15b, MK-15c, MK-16, MK-18a, MK-22a, MK-22b; given MK-15c, MK-22b, MK-11a, MK-11b, MK-10c, MK-09e, MK-08e, MK-08c, MK-08d, MK-02b, MK-18a, MK-22a, MK-09c, MK-15b, MK-16, MK-02c, MK-02e
- Langmuir MR-1 can make MK-01, MK-02b, MK-02c, MK-02d, MK-02e, MK-08c, MK-08d, MK-08e, MK-09a, MK-09c, MK-09d, MK-09e, MK-09f, MK-10c, MK-11a, MK-11b, MK-15a, MK-15b, MK-15c, MK-16, MK-18a, MK-22a, MK-22b; given MK-09a, MK-15c, MK-22b, MK-11a, MK-11b, MK-10c, MK-09d, MK-01, MK-09e, MK-08e, MK-08d, MK-15a, MK-18a, MK-09c, MK-16, MK-02d
