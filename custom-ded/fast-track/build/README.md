# Copper DED fast track: order list, build sequence, commissioning and first wall (ping 11)

For [issue 523](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/523) (ping 11 of the copper DED study,
[issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469)), 2026-12-17. **Work in progress.**

**Status: nothing here has been ordered, built, quoted by a person, or reviewed by BYU's Laser Safety Officer (LSO),
EHS, Facilities or the Fire Marshal. No vendor was contacted.**

## Which pick

[`../README.md`](../README.md) has three picks. Its section 3 calls goal 1 (pulsed MIG in a booth) "the fast track",
but this ping's commissioning list (interlock tests, an O₂ purge curve, a power check) and its circuit check against
ping 1 (a 1 kW laser) fit the powder-fed pick, goal 3: `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400`, which
is CuDED-1 with an 800 W air-cooled source and a torch radiator in place of the 1 kW water-cooled source and the
chilled-water loop. Decision 9 in [`../../decisions.md`](../../decisions.md) also suggests skipping the arc fast track,
because the Mines trial gives the same walls at no capital, and only the powder machine can use the atomizer's powder.

So this folder builds the **goal 3 pick**, and also prices **goal 1's order list** (6 of its 11 lines are shared), in
case decision 9 goes the other way.

## Files (filled in as the run goes)

| File | What it is |
|---|---|
| `README.md` | this note |
