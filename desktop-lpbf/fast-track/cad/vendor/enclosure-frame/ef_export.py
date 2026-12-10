"""STEP assemblies of this subsystem alone (#350): the box or the cube, the frame and gantry, the interlocks and the
fan, as ft_model builds them in FT-1 and FT-1V. For opening the subsystem in another CAD program without the rest
of the machine; the vendors' own files are not in them, only our models of them.

    python desktop-lpbf/fast-track/cad/vendor/enclosure-frame/ef_export.py [dir]  # -> dir/ef-ft-1.step, ef-ft-1v.step

dir defaults to this folder's out/. The files are not committed: on 2026-12-10 they were 17.4 MB (FT-1, 45 parts) and
33.0 MB (FT-1V, 46 parts), against 5.7-8.4 MB for each whole machine's STEP before these parts (the cube's plates and
the T-slot sections carry most of the faces). Write them where you need them.
"""
from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE))
import ft_model as M  # noqa: E402

SUBS = ("enclosure", "frame")                       # ft_model's Part.sub for this subsystem's parts
ALSO = ("Lid interlock", "Door interlock")          # the interlocks, filed under safety


def mine(p):
    return p.sub in SUBS or p.name.startswith(ALSO)


def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out"
    out.mkdir(parents=True, exist_ok=True)
    for st in ("FT-1", "FT-1V"):
        parts = [p for p in M.build(st) if mine(p)]
        path = out / f"ef-{st.lower()}.step"
        M.to_assembly(parts, f"enclosure_frame_{st.replace('-', '_')}").export(str(path))
        print(f"{st}: {len(parts)} parts -> {path} ({path.stat().st_size / 1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
