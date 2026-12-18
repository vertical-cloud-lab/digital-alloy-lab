# Lifting the laser onto the bench (#494)

This plan covers beats 5.0014 and 5.0028 of the every-step video, both "not planned: how the 50 kg laser is lifted onto
the 36 in. bench".

The laser and its crate (labels per number):

- **The chassis:** 6U, 19 in., 448 × 497 × 266 mm, water-cooled (source: IPG's YLR datasheet and brochure, in
  `../cad/vendor/laser-optics/FIDELITY.md`).
- **The mass: about 50 kg** (source: IPG's YLR-SM brochure, for the 500 W SM unit).
- **The crate:** the seller lists it at 100 lb and 26 × 30 × 16 in. (source: OCO Industrial's listing, in
  `../execution-plan.md`). The two figures disagree, since a 50 kg laser can't ship at 45 kg crated, so this plan
  takes the larger. Weigh the crate when it comes.
- **Its place:** the bench's left end, back to the wall (beat 5.0028; `ft_fixture.EQUIP`: x −838 to −390,
  y −127 to 367 mm).

## Under the cap

FT-1's hardware has a $35,000 cap with $71 left ([`../budget-35k/`](../budget-35k/README.md)), so nothing for the lift
is bought now:

- **The cart: borrow one** from a BYU shop or Facilities: a double-scissor cart that rises past 36 in. and takes
  500 lb or more. Buying one (about $313) waits for a later budget (`option` in [`bom-rows.csv`](bom-rows.csv)).
- **The foam, straps and shims: lab stock.** If they have to be bought, their $15–30 (estimate) fits in the $71 left.
- **If no cart can be had,** the two-stage lift (§1, "Without a cart") needs EHS's agreement first.

## Short answer

- **Use a lift table, not a two-person lift.**
  - A double-scissor hydraulic cart that rises past 36 in. takes the laser from the crate's height to the bench top,
    and the laser slides across. Nobody lifts it more than a few inches.
  - Single-scissor carts stop at about 30 in. A 500 lb double-scissor cart that rises to 50 in. lists at about $313
    (VEVOR, a Walmart listing seen in a search on 2026-12-17). Borrowing one from a BYU shop is just as good.
- **Why not two people:** carried straight from the crate to the bench, each person takes about 25 kg. That is over
  NIOSH's 23 kg load constant on its own. With this lift's geometry, the recommended weight limit per person is
  13.7 kg, a lifting index of 1.8 (calc, §2).
- **Hold it by the bottom.** Lift from under the chassis's bottom edges or slide it. Don't carry it by the 19 in.
  rack handles on the front: they are for sliding the unit in a rack (estimate; check IPG's user guide on arrival).
- **The fiber.**
  - Coil the 5 m armored process fiber at no less than 200 mm radius (IPG's minimum under tension, user guide
    P21-010078 p. 92), so 400 mm across or more, and keep the collimator's cap on.
  - Strap the coil on foam to the top of the chassis before it moves. Never let it hang or take any load.
  - A third person minds it throughout.
- **People:** three, two to move the laser and one for the fiber and the cart. About 30 minutes (estimate).
- **Order:** the bench is assembled, leveled and anchored, and B8's inserts are in, before the laser comes in. The B4
  chocks go on after it is in place.

## 1. The plan

| Step | What | Who |
|---|---|---|
| 0 | **Before delivery.** The bench is built, leveled and anchored ([`bench-assembly.md`](bench-assembly.md)), and B8's threaded inserts are in the maple. The laser's outline is marked on the bench in tape from the CAD's placement. The floor from the door to the bench's front edge is clear. The lift cart is in the room. | 1 |
| 1 | **Receive.** Photograph the crate and any tip or shock indicators before signing for the LTL delivery. Bring it to CB 154 on a pallet jack or flat cart, and set it down at the bench's front, near the laser's place. | 2 |
| 2 | **Open the crate.** Take off the lid and the top foam. Find the fiber and its collimator end, and check its cap. If the crate's side panel is screwed on, take that panel off, so the laser can slide out level instead of being lifted over the side. | 2 |
| 3 | **Secure the fiber.** Coil it at 400 mm across or more, pad the coil with foam, and strap it with soft hook-and-loop straps to the top of the chassis. Cap the water ports if they aren't capped. | 1 |
| 4 | **Onto the cart.** Lower the cart's table to the crate floor's height and lock its casters. Slide the laser out onto the table. If it has to be lifted, it is a short lift of 15–25 cm, two people, hands under the bottom edges, knees bent, no twisting. | 2 + 1 on the fiber |
| 5 | **Raise.** Raise the table to 5–10 mm above the bench top (914 mm). Roll it, slowly, against the bench's front edge in front of the laser's place, and lock the casters. | 1 + 1 steadying |
| 6 | **Slide it on.** Push the chassis straight back across the table edge and the maple to its taped outline. That takes about 200 N, two people pushing (calc: 0.4 × 50 kg × 9.81, rubber feet on maple, estimate). Keep a hand on the fiber coil the whole way. | 2 + 1 |
| 7 | **Chocks (B4).** Fit the six chocks 2 mm off the chassis with 2 mm shims as spacers, screws into B8's inserts at B4's torques ([`bench-assembly.md`](bench-assembly.md) §2). Then take the shims out. | 1 |
| 8 | **Route the fiber** along the CAD's path, its bends at R145 (`../cad/out/checks.md`: over the 100 mm unstressed minimum), laid without tension. No water and no power yet: water goes in before power, with the loop (chapter 6). | 1 |

**Without a cart** (if none can be had): two people lift from the bottom edges and a third minds the fiber. Go in two
stages through a sturdy platform about 18 in. high, such as a flat cart with its brakes on, so that no one lift
travels more than about 45 cm. That still puts about 25 kg on each person, over NIOSH's load constant. EHS should
agree to it first.

## 2. The lift by the NIOSH equation (calc)

Revised NIOSH lifting equation, applied per person for a lift straight from the crate to the bench by two people
sharing the load equally. NIOSH has no equation for team lifts, so this is an approximation.

| Factor | Value | Multiplier |
|---|---|---:|
| Load constant | 23 kg | – |
| Horizontal reach H | 30 cm (hands at the chassis's near bottom edge; estimate) | HM = 25/H = 0.83 |
| Start height V | 25 cm (the chassis's bottom in a crate on a pallet; estimate) | VM = 1 − 0.003·\|V − 75\| = 0.85 |
| Vertical travel D | 68 cm (to the bench top at 93 cm) | DM = 0.82 + 4.5/D = 0.89 |
| Twist | none | AM = 1.0 |
| Frequency | one lift | FM = 1.0 |
| Coupling | fair (no handles meant for lifting) | CM = 0.95 |
| **Recommended weight limit per person** | | **13.7 kg** |
| **Lifting index**, 25 kg each | | **1.8** (over 1: a raised risk) |
| Lifting index, one person (50 kg) | | 3.6 (high) |

With the cart, the only lift is step 4's short one, and none if the crate's side opens.

## 3. Parts

| Item | Price | Basis |
|---|---|---|
| Hydraulic double-scissor lift cart, 500 lb or more, rises to 36 in. or more (for example VEVOR's 50 in. model), or one borrowed | about $313, or nothing if borrowed | search snippet, Walmart listing, 2026-12-17 |
| Foam and soft hook-and-loop straps for the fiber coil, 2 mm shim stock for the chocks | $15–30 | estimate |

The cart row is in [`bom-rows.csv`](bom-rows.csv) as optional, since one may be borrowed.

## 4. Open

- The laser's real mass and its crate (§ intro). Weigh it when it comes.
- IPG's handling guidance for this chassis. Read the user guide's handling section on arrival, before step 4.
- Whether BYU's shops lend a lift cart that reaches 36 in.
- EHS's view, if the cart route isn't possible.
