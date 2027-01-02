# What the machine costs with used parts, and with cheaper same-spec parts (recomputed 2026-12-05; totals again on 2026-12-06 and four times on 2026-12-09)

For [issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260) and PR 266. Sterling asked what the
machine costs if we buy used parts, and if we swap McMaster and similar catalogue parts for cheaper, not
lower-quality, equivalents from other sources. This note was first written on 2026-11-20, on a 40-line BOM of
$39,440–112,978. On 2026-12-05 it was recomputed on today's 66-line BOM, after every used listing was read again
(17:50 to 18:45 UTC; eBay through a lab Pi on the BYU network). On 2026-12-06 the totals were recomputed on the 67-line BOM that
the powder recovery work left ([`powder-recovery.md`](powder-recovery.md)), and on 2026-12-09 on the 68-line BOM that Sterling's answers
to [`decisions.md`](decisions.md) left, again later that day after Sterling ruled out PRC-made lasers, and once more on the 71-line BOM that the tensile-bar modules
left (decision 4), and last after D8 (no PRC-made optics or control electronics; the Ø100 x 8 mm window); no listing was read again on any of those days. Nothing was bought
and no seller was contacted.

**BOM total today (2026-12-16): $123,548 – $196,280** (after D8, and +$49–59 on 2026-12-16 for the guard door's eight carriage wheels and two stiffener tubes, [`guard-door/README.md`](guard-door/README.md)). D8 ruled out PRC-made optics and control electronics ([`decisions.md`](decisions.md#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 3), thickened the chamber window and gave B3 robot handling: +$5,871 at the low end and −$792 at the high end, almost all of it L5's low end, which is now the Thorlabs QS20XY-Y1 with its supply ($6,494) in place of a Sino-Galvo marking head ($419); the window (−$270), the dropped trial protective windows and the B3 slides' US price (A2, −$90 / −$1,030), the US-made stepper drive (C3, +$18), the SOLO relay in place of the Omron K8DT (H2, −$112) and B3's zero-point pins and longer posts (B3, +$250 / +$620) are the rest. Before D8 it was **$117,629 – $197,013** (after decision 4, the tensile-bar modules B3 and the M50C, built into the model and checked on 2026-12-09: +$9,490 at the low end and +$17,813 at the high end, on lines with no used or cheaper option listed here; [`README.md`](README.md) §6 lists each change. [`bom.csv`](bom.csv), 71 lines, four of them options at qty 0 outside the total: T5 and, since 2026-12-09, P3, the robotic powder station, P4, the powder lot checks of [`powder-spec.md`](powder-spec.md) §8, which are the lab's, and T6, the closed-loop control hardware of [`monitoring/closed-loop.md`](monitoring/closed-loop.md) §3 (decision 14). **Sterling ruled out PRC-made lasers, new or used, on 2026-12-09** ([`decisions.md`](decisions.md) item 3), so L1's low end, a Raycus or MAX unit at $3,300, is now IPG's quote, $23,000, like its high end: +$19,700 at the low end, for $108,138 – $179,200 in 70 lines. Earlier that day it was $88,438 – $179,200. It was $88,256 – $177,860 in 67 lines on 2026-12-06: Sterling's answers to [`decisions.md`](decisions.md) added $182 at the low end and $1,340 at the high end, all on lines with no used or cheaper option listed here: the layer light drawn as one white LED behind the back-wall window in place of a $513 bar (T4, −$263 / +$287), the in-chamber LED bar and its feedthrough gone (M6 −$20–60, E5 −$108 at the high end), the upper slot's throttling valve with face-seal ends (G4 +$150–450) the regenerated fastener list (FX +$11) and the machining hours re-run on today's model (X1 +$304–760). On 2026-12-05 it was $87,370 – $174,707 in 66 lines; the overflow bin on its cam shafts, two brush cartridges and the powder transfer kit added $886–3,153). The low end takes the cheapest
listed option on every line and the high end the premium one. [`cost/cost_scenarios.py`](cost/cost_scenarios.py)
recomputes every figure below from `bom.csv`, [`cost/used-options.csv`](cost/used-options.csv) (39 listings) and
[`cost/cheaper-equivalents.csv`](cost/cheaper-equivalents.csv) (128 rows).

**Since 2026-12-11 PRC-made parts can be considered** ([`decisions.md`](decisions.md#d9-2026-12-11-prc-made-parts-can-be-considered)
D9; Sterling: "PRC parts can be considered"). That lifts decision 3 (no PRC-made laser, new or used) and D8 item 3 (no
PRC-made optics or control electronics). No scenario is re-run and no figure in this note changes. The options dropped for
being PRC-made could come back, each on its own merits: L1's Raycus or MAX low end ($3,300), L5's Sino-Galvo and Sunny Galvo
heads, C1's JCZ card, A2's trial protective windows and L3's Wavelength collimator. The engraver stays dropped under
decision 22. Every part's country of manufacture is still recorded.

## Short answer

- **At the design's spec, the machine is $135.0k all new and $91.5k–97.2k with used majors.** The difference, $38–44k,
  is almost all the CW optics chain (laser, collimator, scan head, lens, scan card): $42.3k new and $5.8k–11.5k used.
  With cheaper catalog parts as well it is $88.2k–93.9k.
- **Across the BOM's whole range, used parts take $123,548–196,280 to $90,028–152,135.** Cheaper same-spec catalog
  parts take it to $120,049–190,725. Both together: **$86,730–146,781**. Only the all-new and cheaper-parts low ends
  moved when the PRC laser left L1 (decision 3): the used scenarios already took the used IPG there. The same holds for
  L5 in D8: the used hurrySCAN 25 ($1,400) was already the used scenarios' head, so they rose only by its $981 over the
  Sino-Galvo head.
- **All 13 used picks are still listed after 16 days.** Seven of the 63 listings changed price, all of them down, three
  of them picks: the dry scroll pump ($1,149.99 to $1,000), a lens ($599.99 to $539.99) and a dew-point transmitter
  ($1,100 to $800). One listing sold, one is out of stock, two pages are gone and one would not load; none of those is
  a pick today.
- **The used laser to try first is unchanged:** an IPG YLR-400-SM-EOS (400 W single-mode) at $2,099.99 or best offer,
  with 30-day returns and the seller paying return shipping, against IPG's ~$23k quote and 10–12 weeks.
- **Two things to settle before buying the used chain as picked** (§1.3): both used lenses are f = 254 mm and the model
  now draws f = 160 mm; and the scan card has to match the scan head's interface (SL2-100 or XY2-100).
- **The used saving at the high end barely moved while the BOM's high end grew by $84k:** $41.1k on 11-20, $44.1k today. The lines
  added since (electrical, machining, zero-point clamps, the tray dock, the monitoring hardware, the tensile-bar
  modules) have no used option here. At the low end it is $33.5k: it grew from $2.8k on 11-20 to $8.7k, because the BOM's low end named at-spec
  parts on four lines that have used listings (pump, dew point, power sensor, lens), by $19.7k more when the PRC
  laser left L1's low end on 2026-12-09, and by $5.1k more when D8 took the Sino-Galvo head out of L5's.
- **Cheaper same-spec catalogue parts save $3.5k at the low end and $5.6k at the high end,** down from $5.3k and
  $7.7k. 27 of the swaps counted on 11-20 no longer apply, because the BOM has since replaced the part they stood in
  for (§2).
- **Engraver testbed first: dropped on 2026-12-09** ([`decisions.md`](decisions.md) items 22 and 3: the engraver route is closed, and its Gztech source is a PRC-made laser; item 3 was lifted on 2026-12-11, D9, and item 22 still holds). `--engraver` still prints it (§3).

| Scenario | Low (USD) | High (USD) | vs baseline low | vs baseline high |
|---|---:|---:|---:|---:|
| Baseline, all new (bom.csv) | 123,548 | 196,280 | +0 | +0 |
| Used majors | 90,028 | 152,135 | -33,520 | -44,145 |
| Cheaper same-spec equivalents | 120,049 | 190,725 | -3,499 | -5,555 |
| Both (used majors + cheaper equivalents) | 86,730 | 146,781 | -36,818 | -49,499 |

How the script combines them: each row of the two CSVs names the BOM component it replaces and what that component
adds to the line's low and high totals. For each component and each end, the scenario takes the cheaper of the BOM's
option and the alternative. So a scenario's low end still holds the BOM's under-spec low options (an analog Thorlabs head
with no CW rating since D8, where a $419 marking head was; the $60 open-source scan controller). The like-for-like comparison is the at-spec table:

| Build (CW chain at spec, cheapest listed option on every other line) | CW chain (USD) | Machine total (USD) |
|---|---:|---:|
| All new (IPG quote, SCANLAB placeholders) | 42,321 | 134,994 |
| All new chain + cheaper equivalents elsewhere | 42,321 | 131,495 |
| Used CW chain + other used majors | 5,830–11,495 | 91,488–97,154 |
| Used CW chain + used majors + cheaper equivalents | 5,830–11,495 | 88,190–93,856 |

| CW chain line | New at spec (as drawn) | Used low pick | Used high pick |
|---|---:|---:|---:|
| L1 laser | 23,000 | 2,500 | 6,953 |
| L3 collimator | 0 | 0 | 495 |
| L5 scan head | 12,000 | 1,400 | 1,678 |
| L6 f-theta lens and spare windows | 1,256 | 344 | 784 |
| C1 scan card and breakout | 6,065 | 1,586 | 1,586 |
| **Total** | **42,321** | **5,830** | **11,495** |

"At spec" means the parts as drawn: IPG's quoted 500 W laser with its own collimator (no price yet, so $0), the
basiCube 20 and RTC6 at their placeholder prices ($12,000 and $6,065; SCANLAB has not quoted), and the Thorlabs
f = 160 mm lens. On 11-20 this rule took the high end of L3 and L6, which today would add a $790 expander and a
$2,500 lens that the model does not draw.

Run `python desktop-lpbf/cost/cost_scenarios.py --lines --at-spec --dropped` for every BOM line that changes, per
scenario, and the swaps that no longer apply. The script now stops with an error if a replaced component is worth
more than the BOM line it sits in, which is how stale rows show up.

## 1. Used scenario

### 1.1 The re-read of 2026-12-05

PR 270's [`sourcing/`](sourcing/README.md) is merged into this branch, so the listings this note cites are in the
folder now. Its 63 listings (the union of `sourcing/listings.csv` and `cost/used-options.csv`) were read again on
2026-12-05 between 17:50 and 18:45 UTC: eBay in headed Chrome through a lab Pi's tunnel (43 page loads: 15 searches
and 27 item pages), dealer pages directly. Every row is in
[`sourcing/reread-2026-12-05.csv`](sourcing/reread-2026-12-05.csv): the price before, the status, price, shipping and
returns today, how it was read, and a note. [`cost/apply_reread.py`](cost/apply_reread.py) writes the result into
`cost/used-options.csv` (`status`, `reread_utc`, `price_before_usd`, `reread_note`), and the scenario script never
counts a pick whose status is not `listed`. Seller names are left out. These are asking prices, and most take offers.

| Status today | Listings |
|---|---:|
| listed, same price | 50 |
| listed, price changed (all down) | 7 |
| ended and listed again by the same seller, same price | 1 |
| sold | 1 |
| out of stock | 1 |
| page gone (the URL now redirects to a catalogue page) | 2 |
| unreadable (the dealer's page returned HTTP 500 three times) | 1 |

- **All 13 picks are still listed.** 27 listings were read from their own page, including every pick but one; 23 were
  read from search cards only, so their price, shipping and returns badge are current but their descriptions were not
  re-checked. The $99.99 lens is the pick read from a card: its seller ended it on Nov 23 and listed it again under a
  new item number.
- **The prices that fell:**

  | Listing | 11-19/20 | Today | A pick? |
  |---|---:|---:|---|
  | Agilent IDP-3 dry scroll pump | $1,149.99 | $1,000.00 | yes (G2) |
  | LINOS f = 254 mm f-theta lens ("last one") | $599.99 | $539.99 | yes (L6 high) |
  | Michell Easidew dew-point transmitter | $1,100.00 | $800.00 | yes (G9 high) |
  | SCANLAB RTC6 PCIe scan card | $2,350.00 | $1,950.00 | no: now about $440 above the RTC5 pick |
  | IPG YLR-400-WC laser (its three sister listings are also $4,500) | $5,000.00 | $4,500.00 | no |
  | IPG YLR-400-WC-Y14 laser with collimator, pickup only | $21,999.99 | $20,899.99 | no |
  | TRUMPF TruPrint 1000 (2022), the whole-machine fallback | EUR 90,000 | EUR 75,000 | no |

- **Gone:** the Edwards RV3 two-stage pump sold on Nov 24. It was a pick on 11-20, but the BOM has had no oil-sealed
  pump since 11-22, so nothing needs replacing. The Varian TriScroll 300 and the AMETEK blower pages are gone, and the
  rebuilt XDS10 is out of stock. None of them was a pick.
- **Returns, read from today's item pages:** the dry scroll pump, both Pirani gauges, the pressure transmitter, the
  power-sensor head, the servo and the UPS are sold with no returns. Together they are about $2.6k of the low route.
  The low-pick laser, both scan heads, the scan card, both lenses, the collimator, the power meter, both O₂ analyzers
  and both dew-point transmitters are returnable or carry a dealer warranty.
- **New since 11-20** ([`sourcing/new-listings-2026-12-05.csv`](sourcing/new-listings-2026-12-05.csv), 19 rows, read
  from search cards only, none picked). The ones that matter:
  - a SCANLAB hurrySCAN 25 sold with a Sill 1064 nm f = 163 mm f-theta lens, $1,500: one purchase for L5 and L6, at
    nearly the focal length the model draws;
  - a used intelliSCAN III 20 at $999 with free returns, from the seller of the $1,500 open-box one;
  - RTC5 cards in the older PCI format (not PCIe) at $570–633 delivered, from Singapore and China (D8: not to be bought:
    RTC cards shipped from China or Hong Kong are where the clones are, and a PRC-made card was ruled out, decisions.md
    item 3. D9 lifted that rule on 2026-12-11, but the clone risk stands: check a card's serial with SCANLAB before paying);
  - a 2020 IPG "YLM-100-AC 450W single-mode CW" at $3,999.99 with free returns. YLM-100 is a 100 W model name, so ask
    IPG with the serial before considering it;
  - trace-O₂ analyzers at $335–400, and replacement RV3 and IDP-3 pump listings.

### 1.2 The picks the totals use

Prices include shipping and the estimated extras in `used-options.csv`.

| Line | New (BOM today) | Used, low pick | Used, high pick | Returns today | Verdict |
|---|---|---|---|---|---|
| L1 laser | $3,300–23,000 | IPG YLR-400-SM-EOS (M6860), $2,099.99 + ~$400 freight (estimate) | IPG YLR-500-AC, $4,999.90 + $1,953 shipping, Korea | low: 30 days, seller pays; high: none | low: sensible with checks; high: risky |
| L3 collimator | $0–790 | $0 if the laser keeps its output optics | IPG P30-001277, $495 | 30 days, buyer pays | check beam diameter and connector |
| L5 scan head | $6,494–12,000 (since D8; was $419) | SCANLAB hurrySCAN 25 (1,500 W at 1064 nm), $1,200 + ~$200 shipping and DC supply (estimates) | SCANLAB intelliSCAN III 20 (1080 nm), new open box, $1,527.71 + ~$150 supply (estimate) | low: dealer's 30-day warranty; high: 30 days, seller pays | sensible with checks |
| L6 lens | $1,256–2,500 | LINOS F-Theta-Ronar f = 254 mm, $99.99 | the same lens from another seller, $539.99 | low: free returns; high: 30 days, seller pays | marking lens, no CW rating, and not the drawn focal length (§1.3) |
| C1 scan card | $125–6,065 | (the $60 OPAL controller stays) | SCANLAB RTC5 PCIe, $1,520.55 | 30 days, buyer pays | sensible with checks (§1.3) |
| G2 pump | $5,470–7,469 | Agilent IDP-3 dry scroll, $1,134.59, for the new scroll at either end | the same | none | sensible with checks: hours and tip seals unknown |
| G6 trace O₂ | $1,271–2,091 | Alpha Omega Series 3000, $677.65 + ~$350 new cell (estimate) | Teledyne 3190, 4–20 mA, $779 + ~$350 cell | low: 30 days, buyer pays; high: 60 days, seller pays | check the lowest range |
| G7 gauges | $3,890–4,190 | Agilent PVG-500 Pirani, open box, $289 + ~$30 reducer; Dwyer 628 0–15 psia transmitter, new surplus, $31 | InstruTech CVM211 Pirani, used, $356.53 + reducer; the same transmitter | none | sensible |
| G9 dew point | $1,868–2,282 | Atlas Copco −100 to +20 °C dp transmitter, open box, $165.99 | Michell Easidew EA2-TX-100-DH, refurbished, $800 | low: 30 days; high: 14 days; buyer pays | check calibration date |
| T1 power sensor | $2,785 | Ophir L1500W head, $499 (China) + Nova II meter, $1,279.99 (US) | the same | head: none; meter: 30 days, buyer pays | recalibrate |
| M2 servo | $530–586 | one of the two ClearPath-SD NEMA 23, open box, $197.18 | the same | none | sensible; check the part number against the drawn 2311S |
| D2 UPS | $1,138–2,707 | APC Smart-UPS X 1500 (SMX1500RM2U), refurbished with new batteries, $449.99 | the same | none | sensible. New pick: D2 entered the BOM on 11-22 |

Changed from 11-20: G2 (the BOM is a dry scroll at both ends now, so the used IDP-3 replaces either), T1 (the Gentec
head is at both ends), G9 and the G7 Pirani (real parts replaced the estimates), L3, L6 and M2 (new BOM parts), and D2
(new). `base_basis` in `used-options.csv` says what each used row now replaces.

### 1.3 Two things to settle before buying the chain as picked

1. **The lens.** Both used L6 picks are the LINOS f = 254 mm marking lens, the focal length this design had on 11-20.
   Since the low-profile layout ([`low-profile.md`](low-profile.md) §2), the model draws f = 160 mm (Thorlabs
   FTH160-1064, 182.5 mm working distance) to fit the tray height. The earlier model put the f = 254 mm lens 301 mm,
   its working distance, above the powder (README §1a), so it would sit about 120 mm higher than the scan head is
   drawn. It also wants a wider beam for the same ~75 µm spot: about 5 mm, against 3.2 mm now (`low-profile.md` §5).
   - Keep the new Thorlabs lens: the used chain is then $6,742–11,967 and the machine $81.9k–87.1k, $912 more at the
     low pick and $472 more at the high.
   - Or look at the hurrySCAN 25 listed with a Sill f = 163 mm lens ($1,500, §1.1), which is close to the drawn focal
     length. Its listing was read from a search card only.
2. **The scan card and the scan head must speak the same interface.** [`electrical.md`](electrical.md) §7 notes that
   the RTC6 speaks SL2-100 natively and needs SCANLAB's optional converter for XY2-100.
   [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)'s control note says the same of the RTC5
   with the hurrySCAN 25, and pairs that head with an RTC4. Neither used head's listing states its interface. So ask
   before buying, and buy the card after the head. If the head is XY2-100, the RTC4 listed at $605.50 with free
   returns (11-20's verdict on it: obsolete) is about $915 less than the RTC5.

### 1.4 Sensible, risky, and not worth buying used

- **Sensible, mostly because they are returnable:** the M6860 laser, after the checks below; the SCANLAB heads that
  come with returns or a warranty; the RTC5; the O₂ analyzers with a new cell; the dew-point transmitters. The
  returnable $4,500 YLR-400-WC units are the fallback laser if IPG confirms from the serial that they are single-mode;
  they bring back the chiller (L2).
- **Sensible but final (no returns):** the IDP-3 pump, the Pirani gauges, the Dwyer transmitter, the Ophir head, the
  ClearPath and the UPS. Each is cheap against its new price, but there is no way back if one arrives dead.
- **Risky:**
  - the $1,299.99 YLR-400-SM-EOS, whose description says "Laser cable was cut": a single-mode output fibre has to be
    re-spliced or replaced by IPG, and that repair isn't quoted;
  - the Korean YLR-500-AC (no returns; "Power on tested, not functional tested");
  - the Chinese YLR-500-WC units (no stated returns). From 2026-12-09 no PRC-made laser could go on the funds
    ([`decisions.md`](decisions.md) item 3); since 2026-12-11 PRC-made parts can be considered (D9). These are IPG lasers
    sold from China, with the country of manufacture not stated, so read the rating label before considering one, to
    record it;
  - the $1,850 YLR-500-WC, whose mode isn't stated (500 W multimode units are common and won't give the spot);
  - used blowers, which aren't shown to be gas-tight.
- **Not worth buying used:**
  - safety relays, door interlocks, e-stops, laser eyewear, laser windows and extinguishers: buy these new and
    traceable;
  - HEPA elements, which are consumables;
  - gloveboxes, whose used inert boxes were $3,000–7,875;
  - KF hardware, which costs less new (§2).

### 1.5 The risks of a used laser, and the checks

Unchanged from 11-20: no seller, vendor or IPG has been contacted.

- **Back-reflection protection.** None of the listings states it. Al is reflective, and back-reflection damaged
  optics on NIST's AMMT (README §3.2). Give IPG the serial number and ask.
- **Hours.** None stated. Ask the seller, and read the status and alarm registers over RS-232 or Ethernet inside the
  return window (whether a model reports its hours wasn't checked).
- **Interlock and interface documents.** The -EOS units are OEM variants built for EOS machines. Ask IPG whether one
  runs stand-alone on the standard interface, with a hardware interlock and the guide laser, and get the user guide
  for that model.
- **Import.** A laser bought from Korea or China comes through US customs as a laser product under FDA's
  radiation-safety rules. Ask BYU's customs broker or purchasing what paperwork it needs (not checked). Buying within
  the US is not an export, so export rules only matter if the laser later leaves the country. ITAR isn't expected for
  a commercial industrial fibre laser, but I didn't check.
- **No vendor support or warranty.** Ask IPG what an evaluation or repair of a second-hand unit costs before
  relying on one.
- **Safety work is the same as for a new laser:** BYU Laser Safety Officer registration and the interlock chain in
  README §3.7.

**Test it inside the 30 days** ([`sourcing/README.md`](sourcing/README.md)). Inspect the fibre end and the guide laser.
Fire into a dump at 10–100 % with a power meter, and plot power against set point. Read the status registers. If a
profiler is available, check M².

## 2. Cheaper same-spec equivalents

On 2026-11-20 every McMaster row the BOM totals counted was looked up, with the DigiKey and Thorlabs catalogue parts
in the safety and controls lines. Each row of [`cost/cheaper-equivalents.csv`](cost/cheaper-equivalents.csv) gives the
part it replaces and its price, then the alternative's vendor, part number, URL, price, fetch time, a same-spec call
(`yes`, `close` or `no`), an equivalence note and a lead-time note. The script counts a row only if a loaded page
showed its price and the spec is `yes` or `close`: 79 of the 128 rows.

**What changed on 2026-12-05:**

- **27 of the 79 counted rows are left out,** because the part they replace is no longer named in its BOM line. The
  script now looks for each row's replaced part number in today's `bom.csv` and its side lists (`--dropped` lists the
  27, with what each saved when it was read). Two of them went on 2026-12-06 with the overflow jar's KF-40 port: G7's
  clamp and centering ring, whose MKS alternatives had saved $5.36. The BOM has moved on in two ways:
  - it took the suggestion: G9 is the Vaisala DMT143 the row proposed, the G7 Pirani estimate is a real $455 gauge,
    and C6's DIN rail is the AutomationDirect one;
  - it names a different part: S2 is an IDEC HS5L guard lock (not the Omron D4JL), S1 a Banner XS26-2 safety
    controller (not the G9SE relay), S7 a fixed Macurco room monitor (not the clip-on detector), M3 a THK actuator
    (not the McMaster ball screw and rails), G2 a dry scroll pump (not the 4396K21 rotary vane), and C4, C6 and L7
    have new parts.

  Nine of the 27 saved nothing when they were read, because the alternative cost more than the part. G6's two rows
  are among them: the BOM still has that analyzer, but names it by model and not by a part number the script can
  match, and the new ppm analyzers found cost more than it does.
- **The 10 biggest alternatives were read again** (13 rows; `fetched_utc` is today's on those). Eight are unchanged.
  OnlineMetals' 0.063 in. 5052 sheet rose from $42.69 to $46.00, and the Robinair pump fell from $281.55 to $279.10
  (its row is one of the 27). The other counted rows keep their 11-20 prices.
- **S9 takes 7 sheets now, not 9.**

52 rows on 50 components still count. They save $3,499 at the low end and $5,555 at the high end:

| Line | Replaces | Alternative (vendor: part) | Now (USD) | Alt (USD) | Saving | Same spec? |
|---|---|---|---:|---:|---:|---|
| P1 | 4083N14 (the high end) | Lab Supply Network: Cleatech 2100-2 with airlock | 4,305.48 | 2,135.00 | 2,170 | close: acrylic, not painted steel; 8 in. ports; larger; no humidity meter. Ships within 25 days |
| G2, G7 | 3497N23 × 5 | Kurt J. Lesker: MHB-QF-B24 | 1,922.25 | 1,097.50 | 825 | yes: braided, KF-25, 24 in., 1 in. ID; 7 on hand |
| A2 | 5572N116 | TA Industrial: Dynabrade 61470 | 3,189.78 | 2,787.53 | 402 | close: very likely the unit McMaster resells; confirm NFPA 484. Ordered in, 6 days |
| H1 | 3871K606 × 9 | RSP Supply: Omega TJ36-CASS-040U-6-CC | 1,338.03 | 937.35 | 401 | close: 304 sheath, not 316; 40 in. cable. The page shows both "manufacturer delay" and "ships same day" |
| G7 | 8077K237 × 2 | U.S. Solid: USS2-00052 | 346.18 | 31.88 | 314 | close: brass, NC, zero-differential, but Cv 0.23 not 0.58; import brand |
| G7 | 3861N11 | ZOT Supply: Dwyer 628-00-GH-P1-E1-S1 | 358.05 | 157.06 | 201 | close: 0–15 psia, 4–20 mA; 0 in stock, 8 weeks (11-20) |
| S9 | 88895K51 × 7 | OnlineMetals: 7128 | 508.06 | 322.00 | 186 | yes: 5052-H32, 0.063 in., 24 × 24 in.; mill test report on request |
| P1 | 4083N11 (the low end) | Lab Supply Network: Cleatech 2100-2, no airlock | 1,693.76 | 1,556.00 | 138 | close |
| G7 | 4123K45 | MROSupply: Dixon BV2CV-100VV-A | 300.80 | 178.08 | 123 | yes: cast 316, KF-25, helium-tested to 1e-8 Torr (11-20) |
| S3, S4 | IDEC e-stops and McMaster panel parts (6 rows) | AutomationDirect (Fuji, Patlite and its own brand) | 520.49 | 203.25 | 317 | mostly close (11-20) |
| G2 | 3394N12 | Kurt J. Lesker: LDA-KJLC-S-2KF25 | 722.41 | 640.00 | 82 | close; 6–7 weeks (11-20) |
| G3 | 78595A5 | Cyberweld: Harris 355-2 Ar regulator | 334.10 | 261.60 | 73 | yes (11-20) |

The other counted swaps save about $450 more: the same Omron fibre sensor parts from MRO Supply, a HIWIN carriage for
the recoater, a StepperOnline stepper, MKS KF clamps and rings, a ProSense transmitter, a laser-safety window at S5's
high end, and 316 screws.

**McMaster is already the cheapest found for** 6061-T651 1/2 in. plate, the 30 mm T-slot rail, the M12 ball screws,
the 30 lb Class D extinguisher, the Solberg intake-filter housing, the DIN rail and the Thorlabs window (11-20; not
re-read).

**Equivalence and traceability.** McMaster gives no certificates by default either. The name-brand alternatives
(Lesker, MKS, Dwyer, Omega, HIWIN, Patlite, Harris, Dixon) trace to their makers. OnlineMetals offers a mill test
report. U.S. Solid and StepperOnline are import brands.

## 3. Engraver testbed first

**Dropped on 2026-12-09.** Sterling closed the engraver route ([`decisions.md`](decisions.md) item 22) and ruled out
PRC-made lasers ([`decisions.md`](decisions.md) item 3); the GT 200 W's source is a Gztech unit, made in the PRC. Item 3
was lifted on 2026-12-11 (D9); item 22 still closes the route. The scenario no longer prints by default (`cost_scenarios.py --engraver` prints it for the record). The text below is the
2026-12-05 reasoning, kept as it was.

Monport's answers in the thread: the GT 200 W split MOPA is about $7,500 with the academic discount. It is pulsed only
(no CW or QCW), it runs Monport's closed "BSL" controller, and its galvo has a 15 mm aperture. So it can't stand in for
lines L1, L5 or C1 at the design's spec. It has no Python SDK (C1's requirement), and nothing says its galvo or lens
take 400–500 W CW.

What it would buy is a running bench while the CW chain is on order:
- commissioning of the chamber, gas loop, O₂ and dew-point sensing, interlocks, recoater, heated plate and layer camera;
- the open question in README §1b.1: whether pulsed 200 W light melts our Al powders at all.

The script prints the phase-0 spend (CW chain deferred, engraver added) and the total once the CW chain is bought as
well: $89,690–134,652, then $94,790–182,007 at baseline prices. **Either way the engraver adds $7,500.** It saves time
only against a new IPG laser. A returnable used 400 W single-mode laser can be on the bench in one to two weeks for
about a third of the engraver's price, and it is the real CW source. So buy the engraver only if the pulsed-melting
question matters for its own sake, or if the used laser fails its checks and the new IPG order goes in.

For first coupons sooner than this machine can give them, [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)'s
fast track is the nearer comparison (README §5b), and which is built first is decision 1 in
[`decisions.md`](decisions.md).

## 4. Lead time

[`robot-build/lead-times.md`](robot-build/lead-times.md) (2026-11-25) replaced this section's table: it has the lead
time of every slow part, new and used, with the page each was read from. Its short answer:

- **Bought new, the laser sets the schedule:** 12–15 weeks until it arrives (IPG's 10–12 weeks plus BYU's purchase order
  and freight), and the machine is assembled at about 13–16 weeks.
- **Two cheap switches would be slower than the laser as chosen in `bom.csv`:** S2's IDEC HS6B-12B05 (27 weeks) and
  H2's Omron K8DT (19 weeks). Swap both for stocked parts before ordering. D8 (2026-12-09) swapped the K8DT, which is
  made in China, for an AutomationDirect SOLO SL4824-RR-D (made in India, in stock); S2's switch is still to swap.
- **Bought used, the purchases take 1–4 weeks and fabrication sets the schedule:** assembled at about 10–11.5 weeks,
  2.5–4.5 weeks sooner. The used laser is about $2.5k with freight, under BYU's $3,500 purchase-order line.

Its dollar tables are on the 64-line BOM of 11-25 ($76,339–161,155); this note has today's.

## 5. The BOM changes suggested on 11-20, and where each stands

| # | Suggestion | Today |
|---|---|---|
| 1 | L1: add the used IPG route as an alternative; make $2,500 the low end | not made. It is decision 2 in [`decisions.md`](decisions.md) |
| 2 | L5: the $419 low end is under spec; use a used SCANLAB head ($1,400–1,700) | the $419 head is gone (D8: PRC-made, decisions.md item 3); the BOM stays new parts, so the low end is the Thorlabs head and the used heads are here |
| 3 | C1: add the used RTC5 PCIe as an alternative | made in D8 (2026-12-09), with the JCZ card gone; see §1.3 on the interface first |
| 4 | G2: a lab two-stage pump at the low end | overtaken: G2 is a dry scroll at both ends since 11-22 ($3,979–5,978 new, $1,135 used) |
| 5 | G7: live prices for the Pirani; Lesker hoses; a Dwyer 628 | the Pirani is a real part ($455). The hoses ($825) and the transmitter ($201) are still open |
| 6 | G6 and G9: raise the lows or name a used unit | G9 done (Vaisala DMT143). G6 is unchanged: its $1,271 low end may be a percent-level sensor |
| 7 | H1: Omega thermocouples for 3871K606 | still open, $401 |
| 8 | Safety and panel parts from AutomationDirect; a fixed room O₂ monitor | S1 and S2 chose other parts (Banner, IDEC); S7 is the fixed monitor. The e-stops and panel parts are still open, $317 |
| 9 | P1 and A2: the Cleatech glovebox and Dynabrade's own vacuum | still open, $138–2,170 and $402. Confirm the glovebox's gas ports and the vacuum's NFPA 484 listing first |

None of these is made in `bom.csv` by this note.

## 6. Not done

- **No seller, vendor or IPG was contacted.** No used-laser listing states hours, cooling or back-reflection
  protection.
- **23 of the 63 listings were re-read from search cards only,** and one dealer page would not load.
- **115 of the 128 cheaper-equivalents rows were not re-read:** they keep their 11-20 prices and stock notes.
- **Freight, the head's DC supply, the O₂ cell and the reducer are estimates,** labelled as such in
  `used-options.csv`. Import duty, brokerage, tax and shipping on the new parts are not included.
- **Chillers weren't searched used.** L2 is needed only if the laser bought is water-cooled.
- **No used option was searched for the lines added since 11-20** except the UPS: the electrical parts, the zero-point
  clamps, the Z actuator and the monitoring hardware (T4).
- **`robot-build/hud.json` and its two CSVs were not regenerated.** They are the published video's numbers, on the
  11-25 BOM. `python desktop-lpbf/analysis/robotbuild_data/build_hud.py` rebuilds them, and runs on today's BOM again
  (it had stopped on the new line T4). It still takes its used prices from the 11-25 re-check and uses the old at-spec
  rule, so its totals differ from this note's by $150–450 (used majors) and about $2.0k (at spec, all new).
- **Prices change.** Three picks fell in 16 days and one earlier pick sold, so re-read before buying:
  [`sourcing/README.md`](sourcing/README.md) says how.

## Files

| File | What it is |
|---|---|
| [`cost/used-options.csv`](cost/used-options.csv) | 39 used and new-surplus listings: BOM line, component replaced and what it is worth in today's line (`base_low_usd`, `base_high_usd`, `base_basis`), condition, price, shipping, estimated extras, returns and warranty, URL, checks, verdict, whether the totals use it (`pick`), and the re-read (`status`, `reread_utc`, `price_before_usd`, `reread_note`) |
| [`cost/cheaper-equivalents.csv`](cost/cheaper-equivalents.csv) | 128 rows: the McMaster, DigiKey or Thorlabs part and its price, the alternative's vendor, part number, URL, price and fetch time, a same-spec call, equivalence and lead-time notes, and whether the totals count it |
| [`cost/cost_scenarios.py`](cost/cost_scenarios.py) | reads `bom.csv` and both CSVs, then prints the scenario totals, the at-spec table and, with `--lines` and `--dropped`, every BOM line that changes and the swaps left out |
| [`cost/apply_reread.py`](cost/apply_reread.py) | writes a dated re-read into both CSVs; picks stay a person's choice |
| [`sourcing/reread-2026-12-05.csv`](sourcing/reread-2026-12-05.csv) | the re-read: 63 listings and 10 alternatives, before and today |
| [`sourcing/new-listings-2026-12-05.csv`](sourcing/new-listings-2026-12-05.csv) | 19 listings that were not in the earlier files |
