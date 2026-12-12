| Input | Value | Status | Source |
|---|---|---|---|
| `L1.price` | 2099.99 | listed | video/decision/data/lasers.csv row L1 |
| `L1b.price` | 2450.0 | listed | video/decision/data/lasers.csv row L1b |
| `L1c.price` | 14000.0 | listed | video/decision/data/lasers.csv row L1c |
| `L1d.price` | 3995.0 | listed | video/decision/data/lasers.csv row L1d |
| `L1e.price` | 4999.9 | listed | video/decision/data/lasers.csv row L1e |
| `L1f.price` | 19950.0 | listed | video/decision/data/lasers.csv row L1f |
| `L1g.price` | 1300.0 | listed | video/decision/data/lasers.csv row L1g |
| `L1h.price` | 4500.0 | listed | video/decision/data/lasers.csv row L1h |
| `L1i.price` | 20900.0 | listed | video/decision/data/lasers.csv row L1i |
| `L1j.price` | 32725.0 | listed | video/decision/data/lasers.csv row L1j |
| `L1new.price` | 23000.0 | quoted | video/decision/data/lasers.csv row L1new |
| `L1p3.price` | 5000.0 | listed | video/decision/data/lasers.csv row L1p3 |
| `L1p6.price` | 3300.0 | listed | video/decision/data/lasers.csv row L1p6 |
| `L1v1.amps` | 8.8 | listed | video/decision/data/lasers.csv row L1v1 |
| `L1v1.lead_weeks` | (10, 12) | estimate | video/decision/data/lasers.csv row L1v1: by quote; probably 10-12 weeks, as IPG's other quote |
| `L1v2.price` | 4265.7 | listed | video/decision/data/lasers.csv row L1v2: listing price plus the listed shipping |
| `L1v2.price_high` | 4765.7 | estimate | video/decision/data/lasers.csv row L1v2 (price_with_freight_high: import fees up to $500, an estimate) |
| `L1v3.price` | 2499.99 | listed | video/decision/data/lasers.csv row L1v3 |
| `L1v9.price` | 3100.0 | listed | video/decision/data/lasers.csv row L1v9 |
| `MX120.price` | 49000.0 | listed | video/decision/data/lasers.csv row MX120 |
| `build10.h` | (1.5, 3.0) | computed | desktop-lpbf/fast-track/README.md, short answer (10 mm build, substrate within +10 K) |
| `card.month` | 10000 | listed | PR 294 (BYU card limits) |
| `card.purchase` | 3500 | listed | PR 294 (BYU card limits) |
| `chiller.price` | (1000.0, 2500.0) | estimate | video/decision/data/lasers.csv row L1: chiller_low, chiller_high (parts.csv L10) |
| `days.in3wk` | 11 | computed | desktop-lpbf/fast-track/flat/README.md (BYU working days, Dec 14 to Jan 4) |
| `days.path` | 14 | computed | desktop-lpbf/fast-track/flat/out/schedule_flat.md (the shortest path to first coupons) |
| `fc.flat1` | 2027-01-11 | quoted | video/decision/data/made_parts.csv route b: first_coupons_one_person |
| `fc.flat2` | 2027-01-06 | quoted | video/decision/data/made_parts.csv route b: first_coupons_two_people |
| `fc.late` | 2027-02-03 | computed | video/decision/data/made_parts.csv route b: first_coupons_two_people_late |
| `fc.mach1` | 2027-01-27 | computed | video/decision/data/made_parts.csv route a: first_coupons_one_person |
| `fc.mach2` | 2027-01-12 | computed | video/decision/data/made_parts.csv route a: first_coupons_two_people |
| `ft0.bought` | (24416.46, 37382.09) | computed | video/decision/data/machines.csv row FT-0: bought parts plus the monitoring set |
| `ft0.cost` | (29053.86, 46591.99) | computed | video/decision/data/machines.csv row FT-0: cost_total (fast_track.costs() option FT0 on today's parts.csv: FT-0 built on its own. Shop ) |
| `ft0.orders` | (datetime.date(2027, 1, 8), datetime.date(2027, 2, 9)) | computed | video/decision/data/machines.csv row FT-0: the mock order schedule's FT-0 FIRST TRACKS |
| `ft0.shop` | (4287.4, 8609.9) | computed | video/decision/data/machines.csv row FT-0: shop time at $65/h |
| `ft0.stock` | (350.0, 600.0) | computed | video/decision/data/machines.csv row FT-0: stock for the made parts |
| `ft0.weeks` | (2.6, 7.1) | computed | video/decision/data/machines.csv row FT-0: first_tracks_weeks |
| `ft1.bought` | (31958.2, 46045.130000000005) | computed | video/decision/data/machines.csv row FT-1-d40: bought parts plus the monitoring set |
| `ft1.cost` | (37594.0, 57394.18) | computed | video/decision/data/machines.csv row FT-1-d40: cost_total (the build path through FT-1's first coupons: orders/mock_orders.py lines() for s) |
| `ft1.orders` | (datetime.date(2027, 1, 15), datetime.date(2027, 3, 2)) | computed | video/decision/data/machines.csv row FT-1-d40: the mock order schedule's FT-1 FIRST COUPONS |
| `ft1.shop` | (5285.8, 10749.05) | computed | video/decision/data/machines.csv row FT-1-d40: shop time at $65/h |
| `ft1.shop_h` | (81, 164) | computed | desktop-lpbf/fast-track/README.md, short answer |
| `ft1.stock` | (350.0, 600.0) | computed | video/decision/data/machines.csv row FT-1-d40: stock for the made parts |
| `ft1.weeks` | (4.4, 11.3) | computed | video/decision/data/machines.csv row FT-1-d40: first_coupons_weeks |
| `ft1v.bought` | (41133.009999999995, 56198.950000000004) | computed | video/decision/data/machines.csv row FT-1V: bought parts plus the monitoring set |
| `ft1v.cost` | (48869.61, 71622.2) | computed | video/decision/data/machines.csv row FT-1V: cost_total (fast_track.costs() option FT1V on today's parts.csv: FT-1V built on its own (the) |
| `ft1v.orders` | (datetime.date(2027, 2, 5), datetime.date(2027, 4, 5)) | computed | video/decision/data/machines.csv row FT-1V: the mock order schedule's FT-1V FIRST COUPONS (< 100 ppm) |
| `ft1v.shop` | (7386.6, 14823.25) | computed | video/decision/data/machines.csv row FT-1V: shop time at $65/h |
| `ft1v.stock` | (350.0, 600.0) | computed | video/decision/data/machines.csv row FT-1V: stock for the made parts |
| `ft1v.weeks` | (5.4, 14.2) | computed | video/decision/data/machines.csv row FT-1V: first_coupons_weeks |
| `hours.flat` | 76 | computed | desktop-lpbf/fast-track/flat/README.md and flat/out/hours_flat.md (expected, to first coupons) |
| `hours.machined` | 165 | computed | desktop-lpbf/fast-track/flat/README.md and flat/out/hours_flat.md (expected, to first coupons) |
| `jlc.high` | 1178.97 | quoted | desktop-lpbf/fast-track/quotes/quotes.csv (JLCCNC, 19 pieces, Expedited, with shipping) |
| `jlc.low` | 718.5899999999999 | quoted | desktop-lpbf/fast-track/quotes/quotes.csv (JLCCNC, 19 pieces, Economic, with shipping) |
| `o2.box` | (100, 1000) | computed | desktop-lpbf/fast-track/README.md, short answer (flow purge; purge CFD) |
| `o2.cube` | 100 | estimate | desktop-lpbf/fast-track/README.md, short answer (pump-purge in the cube: under 100 ppm) |
| `o2.pr266` | 100 | estimate | analysis/out/configurations/configurations.csv row PR266, from PR 266's branch: README.md §4: under 100 ppm, ideally about 10 |
| `oshcut.rush` | 2285.82 | quoted | desktop-lpbf/fast-track/quotes/quotes.csv (OSH Cut, FT-1 flat set, Priority Rush) |
| `oshcut.std` | 1576.44 | quoted | desktop-lpbf/fast-track/quotes/quotes.csv (OSH Cut, FT-1 flat set, Standard) |
| `pieces.flat` | 25 | computed | desktop-lpbf/fast-track/flat/README.md and flat/out/ |
| `pieces.total` | 62 | computed | desktop-lpbf/fast-track/flat/README.md and flat/out/ |
| `pr266.bought` | (0.0, 0.0) | computed | video/decision/data/machines.csv row PR266: bought parts plus the monitoring set |
| `pr266.cost` | (123500.0, 196000.0) | computed | analysis/out/configurations/configurations.csv row PR266, from PR 266's branch: desktop-lpbf/bom.csv, 71 lines, all new (2026-12-09) |
| `pr266.cost_used` | (90000, 152000) | computed | analysis/out/configurations/configurations_long.csv PR266 cost_used_parts, from PR 266's branch: desktop-lpbf/cost-scenarios.md Short answer |
| `pr266.laser_weeks` | (10, 12) | listed | analysis/out/configurations/configurations.csv row PR266, from PR 266's branch: README.md §3.2: a new IPG YLR-500 arrives 10-12 weeks after the order |
| `pr266.shop` | (0.0, 0.0) | computed | video/decision/data/machines.csv row PR266: shop time at $65/h |
| `pr266.shop_h` | 359 | computed | analysis/out/configurations/configurations.csv row PR266, from PR 266's branch: README.md status block (74 machined parts, 2026-12-09) |
| `pr266.stock` | (0.0, 0.0) | computed | video/decision/data/machines.csv row PR266: stock for the made parts |
| `pr266.weeks` | (8.0, 14.0) | estimate | analysis/out/configurations/configurations.csv row PR266, from PR 266's branch: execution-plan.md §4.2, first prints counted from the design freeze (week 8-9 with a used laser, 13-14 with a new one) |
| `prc.price` | None | estimate | desktop-lpbf/fast-track/sourcing/2026-12-11-prc-candidates.md §1 (sold by quote) |
| `scs.cnc` | 3111 | quoted | desktop-lpbf/fast-track/quotes/quotes.csv (SendCutSend CNC, 9 pieces, model only) |
| `scs.flat` | 1290 | quoted | desktop-lpbf/fast-track/quotes/quotes.csv (SendCutSend, FT-1 flat set) |
| `spot_um` | 76 | computed | desktop-lpbf/fast-track/out/summary.md (optics: 5 mm beam, f = 254 mm, M2 1.1) |
| `start.P` | 255 | computed | desktop-lpbf/fast-track/process/README.md (AlSi10Mg starting set) |
| `start.v` | 1.25 | computed | desktop-lpbf/fast-track/process/README.md |
| `t3.bought` | (33263.78, 48355.91) | computed | video/decision/data/machines.csv row FT-1T3: bought parts plus the monitoring set |
| `t3.cost` | (42543.98, 67404.96) | computed | video/decision/data/machines.csv row FT-1T3: cost_total (fast_track.costs() option FT1 on today's parts.csv: FT-1 with the three-bar bed ) |
| `t3.orders` | (datetime.date(2027, 1, 20), datetime.date(2027, 3, 15)) | computed | video/decision/data/machines.csv row FT-1T3: the mock order schedule's FT-1 FIRST BARS |
| `t3.shop` | (8159.45, 16599.05) | computed | video/decision/data/machines.csv row FT-1T3: shop time at $65/h |
| `t3.shop_h` | (44, 90) | computed | desktop-lpbf/fast-track/README.md, short answer |
| `t3.stock` | (1120.75, 2450.0) | computed | video/decision/data/machines.csv row FT-1T3: stock for the made parts |
| `t3.weeks` | (4.8, 12.3) | computed | video/decision/data/machines.csv row FT-1T3: first_bars_weeks |
| `xom.calls` | 17225.08 | computed | desktop-lpbf/fast-track/fab/out/xometry/totals.json: in_time.cheapest_mix_usd (the run's calls) |
| `xom.calls_bought` | 31 | computed | desktop-lpbf/fast-track/fab/out/xometry/totals.json: in_time.bought_xometry |
| `xom.calls_usd` | 6970.2 | quoted | desktop-lpbf/fast-track/fab/out/xometry/totals.json: in_time.xometry_usd |
| `xom.fastest` | 32465.05 | quoted | desktop-lpbf/fast-track/fab/out/xometry/totals.json: fastest.all_xometry_usd |
| `xom.hours` | (319.4, 155.8) | computed | desktop-lpbf/fast-track/fab/out/xometry/totals.json: in_time: all_in_house_h_expected, in_house_h_expected |
| `xom.in_hand_least` | 2027-01-06 | quoted | video/decision/data/made_parts.csv route e: in_hand_note (Xometry's arrival at its least expensive option, as quoted on Dec 11) |
| `xom.in_house` | 21690.88 | computed | desktop-lpbf/fast-track/fab/out/xometry/totals.json: least.all_in_house_usd (the fab plan's hours at $65/h, plus SendCutSend for the sheet pieces) |
| `xom.in_time` | {'usd': 17225.08, 'xometry': 31, 'sendcutsend': 9, 'made': 34, 'shop_usd': 9597} | computed | desktop-lpbf/fast-track/fab/out/xometry/totals.json: in_time: the cheapest option that arrives by each piece's need date |
| `xom.least` | 15935.58 | quoted | desktop-lpbf/fast-track/fab/out/xometry/totals.json: least.all_xometry_usd (cheapest lead time) |
| `xom.not_priced` | 2 | quoted | desktop-lpbf/fast-track/fab/out/xometry/totals.json: not_priced.pieces (the two Macor standoffs) |
| `xom.pieces` | 74 | quoted | desktop-lpbf/fast-track/fab/out/xometry/totals.json: least.pieces (of 76; the two Macor pieces not offered) |
| `xom.standard` | 24200.84 | quoted | desktop-lpbf/fast-track/fab/out/xometry/totals.json: standard.all_xometry_usd |
