# CuDED-1 feeders: Pareto study (issue 522)

Powder feeders for the atomizer's 0.5 kg lots, and the five masters the Cu-Ni-Al-Fe-Mn box needs (Cu, Monel 400,
Al-50Cu, Fe, Cu-30Mn). Read live on 2026-12-17 from 04:13 UTC; nothing was bought, quoted or put in a cart. Every
number has a source in [`options.csv`](options.csv), [`feedstocks.csv`](feedstocks.csv) or
[`reads.csv`](reads.csv), comes from a model here ([`feedmodel.py`](feedmodel.py)), or is labeled an estimate.
`python3 build_options.py` rewrites both CSVs.

## 1. Answer first

**Pick: buy one disc feeder, build four weighing feeders (`F-POW5MIX1` + `X-CH5`).** That is one Chinese disc
feeder for the Cu base channel and the first walls, and four lab-built small-lot weighing feeders for Monel 400,
Al-50Cu, Fe and Cu-30Mn. The four are the design's H05 unit: a 150 mL hopper on a load cell, about $450 of parts
each. Add a five-channel set: three more carrier MFCs, a 5-inlet mixer and I/O. It costs about **$8,000 expected
($3,500-22,000)**, including duty and freight on the import, and has five working channels about 12 weeks after
the order.

- **The rate floor matters more than the feeder count.** At the campaign twin's 6 g/min total feed, the four solute
  masters need 0.03-2.7 g/min (Fe only 0.03-0.27).
  - The disc-feeder class runs from 1 g/min up (Greenstone GST-SF: 1-300 g/min). With every channel on such a
    feeder, five feeders reach **under 1 % of the box, not 100 %** (model, [`feedmodel.py`](feedmodel.py)).
  - With the Cu base on a disc feeder and the four solutes on 0.03 g/min feeders, they reach 100 %.
  - With Monel also on a disc feeder ("buy two, build three") they reach 65 %: 0.5-11 wt% Ni is out of reach.
- **The heel matters where the lots are small.** Al-50Cu and Cu-30Mn come from the atomizer in 0.5-1 kg runs.
  - In a 150 mL weighing hopper the heel is about 8 g, 1.6 % of a 0.5 kg lot (estimate), and the load cell
    measures it.
  - Disc feeders of this class have 1.5-3 L hoppers, with a heel of 20-500 g depending on the hopper's cone
    (estimate). No seller publishes one.
  - The bought masters (Cu 5 kg, Monel 10 kg) don't care about a heel.
- **The first wall doesn't wait.** The bought disc feeder prints the first walls on its own, as `F-POW1` in the fast
  track. The four lab-built feeders are one design with one groove size, built while the import is in transit
  (10.5 weeks).
- **It is on the front** (section 4): it is the lowest-risk five-channel set that doesn't hang on a quote, at about
  $1,500 a channel.
- **Runner-up: build all five (`F-POW5LAB` + `X-CH5`), about $4,000.** It is the cheapest per channel. But it needs
  a second groove size for the Cu base (1.4-5.9 g/min), takes about 3 weeks longer, and puts the first wall on a
  lab-built feeder. The fast track scored that case at 28.5 weeks and risk 0.46.
  - Powder Motion Labs' X3E/X3W set (`F-POW5PML`) meets every function need with no build. It is quote only,
    about $58,000 at the BOM's own guess (estimate).

## 2. The fast track's assumption: partly refuted

The fast track and CuDED-1 take `F-POW2CN`: two Chinese single-hopper disc feeders at $6,500 for two ($6,500 low
and expected, $12,000 high), in 4 weeks, with 0.5-1 L hoppers and "small_lot: fair". The third feeder is a
lab-built weighing feeder (`F-POW2LAB` in the model; BOM H05, about $450 of parts). Decision 5 suggests: leave room
for five; buy two, build one.

| What the fast track took | What the reads say | Verdict |
|---|---|---|
| $3,250 per feeder (the audit's NTO listing on Alibaba) | Alibaba answered a CAPTCHA on 2026-12-17, so the listing couldn't be re-read. Made-in-China's live single-feeder listings are $7,800 (Suzhou Nistar Pem01), $8,200 (Pem02) and $9,302-15,503 (Nanjing Aurora). The audit's Alibaba range of 2026-12-16 was $2,000-4,500. With duty at BOM L02's 25 % and $400 of freight each (estimates), two NTO-class feeders come to about **$9,000, not $6,500** ($4,000-25,000) | price partly refuted |
| 4 weeks (2-8) | The NTO listing showed "Delivery by Feb 28" when the audit read it on 2026-12-16: **10.5 weeks**. Demark's showed "by Mar 11" (12.5). Air freight might cut this to about 4 (estimate) | refuted |
| 0.5-1 L hoppers, "small_lot: fair" | No listing states a hopper volume, a heel or a 0-10 V input; the 0.5-1 L figure is BOM H03's own assumption. Greenstone's GST-SF disc feeders have 1.5, 2 or 3 L hoppers. Only GTV lists a 0.5 L hopper (quote only) | unconfirmed; likely refuted |
| Two feeders make CuDED-1 gradient-capable; five reach the whole box (decision 5) | True only with rate floors near 0.03 g/min. Five disc feeders at a 1 g/min floor reach 0.4 % of the box; two disc plus three low-floor feeders 65 %; one plus four 100 % (model) | refuted as stated |
| Lab-built weighing feeder, $1,500/$3,000/$6,000 for two in the model; about $450 of parts in BOM H05 | The bought parts re-read live total $111.52: load cell $15.50, NAU7802 $5.95, NEMA 17 $35.12, Tic T249 $54.95. A carrier MFC is $405 (Alicat BASIS). Two units with their MFCs and a mixer come to about $2,000 (estimate for the machined parts) | confirmed, a bit cheaper |

So the direction holds: bought disc feeders plus a lab-built small-lot feeder. The split flips from two bought and
one built to one bought and four built.

## 3. The options

`options.csv` has the fast track's five powder rows re-read, under their own ids, and 16 new rows. Coverage is the
share of the box within ±0.5 wt% with each set's rate floors (model); the heel is for the hopper that holds an
atomizer lot. Five-channel sets need `X-CH5` on top (about $2,000 expected, $522-6,365).

| Option | What | Cost expected (low-high) | Lead, weeks | Build h | Box coverage | Heel, atomizer lot | Response | Status |
|---|---|---|---|---|---|---|---|---|
| `F-POW2CN` | fast track: 2 Chinese disc feeders | $9,000 ($4,000-25,000) | 10.5 (4-12.5) | 16 | a line | 70 g (20-500) | 20 s (10-60) | listing + estimate |
| `F-POW2LAB` | fast track: lab-built, 2 hoppers | $2,010 ($948-5,610) | 2 | 120 | a line | 8 g (3-20) | 6 s | listing + estimate |
| `F-POW1` | fast track: 1 Chinese disc feeder | $4,500 ($2,000-12,500) | 10.5 | 12 | none | 70 g | 20 s | listing + estimate |
| `F-POW2`, `F-POW4` | fast track: dual-hopper units | $8,500, $17,000 | 10.5 | 16, 24 | a line, 40 % nominal | 70 g | 20 s | listing + estimate |
| `F-POW3CL` | CuDED-1 as designed (2 + 1) | $9,500 ($4,500-26,000) | 10.5 | 106 | 4.7 % nominal | 8 g | 20 s | listing + estimate |
| **`F-POW5MIX1`** | **buy one, build four** | **$6,262.50 ($3,200-15,700)** | 10.5 | 188 | **100 %** | **8 g** | 20 s | listing + estimate |
| `F-POW5MIX` | buy two, build three | $10,275 ($4,900-27,400) | 10.5 | 166 | 65 % | 8 g | 20 s | listing + estimate |
| `F-POW5LAB` | build five, two groove sizes | $2,250 ($1,500-4,000) | 2 | 240 | 100 % | 8 g | 6 s | listing + estimate |
| `F-POW5CN` | 5 Chinese disc feeders | $22,500 ($10,000-62,500) | 10.5 | 40 | 0.4 % | 70 g | 20 s | listing + estimate |
| `F-POW6DUAL` | 3 Chinese dual-hopper units | $25,500 ($13,000-72,000) | 10.5 | 36 | 0.4 % | 70 g | 20 s | listing + estimate |
| `F-POW5PML` | Powder Motion Labs, 1 X3W + 4 X3E | $56,000 ($28,000-84,000) | 8 | 40 | 100 % | 15 g | 5 s | quote only, estimate |
| `F-POW6TWIN` | 3 Oerlikon Metco Twin 150 | $75,000 ($45,000-120,000) | 12 | 36 | 0.4 % (floor assumed) | 70 g | 20 s | quote only, estimate |
| `F-POW5GTV` | 5 GTV PF, 0.5 L hoppers | $75,000 ($50,000-125,000) | 10 | 40 | 0.4 % (floor assumed) | 40 g | 20 s | quote only, estimate |
| `F-USED9MP` | used Metco 9MP fluidized bed | $42,500 ($5,000-50,000) | 2 | 60 | 0 % | 300 g | 30 s | used listing + estimate |
| `F-POW5VIB` | 5 lab-built vibratory feeders | $2,000 ($1,000-4,000) | 2 | 220 | 95 % | 10 g | 4 s | estimate |
| `F-POW5AUG` | 5 lab-built micro-augers | $2,000 ($1,000-4,000) | 2 | 220 | 10 % | 20 g | 8 s | estimate |
| `F-POW5US` | 2 disc + 3 ultrasonic capillary | $10,500 ($4,600-28,000) | 10.5 | 166 | 57 % | 5 g | 20 s | listing + estimate |

Notes on the numbers:

- **Rate floors.** The disc-feeder class's 1 g/min floor is Greenstone's published 1-300 g/min. The NTO's floor is
  not stated, so ask for it. The lab-built feeder's 0.03 g/min is a design target, not a measurement: the MX-Lab's
  feeders run 0.03-2 g/min (PR 245 survey). An auger's floor is taken at 0.3 g/min, because it delivers one flight
  per turn (estimate).
- **Response.** A disc hopper with 5 m of hose was given a 60 s dwell to reach steady state in the UC Davis thesis
  on a DMG Mori LaserTec 65. A splitter 200 mm from the nozzle cut the response to 0.54 s, and the closed-loop
  scatter was 1.5 % CoV against 11.7 % open loop ([thesis](https://escholarship.org/uc/item/0x2464vf)).
  - The 20 s (10-60) for disc feeders and 6 s for the lab-built feeder on 1.5 m of hose are estimates from that
    and from `alloy-discovery.md`'s 5-20 s.
  - Powder Motion Labs claims "near-instant" on and off but gives no figure.
- **The load cell can't control fast.** At 0.27 g/min, a minute's feed is 0.27 g. That is close to what a 5 kg
  load cell with an NAU7802 resolves, so the weight calibrates the volumetric feed and counts the powder used per pad
  and the heel; it doesn't close a seconds-scale loop (estimate). A 1 kg cell would help.

## 4. The front

[`front.py`](front.py) writes [`out/front.csv`](out/front.csv) and [`out/front.png`](out/front.png). Candidates are
the `F-` sets, each five-channel set with `X-CH5` added. Gates: five channels, box coverage of at least 90 % (model),
powder in argon carrier, no more than 0.3 kW of wall power. Objectives, all minimized: cost per channel, weeks to
five working channels (the larger of lead and build hours at 20 h a week, plus 1 week; estimate), heel as a share
of a 0.5 kg lot, response, and risk. Risk is a heuristic (estimate): 0.05, plus 0.03 per lab-built channel, 0.03 if
the first-wall feeder is lab-built, 0.04 for an import, 0.10 for quote only.

| Set | Per channel | Weeks | Heel / 0.5 kg | Response | Risk |
|---|---|---|---|---|---|
| `F-POW5VIB` | $763 | 12.8 | 2 % | 4 s | 0.23 |
| `F-POW5LAB` (runner-up) | $813 | 13.8 | 1.6 % | 6 s | 0.23 |
| **`F-POW5MIX1` (pick)** | **$1,615.50** | **11.5** | **1.6 %** | 20 s | **0.21** |
| `F-POW5PML` (quote only) | $11,563 | 9.0 | 3 % | 5 s | 0.15 |

All four are non-dominated; the pick is the fastest and lowest-risk of the three sets with a price. Gated out: every
set with a 1 g/min floor on a solute channel (`F-POW5CN`, `F-POW6DUAL`, `F-POW6TWIN`, `F-POW5GTV`, `F-USED9MP`,
`F-POW5MIX` at 65 %; the first four and the used set also exceed 0.3 kW), the auger set (10 %), the ultrasonic set
(57 %), and the sets with fewer than five channels.

## 5. The five feedstocks

| Master | Need at 6 g/min | Who sells it (45-150 µm) | Price, smallest lot | Atomizer? |
|---|---|---|---|---|
| Cu | 1.4-5.9 g/min | Atlantic Equipment Engineers CU-115-S, gas atomized, 150-50 µm: $324/kg, 500 g minimum. China: $26-42/kg, 5 kg MOQ, size not stated | 5 kg: $130-1,770 | yes, but hard (feedstock.md) |
| Monel 400 | 0.045-2.7 | Made-in-China (Shandong Titanium Nickel): $65.50-68.20/kg, 10 kg MOQ, size and route not stated | 10 kg: $655-1,323 | no (liquidus over 1,300 °C) |
| Al-50Cu | 0.06-1.14 | none found as powder | one 1 kg run: $90-356 | yes (about 600 °C, estimate) |
| Fe | 0.03-0.27 | MSE Supplies, gas atomized, 45-105 µm: $274.95/kg, 1 kg (out of stock); China 15-45 µm only, $2.80-4.50/kg | 2 kg: $9-925 | no |
| Cu-30Mn | 0.1-0.8 | none found as powder or priced master alloy | one 1 kg run: $90-356 | yes (about 880 °C, estimate) |

The first lots of all five come to about $3,500 ($974-4,730; `X-MASTERS5`). Atomizer runs are costed as in the
campaign twin: charge, 3-6 m³ of argon at $10-30.2/m³ and $50-150 of consumables, all estimates.

What affects feeding:

- **Density.** Al-50Cu's 4.15 g/cm³ is under half the others' 7.9-9.0. In one hopper it would segregate from them;
  in its own feeder it gives about half the mass per disc turn and follows the gas more readily, so calibrate its
  catchment on its own.
- **Fe** is the smallest flow of the five. Blending it 1:9 into Cu powder (7.9 against 9.0 g/cm³, little
  segregation) would raise its channel's rate tenfold, into a disc feeder's range.
- **Shape.** Spherical gas-atomized powder flows well. The lab's ultrasonically atomized powder flowed better than
  a gas-atomized reference (angle of repose 13.7° against 20.1°, `feedstock.md`).
- **Fines.** Sieve at 45 µm: fines hurt both flow and catchment.

## 6. Proposed BOM changes (for the integration step; `bom.csv` not edited)

Old values are from `design/audit/bom_audited.csv`.

| BOM line | Change | Old (ext. expected, low-high) | New | Source |
|---|---|---|---|---|
| H03 | 2 disc feeders → 1, with 25 % duty and $400 freight carried | $6,500 ($1,000-24,000) | $4,462.50 ($2,000-12,500) | audit listing (2026-12-16); Made-in-China (live) |
| H05 | 1 lab-built weighing feeder → 4 (Monel 400, Al-50Cu, Fe, Cu-30Mn) | $450 ($300-800) | $1,800 ($1,200-3,200) | live parts reads; rest estimate |
| H04 | Y-mixer with 5 inlets ahead of the 1-to-4 splitter | $200 ($100-400) | $500 ($250-1,000) | estimate |
| G03 | 2 → 5 carrier MFCs (Alicat BASIS 10 SLPM, $405) | $1,271 ($222-5,883) | $2,486 ($444-10,998) | Alicat store (live) |
| H06 | Hoses and push-in fittings for five lines | $120 ($80-250) | $220 ($130-500) | estimate |
| new (Controls) | I/O for feeder channels 3-5 (USB or serial to the four Tic controllers and load cells) | none | $200 ($100-400) | estimate |
| P04 | Elemental Cu, Ni, Al, Fe, Mn → the five masters' first lots | $300 ($150-600) | $3,660.40 ($974-4,730.25) | feedstocks.csv |

If the lead extends L02's duty to the Chinese parts, take H03's duty out of the new H03 to avoid counting it twice.

## 7. Open questions

- **For Sterling:**
  - One bought feeder and four built, or two and three? The second disc feeder buys redundancy for the first
    walls but takes Monel's low end away (65 % of the box).
  - Is a lab-built feeder acceptable on the solute channels from the first campaign?
  - Blend Fe 1:9 with Cu, or keep pure Fe on a low-floor feeder?
- **For a seller** (Sterling sends; nobody was contacted): the NTO feeder's hopper volume, heel, smallest disc and
  its rate floor, a 0-10 V input, and freight to Provo. Ask Shandong Titanium Nickel whether the Monel 400 is gas
  atomized, and in what size cut.
- **For EHS:** Al-50Cu and Mn-bearing powder are combustible metal dust (NFPA 484), and Monel is a Ni powder.
  Five open hoppers means more loading in the glovebox.
- **For the other children:**
  - CAD: room for one disc feeder and four small feeders within about 1.5 m of the head, with no sagging hose
    (US 4540120).
  - Controls: four USB or serial stepper controllers and four load-cell channels.
  - Atmosphere: five carrier flows of 1-3 L/min each join the chamber's argon budget (estimate; `transport.py`
    will size it).
  - Build plan: the four lab-built feeders come off the first wall's critical path.

## 8. Done / not done

- Done:
  - live reads of the fast track's five powder rows (Alibaba blocked; Made-in-China, Greenstone, SparkFun,
    Adafruit, Pololu and Alicat read);
  - Western feeders: Powder Motion Labs, Oerlikon Metco, GTV, and used Metco units;
  - the five feedstocks;
  - the coverage model, options.csv, feedstocks.csv, reads.csv and pick.json;
  - `front.py`, `out/front.csv`, `out/front.png` (`python3 front.py`, under a second).
- Not done:
  - the heel model, the transport-delay model and the powder cost per pad at the twin's rate (extensions; resume by
    writing `heel.py`, `transport.py` here and reading `custom-ded/compare/twin.py`).

## 9. Reads

51 live reads (see `reads.csv`): Made-in-China by plain curl (12 pages), the lab Pi (4: AliExpress, the Oerlikon
download center, Surplus Record, Alibaba), WebFetch (6), store JSON and HTML by curl, and 4 web searches. Blocked:
Alibaba (CAPTCHA through the Pi, not retried), Surplus Record from the runner (Cloudflare; it loaded through the
Pi), and eBay (403, known; not tried). Oerlikon, GTV, Greenstone and Powder Motion Labs publish no prices.
