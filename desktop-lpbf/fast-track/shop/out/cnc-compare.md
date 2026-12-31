# Buy or make: the CNC pieces on the path to FT-1 (`cnc_compare.py`)

No shop access Dec 18 - Jan 5 (issue 455, follow-up of Dec 16). Each piece: SendCutSend CNC (the Dec 16 live price and date; 6061 only, ±.005″, no drawing), Xometry (with the drawing's tolerances: the Dec 17 re-quote and Xometry's own dates for the six pieces it makes, else the Dec 11 price with arrival estimated, Jan 4 at the earliest), or made in 117 EB from Jan 6 (scenario C, everything made here). Prices are at FT-1's quantity.

Dates count BYU's ordering lag (`byu_orders.py`, Sterling's comment of Dec 17): approved Thu Dec 17, the ME office places the order Fri Dec 18, and the vendor's clock starts then. On Sterling's card it starts Thursday; the totals give both.

| Piece | State | Qty | Tightest callout | Make: hours (low / exp. / high), done | SendCutSend now | Xometry now (Dec 17 or Dec 11 price) | Recommendation |
|---|---|---:|---|---|---|---|---|
| MK-09c Angle brackets, plates to the cross-beams… | S1 | 4 | ±.005″ (standard) | 1.8 / 3.7 / 5.2 h, Wed Jan 6 | $531.28, Wed Dec 23 | $313.60 standard, about Mon Jan 4 | **SendCutSend now**: holds its tolerances and arrives Wed Dec 23, before Jan 4 (Xometry's economy is $183 but arrives about Jan 7) |
| MK-09g Head-plate gussets over the input stack… | S1 | 2 | ±.005″ (standard) | 2.0 / 4.9 / 7.2 h, Wed Jan 6 | $96.08, Wed Dec 23 | $264.42 standard, about Mon Jan 4 | **SendCutSend now**: holds its tolerances and arrives Wed Dec 23, before Jan 4 |
| MK-22b Collimator adapter on the hurrySCAN's input… | S1 | 1 | ±.0005″ x1 | 2.1 / 4.0 / 5.7 h, Wed Jan 6 | $381.05, Wed Dec 23 (holds only ±.005″; the drawing has ±.0005″ on 1 feature) | $466.88 standard, about Mon Jan 4 | **make in January**: its bore is cut to the collimator's largest measured diameter + 0.03 (the drawing), and the collimator comes with the laser (L1, about Dec 30) |
| MK-02a Window ring Ø120, Ø100.5 seat (box) | S2 | 1 | ±.0005″ x1 | 2.7 / 4.6 / 10.3 h, Thu Jan 7 | $400.51, Wed Dec 23 (holds only ±.005″; the drawing has ±.0005″ on 1 feature) | $195.81 economy, about Tue Jan 5 | **Xometry now**: economy arrives about Tue Jan 5 for $196; the shop would finish it Thu Jan 7, after Jan 6, for 4.6 h |
| MK-02b Window retaining flange Ø120… | S2 | 1 | ±.001″ x2 | 1.9 / 3.9 / 5.5 h, Thu Jan 7 | $392.29, Wed Dec 23 (holds only ±.005″; the drawing has ±.001″ on 2 features) | $194.57 economy, about Tue Jan 5 | **Xometry now**: economy arrives about Tue Jan 5 for $195; the shop would finish it Thu Jan 7, after Jan 6, for 3.9 h |
| MK-10a Beam tube center section, long (box), Ø95… | S2 | 1 | ±.002″ x4 | 3.3 / 6.6 / 9.6 h, Thu Jan 7 | $871.83, Mon Dec 28 (holds only ±.005″; the drawing has ±.002″ on 4 features) | $1,018.49 standard, about Tue Jan 5 | **make in January**: the shop finishes it Thu Jan 7, 1 working day after Jan 6; the cheapest Xometry tier in time costs about $1,000 |
| MK-10c Lens collar with the tube's upper spigot Ø87… | S2 | 1 | ±.002″ x1 | 2.5 / 5.4 / 7.8 h, Thu Jan 7 | $715.28, Mon Dec 28 (holds only ±.005″; the drawing has ±.002″ on 1 feature) | $707.62 standard, about Wed Jan 6 | **make in January**: the shop finishes it Thu Jan 7, 1 working day after Jan 6; the cheapest Xometry tier in time costs $708 |
| MK-06a Piston rod, box (84.6 long) | FT-0 | 1 | ±.001″ x2 | 3.2 / 6.4 / 9.3 h, Fri Jan 8 | not 6061 | $688.34 standard, about Wed Jan 6 | **make in January**: the shop finishes it Fri Jan 8, 1 working day after Jan 7; the cheapest Xometry tier in time costs $688 |
| MK-04 Heater plate | FT-0 | 1 | ±.0005″ x3 | 2.7 / 7.0 / 10.3 h, Fri Jan 8 | $226.77, Wed Dec 23 (holds only ±.005″; the drawing has ±.0005″ on 3 features) | $222.23 economy, about Tue Jan 5 | **Xometry now**: economy arrives about Tue Jan 5 for $222; the shop would finish it Fri Jan 8, after Jan 7, for 7.0 h |
| MK-03s Macor standoffs (4) | FT-0 | 4 | ±.001″ x1 | 2.3 / 2.2 / 3.5 h, Fri Jan 8 | not 6061 | no Macor at Xometry | **make in January**: the shop finishes it Fri Jan 8, 1 working day after Jan 7 |
| MK-05 Substrate discs (10) | FT-0 | 10 | ±.0005″ x2 | 2.9 / 5.1 / 7.1 h, Fri Jan 8 | $1,603.30, Tue Dec 29 (holds only ±.005″; the drawing has ±.0005″ on 2 features) | $268.17 economy, about Tue Jan 5 | **Xometry now**: economy arrives about Tue Jan 5 for $268; the shop would finish it Fri Jan 8, after Jan 7, for 5.1 h |
| MK-07 Rod gland plate, 2 x AS568-112 rod seals | FT-0 | 1 | ±.0005″ x3 | 3.0 / 6.1 / 13.4 h, Fri Jan 8 | $155.49, Wed Dec 23 (holds only ±.005″; the drawing has ±.0005″ on 3 features) | $203.46 economy, about Tue Jan 5 | **Xometry now**: economy arrives about Tue Jan 5 for $203; the shop would finish it Fri Jan 8, after Jan 7, for 6.1 h |
| MK-19b Camera port block: Ø50 flange, Ø30.5 boss bored… | FT-0 | 2 | ±.0005″ x2 | 3.4 / 3.4 / 4.5 h, Fri Jan 8 | $435.14, Mon Dec 28 (holds only ±.005″; the drawing has ±.0005″ on 2 features) | $2,537.76 expedite, about Mon Jan 4 | **make in January**: the shop finishes it Fri Jan 8 (anodized after first tracks), 1 working day after Jan 7; the cheapest Xometry tier in time costs about $2,500 |
| MK-21a Light-port block: 46 x 46 x 6 flange, Ø36 boss… | FT-0 | 2 | ±.0005″ x2 | 3.5 / 3.5 / 4.7 h, Mon Jan 11 | $411.64, Mon Dec 28 (holds only ±.005″; the drawing has ±.0005″ on 2 features) | $1,378.74 expedite, about Mon Jan 4 | **make in January**: the shop finishes it Mon Jan 11 (anodized after first tracks), 2 working days after Jan 7; the cheapest Xometry tier in time costs about $1,500 |
| MK-03 Well block, 40.00 H7 bore | FT-0 | 1 | ±.0005″ x2 | 2.4 / 5.4 / 13.0 h, Fri Jan 8 | $410.52, Wed Dec 23 (holds only ±.005″; the drawing has ±.0005″ on 2 features) | $250.57 economy, about Tue Jan 5 | **Xometry now**: economy arrives about Tue Jan 5 for $251; the shop would finish it Fri Jan 8, after Jan 7, for 5.4 h |
| MK-15c Rod-end block: rod clamp, lead pocket, AE face | FT-1 | 1 | ±.0005″ x2 | 2.8 / 6.8 / 9.9 h, Mon Jan 11 | $356.14, Wed Dec 23 (holds only ±.005″; the drawing has ±.0005″ on 2 features) | $244.28 economy, about Mon Jan 11 | **make in January**: the shop finishes it Mon Jan 11, by Jan 11; Xometry's economy ($244, about Jan 11) is the fallback if January's shop time runs short |

## Totals

- **SendCutSend now:** MK-09c, MK-09g: $627 at FT-1's quantities (each piece's price is in the table), in hand Wed Dec 23.
- **Xometry now:** MK-02a, MK-02b, MK-04, MK-05, MK-07, MK-03: about $1,500 at FT-1's quantities (each piece's price is in the table), in hand Tue Jan 5.
- **SendCutSend now, on Sterling's card (placed Thu Dec 17):** $627, in hand Tue Dec 22.
- **Xometry now, on Sterling's card (placed Thu Dec 17):** about $1,500, in hand Mon Jan 4 (the cheapest tiers still in time from Thursday).
- **Made in 117 EB from Jan 6:** MK-22b, MK-10a, MK-10c, MK-06a, MK-03s, MK-19b, MK-21a, MK-15c: 38.3 h expected.

## How each piece was called

1. SendCutSend, when it holds the piece's tolerances (±.005″ or looser) and arrives by the date assembly needs the piece.
2. Xometry, when the shop would be late and the cheapest Xometry tier that arrives in time costs at most 1.5 times the shop's hours at $65/h, or $250 more.
3. The shop, when it finishes the piece no more than 2 working days after the need date.
4. Otherwise Xometry's cheapest tier that beats the shop at no more than twice its cost; otherwise the shop.

Need dates: S1 Mon Jan 4, S2 Wed Jan 6, FT-0 Thu Jan 7, FT-1 Mon Jan 11. MK-22b stays in the shop whatever the price: its bore is cut to the measured collimator. MK-19b and MK-21a count as done at their last shop session, with the black anodize after first tracks (a decision to confirm). The six pieces bought from Xometry were quoted again on Dec 17 (Q45-2968-7519; set MK-05 to 10 before checkout); the rest keep their Dec 11 quotes. The SendCutSend reads, with their times, are in [`sendcutsend-cnc-2026-12-16.csv`](sendcutsend-cnc-2026-12-16.csv), with a screenshot of each in [`sendcutsend-cnc-2026-12-16/`](sendcutsend-cnc-2026-12-16/) (`<piece>_q<quantity>.jpg`). Its prices include the default media-blast finish; MK-19b and MK-21a were read with black anodize.
