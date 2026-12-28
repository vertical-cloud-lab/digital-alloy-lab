"""Which gauge is the Wiegmann SSN4161208? A weight check.

For the FT-1 safety audit of Dec 26 (issue 664). Hubbell's current pages give no gauge, only "Weight: 24 lb"
(product page and spec sheet for SSN4161208). An older Wiegmann catalog page says 14 gauge for the SSN4 series.
This estimates the sheet weight at 16 and 14 gauge for a 16 x 12 x 8 in. body and door, with allowances for the body's
return flange, the door's lip, mounting feet, hinge and clamps. It is a plausibility check, not a measurement.
"""
RHO = 0.289          # lb/in3, 304
body = 16 * 12 + 2 * 16 * 8 + 2 * 12 * 8          # back and four sides, in2
door = 16 * 12
flanges = 2 * (16 + 12) * 1.25 + 2 * (16 + 12) * 0.75    # body's rolled lip about 1.25 in., door's lip on three or four sides about 0.75 in.
feet = 4 * 2 * 1.5                                  # four external mounting feet, about 2 x 1.5 in. each
area = body + door + flanges + feet
hardware_lb = (1.5, 3.0)                            # hinge, four clamps and screws, hasp, gasket, collar studs
for name, t in (("16 ga (0.0625 in. US Standard)", 0.0625), ("14 ga (0.0781 in. US Standard)", 0.0781), ("12 ga (0.1094 in.)", 0.1094)):
    sheet = area * t * RHO
    print(f"{name}: sheet {sheet:.1f} lb, with hardware {sheet + hardware_lb[0]:.1f}-{sheet + hardware_lb[1]:.1f} lb  (catalog: 24 lb)")
print(f"sheet area counted: {area:.0f} in2")
