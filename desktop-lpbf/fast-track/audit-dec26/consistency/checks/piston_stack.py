"""Does the BYU-built screw piston fit between the box and the bench top? (finding C-13)

Own arithmetic from catalog sizes, no repo code. Heights from PR 294 (499a3a4) cad/ft_model.py:
  powder plane 62.7 mm above the box's inside floor (P["bed_floor"]); box wall 1.905 mm; bench top at z = -272.6 mm
  ("leaves a 10 mm riser under the X-VSR20A").
Drive as PR 294's budget-35k/README.md describes it: SFU1204 screw with BK10/BF10 supports, a jaw coupler and a
closed-loop NEMA 17, hung vertically beside the well with the motor in line with the screw.
"""
import json

Z_BOX_UNDER = -(62.7 + 1.905)      # underside of the box floor
Z_BENCH = -272.6
GAP_TOP = 7.4                      # BK10 lock nut to the box underside (PR 562 build-modules/cad/README.md)
COUPLER = 30.0                     # 8 x 8 mm jaw coupler, typical length 25-30 mm
MOTOR = 48.0 + 20.0                # NEMA 17, 48 mm body, plus about 20 mm of encoder cap (17HS19-class closed loop)
OVER_SCREW = 12.0                  # motor-side journal of the screw kit left outside the support (typical 10-15)

room = Z_BOX_UNDER - Z_BENCH
out = {"room_box_underside_to_bench_top_mm": round(room, 1), "cases": []}
for screw in (200.0, 250.0):
    # the kit's overall screw length includes both journals; the coupler and motor add below it
    need = GAP_TOP + screw + COUPLER + MOTOR - OVER_SCREW
    out["cases"].append({"screw_mm": screw, "drive_length_mm": round(need, 1),
                         "below_bench_top_mm": round(need - room, 1)})
out["stroke_from_200mm_screw_mm"] = "about 85 (200 less two supports, the nut and its housing)"
print(json.dumps(out, indent=1))
