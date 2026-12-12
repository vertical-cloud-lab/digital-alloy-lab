#!/usr/bin/env python3
"""Split each field's `floor` boundary entry into `floor` + `bed` after topoSet + createPatch -overwrite.

usage: split_floor.py FLUID_CASE TIME        (called by prep_fluid.sh)

createPatch in OpenFOAM v2406 rewrites the mesh only. The old floor faces are startFace..startFace+nFaces-1
of FLUID_CASE/prep/boundary.orig; `bed` takes those listed in prep/bedFaces (topoSet's face set, old labels).
Both new patches keep the old relative order; that is checked against prep/C.orig and prep/C.new (face
centers from writeCellCentres before and after createPatch), and the script stops on any mismatch.
T on `bed` becomes `mixed` (the preCICE adapter sets refValue and valueFraction every step: Robin coupling);
every other field's `bed` entry is a copy of its `floor` entry with the bed's values.
"""
import os
import re
import sys

case, time = sys.argv[1:3]


def boundary(path):
    s = open(path).read()
    return {m.group(1): (int(m.group(2)), int(m.group(3)))
            for m in re.finditer(r"\n\s+(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);", s)}


def label_list(path):
    s = open(path).read()
    body = s[s.index("(", s.index("}")) + 1: s.rindex(")")]
    return set(int(x) for x in body.split())


def centres(path, patch):
    t = open(path).read()
    i = t.index("\n    %s\n" % patch)
    j = t.index("(", t.index("List<vector>", i))
    k = t.index("\n)", j)
    return [tuple(map(float, u.strip("()").split())) for u in re.findall(r"\([^()]*\)", t[j + 1:k])]


old = boundary(f"{case}/prep/boundary.orig")
new = boundary(f"{case}/constant/polyMesh/boundary")
nF, sF = old["floor"]
bed = label_list(f"{case}/prep/bedFaces")
mask = [(sF + i) in bed for i in range(nF)]
assert sum(mask) == new["bed"][0] and nF - sum(mask) == new["floor"][0], (sum(mask), new.get("bed"), new.get("floor"))

c_old = centres(f"{case}/prep/C.orig", "floor")
c_floor, c_bed = centres(f"{case}/prep/C.new", "floor"), centres(f"{case}/prep/C.new", "bed")
err = max(max(abs(a - b) for a, b in zip(p, q))
          for p, q in list(zip(c_floor, [c for c, m in zip(c_old, mask) if not m])) +
          list(zip(c_bed, [c for c, m in zip(c_old, mask) if m])))
assert err < 1e-12, f"face order check failed (max centre difference {err})"
print(f"floor {nF} -> floor {new['floor'][0]} + bed {new['bed'][0]}; face order checked (max diff {err:g})")


def patch_block(s, name):
    m = re.search(r"\n    %s\n    \{\n" % name, s)
    i = m.end(); depth = 1; j = i
    while depth:
        depth += (s[j] == "{") - (s[j] == "}"); j += 1
    return m.start(), j, s[i:j - 1]


list_re = re.compile(r"nonuniform List<(\w+)>\s*\n?(\d+)\s*\n?\(\n?(.*?)\n?\)\s*;", re.S)


def split_body(body):
    fl, bd = body, body
    for m in list(list_re.finditer(body)):
        kind, n, text = m.group(1), int(m.group(2)), m.group(3)
        items = text.split() if kind == "scalar" else re.findall(r"\([^()]*\)", text)
        assert len(items) == n == nF, (len(items), n, nF)
        a = [v for v, k in zip(items, mask) if not k]
        b = [v for v, k in zip(items, mask) if k]
        fl = fl.replace(m.group(0), "nonuniform List<%s> \n%d\n(\n%s\n)\n;" % (kind, len(a), "\n".join(a)), 1)
        bd = bd.replace(m.group(0), "nonuniform List<%s> \n%d\n(\n%s\n)\n;" % (kind, len(b), "\n".join(b)), 1)
    return fl, bd


for f in sorted(os.listdir(f"{case}/{time}")):
    p = f"{case}/{time}/{f}"
    if not os.path.isfile(p):
        continue
    s = open(p).read()
    if "\n    floor\n" not in s or "\n    bed\n" in s:
        continue
    a, b, body = patch_block(s, "floor")
    fl, bd = split_body(body)
    if f == "T":
        vals = list_re.search(bd)
        val = "value           " + (vals.group(0) if vals else "uniform 473.15;")
        bd = ("\n        type            mixed;\n        refValue        uniform 473.15;\n"
              "        refGradient     uniform 0;\n        valueFraction   uniform 1;\n        " + val + "\n    ")
    open(p, "w").write(s[:a] + "\n    floor\n    {" + fl + "}\n    bed\n    {" + bd + "}" + s[b:])
    print(f"  {f}: split")
