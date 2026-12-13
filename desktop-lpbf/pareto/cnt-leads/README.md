# CNT leads for the desktop LPBF machine: what transfers from autonomous-cnt-growth

This is a read-only check of parts the desktop LPBF machine could share with, reuse from or substitute from the sibling
project `vertical-cloud-lab/autonomous-cnt-growth` (CNT). The two sources were compared at these commits:

- DAL: `desktop-lpbf/fast-track/parts.csv` and `fab/` at `45d776f7` (branch `claude/pareto-synthesis-20261212`).
- CNT: `bom/bom.csv` at `6135722` (2026-12-12), plus CNT PR 54, which merged 2026-12-11T19:49Z.

Vendor pages were read on 2026-12-12 between 18:58 and 19:04 UTC from public pages, with no sign-ins. Lesker and
AutomationDirect did not answer from this runner, so their prices are the ones CNT recorded, with CNT's dates.
Every CNT line is `candidate`, `to-source` or `quote-draft` (297, 50 and 8 lines, plus 1 dropped). CNT has bought
nothing, so no "spare in hand" exists yet.

The outputs are `cnt_leads.csv`, one row per lead, and `stock_vs_machined.csv`, which sets out the machined and stock
levels for chamber ports, window mount and gas panel. Deltas are before tax. Lead times are in working days, with
CNT's calendar days scaled by 5/7. BYU hours are valued at F2's $65/h only where a note says so.

## Shared parts

**a. Macurco OX-6.** The OX-6 is DAL's S4 room monitor ($663-1,275, quantity 1 in each of FT-0, FT-1 and FT-1V) and
G6, the second unit on the exhaust ($553.50-663, 1/1/1). CNT's SF16 is the same model (Kele OX6, quantity 1,
$663-1,275, candidate, lead 2-30 days estimated; `bom/bom.csv` line 332).

- **Verdict:** same part, so buy together; a shared spare is possible but unconfirmed.
- **Effect:** none, because no price break was read.
- **Caveat on the price:** CNT's price and link are copied from DAL's own search extract (its note says so), so the
  only independent number is DAL G6's Kele read of 2026-11-27. PR 54 saw eBay OX-6/OX-12 units at $548-878 and keeps
  the part new because it is safety equipment.
- **One thing to share:** CNT lists no O2 bump-test kit. DAL's S23 (Macurco OX-FTK, $670) could serve both monitors
  if the rooms are close (unconfirmed).

**b. IDEC operators.** DAL's S1 station uses the XW1E-BV403M-R, a **3 NC** E-stop (IDEC list $79.46), in an FB3W-413Z
box, with HW1K/HW1B/HW1P operators. CNT uses the **2 NC** XW1E-BV402M-R ($36.62 at Wolf, $50.65 at DigiKey; SF4 ×3),
one-hole FB1W-111Y and FB1W-111Z boxes ($22.58 each; SF5 and E829, with a 6-week lead), and the HW1B-M1F10-S reset
button ($16.20; E815).

- **Verdict:** only the HW1B-M1F10-S is the same part, so buy those together. The E-stop and the box are the same
  family but a different model.
- **Effect:** -$3.27 by buying the reset button at DigiKey. -$42.84 if DAL took the BV402, but only if its third NC
  contact is unused, which I did not check.
- **Provenance:** CNT's BV402 price was copied from DAL's old `electrical-bom.csv` (E5-04).

**c. Saginaw enclosures.**

- **DAL:** C6 is an SCE-24H2408LP with an SCE-24P24 back panel. The line is $1,000-1,500, and the 24 × 24 enclosure's
  price was estimated from the 24 × 20's. E1 is the 304 stainless SCE-16EL1208SSLP argon box, $694.24 at Solutions
  Direct.
- **CNT:** G80 is a carbon-steel SCE-16H1208LP ($326), with an SCE-16P12 subpanel ($25.50). E817 is an SCE-30H2408LP
  ($650), with an SCE-30P24 subpanel ($109). All were read at AutomationDirect on 2026-12-10.
- **Verdict:** same family, not the same model.
  - E1 can't become CNT's carbon-steel box: it is the stainless argon box with the window bore and the two-latch
    layout from #350.
  - The DIN accessories are the same parts in both, so buy them together: DN-R35S1, DN-EB35, DN-T12-A ($75 per 100 in
    both), DN-G10, and the Eaton FAZ-C20-2-NA.
- **Effect:** 0. CNT's two reads bracket DAL's unread 24 × 24 price.

**d. Mean Well DIN supplies.** The SDR-240-24 is the one exact match: DAL C5 and CNT E811, where TRC lists it at $104.38.
The rest are the same families at other voltages: DAL's HDR-150-15 against CNT's HDR-150-24, and DAL's DDR-30G-12
against CNT's DDR-30G-5. CNT also has an SDR-120-24 and a DRC-100B UPS, which DAL doesn't.

- **Verdict:** same part, so buy together; a shared spare is possible but unconfirmed.
- **Effect on C5:** the top of C5's range uses Antaira's $209 for this supply. Buying Mean Well's own at TRC ($104.38)
  or Mouser ($94.20, from DAL's own note) moves C5 from $212-356 to $226-251, which is about -$45 expected. DAL's C5
  note already points this way.

## Substitutes

**1. Stock KF ports on the cube plates (E2, E5, F2c).**

What DAL has now:

- **No machined bosses.** The 7.62 mm boss on each P108171 plate is Ideal Vacuum's own. DAL bores each port as a Ø26.2
  hole with five #10-32 taps on a 48 mm circle, which is the pattern of Ideal Vacuum's ported plate P108174. A
  bulkhead U-clamp (P108102) and a centering ring (P101243) then hold the KF-25 flange (`cad/vendor/enclosure-frame/ef_cube.py`).
- **Six ports on three plates** (`cad/ft_model.py` lines 1441-1452):
  - left plate: the pump and the Pirani gauge;
  - right plate: argon in and exhaust;
  - back plate: the two electrical feedthroughs, at (±60, 60) mm.
- **The ports aren't in the shop budget.** They are not pieces in `fab/parts.py`, so F2c's 114-228 h doesn't count
  them. The "66-228 h" figure spans all of F2a-F2c (FT-0 low to FT-1V high), not the ports.
- **E2 comes with no ports.** E2 is the P107540 frame plus five blank P108171 plates. The frame was read at
  $6,030.99 on sale, "Available Now 14".

The stock option, read at idealvac.com at 18:59 UTC:

- P108171 blank plate: $492.24 on sale ($535.04 list), 17 available.
- **P1011571, four KF-25 bulkhead ports: $534.71 on sale ($581.21 list), 39 available.** Its STEP puts the ports at
  (±38.1, ±38.1) mm.
- P1013748, one centred KF-25 port: $518.63, 20 available.
- P108174, seven KF ports: $727.77, 40 available.
- Bulkhead clamp P108102: $41.22, "Out of Stock"; the alternative P104599 is $47.66 and in stock. Centering ring
  P101243: $10.53.

Lesker half-nipples and weld-in KF flanges are not a fit: they are 304 stainless weld parts, and the plates are 6061.

- **Verdict:** substitute that fits with a change.
  - **Back and right plates:** buy them as P1011571 and move their four lines to the stock 76.2 mm square. On each
    plate, blank the two spare ports or use them (for example a thermocouple feedthrough, the relief valve or the O2
    sample).
  - **Left plate:** it stays bored in house, because MON2's tilted light bore (MK-21c, at (-45, -35.8)) overlaps the
    stock port at (-38.1, -38.1).
- **Effect:** +$332 to +$405 in purchases (expected +$368): two plates, plus four blanked spares at $62-78 each.
  - Against the real job, this removes about 4.9-13.8 BYU hours, estimated from MK-14 (a bored P108171 at 2.43-6.9 h).
  - Against F2c as it stands, the hours change is 0, because F2c never counted the ports.
- **Two gaps this turned up:**
  - The six cube port bores are missing from the fab plan.
  - Neither E2 nor E5 prices the six clamps and rings, which come to $310.50 at P108102/P101243 prices.
- **Already assumed elsewhere:** the Pareto chamber option CH-07 already assumes "bought port plates".

**2. Stock CF viewport instead of L8/L8b and MK-02.**

CNT's parts:

- C10 is the Lesker VPZL-275Q: a 2.75 in. CF flange, Corning 7980 fused silica, 35.6 mm view, $276, lead 1-10 days
  estimated, uncoated.
- G17, the VPZL-450, is Kodial glass, not fused silica, so it isn't a candidate for the beam.

Stock CF viewports coated for 1064 nm do exist. MPF makes them and Ideal Vacuum sells them:

- **P1010666:** 2.75 in. CF, HPFS fused silica, AR at 780 and 1064 nm (<0.25 % per surface), 36 mm clear aperture,
  **$1,312.71, out of stock** (read 19:02 UTC).
- **P1011634:** 4.5 in. CF, AR at 532 and 1064 nm, 2.69 in. clear aperture, **$2,072.78, out of stock** (read 19:01 UTC).
- Thorlabs' AR-coated CF viewports (VPCH42-C, 1050-1700 nm) appear only in its obsolete-catalog folder.

Lesker's own coated options could not be read.

Does a CF viewport fit?

- **The cube:** the scanned beam stays within 14.8 mm of the window centre (`fab/parts.py`, `mk02_flange`), so about
  29.6 mm of clear aperture is needed. A 2.75 in. viewport's 36 mm clears that.
- **The box:** a flow-purged NEMA 4X box with a 1.9 mm door can't take a CF flange without welding, and the T3 plate
  needs about 90 mm clear.

- **Verdict:** for FT-1V, a substitute that fits with a change. It has to be the coated MPF part, and MK-13 needs a CF
  seat or a CF-KF40 adapter. For FT-0 and FT-1, not a fit.
- **Effect on FT-1V:** +$998 to +$1,233 (expected +$1,115) and -1.8 to -7.8 BYU hours.
  - What changes: MK-02g drops, MK-02h is redrawn, and MK-13's CF seat adds 1-3 h. The cover slides stay.
  - Lead time is unknown, because the coated viewport is out of stock.
- **The uncoated VPZL-275Q:** about -$39 to +$196, but it reflects about 3.4-3.5 % at each face (DAL's own L8b note).
  It fails the AR requirement, so it only works if AR is dropped.
- **Coating separately:** MPF lists the coated version as a catalog part, so a separate AR coating run isn't needed.
  No coating-service price was read.

**3. Accu-Glass feedthroughs for E5.** E5 ($300-700, estimated, not chosen) already draws Accu-Glass: two 9C-K25
(part 100016, 9-pin Subminiature-C on NW25, 5 A per pin). CNT's Accu-Glass parts are all KF40: the 9D-K40 at $324,
its cables at $283 and $98, and a type K thermocouple feedthrough, 100791, at $426. CNT found no 9D-K25.

Read at accuglassproducts.com at 19:03 UTC:

- 9C-K25: $368.00.
- Vacuum-side cable 100110: $265.00 (19 in.).
- Air-side cable 100020: $154.00 (48 in.).

- **Verdict:** substitute that fits with a change. Keep the KF25 9C-K25; CNT's KF40 parts don't fit DAL's KF-25 ports.
- **Effect:** E5 is underestimated. Re-priced, it is $836 with the feedthroughs and cheap tube bulkheads, or $1,874
  with Accu-Glass's cables: +$536 / +$855 / +$1,174.
- **A point from CNT that applies to DAL:** thermocouples run through copper pins pick up a junction error. Accu-Glass's
  type K feedthrough is KF40, so using it would need a KF-40 port.

**4. IDP-3 scroll pump instead of the rotary vane (E3), plus the KJL gauge.**

- **Current pump:** E3 ($1,600-2,500) holds the McMaster 4396K21 rotary vane. It is $587.53
  (`desktop-lpbf/vendor-parts.csv`, read 2026-11-20) and draws 7 A.
- **CNT:** G40 is a new IDP3B01, $3,609-3,718. PR 54's IDP-3 listings (read 2026-12-11) are:
  - PTB Sales rebuilt, "starting at" $2,365 with a one-year warranty (115 V and freight to confirm);
  - an open-box new IDP3B01 with 0.2 h on it, $2,850;
  - as-is units at $1,000-1,300, plus a $374 tip-seal kit.

- **Verdict:** substitute that fits with a change.
  - **Inlet:** the IDP-3's inlet is NW16, so a KF25-KF16 reducer replaces the flare adapter.
  - **Speed:** it pumps 60 L/min against the 4396K21's 3 cfm, so pump-down takes about 1.4 times as long (estimate).
  - **Gains:** it is oil-free, so no oil mist reaches the argon cell. It draws 2.41 A against 7 A, which takes it off
    the counter circuit in the Pareto controls plan.
- **Effect:** +$786 for an as-is pump with new seals, +$1,912 expected for a rebuild at about $2,500, or +$3,130 new.
- **Gauge:** CNT's KJL275808 is KF40. DAL would take the KF25 version, KJL275807 ($568), which is about +$249 over an
  open-box PVG-500. That is not added to the delta.

**5. CNT's gas panel.**

- **The SS-4FW-7 inline filter** (CNT G56, $150-260, estimated, because Swagelok prices need a distributor login) is a
  substitute that fits with a change. It is a new item after the regulator, and FT-1's 3/8 in. feed needs the 3/8 size.
  Effect +$150 / +$205 / +$260, lead 1-8 days. Its pressure drop at 86 L/min was not computed.
- **Alicat MC controllers** are not a fit. CNT's units are 1-2 SLPM and 100-500 SCCM full scale, against DAL's
  20-86 L/min, which DAL's G1c option (MCR-100SLPM) already covers. A 5 SLPM unit could replace G7's 2 L/min dwell
  branch for about +$1,630; that is not counted.
- **Swagelok fittings are already shared:** the SS-400-6 union is in both repos.
- **Solenoids:** keep DAL's ASCO and McMaster solenoids.
- **CNT's own panel is a made plate too** (G73, with machined spacers and brackets), not a stock panel.

**6. Vaisala DMT153 dew-point transmitter.** DAL measures only O2 (G5 and G6). CNT's G44 is the DMT153A2AA1A1A0A0N
($2,767-3,500, estimated), with the KF40 flange 225220SP and copper rings.

- **Verdict:** can't tell. No DAL requirement sets a moisture limit. Mechanically it fits with a change: a KF-40 port or
  an adapter on the cube, or a sample cell on the box's exhaust tap (not priced).
- **Effect if adopted:** +$2,902 / +$3,306 / +$3,710, lead about 5 days (in stock at US distributors, $3,168-3,182,
  per PR 54's snippets).
- **No used DMT153 exists:** Vaisala launched it in March 2026. A used DMT152 with recalibration is $1,325-1,497, but
  it is discontinued.

**7. CNT PR 54's used-market listings.** PR 54 (head `claude/issue-52-20261211-1541`) contains:

- `sourcing/2026-12-11-used-market.md`;
- `sourcing/used-candidates.csv`, with 145 rows;
- `sourcing/used_savings.py`;
- 42 screenshots.

It changed no BOM lines and contacted no sellers. These are the rows relevant to DAL:

- IDP-3, ten rows, $1,000-3,375 (see lead 4);
- OX-6, $548.31 lowest, kept new;
- InstruTech CVM211 gauges, $350-540;
- DMT152, $725-1,350, plus recalibration;
- SS-4FW-7, open box $68-75, kept new;
- Edwards PV40PKA KF40 angle valves, $220-300.

- **Verdict:** can't tell. These are asking prices from 2026-12-11, mostly read through search snippets and PicClick,
  and PR 54 itself expects most to be gone. The useful part is the broker names, such as PTB Sales for rebuilt IDP-3s.

**Doesn't transfer (confirmed).** CNT's BOM has no fiber laser, scan head, scan card, f-theta lens or Zaber stage. Its
stages are Thorlabs units for mechanical tests. So L1, L3, L4, L5b, M1c/M1d and M2 have no CNT counterpart. Keep the
ASCO 8262 and McMaster 8077K237 solenoids over Swagelok 6LVV, which are pneumatic and need pilot solenoids and air.

## Machined vs stock levels (`stock_vs_machined.csv`)

| Axis | Machined (current) | Stock |
|---|---|---|
| Chamber ports (FT-1V) | $1,787-1,954, 7.3-20.7 BYU h | $2,119-2,359, 2.4-6.9 BYU h, 1-5 working days |
| Window (FT-1V) | $315-345, 4.5-16.1 BYU h | Coated: $1,343-1,548, 2.8-8.3 BYU h, lead unknown. Uncoated (CNT's part): $306-511, fails AR |
| Gas panel (all configurations) | G10, $350-850, an estimated 3-8 BYU h (not in `fab/parts.py`) | $150-400, 1-2 BYU h (valves on the Justrite stand's panel, G10b); estimate only |

- **Box window:** it has no stock level.
- **The SS-4FW-7 filter** is listed in the gas-panel rows as an add-on to either level.
- **Comparing totals:** the chamber-port levels include the clamps and rings both need, so compare their totals, not
  the plate prices alone.

## What I could not verify

- **Vendor CAD:** `vertical-cloud-lab/vendor-cad` returned 404 both with the workflow token and anonymously, so it is
  private and unreachable from here. CNT's rule is that vendor CAD stays in the ignored `cad/vendor-cache/` and is
  never committed. CNT's `cad/library` reconstructions exist for OX-6, XW1E-BV402M-R, FB1W-111Y/Z, HW1B-M1F10-S,
  SDR-240-24, VPZL-275Q, VPZL-450, KJL275808, IDP3B01, DMT153 and SS-4FW-7. I read Ideal Vacuum's public STEP files
  for P108174 and P1011571 in `/tmp` and then deleted them.
- **Sites that didn't answer:**
  - Lesker (no connection): Lesker prices, stock and any coated VPZL option are CNT's reads from 2026-12-09 and 12-10.
  - AutomationDirect (no connection): SCE-16EL1208SSLP and SCE-24H2408LP were not read.
  - WebFetch to idealvac.com returned 403; curl worked.
- **Not read:**
  - the KF-25 blank flange price, estimated at $10-20;
  - the Justrite 35306 panel's size;
  - a KF25 thermocouple feedthrough price;
  - Swagelok list prices;
  - the MPF lead time for the out-of-stock coated viewports;
  - the price of the PTB IDP-3 rebuild at 115 V.
- **Not checked:**
  - whether DAL's S1 uses the E-stop's third NC contact;
  - the inline filter's pressure drop at 86 L/min;
  - whether the CNT and DAL rooms are close enough to share a spare or the bump-test kit.
- **The lead's numbers:** BYU hours for the KF ports and the gas panel's made pieces are my estimates, because neither
  is in `fab/parts.py`. The "~$2,500 used IDP-3" in the lead matches PTB's "starting at $2,365" plus 115 V and freight,
  which were not read.
