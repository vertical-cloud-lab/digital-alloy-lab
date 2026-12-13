# The recommended laser-and-optics purchase

Made by [`build_options.py`](../build_options.py) from [`options.csv`](../options.csv): the used Seoul YLR-300-AC with its affixed collimator (5 mm if standard: ask) and the fast track's used head, lens and card, which the README's "In short" recommends. Costs include shipping and Utah tax where the row does; lead is the longest row's. Not included: the CW-5000DI recirculator for the head and the beam dump (the cooling run, #411, about $500), the 120 V circuit, and the parts other runs price.

| Row | What | Cost low / expected / high, $ | Lead days low / expected / high | Safety |
|---|---|---|---|---|
| LO-LAS-02 | IPG YLR-300-AC, used, sold as is (eBay, Seoul) | 4,266 / 4,583 / 4,883 | 7 / 12 / 28 | yes |
| LO-COL-01 | IPG affixed collimator (part of the laser; 5 mm if standard: ask the seller) | 0 / 0 / 0 | 0 / 0 / 0 | yes |
| LO-HEAD-01 | SCANLAB hurrySCAN 25, used (eBay, Leander TX) | 1,340 / 1,440 / 1,740 | 4 / 8 / 14 | yes |
| LO-LENS-01 | LINOS 4401-288-000-20, f = 254.4, used (eBay) | 540 / 580 / 730 | 4 / 8 / 14 | yes |
| LO-CARD-01 | SCANLAB RTC4 PCIe, used (eBay, Sacramento) | 349 / 375 / 525 | 4 / 8 / 14 | yes |
| LO-WIN-01 | Edmund 29-621 NIR II cover slides, two (optional) | 1,510 / 1,622 / 1,822 | 6 / 13 / 42 | yes |

- **Laser, collimator, head, lens and card:** $6,495 / $6,978 / $7,878, 7 / 12 / 28 days.
- **With the NIR II slides:** $8,005 / $8,601 / $9,701, 7 / 13 / 42 days.

## Before ordering

From the README's questions and conditions (nothing here has been asked or sent):

- **LO-LAS-02, sold as is:** ask the seller what caused the "Error: Fiber Interlock" on its display in one photo, and whether it clears with the collimator connected; for a photo of the fiber's end (the collimator, 5 mm if IPG's standard) and its window; its hours, and whether it was seen lasing, with a power reading; and the mains cord's length. The cord ends bare, so an electrician fits a NEMA 5-20P (a 6-20P on plan C's 208 V). Its label reads 1,250 VA: 10.4 A at 120 V.
- **LO-HEAD-01:** ask the focal length of the lens in its input turret, and whether both axes were seen moving. The spots and back-reflection margins assume IPG's collimated 5 mm beam into the head, so check with the guide laser that the beam leaves the turret collimated, or take the lens out. The focus and spot at power come from S2's focus ladder, in the closed box.
- **LO-LENS-01:** ask for photos of both faces (scratches or burn marks) and its reflectance at 1070-1080 nm (it is coated for 1064 nm).
- **LO-CARD-01:** check the PC can run SCANLAB's RTC4 driver, and install it before the card arrives: its current package lists Windows 10, 8 and 7, not 11.
- **Facilities:** two 120 V 20 A circuits (or the controls run's plan C at 208 V); and for the recirculator, whether it may share 1PA-12 with the laser (16.02 A by the Seoul unit's label, just over 16 A), with the PC and monitor on the counter circuit 1PA-20 (the controls run's `EL-CIRC-BORROW-RECIRC`); otherwise, and on plan C, it goes on 1PA-20, a GFCI circuit whose trip stops the build.
- **At S2, in the closed box:** measure the laser's output at 100 % into the dump (the controls run's `ftctl` checks each program against it). On arrival, check only what needs no emission. The recommended defocused set needs the full 300 W at the laser, 261 W at the powder with the optics as drawn.
