# Laser, optics and process at 120 V and 300 W (issue 390)

One area of the desktop LPBF Pareto study (PR 294's objectives: safe operation first, then a real part, then time to
first print, then price). Every option is a row in [`options.csv`](options.csv), in the shared format. `area =
laser_optics` holds the lasers, collimators, heads, lenses and cards. `area = process` holds each plate × laser
route × alloy. Costs in the tables are rounded to the nearest $500, with the exact figures in the CSV; the text
quotes some list prices exactly. Numbers come from
a data sheet, a listing read on 2026-12-11 or 12, or a simulation file linked beside them. Anything else is marked
**estimate**.

## In short

- **Laser:** the YLR-300-AC runs on 120 V (8.8 A at full output, 10.4 A on its nameplate), but CB 154 has no free
  120 V circuit: the machine needs two 120 V 20 A circuits (1PA-12 if the MX120 isn't coming, plus a new one, or two
  new ones), or the controls run's plan C at 208 V. A new unit takes about 11–15 weeks (estimate). The used one from
  Seoul (≈ $4,500 delivered, 1–4 weeks, sold as is) is the only 300 W single-mode laser seen that meets the 6-week
  threshold, but one of its photos shows a "Fiber Interlock" error on its display: ask the seller what caused it
  before buying. If it can't be cleared, nothing else seen at 300 W meets the threshold: the fallbacks are a used
  200 W unit, about as fast to the first coupons, or a new YLR-300-AC at 11–15 weeks, past the threshold.
- **Head, lens and card:** the fast track's used hurrySCAN 25 + LINOS f = 254.4 + RTC4 (≈ $2,500, still listed)
  stays. The optics as drawn pass 0.87, so the in-focus set needs 99 % of the 300 W laser and the recommended
  defocused set all of it; Edmund's NIR II slide raises the transmission to 0.91.
- **What to buy:** the Seoul laser with the used head, lens and card comes to ≈ $7,000 expected ($6,500–8,000 from
  low to high, the high with risk allowances), the laser the longest at 1–4 weeks; the NIR II slides add ≈ $1,500
  and, at the high end, two more weeks ([`out/purchase.md`](out/purchase.md), with what to ask and check before
  ordering). The cooling run's recirculator (≈ $500) and the circuits are extra. On plan C, which the optimizer
  uses, the recirculator joins the PC and monitor on the counter circuit 1PA-20, a GFCI circuit whose trip stops
  the build; beside the laser on 1PA-12 it fits only with a label of 10.4 A or less, and the Seoul unit's 1,250 VA
  is 10.42 A (§8).
- **Process:** defocus about 4 mm to a 110 µm spot, with the focus above the powder: AlSi10Mg 14.0 cm³/h at
  King 13, inside the published dense sets, and 316L 9.0 (estimate). A larger spot buys little, because the
  head's speed and then the laser's power cap the rate.
- **Build time:** the plate's dwell sets it: three sub-size E8 bars 5.5 h at the recommended set (11.1 h if the
  plate absorbs 60 % of the laser energy), the Ø40's density cubes 1.4 h. A used 200 W laser is about as fast to
  the first coupons, with a narrower window.
- **Safety:** back reflection passes on every plate if the plates' offset from the lens axis stays along galvo 2
  (k = 0.60; measure it with the guide laser) and IPG's 5 mm beam reaches the head collimated (check the lens in the
  hurrySCAN's input turret). The safety gate's stalled-beam check passes every optic here with the baseline's or the
  cube's aluminum beam catch. Since gate 1.13 (11:25Z) it fails every optic here with the LSI hardwall's rated panels
  at 0.3 m (FT-1's optics pass there only with a rating for a 2.6 mm or wider beam), and f = 420 and the 2.5 mm
  collimator fail the bought Class 1 enclosure's panels too. Four chamber options' stainless catches fail it at
  300 W with any optics.
- **One option worth weighing:** an air-cooled intelliSCAN III 20 (rated 1 kW, ≈ $1,500, listed new and open box)
  takes the water off the head and is 10–11 % faster in the model, at the cost of a 30/48 V supply, a new mount
  (its Y mirror within 24 mm of the lens's first surface, for the back-reflection margin, and IPG's collimator in
  place of the EOS 1:1.6 beam expander its photos show on its input) and the right interface build.

## The answer

1. **The YLR-300-AC runs on 120 V, but CB 154 has no free 120 V circuit for it.**
   - **What it needs (confirmed):** IPG's [YLR data
     sheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf) (rev.
     2/26) gives the 200 and 300 W air-cooled units single-phase 100–240 VAC. At about 1,000 W input
     ([GoPhotonics](https://www.gophotonics.com/products/lasers/ipg-photonics/29-152-ylr-300-ac)) it draws **8.8 A at
     120 V** (PF 0.95). Its nameplate (a used unit's label, made in March 2020, in the Seoul listing's photos) reads
     100–120/200–240 VAC, 1-phase, 1,250 VA max (it gives no amps): **10.4 A at 120 V**, which is what an electrician
     sizes the circuit for. Either way it fits one NEMA 5-20 circuit at 16 A continuous. That answers the controls
     run's "read the laser's label first": 10.4 A is under the 11.5 A above which it moves the PC and monitor off the
     laser's circuit, so they can share it (14.9 A with its 3.0 A PC and 1.5 A monitor) when there is no recirculator
     (§8).
   - **The unit (same data sheet):** 300 W CW at 1070 nm, single-mode M² < 1.1, a 5 mm affixed collimator (2.5 and
     7.5 mm options), air-cooled, 448 × 500 × 177 mm and under 30 kg. It takes analog, RS-232 or Ethernet control
     and modulates to 50 kHz. IPG publishes no lead time or price (answer 2; [LO-LAS-01](options.csv)).
   - **Where it would go (refuted):** the assumption that it can use an existing circuit is wrong. All six 120 V
     NEMA 5-20 circuits in R4939's sheet are assigned ([`cb154-facility.md`](../../fast-track/day0/cb154-facility.md)).
     1PA-12 is the MX120's, and the rest serve the particle sizer, tensile tester, glovebox, explosion-proof
     vacuum and dehumidifier. 1PA-20 is the counter's GFCI.
   - **What it takes:** sharing an instrument's circuit leaves that instrument about 7 A, and the counter GFCI risks
     nuisance trips. The rest of FT-1 (circuit B: 12.9 A by nameplate with the controls run's right-sized supplies,
     15.2 A with its DIN-rail set) also needs its own 20 A circuit
     ([`2026-12-11-120v-lasers.md`](../../fast-track/sourcing/2026-12-11-120v-lasers.md)). So the machine needs
     **two 120 V 20 A circuits**: 1PA-12 if the MX120 isn't coming, plus one new circuit, or two new ones. That is
     a question for Facilities, citing R4939 (questions below).
   - **Or 208 V, with no new circuit:** the YLR-300-AC's 100–240 V input also takes 208 V. The controls run's plan C
     (`EL-CIRC-C` in `desktop-lpbf/pareto/controls/options.csv` on `claude/pareto-controls-20261212`) puts it on
     1PA-3,5 at 208 V with that receptacle changed to a NEMA 6-20R, the cabinet on 1PA-12, and the PC and monitor on
     the counter circuit 1PA-20. It needs 1PA-3,5 and 1PA-12 to be free (1PA-3,5 was planned for the atomizer's heat
     exchanger) and 4.5 A free on 1PA-20. The optimizer uses plan C on every front point.
   - **The MX120 option:** its maker asks for 35 A, but the sheet shows a NEMA 5-20. If 1PA-12 were built to
     35 A, it could carry the laser and the rest of FT-1 together, but only just: counted by nameplate, as the
     controls run counts them, the laser (10.4 A) and its right-sized cabinet with the PC and monitor (17.4 A) make
     27.8 A of the 28 A continuous limit (26.2 A at the laser's full-output 8.8 A), and the cabinet as drawn
     (24.6 A) puts it over. That would need a different receptacle and branch protection for each cord, which is
     Facilities' call.
2. **A new IPG misses the time goal; a used one meets it.** IPG doesn't publish a lead time. Its 500 W
   single-mode budgetary quote was 10–12 weeks ARO, so a new YLR-300-AC is about **11–15 weeks** from order to BYU.
   That is past the 6-week threshold. Its price, about **$16,000** (an estimate scaled from that quote), is nearly
   half the $35,000 budget. The used 120 V units seen today arrive in 1–4 weeks:

   | Row | Laser | Power, beam | 120 V draw | Cost, expected | Lead days | Read |
   |---|---|---|---:|---:|---|---|
   | [LO-LAS-02](options.csv) | IPG YLR-300-AC, used, from Seoul (eBay listing seen in Google results) | 300 W, M² < 1.1, 5 mm | 8.8 A (label: 10.4 A) | ≈ $4,500 | 7–28 | 06:54Z, Google result; eBay blocks reads. [PicClick's eBay mirror](https://picclick.com/IPG-used-YLR-300-AC-Ytterbium-Single-mode-CW-Lasers-300W-205227463478.html) at 08:40Z (rig), again at 09:44, 10:34 and 11:55Z: still up, 1 left, 0 sold, listed 696 days, as-is |
   | [LO-LAS-03](options.csv) | IPG YLR-200-AC-Y11, used, US seller (Google results) | 200 W, M² < 1.1, 5 mm | 6.1 A | ≈ $3,000 | 5–14 | 06:56Z, Google result. **Not on PicClick's eBay mirror at 08:40Z: may have ended.** The next complete YLR-200-AC seen is $5,999, "new – open box" (PA); a Rofin-branded one without its head is $4,960, and a "YLR-200 Laser System" of unstated variant $3,200 |
   | [LO-LAS-09](options.csv) | Raycus RFL-C330-LM, new old stock (Laser Resale 7955) | 350 W, 1080 nm, water-cooled, 48 V DC; mode not stated | 13.7 A | ≈ $4,000 with freight and a supply | 7–21 | [06:55Z, live](https://www.laserresale.com/?fa=app.view&it=7955) |
   | [LO-LAS-01](options.csv) | IPG YLR-300-AC, new | 300 W, M² < 1.1, 5 mm | 8.8 A | ≈ $16,000 (estimate) | 77–105 | [data sheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf) |
   | [LO-LAS-05](options.csv) | SPI redPOWER QUBE AC 300 / TRUMPF TruFiber 300 P compact, new | 300 W, 1080 nm, M² 1.1 | 5–12 A (sheet) | ≈ $19,000 (estimate) | 63–133 | [data sheet](https://lasphotonics.com/wp-content/uploads/2019/06/redPOWER_QUBE-AC-Datasheet.pdf); no used unit found |
   | [LO-LAS-06/07](options.csv) | IPG YLM-300 or YLM-400 module + 48 V supply | 300 / 400 W, M² < 1.05 | 8.6 / 11.4 A | ≈ $14,000 / $16,500 (estimate) | 77–141 | [2012 data sheet](http://download.rockweld.cz/IPG-Laser/PROSPEKT/YLM_Series_SM_IPG.pdf); no listing or price found |
   | [LO-LAS-08](options.csv) | JPT CW-300 single-mode + 48 V supply | 300 W, 1080 nm | 11.4 A | ≈ $8,000 (estimate) | 21–70 | [distributor's page](https://jpt.astron-japan.co.jp/products/cw/2410-CW05_CW-200W_300W_500W.html), re-read through the rig 08:59Z; no price |

   The used Seoul unit is the only 300 W single-mode option seen today that meets the 6-week threshold. eBay refuses
   this runner, but PicClick's mirror of the listing (read through the lab rig at 08:40Z, and unchanged at 09:44,
   10:34 and 11:55Z) shows it still up: 1 left, 0 sold, 7 watchers, listed for 696 days, sold as is ("power-on tested
   but not functionally tested" in an ebay.de snippet). Ask the seller about hours, the collimator and the interlock
   before buying: the first photo shows the delivery fiber (a yellow armored cable from OPTICAL OUTPUT) coiled at the
   rear, but not its end, where the collimator is. **It has no plug:** the listing's first photo (PicClick's copy,
   downloaded 10:41Z) shows the mains coming in through a terminal cover marked L1, ⏚, L2 on a cord whose end is bare
   (brown, blue, green-yellow), as if it was wired into the machine it came from, and no IEC inlet. So an electrician
   fits a plug (a NEMA 5-20P for a 120 V 20 A receptacle, or a 6-20P for plan C's 208 V); a bought 5-20P to C19 cord,
   the alternative the controls run names for its cabinet (in `EL-CORD-12AWG`'s notes), wouldn't fit it. Its other
   photos show the rating label (made in March 2020, 1,250 VA max), fuses F1 and F2 T 15 A 250 V by the AC line
   input, the INTERFACE, REMOTE E-STOP and ETHERNET connectors, and, in one photo, **the front display reading
   "Error: Fiber Interlock"**. Ask the seller what caused it before buying: an open fiber interlock can mean a
   damaged or unplugged delivery fiber, and the unit is sold as is.

   CAE lists a 2007 YLR-300-SM with the price on request and the voltage not stated. The Raycus module also
   arrives in time, but its mode isn't stated and it needs a chiller. Laser Resale listed no YLR-300 or YLR-200
   today (06:55Z), and no used QUBE AC 300 was found.

   A second search (07:47–07:58Z: Laser Resale's 26 fiber lasers, Surplus Record's 17 IPG listings, CAE, eBay
   snippets, GoPhotonics) found **no price for a YLM or a QUBE AC 300, new or used**. GoPhotonics sends both YLMs to
   IPG for a quote, TRUMPF lists the TruFiber 30x P compact with no price, and one optics marketplace shows the 300 P
   compact as "no longer available". PicClick's mirror of eBay (through the lab rig, 08:52–08:53Z) shows none either:
   no YLM-300/400, QUBE AC 300, TruFiber 300 or JPT CW-300, only small YLM modules, QCW units, a used YLM-200-AC at
   $4,200 and a 1 kW SPI (the searches are in LO-LAS-05 to -08's notes). A 2009 TruFiber 300 showed at GBP 4,950 on
   eBay UK in a snippet, input voltage unknown. A second used YLR-300-AC, "tested", showed at $7,500 in a snippet at
   07:55Z, but PicClick no longer lists it. PicClick's searches for "YLR-300", "YLR-200-AC" and "IPG 300W single mode
   fiber laser" again at 10:10Z (through the rig) show no other single-mode 300 W unit: only the Seoul one, the two
   200 W units in LO-LAS-03's notes ($4,960 without its head, $5,999), multimode water-cooled YLR-300-MM-WC units
   ($5,519–5,572) that can't make the small spot, QCW units and spare boards, besides 400 W, kW-class, pulsed and
   green lasers.

   For the 208 V route, **the fast track's L1 seller has two more YLR-400-SM-EOS at $1,299.99**, $800 under L1's
   $2,099.99 (OCO Industrial M6861, "Used – Good Condition", 2 in stock, 30-day guarantee; read
   live through the lab rig at 08:33Z, [LO-LAS-11](options.csv)). Aucto and Surplus Record show the same price,
   probably for the same units. L1 itself (M6860, [LO-LAS-10](options.csv)) is still listed, 1 in stock, at a new
   address; parts.csv's link now returns 404. M6861's listing says water-cooled, and L1 is the same model, so both
   bring back the chiller and its circuit.
3. **At 300 W the laser has almost no headroom, because the optics as drawn lose 13 %.**
   - **The loss:** mirrors × LINOS lens × NIR II window × **uncoated** cover slide = **0.87**
     ([`process_pareto.py`](process_pareto.py) `T_STACK`; [ft1t3-optics.md
     §4.1](../../fast-track/process/out/ft1t3-optics.md)). So 300 W at the laser is **261 W at the powder**.
   - **AlSi10Mg:** the fastest set with margins is **258 W, 1.25 m/s, 101 µm hatch, 30 µm layers**: 68 J/mm³,
     **13.7 cm³/h**. It needs **297 W at the laser (99 % of rating)**.
   - **316L (estimate):** the set is limited by laser power: 261 W, 1.20 m/s, 67 µm hatch, 8.6 cm³/h. It would be
     9.7 cm³/h with no loss. Its 109 J/mm³ is above the 60–100 J/mm³ the literature uses (Edison's review).
     A 152 µm spot (0.95 m/s, 91 µm hatch) brings it to 101 J/mm³ at 9.3 cm³/h.
   - **The fix: a coated cover slide.** No catalog part fits the drawn Ø101.6 × 1.0 mm holder with a 1064 nm
     V-coat, so there are two routes (Edmund read live through the lab rig at 07:25Z):
     - **Edmund 29-621** ([LO-WIN-01](options.csv)): a Ø100 × 2 mm NIR II slide, ≤ 1 % a face, $755 each. It needs
       the holder's pocket re-cut, and it brings the transmission to **0.913**. The AlSi10Mg set then uses 94 % of
       the laser, and 316L reaches 9.1 cm³/h.
     - **A custom V-coated Ø101.6 × 1 slide** ([LO-WIN-03](options.csv), estimate 3–8 weeks): **0.927**, 93 % load.
       Pairing 29-621 with Edmund's YAG-BBAR Ø100 × 5 window **29-608** ($920, 5 in stock,
       [LO-WIN-02](options.csv)) gives the same 0.927.

     Slides are consumables, so a $755 slide's life under soot matters. The uncoated ones are $38–122.
4. **Where 300 W stops working, and what a larger spot buys**
   ([`rate-vs-spot-300w.png`](plots/rate-vs-spot-300w.png), [`window-300w-76um.png`](plots/window-300w-76um.png)):
   - **What closes the AlSi10Mg window:**
     - a smaller spot: IPG's 7.5 mm collimator (51 µm) or an f = 160 lens (48 µm);
     - 60 µm layers at spots under 95 µm.

     316L keeps a thin window with the smaller spots, at 2–3 cm³/h.
   - **Beyond a 240 µm spot** the laser runs out of power, the speed has to drop, and the rate falls below the
     in-focus rate.
   - **Defocusing to 100–190 µm** raises AlSi10Mg only from 13.7 to **13.9–14.5 cm³/h** (+2 to +6 %), and 316L from
     8.6 to 9.0–9.3. From 85 to 240 µm the head's 1.25 m/s binds along with the laser's power, so a faster head or a
     longer lens helps more: **f = 330 gives 15.7 cm³/h** (99 µm, 1.65 m/s), and an intelliSCAN III 20 (1.0 m/s at f
     = 160, against the hurrySCAN 25's 0.8) gives **15.2 in focus and 15.4 at 110 µm** on the same lens
     ([`out/head_speed.md`](out/head_speed.md)). 316L is held by the laser's power, so the faster head doesn't help
     it.
   - **The larger spot still matters for density.** At the 76 µm set the model's pool is 178 µm wide and 84 µm
     deep (depth/width 0.47, King 22.5 of 30). That is the edge of transition mode. Edison's review independently
     says the margin against keyhole porosity is narrow there. Its one recommended change is to **defocus to
     100–120 µm**. In the model that costs no rate: at 110 µm (4.0 mm of defocus) the set is 261 W, 1.25 m/s,
     104 µm hatch, 14.0 cm³/h, and **King's number falls from 22.5 to 13.1**, far from keyhole at 30. So the first
     build should run with the focus 3.5–4.5 mm off the plate. That needs no part, only a different focus setting.
     That set needs the laser's full 300 W (the in-focus one 297 W, 99 %). The controls run's `ftctl` (its README at
     `3cf27e23`) checks a program against the lower of the rating and the output measured at 100 %, so if the used
     unit measures under 300 W it refuses the set: run cube C's 90 % set instead (270 W at the laser, the same spot,
     King 11.8, 12.7 cm³/h). A unit that measures under 270 W needs the sets recomputed at its measured power
     (`process_pareto.py`).
     **Put the focus above the powder** (the plate farther from the lens), not below it. The spot is the same
     either way, but a stalled beam then reaches the deck and the box floor, 52.7 mm down, wider: at 0.86 times
     the irradiance the safety run's burn-through screening assumed (`nhz-300w.md`, focus on the powder), where
     a focus 4 mm below the powder would give 1.17 times.
     [`out/first_build.md`](out/first_build.md) lays out a five-cube ladder for the Ø40 plate: in focus,
     110 µm at full and 90 % power, 150 µm, and a low-King in-focus reference. Measuring their density settles
     the spot before any bars are built.
   - **A model check points the same way** ([`out/first_build.md`](out/first_build.md)). On this model's scales,
     the published dense AlSi10Mg sets at 175–250 W that Edison compiled (Zavala-Arredondo et al.,
     [doi:10.1016/j.matdes.2019.108018](https://doi.org/10.1016/j.matdes.2019.108018)) sit at **King 6–15**. The
     in-focus set's 22.5 is above them, and the 110 µm set's 13.1 is inside them.
   - **A 400 W laser** (YLM-400 + 48 V, 11.4 A) helps only with a larger spot: 18–20 cm³/h at 30 µm layers with the
     2.5 mm collimator or f = 330 (23 with f = 330 at 40 µm layers). At the 76 µm spot it is no faster than 300 W,
     because King's margin and the head's speed set the limit.
5. **The plate's dwell, not the laser, sets the build time to the first coupons**
   ([`build-time-by-plate-300w.png`](plots/build-time-by-plate-300w.png), [`out/thermal_300w.md`](out/thermal_300w.md)).
   The dwell is the pause each layer needs to hold the plate within 10 K, with 30–60 % of the laser energy
   absorbed by the plate. AlSi10Mg at the in-focus 300 W set (the recommended defocused set is about 1.4 % faster with
   the dwell: three bars 5.5 / 11.1 h):

   | Plate (first coupons) | Plate limit, +10 K | No dwell (drift at 30 / 60 %) | With dwell, 30 / 60 % | With the block 20 K cooler, 30 / 60 % |
   |---|---:|---:|---:|---:|
   | Ø25: two 8 mm cubes, 10 mm tall | 8.1 W (FE, this run) | 0.4 h (+35 / +82 K) | 0.9 / 1.9 h | 0.5 / 0.9 h |
   | Ø40: five density cubes, 10 mm tall | 14.5 W (configurations FE) | 0.6 h (+41 / +108 K) | 1.4 / 2.9 h | 0.8 / 1.6 h |
   | One sub-size E8 bar, 11 mm tall, on the 112 × 51 plate | 43.1 W (FE, this run) | 1.7 h (+13 / +39 K) | 2.0 / 3.9 h | 1.7 / 2.2 h |
   | One sub-size E8 bar on its own 112 × 22 mm plate (the bed run's B1) | 30.4 W (bed run's scaling, estimate) | 1.7 h (+16 / +32 K, linear) | 2.8 / 5.6 h | 1.7 / 3.0 h |
   | Three sub-size E8 bars, 112 × 51 plate | 45.5 W (configurations FE) | 4.0 h (+19 / +63 K) | 5.6 / 11.2 h | 4.0 / 6.2 h |

   A bar on its own narrow plate takes 40 % longer than the same bar on the wide plate, because the smaller plate
   sheds less heat. The bed run scales that plate's limit by area and perimeter from the two FE beds; the same
   scaling gives the Ø25 8.1 W, which this run's FE matches. 316L: Ø40 2.3 / 4.6 h, three bars 8.9 / 17.9 h, one
   bar 3.1 / 6.3 h (4.5 / 8.9 h on its own plate). The 200 W laser builds the three bars in
   5.7 h with the dwell, about the same as 300 W (5.6 h), because the plate takes the same heat per layer either
   way. **A used 200 W laser is about as fast to the first coupons** as a 300 W one: within 2 % on every plate,
   except one bar on the wide plate at 30 % absorbed, where the 200 W needs no dwell and takes 2.3 h against 2.0 h.
   The 300 W buys a wider window (123 W against 75 W wide for AlSi10Mg) and 316L at 8.6 cm³/h against 5.6.
6. **Thermal at 300 W: the optics are fine while the slide is clean**
   ([`out/thermal_300w.md`](out/thermal_300w.md), from the configurations run's
   [`window_lens.json`](../../fast-track/analysis/out/configurations/thermal/window_lens.json)).
   - **Focus shift:** a clean window and slide move the focus by **0.03–0.08 mm** while a layer scans, and by at
     most **0.40 mm** at the 0.1 %-a-face bound. That is about 0.1 (0.103) of the 3.9 mm Rayleigh range.
   - **A sooted slide is the risk.** At 2 % absorption it moves the focus 1.5 mm on the three-bar bed and 2.8 mm
     in the Ø40 box (0.4–0.7 z_R): replace slides on a schedule.
   - **Ghosts:** an uncoated slide sends back **10 W a face** at 300 W, focusing in the beam tube at about
     440 kW/cm². A V-coated one sends 0.75 W.
   - **Heat into the box:** the light the bed doesn't absorb, averaged over a no-dwell layer, is 44 W (Ø25), 81 W
     (Ø40), 115 W (one bar) and 148 W (three bars). The heaters add 52–56 W. The laser's own waste heat, about
     **700 W, goes into the room** through its fans, not into the box.
7. **Back reflection: every plate passes with the lens axis 30 mm off the plate's center, but the Ø40 only
   barely.** A specular return puts over 1 µW into the core only from within **9.5 mm of the lens axis** (5 mm
   beam, 300 W, telecentricity k ≥ 0.58; [`process/optics.py`](../../fast-track/process/optics.py)
   `cats_eye`). The nearest scanned points are 10 mm (Ø40), 16 mm (bars) and 17.5 mm (Ø25), so the Ø40 clears it
   by 0.5 mm.
   - **Lens and beam choices:** the 7.5 mm collimator option fails (14.2 mm line, 18 mW at the Ø40's nearest
     point). An f = 160 lens fails (16.6 mm line). The 2.5 mm option and longer lenses pass back reflection with
     room to spare (the gate's panel check is next).
   - **The stalled beam under the safety gate (LAS-13) depends on the optics too, and gate 1.13 tightened it.**
     A longer lens or a smaller beam makes a narrower cone, which spreads more slowly past its focus, so a beam
     stalled by a fault is more intense 0.3 m on. Gates 1.8 to 1.12 compared a panel's 100 s rating with the beam's
     peak irradiance. 1.13 (the safety run's `4aef4e99`, 11:25Z; 1.14 and 1.15 keep it) multiplies it by EN 12254's
     beam-size factor: ratings are tested with a 1 mm beam, and a wider beam is harder on a panel. At 300 W and 0.3 m,
     f = 254.4 counts as 12,600 W/cm² (2,200 at its peak), f = 330 15,500, f = 420 18,600 and the 2.5 mm collimator
     21,600 (`options_data.panel_rating_w_cm2`, which gives the gate's `rating_irradiance_w_cm2` to the watt on every
     row).
     - **The safety run's LSI hardwall panels (4,000 W/cm² for 100 s, tested with a 1 mm beam) now fail every optic
       here at 0.3 m.** FT-1's f = 254.4 and 5 mm beam passes there only with a rating for a 2.6 mm or wider beam
       (f = 330: 3.1 mm), or from 1.17 m past the focus; f = 420, the f = 352 kit lens (LO-KIT-01) and the 2.5 mm
       collimator fail at 0.3 m whatever the test beam. The safety run's day-0 requests (written, not sent) ask LSI
       for the wider-beam rating.
     - **The bought Class 1 enclosure's panels (`SAF-ENC-CLASS1-BOUGHT`, 17,000 W/cm²) pass f = 254.4 and f = 330
       (by 9 %) but fail f = 420 and the 2.5 mm collimator** (so the `R300c` and `R300c40` routes). With them, a
       5 mm beam passes both this and back reflection at the Ø40 on a lens of about f = 238–374 mm, and a 2.5 mm
       beam on about f = 147–187 mm (no row pairs those two); the 7.5 mm beam fails one or the other on any lens
       (back reflection below about f = 611 mm, the panels above about 561 mm; k from `options_data.k_for`). Under 1.8
       to 1.12 the LSI panels set those upper bounds, at f ≈ 343 and 172 mm.
   - **A thick-metal beam catch is screened on the power and the plate alone** (`guard_screen`), so with one that
     holds 300 W every optic here passes: the baseline's 6.35 mm aluminum (and the chamber options that keep it),
     the cube's 12.7 mm aluminum (CH-07) and CH-09's 6 mm stainless. **The 4.8 mm stainless of CH-08 and CH-10 and
     the 3 mm stainless of CH-12 and CH-15 fail LAS-13 at 300 W with any optics** (4.8 mm holds to 249 W and 3 mm to
     141 W; the safety run's `out/sibling-chamber-gate.json`, now at 1.15). CH-09's 6 mm holds to 328 W, so it fails the
     400 W laser. The chamber run's new portal options, CH-16 and CH-18, keep the re-sized beam catch and pass.
   - **The rows carry their optics for the gate.** A design merged onto `gate.baseline()`, as the optimizer's
     `gatelink` does, keeps FT-1's 254 mm and 5 mm unless it restates them (since 1.8 a design that states no optics
     fails LAS-00). So the PR rows carry `focal_length_mm` (the sheet's EFL, 331.4 mm, for the f = 330 lens; the f =
     420 lens row, LO-LENS-04, uses its 420.5), `beam_diameter_mm`, `m2` and `wavelength_nm`, with the gate's panel
     numbers (`panel_peak_W_cm2_0p3m`; 1.13's `gate113_panel_W_cm2_0p3m`, and its verdicts on both rated
     enclosures).
   - **k now rests on LINOS's own figure, not an assumed principal plane.** The fast track's lens sheet gives no
     telecentricity, but its 980 nm twin does: the 4401-526 has the same housing, the first six of its seven
     focused back-reflex positions within 0.7 mm of the 288's (the seventh, far behind the lens, 6.8 mm off), and a
     9.8° maximum telecentric error. Read at the field corner, with the head's mirrors where
     the fast track's CAD draws them from SCANLAB's drawings, that gives **k = 0.60 along galvo 2**, the axis every
     plate's nearest point lies on. The fast track's 0.58 holds, and the Ø40 clears the 1 µW line by 0.8 mm
     ([`out/telecentricity.md`](out/telecentricity.md), [`telecentricity.py`](telecentricity.py),
     [`back-reflection-300w.png`](plots/back-reflection-300w.png)). Read at the
     field edge, k would be 0.81, but the corner reading is the likelier one: Jenoptik's JENar 255, whose
     telecentricity Edmund gives at the field corner, has the same k at its pupil (0.55) as LINOS's lenses on that
     reading (0.51–0.54).
   - **Keep the plates' offset from the lens axis along galvo 2.** Galvo 1's mirror sits 29.9 mm farther from the
     lens (SCANLAB's beam displacement), so along it k drops to 0.48 and the 1 µW line moves out to 11.4 mm, past
     the Ø40's near edge (about 80 µW there). Turning the head or the plate layout by 90° would do that.
   - **Keep the second mirror within 31.5 mm of the lens's first surface.** It is drawn 18.6 mm before it. Below
     k = 0.55 the Ø40 fails, which on the corner reading is where a thicker adapter ring or spacer would take it.
     Within 23.9 mm k stays at 0.58 or more, which keeps the rows' 0.5 mm margin at the Ø40.
   - **Measure k on the real head before the first full-power layer.** Lock out the main laser, put a flat mirror
     on the build plane, and point the guide laser 3, 5 and 8 mm from the lens axis along each galvo. On a card
     with a hole for the outgoing beam, between the collimator and the head, the return lands 2kr from it
     (3.6–9.6 mm at k = 0.60). Ask LINOS where its telecentric error is taken.
   - **Literature:** Edison found a direct precedent, a 300 W single-mode, 5 mm beam laser welding aluminum with an
     isolator fitted to its collimator (Tu and Paleocrassas, [doi:10.5772/9857](https://doi.org/10.5772/9857)).
   - **One catalog isolator is rated for 300 W and takes these lasers' random polarization, and it has no
     price.** The YLR, the YLM and the QUBE are randomly polarized (IPG's and SPI's sheets), so a
     polarization-dependent isolator would send about half the beam, 150 W, out of its side port. CASTECH's
     polarization-independent type ([LO-ISO-02](options.csv), catalog read live at 07:51Z) has an 8 mm
     aperture, is rated 1,000 W, passes > 93 % and has a water-cooled housing. Its price and lead are estimates
     (≈ $6,000, 4–12 weeks), and it is specified at 1064 nm, so ask for its isolation at 1070.
   - **The others fail.** Coherent's PAVOS Ultra (400 W, [LO-ISO-03](options.csv)) needs linearly polarized
     input. Thorlabs' IO-10-1064-VHP ([LO-ISO-04](options.csv), read live through the lab rig: $6,090, not in
     stock, lead time only through an inquiry form) is rated 200 W, and Newport's 5 mm ISO-FRDY-05-1064-N
     ([LO-ISO-01](options.csv), read live: $1,580, in stock) 50 W. 500 W fiber-input isolators exist, but they
     would be spliced into the laser's fiber.
   - **An isolator costs power.** With CASTECH's the optics pass 0.81 as drawn: AlSi10Mg drops from 13.7 to
     12.9 cm³/h (13.1 defocused), now limited by laser power, and the NIR II slide brings it back to 13.5 (13.7).
     316L drops to 8.0 (8.3). Ask IPG for a collimator-mounted isolator first (Edison's precedent).
8. **Scan head, lens and card:** the used set the fast track chose, a hurrySCAN 25 + LINOS f = 254.4 + RTC4 PCIe
   ([LO-HEAD-01, LO-LENS-01, LO-CARD-01](options.csv)), costs about **$2,500** and arrives in 1–2 weeks. The
   market survey (27 more rows, [below](#scan-heads-lenses-and-cards)) found nothing better for the money, and
   one head as good: the air-cooled intelliSCAN III 20 (LO-HEAD-08, below).
   - **The head, lens and card are still listed.** eBay refuses this runner, and a Google search for the head's and
     card's item numbers found no match at 07:32Z, but PicClick's mirror of the three listings, read through the rig
     at 08:43Z and again at 10:34 and 11:55Z, shows each still up with 1 left: the head at $1,286.29 (0 sold, 30-day
     returns), the lens at $539.99, and the card now at **$340** (was $400). Check each on eBay when ordering. The
     backup head is solid too: a second used hurrySCAN 25 in the US (LO-HEAD-02, $1,200, 1 in stock, free shipping and
     30-day returns, read live at 08:23Z), and PicClick shows 15 hurrySCAN 25 listings at $1,075–1,910 and RTC4 PCIe
     cards from $340, so neither part is scarce. The backup cards are the RTC4 from Shenzhen or a used RTC5 (LO-CARD-02,
     -04); the controls run also lists a used RTC4 on eBay.de (its `CTL-SCAN-RTC4-DE`, ≈ $500).
   - **Install the RTC4 driver on the PC before the card arrives.** The controls run read SCANLAB's current RTC4
     package (2023-11-02): drivers for Windows 10, 8 and 7, not 11, which every new PC runs. Its README has the
     fallbacks.
   - **Field:** about 132 × 157 mm with this lens, not the 157 × 157 the lens alone allows. Galvo 1's ±0.26 rad
     reaches ±66 mm at f = 254.4, and the lens stops galvo 2 at ±78.5 mm. The plates need at most 0.204 rad on
     galvo 1 (14 mm to spare) and 0.240 rad on galvo 2, both for the T3 blanks, per
     [`ft1t3-optics.md`](../../fast-track/process/out/ft1t3-optics.md) and the
     [fast-track process README](../../fast-track/process/README.md). SCANLAB's own typical field for this head
     is an 80 × 130 mm ellipse at f = 163, limited by vignetting at that objective for a full 25 mm beam. Scaled
     to f = 254.4, the T3 plate's far corner (0.204 and 0.240 rad together) sits 2.6 % outside that ellipse in
     angle. A 5 mm beam vignettes far less, but trace that corner with the guide laser before the first T3 build.
   - **Cooling:** an air-cooled laser removes the laser's chiller, and with it the chiller's second loop, which the
     fast track ran to the head's water push-ins (`parts.csv` L10p1, "two loops (laser and optics)"; flow switch
     L11). The hurrySCAN 25 has water for its aperture, electronics and galvos and clean air for its mirrors as
     standard: 5 L/min and 20 L/min
     ([SCANLAB data sheet, 12/2014](https://photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf)).
     But SCANLAB gives its drift figures "without water cooling" at constant load, so it can run dry; the water
     holds it steady under varying load. Dry, its offset drift is 15 µrad/K, 3.8 µm per kelvin at f = 254.4, which
     is small next to a 100 µm hatch. So the laser's chiller can go, but not all the water: the calorimetric beam
     dump (`parts.csv` L9, 1 kW, water-cooled) takes 400–500 W at about 2 L/min during power checks. The cooling
     run ([#411](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/411), PR #417,
     `fast-track/cooling/README.md` §4) recommends a CW-5000DI recirculator (about $500, 3–5 days) for the head and
     the dump with the air-cooled YLR-300-AC. The cooling run counts no new circuit for it, only a receptacle with
     6 A to spare (it draws up to 5.6 A at 110 V; inrush 10–15 A). With the PC and monitor on the laser's circuit,
     neither of FT-1's two circuits has that: the laser's has 2.7 A to spare (1.1 A by the laser's nameplate), and
     the cabinet's 3.1 A (right-sized, by nameplate). The controls run's `EL-CIRC-BORROW-RECIRC` (11:35Z) moves the
     PC and monitor to the counter circuit 1PA-20 (4.5 A, or 11.5 A with FT-1V's 7 A pump) and puts the recirculator
     beside the laser on 1PA-12 (14.4 A), but only while the laser's label shows 10.4 A or less: the Seoul unit's
     1,250 VA is 10.42 A at 120 V, which makes 16.02 A, just over the 16 A line. Otherwise, and on plan C (which the
     optimizer uses), the recirculator joins the PC and monitor on 1PA-20 (10.1 A), and FT-1V's pump then needs a
     circuit of its own. 1PA-20 is a GFCI circuit, so with the recirculator there a trip stops the water, and the
     cooling string then stops the laser mid-build (safe, but the build is lost). Facilities decides (below). The
     mirror air needs a clean, filtered supply either way. Whether
     the hurrySCAN 25 needs water at 300 W CW is a question for SCANLAB (below).
   - **An air-cooled head is listed for about the same money: the intelliSCAN III 20** ([LO-HEAD-08](options.csv),
     ≈ $1,500, listed as "New – Open box" with a 30-day warranty by a top-rated US seller, 1080 nm coating;
     PicClick's eBay mirror at 08:48, 10:34 and 11:55Z). SCANLAB rates it **1,000 W at 1064 nm with air cooling** at 100
     % duty, water optional ([comparison page](https://www.scanlab.de/en/print-product/622), read 09:21Z), so with an
     air-cooled laser only the beam dump needs water, and only during power checks. Its 1.0 m/s marking speed at f =
     160 (0.8 for the hurrySCAN 25) raises the model's AlSi10Mg rate about 10 %, to 15.4 cm³/h at 110 µm (11 % in
     focus, to 15.2), and cuts the three bars from 5.5 to 5.0 h (30 % absorbed), because each layer then puts less
     heat into the plate ([`out/head_speed.md`](out/head_speed.md)). What it costs: a 30 or 48 V, 6 A supply instead
     of the fast track's ±15 V (SCANLAB's figure); the right build for the card (XY2-100 Enhanced for the RTC4,
     SL2-100 for an RTC5), which the listing doesn't settle (its description reads as generic model text: it names
     both builds, says the head "pairs directly with SCANLAB RTC5 or RTC6", and gives "± 15V DC (max 6A) or a 30V/48V
     DC rail"); and a new head mount in the CAD, which must hold the head's Y mirror within 23.9 mm of the lens's
     first surface for the rows' k 0.58 and the Ø40's 0.5 mm margin (the hurrySCAN 25 as drawn: 18.6; past 31.5 mm
     the Ø40 fails along galvo 2). SCANLAB's drawing gives the mirror spacing (25.25 mm, against 29.9) but not the
     mirror's height, so measure it on the head. With the Y mirror where the hurrySCAN 25's is, galvo 1's k rises
     from 0.48 to 0.50 ([`out/telecentricity.md`](out/telecentricity.md)). The listing's photos (read 10:46Z) show
     more than its text: the label reads "intelliSCAN III 20" and "λ 1080 nm" but not the build, a "test passed"
     sticker is dated 13.02.16 (13 February 2016), and **an EOS beam expander ("Strahlaufweitung 1:1.6") is bolted to
     its input**, so it most likely came from an EOS machine or its spares, and "open box" may not mean unused.
     **Take the expander off and mount IPG's collimator on the head.** With the expander fitted, the 5 mm beam
     becomes 8 mm, the spot in focus shrinks from 76 to 48 µm, and the 1 µW back-reflection line moves from 9.5 to
     15.2 mm, past the Ø40's nearest point (57 mW into the fiber's core there). The bars, T3 and Ø25 still pass, and
     the gate's panel figure falls (8,700 W/cm² under gate 1.13, against 12,600 with the 5 mm beam).
     The older intelliSCAN 20 is rated 2,000 W air-cooled
     ([LO-HEAD-04](options.csv), ≈ $2,500; that listing wasn't on PicClick's mirror at 08:47Z). Of 31 intelliSCAN 20
     titles on PicClick's search page, 16 are the III generation; the cheapest, at $499, is listed "Won't Move In X",
     and the next is $899.
   - **No complete head + lens + card kit is rated for 200–500 W.** The kits found are a 3 kW welding head
     (Raytools BG03S, [LO-KIT-02](options.csv): $4,736 and in stock, read through the rig at 08:56Z; its 100 mm
     collimator makes a 7.5–12 mm beam, which pushes the 1 µW back-reflection line from 9.5 mm out to
     14–23.5 mm: past the Ø40's nearest point for every such fiber, and past every plate's for 11–14 µm fibers), an
     unrated Rofin head and a RAYLASE 10 mm bundle that Edmund no longer sells
     (read through the rig at 08:28Z). All three fail the safety column as listed.
   - **The new LINOS 4401-288 is in Last Time Buy** (DigiKey's last order date 23 Dec 2026, $1,822 before tax).
     Used ones are listed (LO-LENS-01, -09), and the f = 330 and f = 420 LINOS lenses are in stock, also in Last
     Time Buy. The fused-silica LINOS f = 255 is current but costs ≈ $5,000.

**For the optimizer:** the cheapest route that meets the time goal is a used laser on the used head, lens and card
(≈ $2,500): the 300 W (LO-LAS-02, ≈ $4,500, 1–4 weeks; still listed at 11:55Z by PicClick's eBay mirror) or the
200 W (LO-LAS-03, ≈ $3,000, 1–2 weeks, but its listing wasn't on PicClick at 08:40Z, so it may have ended). Add a
coated slide (LO-WIN-01, ≈ $1,500 for two), and set the focus 4 mm above the powder for a 110 µm spot. The facility
condition is two 120 V 20 A circuits, or the controls run's plan C (208 V on 1PA-3,5, no new circuit).
- **Process rows to use** (`<plate>` is `D25`, `D40`, `T3`, `BAR1` for one bar on the 112 × 51 plate, or `BAR1N` for
  one bar on its own 112 × 22 mm plate, whose heat limit is the bed run's estimate):
  - `PR-<plate>-R300d110-AL` / `-SS`, defocused, optics as drawn: the recommended set.
  - `R300d110s`, the same with the NIR II slide: AlSi10Mg 14.6 cm³/h, 316L 9.5.
  - `R300d110i`, the same on the air-cooled intelliSCAN III 20 (LO-HEAD-08): AlSi10Mg 15.4 cm³/h and three bars in
    5.0 h (30 % absorbed); 316L 9.0, as before. Its back-reflection margins assume the hurrySCAN 25's k 0.58,
    which needs its mount to keep the Y mirror within 23.9 mm of the lens's first surface, and IPG's 5 mm beam
    with the EOS expander off (§8).
  - `R300`, in focus: the baseline.
  - `R200`, the 200 W laser.
- **The other routes** (`R300c`, `R300c40` with 40 µm layers, `R300f330`, `R400m`, `RQ300`) carry the alternatives.
- **Corrections to the laser numbers the optimizer reads now.** The optimizer branch takes each laser's rate and
  load from the fast track's `configurations.csv`, which puts every watt on the powder. The optics as drawn pass
  0.87, so:

  | Laser | `configurations.csv` (all power at the powder) | This study, optics as drawn | With the NIR II slide |
  |---|---|---|---|
  | 300 W (L1v1, L1v2) | 13.65 cm³/h, load 0.86 | 13.66 cm³/h, load 0.99; 261 W at the powder | 13.66, load 0.94 |
  | 200 W (L1b, L1v3) | 10.7 cm³/h, load 1.0 | **9.05 cm³/h**, load 1.0; 174 W | 9.6 |
  | 400 W (L1, L1d) | 13.65 cm³/h, load 0.645 | 13.65 cm³/h, load 0.74; 348 W | 13.65, load 0.71 |
  | 300 W defocused to 110 µm | — | **14.0 cm³/h**, King 13 (not 22.5) | 14.6 |

  In `_process_score` (`evaluate.py`), `head = power / 258` should use the power at the powder: 1.01 for 300 W, a
  margin factor of 0.90 rather than 0.97. The factor stands for keyhole room, which the defocus gives better than
  spare power: at 110 µm the set sits at King 13, inside published dense sets (King 6–15). Rates are AlSi10Mg at
  30 µm layers from the `PR-*-R300-AL`, `-R200-AL` and `-R300d110-AL` rows, and the slide column from `sensitivity`
  in `out/process_results.json` (all simulation; its "no loss" rows give 13.66 and 10.7, against
  `configurations.csv`'s 13.65 and 10.7: the spot here is 76.25 µm, there 76.2). The 400 W YLR runs the 300 W set,
  which the keyhole margin and the head's speed hold, not the power.
- **Every laser level the optimizer has**, recomputed the same way:
  [`out/optimizer_laser_levels.csv`](out/optimizer_laser_levels.csv) (and [`.md`](out/optimizer_laser_levels.md),
  from [`optimizer_levels.py`](optimizer_levels.py)), keyed by the optimizer's level IDs. With all power on the
  powder it reproduces `configurations.csv`'s rate for all 26 levels. At 0.87 only the power-limited levels change:
  the 200 W lasers (L1b, L1v3) drop from 10.7 to 9.05 cm³/h, the 350 W Raycus (L1v9) from 17.0 to 15.7, and the QUBE
  AC 300 (L1v4, 77 µm spot) from 13.84 to 13.78. The other 300 W lasers keep their 13.65–13.67 at 99 % load. The
  400–500 W lasers are held by the keyhole margin and the head's speed, so they don't change. Defocused to 110 µm,
  they gain the most: 17.5 cm³/h at 400 W (King 17.5) and 20.5 at 500 W (King 21.9), against 14.0 at 300 W.
- **The chiller line for air-cooled lasers.** The optimizer drops `L10p1` with an air-cooled laser. That chiller's
  optics loop fed the head, and the calorimetric beam dump (L9) needs water during power checks too. The head can
  run dry (§8), but the dump can't: add the cooling run's CW-5000DI (#411, about $500, 3–5 days) for both. On plan C,
  which the front uses, it goes on 1PA-20 with the PC and monitor (10.1 A), so FT-1V's pump then needs a circuit of
  its own and a GFCI trip there stops the build (§8).
- **Pass each route's optics to the gate.** `gatelink.gate_design` merges onto `gate.baseline()`, so every design
  gets FT-1's 254 mm lens and 5 mm beam. For `R300c` and `R300c40` (2.5 mm beam) and `R300f330`, restate
  `laser.focal_length_mm` and `laser.beam_diameter_mm` from the row's metrics. The front's box and cube both use an
  aluminum beam catch that holds 300 W (6.35 and 12.7 mm), so the verdicts don't change today. With rated panels
  instead, gate 1.13 fails every route on the LSI hardwall's at 0.3 m (the 300 W routes on FT-1's optics pass
  there only with a rating for a 2.6 mm or wider beam; `R200` 1.9 mm, `R300f330` 3.1 mm, `R400m` 3.3 mm), and
  `R300c` and `R300c40` on the bought Class 1 enclosure's too (rows' `gate113_*` metrics, §7). `R400m` passes those
  panels by 1 %, but that enclosure is rated for 300 W, so the gate fails it there on LAS-02. With a stainless catch the
  laser's power decides, whatever the optics: CH-12's and CH-15's 3 mm fails every route, CH-08's and CH-10's 4.8 mm
  every route over 249 W, and CH-09's 6 mm the 400 W one (§7).
- **A head option, [LO-HEAD-08](options.csv)** (intelliSCAN III 20, ≈ $1,500, listed new and open box, air-cooled,
  rated 1 kW): with it the 300 W AlSi10Mg rates are 15.2 cm³/h in focus and 15.4 at 110 µm (13.7 and 14.0 with the
  hurrySCAN 25), 316L is unchanged, and with an air-cooled laser only the beam dump needs water, during power checks
  ([`out/head_speed.json`](out/head_speed.json)). Its defocused set has its own rows, `PR-<plate>-R300d110i-*`; the
  other routes keep the hurrySCAN 25.
- **Two more rows to price in.** [LO-LAS-11](options.csv) is L1's seller's second YLR-400-SM-EOS at $1,299.99
  (live, 2 in stock), for the L1-type levels; L1's own price is unchanged ($2,099.99, 1 in stock, new URL).
  [LO-ISO-02](options.csv) is the one isolator that fits, if the front wants one: multiply the optics'
  transmission by 0.93, which takes the 300 W levels to 12.9 cm³/h (13.1 defocused).

**For the control software (the controls run's `ftctl`):** the sets here and the fast track's scan programs
(`process/scan_program.py` `PSETS`, 255 W nominal) are powers **at the powder**, the melt-pool model's incident power.
The laser's setpoint is its output. With the optics as drawn the powder gets 0.87 of it, so the nominal set needs
293 W at the laser (98 %) and the defocused 110 µm set needs the full 300 W.
- **Calibrate the setpoint at the build plane:** the calorimetric dump of the S2 power ladder sits under the window
  and the slide, and the scan programs' powers map to setpoints through that curve. Re-measure after each slide
  change, since a sooted slide loses more.
- **Check a program against the same reference as its powers.** The controls run's `lasers.power_check` (at
  `de334435`) compares a program's highest power with the lower of the rating and the calibration table's top, and
  its docstring takes this study's AlSi10Mg set at the laser, 297 W. That holds if the program's powers are
  setpoints at the laser (the powers here ÷ 0.87). If a program keeps the powder powers, as `PSETS` does, the
  table calibrated at the build plane tops out at what reaches the powder: 261 W as drawn (274 W with the NIR II
  slide), not the 300 W rating.
- **If the curve were taken at the laser instead,** the 255 W set would reach the powder as 222 W. That is still
  inside the AlSi10Mg window (lack of fusion at 136 W for that speed and hatch), but it is a different set, at
  King about 19.

## Process window per plate at 300 W

The usable window at the design spot (76 µm), 30 µm layers, plate at 200 °C, optics as drawn
([`out/process_results.json`](out/process_results.json), the `PR-*` rows):

| Alloy | Set (power at the powder, speed, hatch) | Pool W × D | Density window at the set's speed and hatch | Window at the set's speed, with margins | Build rate |
|---|---|---|---|---|---:|
| AlSi10Mg (simulation) | 258 W, 1.25 m/s, 101 µm (68 J/mm³) | 178 × 84 µm | 137–261 W (lack of fusion to the laser's limit), 123 W wide; King 30 at 344 W | 145–258 W, hatch 50–101 µm | 13.7 cm³/h |
| 316L (estimate) | 261 W, 1.20 m/s, 67 µm (109 J/mm³) | 111 × 48 µm | 195–261 W, 66 W wide; King 30 at 286 W | 209–261 W, hatch 50–67 µm | 8.6 cm³/h |

The window is the same on every plate, since the plate changes the dwell, not the melt pool. What changes per plate
is the build time and drift (answer 5) and the back-reflection margin (answer 7). Per laser and optic:

| Route (rows) | Spot | AlSi10Mg rate | AlSi10Mg window | 316L rate | Laser load (Al) |
|---|---:|---:|---:|---:|---:|
| YLR-300-AC, f = 254.4, in focus (`R300`) | 76 µm | 13.7 | 123 W | 8.6 | 99 % |
| same, 2.5 mm collimator (`R300c`; fails the gate's LAS-13 with rated panels, even the bought Class 1 enclosure's, §7) | 152 µm | 14.4 | 113 W | 9.3 | 100 % |
| same, f = 330 lens (`R300f330`) | 99 µm | 15.7 | 123 W | 8.9 | 100 % |
| same, f = 420 lens (fails the gate's LAS-13 with rated panels, even the bought Class 1 enclosure's, §7) | 126 µm | 17.1 | 113 W | 9.2 | 100 % |
| same, 7.5 mm collimator or f = 160 (both fail back reflection on the Ø40, §7) | 51 / 48 µm | closed | — | 3.0 / 2.2 | — |
| YLR-200-AC (`R200`) | 76 µm | 9.1 | 75 W | 5.6 | 100 % |
| YLM-400-AC + 48 V (`R400m`) | 73 µm | 12.8 | 192 W | 9.0 | 69 % |
| QUBE AC 300 (`RQ300`) | 77 µm | 13.8 | 122 W | 8.6 | 100 % |
| YLR-300-AC with the NIR II slide (29-621) | 76 µm | 13.7 | 136 W | 9.1 | 94 % |
| YLR-300-AC with a V-coated slide (or 29-608 + 29-621) | 76 µm | 13.7 | 141 W | 9.2 | 93 % |
| YLR-300-AC with CASTECH's 93 % isolator ([LO-ISO-02](options.csv)), optics as drawn | 76 µm | 12.9 | 113 W | 8.0 | 100 % |
| same isolator, with the NIR II slide | 76 µm | 13.5 | 119 W | 8.4 | 100 % |
| YLR-300-AC, f = 254.4 defocused to 110 µm (`R300d110`), the recommended set | 110 µm | 14.0 | 123 W | 9.0 | 100 % |
| same, on the air-cooled intelliSCAN III 20 (`R300d110i`, 1.55 m/s cap) | 110 µm | 15.4 | 122 W | 9.0 | 100 % |

Sensitivity (`sensitivity` in the JSON): with AlSi10Mg's absorptivity 20 % lower than fitted, the 300 W set becomes
laser-limited at 11.2 cm³/h (12.8 with no optics loss). With it 20 % higher, the set drops to 215 W at the same
rate. The 200 W laser loses a third of its rate at 0.8 × A. 316L, whose absorptivity is the less certain one, swings
more: 6.8 / 8.6 / 9.7 cm³/h at 0.8 / 1.0 / 1.2 × A on the 300 W with the optics as drawn, and 4.3 / 5.6 / 6.8 on
the 200 W. So for 316L the 300 W's lead over the 200 W holds across the range.

## Scan heads, lenses and cards

Every row is in [`options.csv`](options.csv) with its source, read time, field, spot and back-reflection numbers.
The spot and the 1 µW back-reflection line come from `lens_metrics()` in [`options_data.py`](options_data.py): a 5 mm
beam at 300 W, with k = 1 − d/f at the LINOS's mirror distance (an estimate for lenses other than the LINOS;
LO-LENS-07 and -10 take k from their own sheets, `telecentricity.py`).
Prices here are expected costs rounded to $500; the exact figures, shipping and Utah tax are in the CSV.
"Snippet" means the price came from a search result because the site refuses this runner (eBay, AliExpress item
pages); those rows are estimates until someone opens the listing. Edmund, Thorlabs, Next Day Automation and the
Raytools store refused the runner too, but opened through the lab rig (`CLAUDE.md`), so their rows are live, except
LO-KIT-03's price, a snippet (the rig showed only that Edmund no longer sells it). AliExpress puts a sign-in dialog
over its item pages even through the rig (08:58Z), so its three rows stay snippets. Reads are from 2026-12-11
(LO-*-01) and 2026-12-12, 06:52–08:59 UTC (through the lab rig from 07:32), with LO-HEAD-01 and -08, LO-LENS-01
and LO-CARD-01 re-checked on PicClick at 10:34 and 11:55Z.

**Heads.** The hurrySCAN 25 stays first: it is the only 25 mm head seen near $1,500, and its rating, XY2-100 and
±15 V supply match the fast track. The intelliSCAN III 20 is the one to buy if the head's water has to go: rated 1 kW
air-cooled, listed new and open box for about the same price, and faster, but it needs a 30/48 V supply, a new mount
and the right interface build.

| Row | Head | Rating at 1064 nm | Interface, supply | Cost | Lead days | Safety | Source |
|---|---|---|---|---:|---|---|---|
| [LO-HEAD-01](options.csv) | SCANLAB hurrySCAN 25, used (Leander TX) | 1,500 W; water and air standard | XY2-100; ±15 V | ≈ $1,500 | 4–14 | yes | listing 12-11; still up 08:43, 10:34 and 11:55Z (PicClick) |
| [LO-HEAD-02](options.csv) | SCANLAB hurrySCAN 25, used (Next Day Automation, US), 1 in stock, 30-day returns | as above | as above | ≈ $1,500 | 4–14 | yes | [live (rig), 08:23Z](https://www.nextdayautomation.com/products/used-scanlab-hurryscan-25-yag-laser-scan-write-head-1500w-1064nm-25mm-aperture) |
| [LO-HEAD-03](options.csv) | SCANLAB intelliSCAN 14, used, "tested OK" (eBay, seller in China) | 440 W | SL2-100 or XY2-100 Enhanced; 30/48 V | ≈ $1,000 | 11–37 | yes | PicClick's eBay mirror, 08:46Z: 2 left, 5 sold |
| [LO-HEAD-04](options.csv) | SCANLAB intelliSCAN 20, used (eBay, seller in Germany) | 2,000 W, air-cooled | SL2-100 or XY2-100 Enhanced; 30/48 V | ≈ $2,500 | 9–28 | yes | snippet, not on PicClick at 08:47Z; maker page read live |
| [LO-HEAD-05](options.csv) | Greenstone LC2830-GST, new, 30 mm | 3,000 W, 1064–1080 nm, water | XY2-100; ±24 V | ≈ $2,500 (estimate) | 21–56 | yes | [maker page](https://www.greenstone-tech.com/machinery-equipment/lc2830-gst-high-power-galvo-scanner-30-mm-laser-input-aperture-water-cooled-xy2-100-for-3000-w-fiber-lasers/), no price |
| [LO-HEAD-06](options.csv) | 10 mm marking heads (Sino-Galvo SG7110 set, RC1001, Cloudray) | 100 W or unstated | XY2-100; ±15 V | ≈ $500 | 11–37 | **no** | AliExpress search page |
| [LO-HEAD-07](options.csv) | ScannerMAX Saturn 9B dual-axis, new (Edmund #21-969): 10 mm, dielectric mirrors, "tuned for small-signal applications, such as laser marking" | unstated, no cooling | XY2-100; ±24 V | ≈ $4,500 | 7–56 | **no** | [live (rig), 08:29Z](https://www.edmundoptics.com/p/10mm-aperture-ndyag-5321064nm-dielectric-saturn-9b-dual-axis-galvanometer-scanner/47757/), clearance, no stock shown |
| [LO-HEAD-08](options.csv) | SCANLAB intelliSCAN III 20, listed "New – Open box", 1080 nm coating, 30-day warranty (eBay, seller in Michigan) | 1,000 W, air-cooled (water optional) | SL2-100 or XY2-100 Enhanced, by build; 30 or 48 V | ≈ $1,500 | 4–14 | yes | PicClick's eBay mirror, 08:48 and 10:34Z: 1 left; its photos (10:46Z) show an EOS 1:1.6 beam expander on its input, which comes off, and a 2016 test sticker; [SCANLAB's ratings](https://www.scanlab.de/en/print-product/622), 09:21Z |

Also seen and left out (not rows, so not in the CSV). From search results: an intelliSCAN III 20 on eBay.de (about
$1,500), SCANcube 10 and basiCube 10 (150–200 W), an intelliSCAN SE 20 (SL2-100 only, about $6,000), a Ray-Motion
Quantum-20 (about $500, rating unknown), Cambridge Technology ProSeries II 10 mm (EUR 1,999), and unlabeled Cambridge
and RAYLASE surplus heads. Read through the rig: ScannerMAX's protected-silver Saturn 9B and Compact 506 at Edmund
($2,940–4,095 list, in stock, 08:29Z; silver absorbs a few percent at 1064 nm, several watts on each uncooled mirror
at 300 W), and two used RAYLASE heads at OCO Industrial
([an IPG-branded marking head](https://ocoindustrial.com/raylase-ed00052-r5-v2-ipg-m0000001006-galvanometer-laser-scan-head-assembly),
$607.75, and [a TS-14](https://ocoindustrial.com/raylase-ts-14-y-v2-d2-d10055-m0000002169-laser-scan-head-t135924),
$749.25; 08:35Z, no rating or aperture listed).

**Lenses.** The LINOS lenses, Eksma's, OptoSigma's fθ-270 and the AliExpress lens are M85 × 1 (each row's
description), which the CAD's adapter ring takes (`lens_ring` in
[`cad/lpbf_low.py`](../../cad/lpbf_low.py)). The JENar's thread was not read.

| Row | Lens | f, field | Spot / 1 µW line | Cost | Lead days | Status | Source |
|---|---|---|---|---:|---|---|---|
| [LO-LENS-01](options.csv) | LINOS 4401-288-000-20, used (eBay) | 254.4, 157 × 157 | 76 µm / 9.5 mm | ≈ $500 | 4–14 | listing 12-11; still up 08:43, 10:34 and 11:55Z (PicClick) | eBay 298724791756 |
| [LO-LENS-02](options.csv) | LINOS 4401-288-000-20, new, **Last Time Buy** | 254.4, 157 × 157 | 76 µm / 9.5 mm | ≈ $2,000 | 36–49 | live | [DigiKey](https://www.digikey.com/en/products/detail/excelitas-technologies/4401-288-000-20/11698282) |
| [LO-LENS-03](options.csv) | LINOS 4401-360-000-21, new, Last Time Buy, 4 in stock | 331.4, 217 × 217 | 99 µm / 8.1 mm | ≈ $1,500 | 2–11 | live | [DigiKey](https://www.digikey.com/en/products/filter/laser-optics-f-theta-lenses/1041) |
| [LO-LENS-04](options.csv) | LINOS 4401-350-000-21, new, Last Time Buy, 11 in stock | 420.5, 291 × 291 | 126 µm / 7.4 mm | ≈ $1,500 | 2–11 | live | DigiKey, as above |
| [LO-LENS-05](options.csv) | Eksma 151-2541, new, 1 in stock | 254 | 76 µm / 9.5 mm | ≈ $500 | 9–28 | live | [Eksma](https://eksmaoptics.com/optical-systems/f-theta-lenses/f-theta-lens-for-1064-nm/) |
| [LO-LENS-06](options.csv) | OptoSigma fθ-270-1064, new, 6–12 weeks | 273, Ø230 | 82 µm / 9.0 mm | ≈ $1,000 | 43–91 | live | [OptoSigma](https://www.optosigma.com/us_en/fi-lenses-f-theta) |
| [LO-LENS-07](options.csv) | LINOS 4401-499-000-26 fused silica, new, current, 10 in stock | 255, 187 × 187, 1030–1080 nm | 76 µm / 9.8 mm (its sheet) | ≈ $5,000 | 2–11 | live | [DigiKey](https://www.digikey.com/en/products/detail/excelitas-technologies/4401-499-000-26/11698280) |
| [LO-LENS-08](options.csv) | Unbranded fused silica F254, "300W" (AliExpress) | 254 | 76 µm / 9.5 mm | ≈ $500 | 11–37 | search page | AliExpress |
| [LO-LENS-09](options.csv) | LINOS f = 254, used, "tested" (eBay, Florida seller), now $749 | 254 | 76 µm / 9.5 mm | ≈ $1,000 | 4–14 | PicClick's eBay mirror, 08:46Z | eBay 127300510405 |
| [LO-LENS-10](options.csv) | Jenoptik JENar 255, new (Edmund #16-772), 6 in stock | 255, 169 × 169, 1030–1080 nm | 76 µm / 9.1 mm (its telecentricity) | ≈ $1,500 | 4–14 | live (rig) | [Edmund](https://www.edmundoptics.com/p/255mm-1030-1080nm-jenar-f-theta-scanning-lens/45249/) |

- **Back reflection** passes on every plate with every lens listed: each lens's 1 µW line (7.4–9.8 mm from the
  axis) falls short of the plates' nearest scanned points (Ø40 10 mm, bars 16 mm, Ø25 17.5 mm). The Ø40 is the
  tight one at f ≈ 254, with 0.5 mm to spare at the fast track's k = 0.58, which these rows keep (0.8 mm at the
  0.60 its twin's sheet gives, §7), and 0.2 mm with the fused-silica LINOS, whose own telecentric error gives k 0.56.
  The JENar's k comes from Edmund's page (§7). The f = 330 and 420 sheets list no telecentric error, and the other
  makers' lenses use the LINOS's mirror distance scaled to their f, so theirs are estimates. Designs vary:
  Jenoptik's Silverline 255 is twice as telecentric as the plain JENar, so a lens without a published figure needs
  the guide-laser check before a Ø40 build.
- **Longer lenses** buy rate and keep the back-reflection margin: f = 330 gives 15.7 cm³/h AlSi10Mg (`R300f330`
  rows) and f = 420 gives 17.1, because the head's speed limit grows with f. Seated on the same flange, they move
  the focus 97.8 and 204.0 mm farther down (flange focal lengths 442.6 and 548.8 mm against the 4401-288's 344.8,
  from their sheets), which the box and the beam tube would have to follow. Their fields are 217 × 217 and
  291 × 291 mm.
- **Power ratings:** none of the optical-glass lenses states a CW rating. The fused-silica LINOS and JENar state
  1030–1080 nm; the unbranded AliExpress lens is the only one that claims 300 W.
- Seen and left out (not rows): from search results, Cloudray and DMK K9 lenses (BK7 glass, marking class),
  Rodenstock and EO Technics f = 254 used (unknown coatings), Edmund's TECHSPEC 254 mm and a Coherent 120 × 120 mm
  lens with no price; and Jenoptik's Silverline 255 at Edmund ($5,970 list, read through the rig, LO-LENS-10's notes;
  its 7.2° telecentricity puts the 1 µW circle at 11.9 mm, past the Ø40's near edge).

**Cards and controllers.** The 300 W laser needs a gate (TTL) and a 0–10 V power setpoint. RTC4 and RTC5, JCZ's
DLC-3DP and the Mesa card have both; BJJCZ's marking boards and OPAL do not.

| Row | Card or controller | Laser outputs | Cost | Lead days | Safety | Source |
|---|---|---|---:|---|---|---|
| [LO-CARD-01](options.csv) | SCANLAB RTC4 PCIe, used (Sacramento) | gate + 0–10 V (ANALOG OUT1 needs jumper X3 at 2–3; check it) | ≈ $500 | 4–14 | yes | listing 12-11; $340 at 08:43, 10:34 and 11:55Z (PicClick) |
| [LO-CARD-02](options.csv) | SCANLAB RTC4, used (Shenzhen) | as above | ≈ $1,000 | 11–28 | yes | listing 12-11; still up 08:46Z (PicClick) |
| [LO-CARD-03](options.csv) | SCANLAB RTC5 PCIe, used (SCANLAB's XY2-100 converter, an estimated $500, is in the high cost) | gate + 2 × 0–10 V | ≈ $1,500 | 4–14 | yes | listing 12-11; still up 08:46Z (PicClick) |
| [LO-CARD-04](options.csv) | SCANLAB RTC5 PCI, used, "tested" (seller in Singapore; needs a PCI slot; no driver included) | as above; pairs with an intelliSCAN in SL2-100 | ≈ $500 | 11–37 | yes | PicClick's eBay mirror, 08:55Z: 1 left, 30-day returns; the US isn't named among the countries it ships to |
| [LO-CARD-05](options.csv) | JCZ DLC-3DP, the one card built for powder-bed printing | XY2-100 and SL2-100, 4 analog out, 4 axes | ≈ $1,500 (estimate) | 21–56 | yes | [maker page](https://www.lasercontrolcard.com/3d-laser-printing-controller-product/), price on request |
| [LO-CARD-06](options.csv) | BJJCZ LMCV4-FIBER-M (EZCAD2 board) | TTL only, no analog | under $500 | 11–37 | n/a | AliExpress search page |
| [LO-CTRL-01](options.csv) | Mesa 7I96S + LinuxCNC xy2mod firmware (open) | XY2-100, isolated 0–10 V; ≈ 40 h of software work (estimate) | under $500 | 4–14 | yes | [Mesa](https://store.mesanet.com/index.php?route=product/product&product_id=374), 12 in stock |
| [LO-CTRL-02](options.csv) | galvoplotter / balor / MeerK40t on the LMCV4 (open) | inherits the LMCV4's TTL-only port | free | — | n/a | [GitHub](https://github.com/meerk40t/galvoplotter) |
| [LO-CTRL-03](options.csv) | OPAL (opengalvo), Teensy to XY2-100 (open) | PWM or SSR; "pre alpha", "laser pointers" only | under $500 | 3–14 | **no** | [GitHub](https://github.com/opengalvo/OPAL) |

- **RTC4 jumper:** ANALOG OUT1 gives 0–10 V only with jumper X3 at 2–3 (0–2.56 V at 1–2; the RTC4 manual as the
  fast track's `process/rtc4_list.py` cites it, the PCI version; the PCIe card may differ). Check it, and the gate
  output's level, on the used card before wiring the laser. PicClick's eBay mirror shows RTC4 PCIe cards from $340
  to $1,394 (08:43Z, LO-CARD-01's notes).
- **Windows:** SCANLAB's current RTC4 package (2023-11-02) lists drivers for Windows 10, 8 and 7, not 11 (the
  controls run's read). Its RTC5 package is newer (2024-09-27; [downloads page](https://www.scanlab.de/en/downloads/rtc-software)),
  but the page gives no Windows list, so that wasn't read either.
- **LightBurn** drives only BJJCZ-class galvo boards, so it inherits the TTL-only port.
- Seen and left out (not rows): Next Day Automation's used RTC1000 (ISA) and RTC3 cards
  ([$250–850](https://www.nextdayautomation.com/search?q=scanlab+rtc), read through the rig at 08:24Z), too old for a
  current PC. It has no RTC4 or RTC5. OCO Industrial's used
  [RAYLASE SP-ICE-1 PCI PRO](https://ocoindustrial.com/raylase-sp-ice-1-pci-pro-pci-control-card) ($918.75, "mint",
  read through the rig at 08:35Z) costs nearly three times the RTC4's $340, and its software wasn't checked.

## Edison's review

One `LITERATURE_HIGH` query ([`edison/query.txt`](edison/query.txt)) was submitted at 06:50Z and finished
successfully. Its answer, references, artifacts and the full trajectory are in [`edison/`](edison/). The plain verdicts:

- **AlSi10Mg:** the 255 W, 1.25 m/s, 0.10 mm, 30 µm set (68 J/mm³) is inside the published range (55–72 J/mm³ at
  comparable power) and "can likely produce dense sub-size tensile bars, but the margin against keyhole porosity is
  narrow". The single change: **defocus to about 100–120 µm**. Its examples include Patel and Vlasea's
  70 → 108 µm defocus on a Renishaw AM400 ([doi:10.2139/ssrn.3490412](https://doi.org/10.2139/ssrn.3490412)) and
  Zavala-Arredondo's cross-machine compilation ([doi:10.1016/j.matdes.2019.108018](https://doi.org/10.1016/j.matdes.2019.108018)).
- **316L:** dense bars are possible, but the 290 W, 1.25 m/s, 70 µm set (about 110 J/mm³) is above the usual
  60–100 J/mm³. It suggests widening the hatch to 90–100 µm or defocusing. This run's 316L numbers are labeled
  estimates for the same reason. Examples: an ORLAS Creator at 125–225 W with a 40 µm spot gave UTS 628–703 MPa;
  90 W at 80 J/mm³ gave 99.8 % density ([doi:10.1088/2053-1591/aec545](https://doi.org/10.1088/2053-1591/aec545)).
- **The 200 °C plate:** it removes the residual-stress cracking of small AlSi10Mg builds, but over-ages the lower
  layers in long builds (Bosio et al., [doi:10.1007/s11837-020-04523-8](https://doi.org/10.1007/s11837-020-04523-8)).
  Expect as-built AlSi10Mg at about YS 220 MPa, UTS 360 MPa and 8 % elongation.
- **O₂ at 100–1,000 ppm:** tolerable for a first build. AlSi10Mg's tensile properties barely changed between 100 and
  1,000 ppm (Baroutaji et al., [doi:10.3390/ma16010430](https://doi.org/10.3390/ma16010430)). Spatter oxidizes more,
  which matters for powder reuse.
- **Back reflection:** a serious concern for aluminum during melt-pool start-up. It recommends an isolator or a
  back-reflection-tolerant laser, monitoring with shutdown, and no zero-velocity exposure (skywriting).

Where it disagrees with this run's model: it reads the 76 µm spot's intensity (about 5.8 MW/cm²) as keyhole-prone.
The model's King number (22.5 of 30) says transition mode with a margin. Both point to the same action: defocus.

## Methods and limits

- **Melt pool:** [`process_pareto.py`](process_pareto.py) runs the configurations run's
  [`process_model.py`](../../fast-track/analysis/configurations/process_model.py). That is
  [`process/meltpool.py`](../../fast-track/process/meltpool.py)'s Eagar–Tsai model (Gaussian surface source,
  constant properties) with AlSi10Mg's absorptivity 0.20 fitted to 15 published tracks.
  - **AlSi10Mg (simulation):** margins King ≤ 22.5 and Tang ≤ 0.45; hatch ≥ 50 µm; speed 0.30 m/s up to the
    head's limit.
  - **316L (estimate):** A = 0.32 fitted to Kamath 2014, King ≤ 30, Tang ≤ 0.75; not calibrated on this
    machine's tracks.
  - **Defocus:** spots are set by defocusing the f = 254.4 beam (Rayleigh range 3.9 mm). The model takes the spot
    at the plate and ignores the beam's divergence through the layer.
- **Head speed:** SCANLAB gives the hurrySCAN 25 0.8 m/s at f = 160, so 1.27 m/s at f = 254.4, scaling with focal
  length; the speed grid's 0.05 m/s steps make that 1.25. Longer lenses assume the same galvo dynamics.
- **Optics transmission:**
  - **Mirrors 0.99:** an estimate.
  - **LINOS 0.96:** its data sheet.
  - **NIR II window 0.98:** ≤ 1 % a face, per the brief.
  - **Cover slide 0.934 uncoated, 0.995 V-coated:** [ft1t3-optics.md
    §4.1](../../fast-track/process/out/ft1t3-optics.md).
- **Build time:** layer energy, laser-on time and overheads are scaled from the repo's reference scans of each plate.
  - **Ø40 and three bars:** `process_model.BUILDS`.
  - **Ø25 (estimate):** two 8 mm cubes, scaled from the Ø40's contour share.
  - **One bar:** a third of the three-bar build, on the same plate or on its own 112 × 22 mm plate.

  The dwell holds the plate's heat at the FE limit. **The absorbed share (30–60 %) is not measured**, and it
  doubles the dwell between its ends.
- **Plate FE** ([`thermal_pareto.py`](thermal_pareto.py)): the fast track's own steady FE solver
  ([`ft_thermal.py`](../../fast-track/analysis/fea/ft_thermal.py): linear tetrahedra, with its convection, radiation
  and heater loops; its `verify` checks it against CalculiX on the well block), through the configurations run's
  [`thermal_fe.py`](../../fast-track/analysis/configurations/thermal_fe.py). Neither is edited.
  - **Ø25:** the plate in its sleeve in the Ø40 well, the laser on the two cube footprints. Its +10 K limit is
    8.6 W on the coarse mesh and 8.1 W on the fine one; the fine value is used.
  - **One bar:** the 112 × 51 plate with only the middle bar heated, 43.2 W and 43.1 W on the two meshes.
  - **A bar on its own narrow plate (`bar1n`, the `PR-BAR1N-*` rows):** not computed by FE. Its limit, 30.4 W (56.0 W
    with the block 20 K low), is the bed run's scaled estimate for its 112 × 22 mm B1 plate
    (`sim/thermal/thermal_scaling.py` on `claude/pareto-bed-recoater-20261212`, at `7c369502`). That scaling fits
    area and perimeter through the Ø40 and three-bar FE and gives the Ø25 8.1 W, the same as this run's FE. The
    no-dwell drift for this plate is linear in the heat, which understates it past +10 K.
- **Back reflection:** `process/optics.py`'s cat's-eye model for a specular plate, with η = exp(−(2kr/(D/2))²),
  R = 0.90 and T = 0.95 for the round trip. The 1 µW limit is the repo's line. k for lenses other than the LINOS is
  scaled with the same mirror-to-lens distance, an estimate until their pupil data is read. Diffuse powder returns
  and the melt pool's curvature are not in the number. Like the spots and focus, it assumes IPG's collimated 5 mm
  beam reaches the head unchanged (as `ft1t3-optics.md` does). The fast track keeps the hurrySCAN's input stack,
  whose turret holds "an adjustable focusing input lens" (parts.csv L3, with no focal length given), so check with
  the guide laser that the beam leaves it collimated, or take the lens out. The focus and spot at power come from
  S2's focus ladder, burned in the closed box (2026-12-13: nothing fires above the guide laser with the box open,
  `../fast-track/day0/safety-equipment.md` §2).
- **Listings:** eBay refuses this runner and the lab Pi's exit (one screenshot kept, no retry), so eBay prices are
  as read on 2026-12-11 (parts.csv), as Google showed them today, or as PicClick's mirror of the listing showed them
  through the rig (08:39–08:55Z; the Seoul laser and the head, lens, card and intelliSCAN listings again at 10:34Z and
  11:55Z), and they are labeled. A mirror is not the listing: check it on eBay when ordering. The listings' photos were
  downloaded from PicClick's image server (the Seoul laser's at 10:41–10:43Z, the intelliSCAN's at 10:46Z, and the
  recommended head's, lens's and card's at 10:53Z) and are cited, not committed.
  - **Seen through the rig:** Laser Resale, Aucto, Maverick, ReScience, Edmund, Thorlabs, Next Day Automation,
    OCO Industrial, the Raytools store, JPT's distributor and PicClick (its search pages; one "Popular" page
    returned an HTTP error at 06:54Z).
  - **Blocked or failed, so stopped:** manualshive (a bot check), manuals.online, Equipt and Machinio (404 or
    errors); AliExpress (a sign-in dialog over the item page, 08:58Z); Langer Engineering's IPG shop page, which the
    robot build's lead-time lookups list for new or refurbished YLRs (HTTP 500 through the rig at 10:09Z, as in those
    lookups on 2026-11-25 and the fast track's reads on 2026-12-11). LabX's search doesn't take a link, so it wasn't
    searched.
  - **Prices not published:** the new IPG and SPI prices are estimates scaled from IPG's 500 W single-mode
    budgetary quote.

## Questions to send (not sent)

**IPG (YLR-300-AC):**
1. Price and lead time ARO for a YLR-300-AC with the 5 mm collimator. And with the 2.5 mm collimator option: what
   price difference?
2. Its input current at 120 V and full output, the inrush current, and the plug or cord it ships with (NEMA 5-15 or
   5-20), or whether it has an IEC C20 inlet, which would take a bought 5-20P to C19 12 AWG cord (the alternative
   the controls run names for its cabinet, in `EL-CORD-12AWG`'s notes). The used Seoul unit's photo shows a cord
   through a terminal cover marked L1, ⏚, L2, with bare ends and no inlet.
3. Its back-reflection tolerance, and whether an isolator can be fitted to the affixed collimator (and its effect on
   beam size and M²).
4. Interface details: interlock loops, emission-on and fault outputs, and the analog 0–10 V and gate inputs on the
   rear (the YLR guide's §5 checks in [`control/README.md`](../../fast-track/control/README.md)). With these, the
   controls run's question (its `CTL-OUT-IPG`): the ISO 13849-1 category and PFHD of the two interlock loops, and
   whether the laser's mains may be cut at each lid opening.
5. Whether the YLM-300/400-AC modules are still sold for 48 V, and at what price and lead time.

**SPI / TRUMPF (QUBE AC 300, TruFiber 300 P compact):** price and lead time, the collimator options for a 5 mm
beam, the input current at 120 V, and what "patented back reflection protection" tolerates.

**Sellers (used YLR-300-AC, Seoul; YLR-200-AC, US):**
1. Hours on the unit and the date of manufacture (the Seoul unit's label says March 2020).
2. Whether it was seen lasing, with a power reading.
3. Whether the fiber and collimator are undamaged, with a photo of the collimator window.
4. For the YLR-200-AC: the label (model, voltage). The Seoul unit's photos show its label.
5. Shipping to Provo, and returns.
6. Whether the interlock and control connectors are intact (the Seoul unit's photos show its rear panel; for the
   YLR-200-AC, ask for a photo).
7. For the Seoul unit: the mains cord's length (its end is bare in the photos).
8. For the Seoul unit: what caused the "Error: Fiber Interlock" on its display in one photo, and whether it clears
   with the collimator connected.

**SCANLAB (hurrySCAN 25, a used 2003 unit):**
1. Can it run at 300 W CW without its cooling water, and with or without the mirror air?
2. Whether a used head needs re-tuning for an RTC4 PCIe, and which XY2-100 build it is.
3. For the intelliSCAN III 20 (rated 1,000 W at 1064 nm, air-cooled): whether that rating holds at 1070 nm, how
   to tell from the label whether a used unit is the XY2-100 Enhanced build (for an RTC4) or SL2-100, and the
   height of the beam-in axis (the Y mirror) above the exit face, which the data sheet's drawing doesn't give and
   which sets k with the new mount.

**OCO Industrial (YLR-400-SM-EOS, M6860 and M6861), for the 208 V route:**
1. Hours on each unit and the date of manufacture, and whether it was seen lasing, with a power reading.
2. What the fiber ends in (a collimator or a bare connector), its length, and the beam size if a collimator is
   fitted.
3. Whether M6861 is the same unit as the Aucto and Surplus Record listings at the same price.
4. What the 30-day guarantee covers if a unit doesn't lase on arrival.

**Head, lens and card sellers:** the head's build (XY2-100 or SL2-100) and supply voltage; whether both axes were
seen moving; for the hurrySCAN 25, the focal length of the lens in its input turret; for the intelliSCAN III 20,
whether it was ever installed and for how long (its photos show an EOS beam expander on its input and a 2016 test
sticker), and whether the expander comes off to leave SCANLAB's input flange; the lens's part number and coating
(1064 nm; ask for its reflectance at 1070–1080 nm); scratches or burn marks on the lens and mirrors, with photos.
For the RTC5 PCI from Singapore: whether it ships to the US, and which RTC5 options it carries.

**LINOS (Excelitas):** where in the scan field the data sheets' "telecentric error (maximum deviation)" is taken (the
corner or the edge of the square field), and the 4401-288's own value with the hurrySCAN 25's mirror distances.

**CASTECH (polarization-independent isolator, [LO-ISO-02](options.csv)):** price and lead time; the isolation and
transmission at 1070 nm (the catalog gives 1064); whether the housing needs water at 300 W CW; and whether it mounts
after IPG's 5 mm affixed collimator.

**Facilities (R4939):**
1. Is the MX120 coming, and if not, can 1PA-12 serve the laser?
2. Spare spaces in 1PA for one or two new 120 V 20 A circuits.
3. Can the laser's cord-and-plug count as its disconnect under a lockout procedure?
4. If the cooling run's CW-5000DI recirculator is bought (up to 5.6 A, inrush 10–15 A): may it share 1PA-12 with the
   laser (14.4 A by the laser's draw, 16.02 A by the Seoul unit's 1,250 VA label), with the PC and monitor on the
   counter circuit 1PA-20, a GFCI? (The controls run's question 7. On plan C, or if not, it goes on 1PA-20 itself,
   where a trip stops the build.)
5. If the used Seoul laser is bought: fitting a NEMA 5-20P (a 6-20P on plan C) to its bare-ended mains cord.

## Files

| File | What |
|---|---|
| [`options.csv`](options.csv) | every option row, the shared format |
| [`options_data.py`](options_data.py) | the laser, collimator, head, lens, card, kit, controller, window and isolator rows with their sources and read times |
| [`build_options.py`](build_options.py) | writes `options.csv` from those rows and the process results, and `out/purchase.md` (the recommended purchase's total, and what to ask and check before ordering) |
| [`process_pareto.py`](process_pareto.py) | the process grid, spot sweep, sensitivity and build times; writes `out/process_results.json`, `out/process_rows.csv` |
| [`thermal_pareto.py`](thermal_pareto.py) | the Ø25 and single-bar FE sweeps and mesh check; writes `out/thermal_fe.json`, `out/thermal_results.json` |
| [`thermal_300w.py`](thermal_300w.py) | window, slide, plate drift and dwell, box heat at 300 W; writes `out/thermal_300w.json`, `out/thermal_300w.md` |
| [`first_build.py`](first_build.py) | the five-cube first-build ladder; writes `out/first_build.md`, `.json` |
| [`optimizer_levels.py`](optimizer_levels.py) | the optimizer's 26 laser levels at the optics' real transmission; writes `out/optimizer_laser_levels.csv`, `.md` |
| [`head_speed.py`](head_speed.py) | the 300 and 200 W sets with the hurrySCAN 25's and the intelliSCAN III 20's speed limits; writes `out/head_speed.json`, `.md` |
| [`telecentricity.py`](telecentricity.py) | k from LINOS's published telecentric errors and the back-reflection line it gives each plate; writes `out/telecentricity.md`, `.json` |
| [`plots.py`](plots.py) | the four plots in `plots/` |
| [`edison/`](edison/) | the Edison query, answer, references, artifacts and trajectory |

Re-run, from the repo root:

```bash
python3 desktop-lpbf/pareto/process/process_pareto.py
/path/to/py312-with-cadquery-gmsh/python desktop-lpbf/pareto/process/thermal_pareto.py run d25 bar1   # ~5 min, ft_thermal.py's FE
/path/to/py312-with-cadquery-gmsh/python desktop-lpbf/pareto/process/thermal_pareto.py run conv_d25 conv_bar1   # mesh check, ~5 min
python3 desktop-lpbf/pareto/process/process_pareto.py      # again, to pick up the FE limits
python3 desktop-lpbf/pareto/process/thermal_300w.py
python3 desktop-lpbf/pareto/process/first_build.py
python3 desktop-lpbf/pareto/process/optimizer_levels.py      # ~50 s with an empty pool cache (/tmp/cfg-process/cache), ~2 s after
python3 desktop-lpbf/pareto/process/head_speed.py
python3 desktop-lpbf/pareto/process/telecentricity.py
python3 desktop-lpbf/pareto/process/plots.py
python3 desktop-lpbf/pareto/process/build_options.py
```
