# FT-1 materials audit, part by part (Jan 2, 2027)

**Work in progress.** This folder is filled in as the audit goes. The request is in
[PR 294's comment of Jan 2](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294). It starts from
`claude/desktop-lpbf-fast-track` at 27653343 (PR 693 merged) and includes open PRs 680, 684, 692 and 694.

## Two lines that may change on Mon Jan 4

| Line | Now | Problem | Suggested change | Cost |
|---|---|---|---|---|
| `L287` | fiberglass rope, 1/8 in., the wiper round MK-04, MK-25 and the dose head | Glass fiber is about 6 times harder than 6061 (Vickers about 600 against 107) and brittle. It scores the Ø40.000 H7 bore (Ra 0.8) and sheds fibers into the powder. Patents on piston seals report both (Freemelt US 11214004, Boeing US 11897032, in `feed-piston/precedents/`). `feed-piston/out/cad/fit.md` already names PTFE braid as the alternative | Add a 1/8 in. square pure-PTFE braided packing (no lubricant, or PTFE dispersion only, rated 500 °F) and keep `L287`; try both at FT-0's first heat | about $20-25 |
| `L289` | polyester lacing tape, **wax finish** (Techflex LT2-S3-FB, A-A-52081 finish B), lacing the well block's heater and thermocouple leads | Finish B is 15-32 % microcrystalline wax. The leads run under and beside the 200 °C block at about 60-160 °C, in a heated argon box whose coolest surfaces are the window and the cover slide | Drop it (saves $74.15) and tie the bundle with the Kapton tape already on the list (`L172`, 3M 5413, rated 260 °C) or uncoated stainless ties | −$74.15 |

## Files

- [`inventory.md`](inventory.md): counts, the parts to change or watch, and where the sources disagree.
- [`inventory.csv`](inventory.csv): every made piece (79, from `fab/out/pieces.json`) and every Jan 4 line that isn't
  dropped (549), with its material, where it sits, what it touches, its temperature and a verdict.
- [`inventory.py`](inventory.py): makes both. Run `python3 desktop-lpbf/fast-track/audit-dec26/materials/inventory.py`.
