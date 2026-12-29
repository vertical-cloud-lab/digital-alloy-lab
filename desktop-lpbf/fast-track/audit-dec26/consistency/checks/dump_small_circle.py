"""Is there a beam pattern for the S2 power check that every party to it allows?

Parties (all read on the files, 2026-12-28):
  - the dump that was bought (PR 294 README.md 3.2 item 4): a 6.0 mm lens, clear aperture 5.4 mm, 120 mm above the
    focal plane; set on the guide beam to +/-0.5 mm; 0.09 W on its rim at 0.5 mm off and 1.4 W at 1.0 mm off (400 W);
  - the board (PR 653 design/spec.md, permit P3): a gate-on stretch of 75 ms or more can latch the gate off;
  - the board's firmware (PR 556 control/ftctl/hw/xy2.py default_limits, xy2-100/PROTOCOL.md rules 5-8 and 13):
    no zero-length mark, no mark under 100 mm/s, no gate-on stretch over 67.77 ms on the S2 bed, and no power code
    over the 300 W ceiling of the default limits block;
  - PR 508's ladder (commission.py dump_circle_layer): a 10 mm circle at 1000 mm/s in 5 s lists;
  - PR 294's README: "Park the beam at the field's center".

A parked beam is a zero-length mark (refused). PR 508's 5 s list is one gate-on stretch (refused). What is left is a
small circle about the lens's center, in gate-on stretches under 67.77 ms. This script sizes it.
Pure Python; lens numbers from the makers' sheets (LINOS EFL 254.4 mm; Edmund 21-027 clear aperture 5.4 mm).
"""
import json
import math

EFL, H, CA, BEAM_IN = 254.4, 120.0, 5.4, 5.0
w = BEAM_IN * H / EFL / 2                  # 1/e2 radius at the lens plane, mm
GATE_S2 = 0.06777                           # s, PR 556's limit for the S2 bed
BOARD_MIN = 0.075                           # s, the board's shortest possible window (simulated in PR 653)
SPEED_FLOOR = 100.0                         # mm/s, PR 556's speed floor


def share_outside(r_off, r_ap, w, n=500):
    tot = out = 0.0
    g = [(-3 * w + 6 * w * (i + 0.5) / n) for i in range(n)]
    for x in g:
        for y in g:
            v = math.exp(-2 * (x * x + y * y) / (w * w))
            tot += v
            if (x + r_off) ** 2 + y * y > (r_ap * r_ap):
                out += v
    return out / tot


rows = []
for d in (0.5, 1.0, 2.0, 10.0):
    r = d / 2                               # worst case at the lens plane: a telecentric lens keeps the radius
    for centering in (0.0, 0.5):            # the README's centering tolerance added to the circle's radius
        off = r + centering
        rim = share_outside(off, CA / 2, w)
        for v in (100.0, 200.0, 1000.0):
            loop_s = math.pi * d / v
            loops = int(GATE_S2 // loop_s)
            rows.append(dict(circle_d_mm=d, centering_error_mm=centering, speed_mm_s=v,
                             rim_W_at_400W=round(400 * rim, 3), rim_share=round(rim, 5),
                             loop_ms=round(1e3 * loop_s, 2), whole_loops_in_one_gate=loops,
                             speed_ok=v >= SPEED_FLOOR, fits_gate=loops >= 1))
# The collimator's beam is 5 mm or 7.5 mm (read from its label at the unboxing). Everything above assumes 5 mm.
# The Jan 4 list carries a conditional 9 mm lens (Edmund 21-029, row "A35 alt") for the 7.5 mm case; its clear
# aperture is taken here as 90 % of its diameter, as the 6 mm lens's is (an assumption, not read from its sheet).
collimator = []
for beam_in in (5.0, 7.5):
    wb = beam_in * H / EFL / 2
    for lens, ca in (("6 mm lens (21-027), clear 5.4 mm", 5.4), ("9 mm lens (21-029), clear 8.1 mm assumed", 8.1)):
        for d, centering in ((0.0, 0.0), (0.5, 0.0), (0.5, 0.5)):
            rim = share_outside(d / 2 + centering, ca / 2, wb)
            collimator.append(dict(collimator_beam_mm=beam_in, beam_at_lens_mm=round(2 * wb, 2), lens=lens,
                                   circle_d_mm=d, centering_error_mm=centering, rim_W_at_400W=round(400 * rim, 3)))
out = dict(beam_at_lens_mm=round(2 * w, 2), gate_limit_ms_s2=1e3 * GATE_S2, board_min_ms=1e3 * BOARD_MIN, rows=rows,
           collimator=collimator)
open(__file__.replace(".py", ".json"), "w").write(json.dumps(out, indent=1) + "\n")
print("beam at the lens %.2f mm" % (2 * w))
print("d_mm  center_err  rim W at 400 W   loop ms at 100/200/1000 mm/s (loops in one 67.77 ms gate)")
for d in (0.5, 1.0, 2.0, 10.0):
    for c in (0.0, 0.5):
        sel = [r for r in rows if r["circle_d_mm"] == d and r["centering_error_mm"] == c]
        print("%4.1f  %4.1f  %10.3f   " % (d, c, sel[0]["rim_W_at_400W"]) +
              "  ".join("%.1f (%d)" % (r["loop_ms"], r["whole_loops_in_one_gate"]) for r in sel))
print("collimator  lens                                   circle  center_err  rim W at 400 W")
for c in collimator:
    print("%4.1f mm     %-38s %4.1f    %4.1f      %8.3f" % (c["collimator_beam_mm"], c["lens"], c["circle_d_mm"],
                                                            c["centering_error_mm"], c["rim_W_at_400W"]))
