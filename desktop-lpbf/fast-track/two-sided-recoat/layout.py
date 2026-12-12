#!/usr/bin/env python
"""How much stage travel and well block a two-sided recoat needs on FT-1's beds (issue 422).

A two-sided layer needs, on each side of the plate, a place where the next dose lands that the cord crosses before the
plate, and a place where the cord leaves the excess after the plate. The dose has to sit between the plate and the
overflow. If the overflow slot sat between them, the cord would push the next dose into the slot before it reached
the plate. That pushes the overflow slots outward and, with the cord riding 12-17 mm behind the hopper's outlet,
makes the carriage's ends longer than today's one-sided strokes.

All lengths in mm along x, from the plate's center. The inputs are the CAD's (cad/ft_model.py of 2026-12-12) and
ftctl's (control/ftctl/config.py):

- T3: plate 112 long (p 56); well block 136 long (68); overflow slot 58-63, +x only; hopper 30 wide with the cord
  2 mm behind its wall, so the cord is 17 behind the outlet; parks -64 (outlet 8 outboard of the plate) and 76.5
  (the cord 1.5 into the slot); X-LSM150B-E03, 152.4 travel with mid-travel at x 6.25.
- Ø40: plate 40 (p 20); block 80 (40); slot 22-29, +x only; hopper 20 wide, cord 12 behind the outlet; parks -31.1
  and 35.5; X-LSM150B-E03 (FT-1) or X-LSM100B-E03, 101.6 with mid-travel at x 5.0 (FT-1V).

Layouts (each mirrored about the plate's center):

- one-sided: as drawn.
- B: one hopper with a cord on each side of its outlet, a slot each side, and the dose pulsed on the move as the
  outlet crosses a land between the plate and the slot (the T3 already doses this way; the Ø40 doses parked today).
  The land is as wide as the T3's dose offset today (the outlet 8 mm outboard of the plate) plus 1 mm, so the pulse
  starts over block, not over the slot; the Ø40 is given the same 8 mm (it doses parked 11.1 mm out today). End of a
  stroke: the trailing cord 1.5 mm into the far slot; 5 mm of block beyond each slot, as the T3 has today.
- C: one cord (no hopper on the carriage) and #354's doser line on a fixed bridge each side, laying its line 6 mm
  outboard of the plate (doser-line.md, x -62); the slot 4 mm outboard of the line's center; the cord parks 2 mm past
  the slot. T3 only: the doser line is drawn for the T3.
- D: one hopper with a cord each side and no overflow: the excess rides between the cords. End of a stroke: the
  trailing cord 2 mm past the plate's edge; the next dose falls from the outlet there, so the block reaches 5 mm past
  the outlet.

    python layout.py        # out/layout.md, out/layout.csv
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

BEDS = {
    "t3": dict(p=56.0, block=68.0, slot=(58.0, 63.0), cord=17.0, parks=(-64.0, 76.5), dose_off=8.0, beyond=5.0,
               stages={"X-LSM150B (FT-1)": (152.4, 6.25)}),
    "d40": dict(p=20.0, block=40.0, slot=(22.0, 29.0), cord=12.0, parks=(-31.1, 35.5), dose_off=8.0, beyond=5.0,
                stages={"X-LSM150B (FT-1)": (152.4, 6.25), "X-LSM100B (FT-1V)": (101.6, 5.0)}),
}
X_LSM200B = 203.2           # Zaber X-LSM200B-E03, 104 mm/s, 25 N, $3,136 (zaber.com, 2026-12-12)


def layouts(b):
    p, c, (s0, s1) = b["p"], b["cord"], b["slot"]
    w = s1 - s0
    out = {}
    pl, pr = b["parks"]
    out["one-sided (as drawn)"] = dict(ends=(pl, pr), block=b["block"], note="as drawn")
    # B: two cords, a slot each side, the dose pulsed on the move over a land between plate and slot
    s_in = p + b["dose_off"] + 1.0
    hx = s_in + 1.5 + c
    out["B: two-cord hopper, slot each side"] = dict(
        ends=(-hx, hx), block=max(b["block"], s_in + w + b["beyond"]),
        note=f"slots at ±({s_in:.0f}-{s_in + w:.0f}); dose pulsed on the move")
    # C: doser line each side, one cord, a slot each side (T3 only)
    if "t3" == b.get("key"):
        line = p + 6.0
        s_in = line + 4.0
        cord_end = s_in + w + 2.0
        out["C: one cord, a doser line each side"] = dict(
            ends=(-cord_end + c, cord_end + c), block=s_in + w + b["beyond"],
            note=f"lines at ±{line:.0f}, slots at ±({s_in:.0f}-{s_in + w:.0f}); carriage still carries the cord "
                 f"{c:.0f} behind its center")
    # D: two cords, no overflow
    hx = p + 2.0 + c
    out["D: two-cord hopper, no overflow"] = dict(
        ends=(-hx, hx), block=max(b["block"], hx + 5.0),
        note="excess carried between the cords; today's +x slot filled (a new block)")
    return out


def main():
    rows = []
    for key, b in BEDS.items():
        b["key"] = key
        for name, L in layouts(b).items():
            lo, hi = L["ends"]
            travel = hi - lo
            fits = []
            for st, (tr, mid) in b["stages"].items():
                rng = (mid - tr / 2, mid + tr / 2)
                as_mounted = rng[0] <= lo and hi <= rng[1]
                margin = (tr - travel) / 2
                if as_mounted:
                    fits.append(f"{st}: yes, as mounted")
                elif margin >= 0:
                    fits.append(f"{st}: only re-centered, {margin:.1f} spare each end")
                else:
                    fits.append(f"{st}: no ({travel - tr:.1f} short)")
            if not all(f.split(": ")[1].startswith("yes") for f in fits) and travel <= X_LSM200B:
                fits.append(f"X-LSM200B: yes, {(X_LSM200B - travel) / 2:.1f} spare each end")
            rows.append(dict(bed=key, layout=name, carriage_from=round(lo, 1), carriage_to=round(hi, 1),
                             travel_mm=round(travel, 1), block_mm=round(2 * L["block"], 0),
                             block_now_mm=round(2 * b["block"], 0), fits="; ".join(fits), note=L["note"]))
    OUT.mkdir(exist_ok=True)
    with open(OUT / "layout.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    L = ["# Two-sided layouts: stage travel and well block (issue 422)", "",
         "Written by `layout.py`. Carriage = the hopper's (or the cord carrier's) center, in mm from the plate's "
         "center. Block = the well block's length along x (today: T3 136, Ø40 80).", "",
         "| Bed | Layout | Carriage ends | Travel | Block | Fits | Notes |", "|---|---|---|---:|---:|---|---|"]
    for r in rows:
        L.append(f"| {r['bed']} | {r['layout']} | {r['carriage_from']:g} to {r['carriage_to']:g} | {r['travel_mm']:g} | "
                 f"{r['block_mm']:g} | {r['fits']} | {r['note']} |")
    (OUT / "layout.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
