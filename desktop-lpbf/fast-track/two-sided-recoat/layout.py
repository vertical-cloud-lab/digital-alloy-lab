#!/usr/bin/env python
"""How much stage travel and well block a two-sided recoat needs on FT-1's beds (issue 422).

A two-sided layer needs, at each end of the plate, a place where the next dose lands that the cord crosses before the
plate, and a place where the cord leaves the excess after the plate. From the plate outward the dose has to come first
and the overflow slot second: with the slot between them, the cord would push the next dose into the slot before it
reached the plate. And while the laser scans, the carriage waits at an end, so everything on it has to sit clear of the
plate there. Both rules push the carriage's ends out past today's one-sided parks.

All lengths in mm along x from the plate's center; the layouts are mirrored about it. The inputs are the CAD's
(cad/ft_model.py of 2026-12-12) and ftctl's (control/ftctl/config.py):

- T3: plate 112 long (p 56); well block 136 (68); overflow slot 58-63, +x only, 5 wide; hopper 30 wide (x), its cord
  2 mm behind its wall, so 17 behind the outlet; parks -64 (outlet 8 outboard of the plate) and +76.5 (cord 1.5 into
  the slot); X-LSM150B-E03, 152.4 travel, mid-travel at x 6.25.
- Ø40: plate 40 (p 20); block 80 (40); slot 22-29, +x only, 7 wide; hopper 20 wide, cord 12 behind the outlet; parks
  -31.1 and +35.5; X-LSM150B-E03 (FT-1) or X-LSM100B-E03, 101.6 travel, mid-travel at x 5.0 (FT-1V).

Rules, from today's design:
- clearance at the lasing park: the cord (3 mm, at the powder plane) 2 mm off the plate's edge, the hopper's body
  5 mm off it (today's right park: the cord's edge at 58, the hopper's wall at 61.5);
- the dose starts 8 mm outboard of the plate's edge (the T3's left park today; the Ø40 doses 11.1 out, parked);
- the trailing cord ends a stroke at least 1.5 mm into the far slot; 5 mm of block beyond each slot (the T3 today).

Layouts:
- B: one hopper with a cord on each side of its outlet, a slot each side, the dose pulsed on the move as the outlet
  crosses the land between the plate and the slot (the T3 doses on the move today; the Ø40 doses parked).
- C: the cord alone on a symmetric carrier (the cord under the carriage's center, its arm 8 mm each side), #354's
  doser line on a fixed bridge each side, laying its line 6 mm outboard of the plate (doser-line.md: x -62), the slot
  4 mm outboard of the line. T3 only: the doser line is drawn for the T3.
- D: one hopper with a cord each side and no overflow: the excess rides between the cords.
- E: two hoppers on the carriage, one each side of a single cord. Each stroke is dosed by the hopper ahead of the
  cord; at the end of a stroke that hopper is the inboard one, so its body sets the clearance, and its outlet sets
  where the next dose falls (the slot goes 2 mm outboard of that).

    python layout.py        # out/layout.md, out/layout.csv
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

BEDS = {
    "t3": dict(p=56.0, block=68.0, slot_w=5.0, hl=30.0, cord=17.0, parks=(-64.0, 76.5),
               stages={"X-LSM150B (FT-1)": (152.4, 6.25)}),
    "d40": dict(p=20.0, block=40.0, slot_w=7.0, hl=20.0, cord=12.0, parks=(-31.1, 35.5),
                stages={"X-LSM150B (FT-1)": (152.4, 6.25), "X-LSM100B (FT-1V)": (101.6, 5.0)}),
}
CORD_R, CLEAR_CORD, CLEAR_BODY = 1.5, 2.0, 5.0
DOSE_OFF, INTO_SLOT, BEYOND = 8.0, 1.5, 5.0
X_LSM200B = 203.2           # Zaber X-LSM200B-E03, 104 mm/s, 25 N, $3,136, 1-5 days (zaber.com, 2026-12-12)


def layouts(key, b):
    p, c, w, hl = b["p"], b["cord"], b["slot_w"], b["hl"]
    out = {"one-sided (as drawn)": dict(lo=b["parks"][0], hi=b["parks"][1], block=b["block"], note="as drawn")}

    # B: the carriage center is the hopper's outlet; cords at +-c
    s_in = p + DOSE_OFF + 1.0                       # slot's inner edge: the pulse starts over block, not over the slot
    hx = max(s_in + INTO_SLOT + c,                  # the trailing cord into the far slot
             p + CLEAR_CORD + CORD_R + c,           # the inboard cord clear of the plate
             p + CLEAR_BODY + hl / 2)               # the hopper's body clear of the plate
    out["B: one hopper, a cord each side, a slot each side"] = dict(
        lo=-hx, hi=hx, block=max(b["block"], s_in + w + BEYOND),
        note=f"slots at ±({s_in:g}-{s_in + w:g}); the dose pulsed on the move")

    # C: doser line each side, symmetric cord carrier (T3 only)
    if key == "t3":
        line = p + 6.0
        s_in = line + 4.0
        hx = max(s_in + w + 2.0,                    # the cord parks 2 mm past the slot, outboard of the next line
                 p + CLEAR_BODY + 8.0)              # the carrier's arm clear of the plate
        out["C: cord alone, a doser line each side, a slot each side"] = dict(
            lo=-hx, hi=hx, block=s_in + w + BEYOND,
            note=f"lines at ±{line:g}, slots at ±({s_in:g}-{s_in + w:g}); the cord's carrier made symmetric")

    # D: two cords, no overflow
    hx = max(p + 2.0 + c, p + CLEAR_CORD + CORD_R + c, p + CLEAR_BODY + hl / 2)
    out["D: one hopper, a cord each side, no overflow"] = dict(
        lo=-hx, hi=hx, block=max(b["block"], hx + 5.0),
        note="the excess rides between the cords; today's +x slot filled (a new block)")

    # E: two hoppers either side of one cord at the carriage center
    hx = max(p + CLEAR_BODY + c + hl / 2,           # the inboard hopper's body clear of the plate
             p + DOSE_OFF + c)                      # its outlet over the land
    dose = hx - c
    s_in = dose + 2.0
    hx = max(hx, s_in + INTO_SLOT)
    out["E: two hoppers, one cord between them, a slot each side"] = dict(
        lo=-hx, hi=hx, block=max(b["block"], s_in + w + BEYOND),
        note=f"dose points at ±{dose:g}, slots at ±({s_in:g}-{s_in + w:g}); a second hopper and vibrator")
    return out


def main():
    rows = []
    for key, b in BEDS.items():
        for name, L in layouts(key, b).items():
            lo, hi = L["lo"], L["hi"]
            travel = hi - lo
            fits = []
            for st, (tr, mid) in b["stages"].items():
                as_mounted = mid - tr / 2 <= lo and hi <= mid + tr / 2
                margin = (tr - travel) / 2
                if as_mounted:
                    fits.append(f"{st}: yes, as mounted")
                elif margin >= 0:
                    fits.append(f"{st}: only re-centered, {margin:.1f} spare each end")
                else:
                    fits.append(f"{st}: no ({travel - tr:.1f} short)")
            if not all(": yes" in f for f in fits) and travel <= X_LSM200B:
                fits.append(f"X-LSM200B: yes, {(X_LSM200B - travel) / 2:.1f} spare each end")
            rows.append(dict(bed=key, layout=name, carriage_from=round(lo, 1), carriage_to=round(hi, 1),
                             travel_mm=round(travel, 1), block_mm=round(2 * L["block"], 0),
                             block_now_mm=round(2 * b["block"], 0), fits="; ".join(fits), note=L["note"]))
    OUT.mkdir(exist_ok=True)
    with open(OUT / "layout.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    L = ["# Two-sided layouts: stage travel and well block (issue 422)", "",
         "Written by `layout.py`. Carriage = the carriage's center (the hopper's outlet in B and D, the cord in C and "
         "E), in mm from the plate's center, at its two ends. Block = the well block's length along x (today: T3 136, "
         "Ø40 80).", "",
         "| Bed | Layout | Carriage ends | Travel | Block | Fits | Notes |", "|---|---|---|---:|---:|---|---|"]
    for r in rows:
        L.append(f"| {r['bed']} | {r['layout']} | {r['carriage_from']:g} to {r['carriage_to']:g} | {r['travel_mm']:g} | "
                 f"{r['block_mm']:g} | {r['fits']} | {r['note']} |")
    (OUT / "layout.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
