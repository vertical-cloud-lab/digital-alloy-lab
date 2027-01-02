"""Field helpers for the nuclear-fission reconstructions (issue 576).

The shared code is `reference-parts/_lib/refpart.py`, copied byte-for-byte from
vertical-cloud-lab/aerospace-am-reference-parts at commit 561a5fa (2026-12-14), so every field's copy merges
cleanly. Field-specific additions live here instead of in `_lib`:

- `setup()` puts `_lib` on the path and adds handbook densities for the nuclear alloys to `refpart.DENSITY`
  (used only for mass estimates);
- the 17x17 PWR lattice (guide-thimble pattern) shared by the fuel-assembly parts and the context view.

Every build.py starts with:

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import nf_common  # noqa: E402
    nf_common.setup()
    from refpart import Dim, Part, Source, finish  # noqa: E402
"""
from __future__ import annotations

import sys
from pathlib import Path

FIELD = Path(__file__).resolve().parent
LIB = FIELD.parent / "_lib"

# g/cm3, handbook values (mass estimates only)
EXTRA_DENSITY = {
    "316H": 7.95, "304L": 7.90, "304": 7.90, "Alloy 718": 8.19, "Alloy 617": 8.36, "Alloy 800H": 7.94,
    "Haynes 230": 8.97, "Hastelloy N": 8.86, "Grade 91": 7.77, "Grade 92": 7.85, "ODS steel (14YWT)": 7.80,
    "Alloy 690": 8.19, "Alloy X-750": 8.28, "Zircaloy-4": 6.56, "CF8M": 7.90, "Duplex 2205": 7.80,
    "Ti-6Al-4V": 4.43,
}


def setup():
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    import refpart
    for k, v in EXTRA_DENSITY.items():
        refpart.DENSITY.setdefault(k, v)
    return refpart


# ---------------------------------------------------------------------------------------------------------------
# Westinghouse-type 17x17 PWR lattice. Positions are (row, col), 1-based, of the 24 guide thimbles; the
# instrument tube is at the center (9, 9). This pattern is the standard 17x17 layout (shown, for example, in the
# AP1000 Design Control Document, Tier 2, chapter 4, figure 4.2-1, NRC ADAMS; US-gov hosted). Pitch and tube
# sizes are given with their sources in each part's build.py.
# ---------------------------------------------------------------------------------------------------------------
GT_17x17 = [(3, 6), (3, 9), (3, 12), (4, 4), (4, 14),
            (6, 3), (6, 6), (6, 9), (6, 12), (6, 15),
            (9, 3), (9, 6), (9, 12), (9, 15),
            (12, 3), (12, 6), (12, 9), (12, 12), (12, 15),
            (14, 4), (14, 14), (15, 6), (15, 9), (15, 12)]
INSTRUMENT_17x17 = (9, 9)


def lattice_xy(rc, pitch, n=17):
    """(row, col) 1-based -> (x, y) in mm, lattice centered on the origin."""
    r, c = rc
    mid = (n + 1) / 2
    return ((c - mid) * pitch, (mid - r) * pitch)


assert len(GT_17x17) == 24 and len(set(GT_17x17)) == 24
