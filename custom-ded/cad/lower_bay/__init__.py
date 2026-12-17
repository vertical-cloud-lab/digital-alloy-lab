"""CuDED-1 lower bay: cooling, power and safety (issue 521, CAD fidelity 6 of 6).

Bought parts drawn from their makers' CAD, drawings or data sheets, each in its own local frame with named ports
(hose, pipe and cable connections), and the layout that places them in the lower bay of `custom-ded/cad/model.py`.

- `common.py`   the part record (`Bought`), its sources (`Source`) and ports (`Port`), and geometry helpers
- `cooling.py`  the cooling loop and the building chilled-water connection (`custom-ded/design/cooling.md`)
- `cabinet.py`  the electrical cabinet and what is in it, and the buck-boost transformer
- `safety.py`   the e-stops and the operator station, and the room O2 monitor with its horn and strobe
- `layout.py`   where each part sits, the hoses and cables between ports, and this subsystem's designed contacts
- `vendor.py`   the makers' files this subsystem was drawn from: URL, size and sha256 (the files are not committed)

Grades follow `custom-ded/cad/FIDELITY.md`: A maker's CAD, B dimensioned drawing or data sheet, C scaled from photos
from a named known dimension, D envelope (estimate), M made here.
"""
