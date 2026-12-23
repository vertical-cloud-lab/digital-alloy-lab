# CuDED-1 CAD fidelity 5 of 6: enclosure, door, window and exhaust (issue 520)

Work in progress, started 2026-12-17 by the run for
[issue 520](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/520) (ping 8 of the copper DED study,
issue 469). It replaces the enclosure subsystem's envelopes in `custom-ded/cad/model.py` with the real parts:

- the steel Class 1 chamber (0.38 m³);
- the interlocked door and its switch;
- the laser-safety window (OD from `custom-ded/safety/out/laser_hazard.md`);
- glove ports and gloves;
- the argon diffuser and the O₂ analyzer port;
- the HEPA unit and the exhaust duct.

Each part is graded A, B, C or D in `custom-ded/cad/FIDELITY.md`, with its source and the date it was read. Vendor
files are not committed: this folder records their URLs and sha256 and holds the models derived from them.
