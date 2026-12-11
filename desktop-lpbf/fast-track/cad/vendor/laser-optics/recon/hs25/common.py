"""Paths and frames for the hurrySCAN 25 reconstruction (#363, child 2). Scratch stays outside the repository.

Head frame (lo_parts.hurryscan25()): objective axis on z, the housing's bottom face on z = 0, the entrance face on
x = -57.15, the input beam at y = -29.88, z = 30.0, traveling +x (SCANLAB's 2002 and 2003 sheets).
Stack frame: a out from the entrance face (-x), b along +z from the input axis, c along +y from it, so a head point
is (X0 - a, YIN + c, ZIN + b).
"""
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
LO = HERE.parents[1]                                                    # vendor/laser-optics (lo_parts.py)
CAL = pathlib.Path(os.environ.get("HS25_CAL", "/tmp/cal"))             # cameras, fits, masks and overlays
SRC = pathlib.Path(os.environ.get("LO_SOURCES", "/tmp/lo-sources"))    # ../../fetch_sources.py's downloads
SAM_CKPT = pathlib.Path(os.environ.get("HS25_SAM", "/tmp/sam")) / "sam2.1_hiera_small.pt"   # sources.py fetches it
WB = pathlib.Path(os.environ.get("HS25_WB", "/tmp/hs25-src/wayback"))  # sources.py's SCANLAB sheets
# the seller's photos of SN 28805 (eBay 358291508540), as ../../fetch_sources.py names them; 1000 x 1000 px
PHOTO_ID = {"04": "gycAAeSwjEBqotiu", "06": "i6EAAeSwpRJqotiu", "08": "vZwAAeSwPTBqotiu",
            "09": "wvQAAeSwmlJqotiu"}
X0, YIN, ZIN = -57.15, -29.88, 30.0


def fitted():
    """The stack fit lo_parts.py adopts (stackfit3.py: photos 06, 08 and 09) as {name: value} over stackfit2.NAMES."""
    import json  # noqa: PLC0415
    d = json.loads((CAL / "stackfit3.json").read_text())
    return dict(zip(d["names"], d["p"]))


def photo(view):
    return SRC / f"L3_{PHOTO_ID[view]}.jpg"
