"""The back-reflection keep-out the scan programs are laid out for: one setting, read by the generators
(scan_program.py, optics_t3.py) and by check_programs.py.

KEEPOUT_MM: no vector above KEEPOUT_ABOVE_W comes closer than this to the lens axis, anywhere along its length. It is
the process plan's rule while the head is level (process/README.md §2.2, "Until the head is tilted"; Sterling, Dec 30:
the head stays level): with the head level, a melt pool returns about 4.1 W into the fiber's core at 16-20 mm from the
axis and about 0.9 W beyond 30 mm, at 400 W (analysis/optics/back-reflection/README.md §10.4, a model). It stays at
30 mm until IPG answers whether this laser has back-reflection protection (asked; IPG is closed until Jan 4) and
decision 2 is made.

It is separate from the scan controller's own keep-out, config.BackReflection.r_min_mm (15 mm), which the supervisor
and the driver enforce on every layer: that one is not changed here.

The lens axis is where config.Scan's offsets put it: (0, -30) in the machine frame (cad/ft_model.py P['axis_off']).

Set KEEPOUT_MM (or pass --keepout to the generators and the check) to lay out and check the programs for another
radius: `python scan_program.py --keepout 15` writes the 15 mm versions under out/keepout15/.
"""
KEEPOUT_MM = 30.0             # mm about the lens axis, until IPG answers and decision 2 is made
KEEPOUT_ABOVE_W = 50.0        # W: vectors at or below this power may lie inside it (rung 1's two 50 W lines)
AXIS = (0.0, -30.0)           # the lens axis in the machine frame (config.Scan: x_offset_mm, y_offset_mm)
