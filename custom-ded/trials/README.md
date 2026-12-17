# Copper DED process trials on Mines' and Utah's machines (issue 513)

**Status: work in progress (draft PR).** This folder plans a process trial for the copper DED study
([issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469), [PR 471](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/471)):
set the process window for CuDED-1 on machines the lab can already use, with its own powder, before buying anything.
The task is [issue 513](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/513), ping 2 in
[`../pings/README.md`](../pings/README.md).

Nothing has been sent to Mines or Utah. The outreach drafts in [`outreach/`](outreach/) are for Sterling to send.

Planned contents:

- `machines.csv`: the three machines (Mines FormAlloy X2, Mines Fronius CMT cobot, Utah InssTek MX-Lab), every value with a source or labeled an estimate;
- `plan.py`: runs the PR 471 melt-pool model at each machine's spot, speed and layer height, and writes the test matrix;
- `matrix.csv`: every planned track, wall, cube and gradient, with its settings and the powder or wire it needs;
- `powder_budget.csv`: powder needed per test against the lots (0.5 kg at Utah; about 2 kg to fill the X2's hoppers);
- `shipping-and-handling.md`: Ni-bearing powder classification, packing, shipping and handling;
- `schedule.md` and `decision-map.md`: when, and what each result changes in CuDED-1;
- `outreach/`: one request per lab, plus material-transfer and shipping questions.
