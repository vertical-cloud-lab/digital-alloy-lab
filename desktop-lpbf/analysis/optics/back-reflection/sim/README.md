# Back reflection and stray light: full beam-path simulation (issue 451, second pass)

Work in progress (started 2026-12-15, 18:30 UTC). This folder will hold a non-sequential ray trace of the fast-track
beam path, from the fiber end through the collimator, the two galvo mirrors, the f-theta lens and the window stack to
the plate, and back. It goes beyond [`../return_model.py`](../return_model.py) (the first study, PR 454) in four ways:

1. **The real beam path:** every surface from the fiber end to the plate, with positions from the CAD
   (`fast-track/cad/ft_model.py`), the LINOS F-Theta-Ronar's datasheet and the hurrySCAN 25's drawings, checked
   against the first study's numbers (342 W on axis, the tilt tolerances, the 16 mm rule).
2. **Surfaces with measured BRDFs:** polished, as-machined, bead-blasted, powder and the melt pool, including the
   pool's changing shape and the keyhole, mapped over the scan field against plate tilt, height and the head's offset.
3. **Ghosts and stray light:** every window and lens surface with its coating, and where the scattered light lands in
   the box, with heat fluxes on the window ring, seals, O₂ sensor, camera, printed parts and beam tube.
4. **Damage thresholds and a ranked list of design changes** that push the returned and stray power as low as they go.

The results, figures and the ranked changes will be linked from [`../README.md`](../README.md).
