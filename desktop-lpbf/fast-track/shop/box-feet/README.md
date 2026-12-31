# The Wiegmann box on FT-1's frame: trimming the feet and bolting it down (decision 8, option a)

**In progress (Dec 31, 00:30 UTC).** The simulation is done and pushed; the box's FE, the video and the work
instruction follow in this folder.

- [`feet_sim.py`](feet_sim.py): the maker's STEP of the Hubbell Wiegmann SSN4161208 placed on its feet in this branch's
  FT-1 model, the two back tabs sawn off, the hold-down drilled and bolted, every tool swept along its path, and a
  tolerance study. Results in [`out/feet_sim.json`](out/feet_sim.json).
- [`feet_geom.py`](feet_geom.py): the shared geometry (the box, the frame as drawn, the tools).
- [`build_ft1.py`](build_ft1.py): builds FT-1 from `cad/ft_model.py` into a BREP cache the other scripts read.

The maker's STEP is AutomationDirect's public download (`feet_geom.STEP_URL`, sha256 checked); it is not committed.
