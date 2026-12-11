"""MK-22b's flange on the input plate (#363, child 1): places collimator_adapter() on input_stack()'s port as
ft_model.py does, then checks that each of the plate's 4 tapped holes (port_holes, child 2's recon/hs25/bp.py: a Ø70
circle on the stack's a and c axes) falls inside one of the flange's Ø4.5 clearance holes (its axis and a r 2.0 ring
round it, 4 mm up into the flange, all outside the solid) with flange round it for the M4 head to bear on (a r 3.0
ring, inside the head's Ø7, all in the solid), and that the adapter meets none of the stack's parts.

    python recon/mk22_holes.py
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]
import cadquery as cq  # noqa: E402
import lo_parts as LO  # noqa: E402

V = cq.Vector


def main():
    st = LO.input_stack()
    s_, u_, v_ = st["axes"]
    pp, pd_ = st["port"]
    port, dB = V(*pp), V(*pd_)
    ad = LO.place(LO.collimator_adapter(), port.toTuple(), s_, dB.cross(s_))
    print("adapter: volume %.0f mm3, %.0f g in 6061" % (ad.Volume(), ad.Volume() * 2.7e-3))
    ok = True
    for h in st["port_holes"]:
        q = V(*h) + dB * -4.0
        ring = [q + (s_ * math.cos(t) + v_ * math.sin(t)) * 2.0 for t in [k * math.pi / 4 for k in range(8)]]
        hits = int(ad.isInside(q, 1e-3)) + sum(ad.isInside(r, 1e-3) for r in ring)
        seat = sum(ad.isInside(q + (s_ * math.cos(t) + v_ * math.sin(t)) * 3.0, 1e-3)
                   for t in [k * math.pi / 4 for k in range(8)])
        ok &= hits == 0 and seat == 8
        print("tap at (%.1f, %.1f, %.1f): %d of 9 probe points in the hole's flange, %d of 8 seat points in it"
              % (*h, hits, seat))
    for k in ("plate", "block", "turret", "cell", "base", "rail", "mount", "mirror_glass"):
        vol = ad.intersect(st[k]).Volume()
        ok &= vol < 1e-3
        print(f"adapter x {k}: {vol:.3f} mm3")
    print("OK" if ok else "FAIL")


if __name__ == "__main__":
    main()
