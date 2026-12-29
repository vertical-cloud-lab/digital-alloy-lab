"""Checks of the video's frames before uploading: does anything drawn overlap something it shouldn't?

    python robot/catalog/video/check_v.py [every]     # out/check.json and out/check.md; every n-th frame (default 3)

For every n-th frame of storyboard_v.build(), each moving thing is posed as in the video and tested against the
static scene with VTK's triangle-triangle collision test (vtkCollisionDetectionFilter, through PyVista):
- the arm (links and joint housings) and the gripper's body against the machine, the adapter, the support, the
  pedestal's top, the stand, both pots, the clamp and the cap;
- the gripper's fingers likewise, except the thing the frame says they hold (st["held"]), which they touch;
- each pot, the clamp and the cap against the machine, the adapter, the support, the stand and each other, except
  the pairs the frame says are in contact (seated on the adapter, sitting on the support or in a nest).
It reports every frame with a contact, by pair. It checks what the video draws; the design's own clearance checks
are robot/catalog/cad_k.py's (the cup) and the other run's (the arm's path).
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene_v as S  # noqa: E402

OUT = HERE / "out"
HELD = {"pot": "full pot", "clean": "clean pot", "cap": "cap"}
LEAF = "support: alarm thermocouple's leaf (spring steel)"
# contacts that are part of the design: the bracket's tab holds the clamp's fixed half; the alarm's spring leaf is
# drawn in one pose (seated, as cad_k draws it), and a pot on the plate or sliding over it presses it into its groove
ALWAYS = {tuple(sorted(p)) for p in (("support: clamp bracket (6061)", "upper clamp"), ("full pot", LEAF),
                                     ("clean pot", LEAF))}


def tri(m):
    return m.triangulate().clean()


def statics():
    import pyvista as pv
    M = S.meshes()
    c = S.cell()
    out = {}
    for n, m, col in M["world"]:
        out[f"machine: {n}"] = tri(m)
    out["adapter"] = tri(M["adapter"][0][1])
    for n, m, col in M["support"]:
        out[n] = tri(m)
    ped = S.pedestal_meshes(c)
    out["pedestal"] = tri(pv.merge(ped))
    for k, m in enumerate(S.stand_meshes(c)):
        out[f"stand {k}"] = tri(m)
    return out


def moving_meshes(M, st):
    import pyvista as pv
    out = {}
    pot = pv.merge([m for n, m, c in M["upper_gasket"] + M["pot"]])
    out["full pot"] = tri(pot.transform(st["pot"], inplace=False))
    out["clean pot"] = tri(pot.transform(st["clean"], inplace=False))
    out["upper clamp"] = tri(pv.merge(list(S.dixon_meshes(st["clamp"]).values())))
    if st.get("cap") is not None:
        out["cap"] = tri(pv.merge([m for n, m, c in M["cap"]] + [S.cap_toggle_mesh()]).transform(st["cap"],
                                                                                              inplace=False))
    q = np.asarray(st["q"])
    links, joints = S.arm_mesh(q)
    out["arm"] = tri(pv.merge([links, joints]))
    body, fingers = S.gripper_mesh(S.flange_T(q), st["gap"])
    out["gripper body"] = tri(body)
    out["fingers"] = tri(fingers)
    return out


def hits(a, b):
    try:
        _, n = a.collision(b, contact_mode=0, generate_scalars=False)
        return int(n)
    except Exception:   # noqa: BLE001
        return -1


def main(every=3):
    import storyboard_v as SB
    seq = SB.build()
    M = S.meshes()
    st_m = statics()
    rows, worst = [], {}
    for i in range(0, len(seq), every):
        st = seq[i]
        mv = moving_meshes(M, st)
        ok_pairs = set(tuple(sorted(p)) for p in st.get("contacts", []))
        ok_pairs |= ALWAYS
        held = [HELD[k] for k in st.get("held", [])]
        found = []
        names = list(mv)
        for a in names:
            for sn, sm in st_m.items():
                if a in ("arm",) and sn == "pedestal":
                    continue                     # the base stands on it
                pair = tuple(sorted((a, sn.split(":")[0] if sn.startswith("machine") else sn)))
                if pair in ok_pairs:
                    continue
                if a == "fingers" and sn in held:
                    continue
                n = hits(mv[a], sm)
                if n:
                    found.append([a, sn, n])
            for b in names[names.index(a) + 1:]:
                pair = tuple(sorted((a, b)))
                if pair in ok_pairs or {a, b} <= {"arm", "gripper body", "fingers"}:
                    continue
                if "fingers" in (a, b) and ({a, b} & set(held)):
                    continue
                n = hits(mv[a], mv[b])
                if n:
                    found.append([a, b, n])
        rows.append(dict(frame=i, t=round(i / SB.FPS, 2), caption=st.get("caption", ""), contacts=found))
        for a, b, n in found:
            k = f"{a} / {b}"
            worst.setdefault(k, []).append(i)
        if i % 60 == 0:
            print(f"frame {i}/{len(seq)}: {len(found)} contacts", flush=True)
    res = dict(frames=len(seq), checked=len(rows), every=every,
               pairs_with_contact={k: dict(frames=len(v), first=v[0], last=v[-1]) for k, v in worst.items()},
               rows=[r for r in rows if r["contacts"]])
    OUT.mkdir(exist_ok=True)
    (OUT / "check.json").write_text(json.dumps(res, indent=1))
    L = ["# Overlap check of the video's frames", "",
         f"Written by `check_v.py`: {res['checked']} of {res['frames']} frames (every {every}th), each moving thing "
         "against the static scene and each other, with VTK's triangle-triangle collision test.", "",
         "Not counted, as they're meant to touch: a pot and what it rests on where the storyboard says so (the "
         "adapter when seated, the support's plate, a nest, the cap on the full pot); the fingers and what they hold; "
         "the bracket's tab and the clamp's fixed half; and the alarm's spring leaf, which is drawn in one pose "
         "(seated, as cad_k draws it) while a pot on the plate presses it into its groove.", ""]
    if not worst:
        L.append("No contacts.")
    else:
        L += ["| Pair | Frames with contact | First | Last |", "|---|---:|---:|---:|"]
        for k, v in res["pairs_with_contact"].items():
            L.append(f"| {k} | {v['frames']} | {v['first']} ({v['first'] / SB.FPS:.1f} s) | {v['last']} "
                     f"({v['last'] / SB.FPS:.1f} s) |")
    (OUT / "check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
