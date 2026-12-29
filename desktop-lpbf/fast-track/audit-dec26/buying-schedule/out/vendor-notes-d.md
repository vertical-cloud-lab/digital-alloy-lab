# Sellers for the 40 no-vendor lines: notes (read 2026-12-29, 00:02 to 00:24 UTC)

Written by a helper agent of audit 8 (the fourth of the audit's vendor readers), for the 39 lines of the Jan 4
list at priorities 1 to 4 whose vendor cell is "(vendor to choose)", plus the conditional line 9. The table is
`no-vendor-sellers.csv`. The audit re-read 13 of its Digi-Key and Mouser parts through the APIs at 00:26 UTC
(`dk-no-vendor-recheck.jsonl`, `mouser-no-vendor-recheck.jsonl`): every price and stock figure matched. Nothing
here was ordered, and no login, cart or form was used.

`no-vendor-sellers.csv` has one row per line. Digi-Key and Mouser rows come from their APIs (exact read times; the
helper's raw records are not kept here). Web rows carry the fetch time to within about two
minutes. The helper's own script built the CSV and the totals below; `checks/no_vendor_sellers.py` recounts them.

## Count and money

- 37 of 40 lines have a named seller. For 29 of them the stock was read as in stock (API or the seller's page);
  line 126 is in that 29 but covers one item of its kit only.
- 8 lines name a seller whose stock was not read: 222 (page shows no stock figure), and 9, 155, 264, 265,
  283, 290, 322 (search snippets, or a page that refused the fetch).
- 3 lines have no seller: 154, 229, 288 (below).
- 31 lines are priced as whole lines: $1,003.25 against the list's $669.60 for the same lines (1.5 times;
  $1,038.47 after the audit's correction to line 290, below).
  Lines 126 and 264 are priced for one item of the kit ($34.99 of $210 estimated). Four McMaster lines (28,
  105, 106, 321; $115 estimated) are in stock but their prices are hidden without a login.
- Digi-Key flags a tariff charge at checkout on 14 of its 21 rows; the API does not give the amount.

## Not found

- **288, box pressure relief.** Nothing meets it. McMaster's 1093K relief vents reach 0.3 psi only at 1/8 NPTF
  with flow "Not Rated"; the Plas-Labs glove-box relief is 1/8 NPT; a lab oil bubbler passes a few L/min. My
  estimate (not a read): 119 L/min under 20 mbar needs about a 10 mm clear bore. The line lacks the port size,
  a set pressure with tolerance, the lasing pressure it must stay shut below, and the allowed back-leak.
- **154, BSPP adapters.** Cannot be named until the laser's thread, gender and seal type are read.
- **229, RMC-104 screws.** No thread or length in the line. Dwyer's RM instructions (search snippet) say the
  meter is held by clamp bolts from the rear and that all mounting hardware is included, so the line may not
  be needed. The manual's hole table could not be read.

## Requirement wrong or under-specified

- **126, loop R fittings.** A kit of about eight kinds of parts with no part numbers; the tube size (6 or 8 mm)
  and the head's port thread are open. It also asks for about 20 ft of 3/8 in. Push-Lok while line 226 already
  buys 19 ft of Parker 801-6: check for a double buy.
- **264, tap-water kit.** Five items, no part numbers, and the thread of CB 154's faucet is not given.
- **309-311, pluggable blocks.** "Header" is not defined: a board-mount header needs a board, and a
  wire-to-wire mate is a different part. The horizontal 10-position header (1757323) is out of stock at both
  Digi-Key and Mouser (Mouser lead 70 days); the 6-position one (1757284) is out at Digi-Key only.
- **210, flow switch.** "About 3 L/min" has no off-the-shelf fixed switch in the Gems FS-380 family: the listings
  found step from 0.5 to 1.0 gpm (3.79 L/min). Either accept 1.0 gpm and run the tap above about 4 L/min, or
  specify an adjustable switch.
- **222, labels.** No count, size or wording. Clarion's page calls its "when open and interlocks defeated"
  Class 4 label the IEC format, not ANSI Z535.4.
- **291, standoff.** Wurth 970350477 (460 at Mouser, $3.19) is the stainless female-female M4 x 35, 7 mm part
  by Farnell's and element14's listings; Digi-Key's record for the same number says M3, an error there.
- **275, blanking plug.** The Digi-Key record for the Jacob screw plug gives no material or IP rating.
- **105, draw latch.** McMaster 6082A12 is stainless on M3 screws; its hole pitch was not on the page, so the
  16 mm pitch and 40 mm span are unconfirmed.
- **221, 206, 263.** Wait on the laser's connectors (coding, pins, gender); the parts named are candidates.
  Line 263 gives no cable length. Lines 290 and 312 give no length either; line 373 gives no cord diameters.
- **155.** The "5 gallon" search hits are purified water with minerals added, not distilled.
- **9.** A luggage scale steps in 0.1 N but is not a 0.1-30 N gauge; fine for a stall check above a few newtons.

## Surprising

- **26, XY2-100 cable.** Belden 8105 is sold only as a 100 ft spool: $991.94 at Digi-Key and $924.93 at Mouser,
  one in stock at each. The $3/ft estimate has no match. By the foot, Digi-Key lists two marketplace cables of
  the same class (5 pair, 24 AWG, foil + braid): SAB 3842405 at $7.07/ft (2,878 ft) and Igus CF211-02-05-02 at
  $6.46/ft (4,513 ft). They ship from the seller, and the ship time was not read: with a Jan 11 need-by, ask
  for it at checkout. Impedance and outside diameter are not in the API record.
- **28, PVC pipe.** McMaster 48925K314 is the only 2 ft piece found (in stock, OD 12-3/4 in., wall 0.406 in.).
  Ferguson sells 20 ft sticks; Walmart's cut lengths are third-party at $292 for 6 ft. Zoro's "12 in x 2 ft"
  result is Charlotte PVC 04005, a 1/2 in. pipe.
- **292, PTFE wire.** 11.5 times the estimate: smallest put-up is 25 ft at $64.56 (marketplace).
- **289, lacing tape.** 4.9 times: 1,500 ft spools only; the waxed polyester type is obsolete at Digi-Key and
  the polyester one in stock (3 spools) has the rubber finish.
- **312, sleeving.** 3.7 times: 100 ft minimum.
- **313, HS201DR.** $56.13 each against $30: $52 over for the pair.
- **261, 262, 322, 265.** About twice the estimate each. **207, 208:** $13.50 and $16.96 against $10 and $12.
- **205.** FTDI's 10 cm cables are still at 0 stock with a 50 week lead; the 1 m US232R-100-BULK has 631.
- **221.** AutomationDirect's M12 plug is $13.50 but backordered to 1/13/2027; Digi-Key's Phoenix plug is in
  stock at $17.69.
- **263.** The matching HARTING 15-position hood is out of stock at Digi-Key (2,409 at Mouser, $14.62).
- **322.** Ordinary brass 1/2 NPT couplings in the search are rated 1,000-1,200 psi; only the Western
  Enterprises BF-8HP was found at 3,000 psig, and its price ranged from $13.10 to $30.95 across snippets.
- AutomationDirect is closed Dec 31 and Jan 1 (its page says so).

Refused or unreadable: Zoro, Global Industrial, Omega, DwyerOmega, Staples, Kentek, FlexPVC (403); Nassau
National Cable (429); Walmart (bot check: stopped); McMaster shows stock, not prices. No login, cart or form used.

## Corrected by the audit after the helper finished

- The helper counted list lines from the first data row, so three of its references to other lines were one
  low; they are corrected here and in the table (the hose is line 226, the hose barbs line 268, the well
  block's probe line 303).
- **290, heater-plate thermocouple.** The helper could not read Omega's page and carried the list's $45. The
  audit read that page through the lab's rig on Dec 28 for line 303, the same probe: $80.22, one in stock,
  "Additional stock ships in 4 weeks". Line 303 takes the one in stock, so the table now shows $80.22 and
  the second probe as 4 weeks out. With that the 31 whole lines come to $1,038.47 against $669.60.
