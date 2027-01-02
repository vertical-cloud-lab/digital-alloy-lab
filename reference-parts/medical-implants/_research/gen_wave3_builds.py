"""Write a build.py for each wave-3 spine and SI product from its research row's reconstruction hints.

    python _research/gen_wave3_builds.py SLUGS_FILE [--force]

SLUGS_FILE lists one slug per line. Each slug's row is in catalog_source.jsonl, and its hints (family, a representative
size, dimensions with sources) are in _research/recon_hints.jsonl.

The third research wave (issue 579) found 95 more cleared spine and SI products. Most are cages from small makers,
documented only by their 510(k) summary and their GUDID records. Rather than hand-write 95 near-identical builds, this
script writes one short, readable build.py per product. Each calls `medlib.cage_from_dims` or
`medlib.threaded_si_screw` with the product's own sourced envelope where one is stated, and a typical envelope (`est.`)
where none is.

The kind of cage comes from the representative size's wording (ALIF, cervical, lateral, PLIF/TLIF, expandable,
corpectomy), and otherwise from the earliest kind named in the row's subsystem.

Grades:
- B: footprint, height and lordosis all come from a stated record.
- C: some of them do.
- D: none do.

A build.py that already exists is left alone unless --force is given, so hand edits survive.
"""
import json
import math
import re
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent
ROWS = {json.loads(l)["slug"]: json.loads(l) for l in (F / "catalog_source.jsonl").read_text().splitlines() if l.strip()}
HINTS = {json.loads(l)["slug"]: json.loads(l) for l in (F / "_research" / "recon_hints.jsonl").read_text().splitlines()
         if l.strip()}

TYPICAL = {  # kind: (L, W, H, lordosis) when the record states nothing
    "alif": (36.0, 27.0, 12.0, 8.0), "cervical": (15.0, 13.0, 7.0, 6.0), "lateral": (50.0, 20.0, 10.0, 6.0),
    "bullet": (26.0, 10.0, 10.0, 5.0), "banana": (30.0, 11.0, 10.0, 5.0), "expandable": (28.0, 11.0, 8.0, 0.0),
    "column": (16.0, 13.0, 30.0, 0.0), "flat": (30.0, 16.0, 5.0, 0.0),
}
TEETH = {"cervical": (1.2, 0.4), "flat": (1.2, 0.4)}  # (pitch, depth); lumbar default (1.5, 0.5)
ROLE = {
    "alif": "Placed from the front of the abdomen into a lumbar disc space (anterior lumbar interbody fusion) to restore "
            "disc height and lordosis and hold bone graft until the vertebrae fuse.",
    "cervical": "Placed from the front of the neck into a cervical disc space (ACDF) to restore disc height and hold bone "
                "graft until the vertebrae fuse.",
    "lateral": "Placed from the side, through the psoas (lateral lumbar interbody fusion), to restore disc height and hold "
               "bone graft; its long footprint rests on the strong outer rim of the endplates.",
    "bullet": "Placed from behind into a lumbar disc space (posterior or transforaminal lumbar interbody fusion) to "
              "restore disc height and hold bone graft until the vertebrae fuse.",
    "banana": "Placed from behind through the foramen and turned to lie across the front of the disc space (TLIF), "
              "restoring height and lordosis and holding bone graft.",
    "expandable": "Inserted collapsed into a lumbar disc space and expanded in place to restore disc height; it holds "
                  "bone graft until the vertebrae fuse.",
    "column": "Replaces a removed vertebral body (corpectomy) between the vertebrae above and below, holding bone graft "
              "in its open core until the spine fuses.",
    "flat": "Placed into the sacroiliac joint from behind to transfix the joint and hold graft until it fuses.",
    "si-screw": "Placed across the sacroiliac joint from the side of the pelvis to fix the joint while it fuses, with "
                "bone growing into its porous surface and fenestrations.",
}
KIND_WORDS = [  # (regex, kind), searched in the representative size first, then in the subsystem
    (r"corpectomy|vertebral body", "column"), (r"expandable", "expandable"), (r"\balif\b|anterior lumbar", "alif"),
    (r"lateral|\bllif\b|\bxlif\b|\(m/l\)", "lateral"), (r"cervical|\bacdf\b|\bacif\b", "cervical"),
    (r"curved|banana|crescent", "banana"),
    (r"\btlif\b|\bplif\b|posterior|transforaminal|neutral spacer|straight spacer|endolif", "bullet"),
]
SCREW_WORDS = r"stand-alone|standalone|fixated|integrated|\d-hole|\bzp\b|anchor"
FOOT_KEYS = ["length", "width", "depth", "footprint_a", "footprint_b", "footprint_width", "footprint_depth",
             "outer_diameter"]  # the hints' other-variant examples (lateral_*, acif_*) are not the modeled size
H_KEYS = ["height", "size_height", "height_cervical", "height_min"]
LORD_KEYS = ["lordosis", "angle", "lordosis_min"]
MANUAL = {  # hand-read from the row's own size field (GUDID listings quoted there), for rows whose hints had no dims
    "xenix-medical-si-fixation-and-solace": {"major_d": (12.0, "GUDID listing quoted in the row: 'SI Implant, 12mm x 45mm' (stated)"),
                                             "length": (45.0, "GUDID listing quoted in the row: 'SI Implant, 12mm x 45mm' (stated)")},
    "sivantage-simmetry-plus": {"major_d": (10.5, "GUDID listing quoted in the row: 'SImmetry Implant 10.5 mm x 100 mm' (stated diameter)")},
}


KIND_OVERRIDE = {  # read by hand from the row: the modeled size is this kind
    "camber-enza-titanium-alif": "alif",  # ENZA "lateral anterior" ALIF; its 26 x 32 mm footprint is an ALIF's
    "osseus-pisces-standalone": "cervical",  # Pisces-SC, the stand-alone cervical cage (14 x 12 mm)
}
SCREW_OVERRIDE = {"osseus-pisces-standalone": 2}  # Pisces-SC has a locking plate with screws


def kind_of(slug):
    h, r = HINTS[slug], ROWS[slug]
    if slug in KIND_OVERRIDE:
        return KIND_OVERRIDE[slug]
    if h["family"] == "si-implant":
        return "flat" if slug == "vgi-medical-sijoin-t3" else "si-screw"
    if h["family"] == "vertebral-body":
        return "column"
    for text, is_sub in (((h.get("representative_size") or "").lower(), False), ((r.get("part") or "").lower(), False),
                         ((r.get("subsystem") or "").lower(), True)):
        if text.startswith("no size table"):
            continue
        hits = []
        for rx, k in KIND_WORDS:
            m = re.search(rx, text)
            if m:
                hits.append((m.start(), k))
        if is_sub:
            m = re.search(r"lumbar", text)
            if m:
                hits.append((m.start(), "bullet"))
        if hits:
            return min(hits)[1]
    return "bullet"


def plan(slug):
    """The envelope, its sources and the grade for one slug."""
    h = HINTS[slug]
    kind = kind_of(slug)
    dims = h.get("dims") or {}
    man = MANUAL.get(slug, {})
    out = {"kind": kind, "dims": {}, "screws": 0}
    if kind == "si-screw":
        dkey = next((k for k in ("diameter", "outer_diameter") if k in dims), None)
        if dkey:
            out["dims"]["major_d"] = (float(dims[dkey]["value"]), dims[dkey]["source"], True)
        elif "major_d" in man:
            out["dims"]["major_d"] = (*man["major_d"], True)
        else:
            out["dims"]["major_d"] = (11.0, "est.: a typical SI fusion screw diameter (10-12.5 mm across cleared systems)", False)
        if "length" in dims:
            out["dims"]["length"] = (float(dims["length"]["value"]), dims["length"]["source"], True)
        elif "length" in man:
            out["dims"]["length"] = (*man["length"], True)
        else:
            out["dims"]["length"] = (45.0, "est.: a typical SI screw length (30-110 mm across cleared systems)", False)
        n = sum(v[2] for v in out["dims"].values())
        out["grade"] = "B" if n == 2 else ("C" if n == 1 else "D")
        return out
    L0, W0, H0, A0 = TYPICAL[kind]
    foot = [(float(dims[k]["value"]), dims[k]["source"]) for k in FOOT_KEYS if k in dims]
    foot.sort(key=lambda t: -t[0])
    if len(foot) >= 2:
        (L, Ls), (W, Ws) = foot[0], foot[1]
        out["dims"]["L"], out["dims"]["W"] = (L, Ls, True), (W, Ws, True)
    elif len(foot) == 1:
        L, Ls = foot[0]
        out["dims"]["L"] = (L, Ls, True)
        out["dims"]["W"] = (round(L * W0 / L0, 1), f"est.: the typical {kind} depth-to-width ratio ({W0:g}/{L0:g}) applied to the stated {L:g} mm", False)
    else:
        out["dims"]["L"] = (L0, f"est.: a typical {kind} footprint", False)
        out["dims"]["W"] = (W0, f"est.: a typical {kind} footprint", False)
    if kind == "flat":
        dims = {k: v for k, v in dims.items() if k not in LORD_KEYS}
    hk = next((k for k in H_KEYS if k in dims), None)
    ak = next((k for k in LORD_KEYS if k in dims), None)
    A = float(dims[ak]["value"]) if ak else A0
    if ak:
        out["dims"]["lordosis"] = (A, dims[ak]["source"], True)
    elif kind == "flat":
        out["dims"]["lordosis"] = (0.0, "a transfixing SI implant is flat (no lordosis)", True)
    else:
        out["dims"]["lordosis"] = (A0, f"est.: a typical {kind} lordosis", False)
    if hk:
        out["dims"]["H"] = (float(dims[hk]["value"]), dims[hk]["source"], True)
    else:
        span = out["dims"]["W"][0] if CAGE_LAX[kind] == "y" else out["dims"]["L"][0]
        Hh = max(H0, round(span * math.tan(math.radians(A)) + 5.0))
        out["dims"]["H"] = (float(Hh), f"est.: a typical {kind} height" + (" (raised so the posterior end stays about 5 mm tall at this lordosis)" if Hh > H0 else ""), False)
    if "screw_count" in dims:
        out["screws"] = int(dims["screw_count"]["value"])
        out["screw_src"] = dims["screw_count"]["source"]
    elif slug in SCREW_OVERRIDE:
        out["screws"] = SCREW_OVERRIDE[slug]
        out["screw_src"] = "est.: the stand-alone version has integrated fixation; hole count typical"
    elif kind in ("alif", "cervical") and re.search(SCREW_WORDS, (h.get("representative_size") or "").lower()):
        out["screws"] = 3 if kind == "alif" else 2
        out["screw_src"] = "est.: the modeled size is the stand-alone (integrated fixation) version; hole count typical"
    if "screw_diameter" in dims:
        out["screw_d"] = (float(dims["screw_diameter"]["value"]), dims["screw_diameter"]["source"])
    n = sum(out["dims"][k][2] for k in ("L", "W", "H"))
    out["grade"] = "B" if n == 3 and out["dims"]["lordosis"][2] else ("C" if n >= 1 else "D")
    return out


CAGE_LAX = {"alif": "y", "cervical": "y", "lateral": "y", "bullet": "x", "banana": "y", "expandable": "y", "column": "y",
            "flat": "y"}


def material(r):
    m = r.get("material") or ""
    if "ELI" in m[:60]:
        return "Ti-6Al-4V ELI"
    if "Ti-6Al-4V" in m[:60]:
        return "Ti-6Al-4V"
    if "unalloyed" in m[:60].lower() or "commercially pure" in m[:60].lower():
        return "CP titanium"
    return "titanium alloy (grade not stated)"


def process(r):
    pr = r.get("process") or ""
    if "implied" in pr.lower():
        return "powder bed fusion (inferred: the material is specified to ASTM F3001/F2924, the PBF Ti-6Al-4V standards)"
    return clean(pr, 80) or "additive manufacturing"


def clean(s, n=110):
    s = re.sub(r"\s*\[S\d+\](\[S\d+\])*", "", s or "").strip().rstrip(".;")
    return s if len(s) <= n else s[: n - 3].rsplit(" ", 1)[0] + "..."


def q(s):
    return json.dumps(s, ensure_ascii=False)


def write_build(slug, force=False):
    path = F / slug / "build.py"
    if path.exists() and not force:
        return "kept"
    r, h, p = ROWS[slug], HINTS[slug], plan(slug)
    kind, dims = p["kind"], p["dims"]
    stated_list = [f"{k} {v[0]:g} ({clean(v[1], 90)})" for k, v in dims.items() if v[2]]
    guessed = [k for k, v in dims.items() if not v[2]]
    lines = []
    for k, (val, src, is_stated) in dims.items():
        unit = ', unit="deg"' if k == "lordosis" else ""
        unc = "exact" if is_stated else ("+-4" if k == "lordosis" else "+-20 %")
        lines.append(f"    {q(k)}: Dim({val:g}, {q(src)}, {q(unc)}{unit}),")
    product = clean(r["part"], 90)
    if kind == "si-screw":
        size = f"{dims['major_d'][0]:g} x {dims['length'][0]:g} mm"
        geom = ("body = medlib.threaded_si_screw(D[\"major_d\"], D[\"length\"])\n")
        extra_dims = ""
        plausible = ["ring teeth in place of a helical thread", "tip taper", "cannula", "hex drive", "cross fenestrations",
                     "the porous region is drawn solid in the envelope"]
        method = ("Generated by `_research/gen_wave3_builds.py`: a sawtooth profile revolved about the axis "
                  "(`medlib.threaded_si_screw`) gives ring teeth, a tapered tip and a rounded end; a cannula, a hex "
                  "recess and cross fenestrations are cut.")
        min_wall, min_hole, sec, view = 0.8, 3.0, "x", (1, -1.3, 0.8)
        still = ["thread pitch and depth", "tip, drive and fenestrations", "porous region"] + guessed
    else:
        tp, td = TEETH.get(kind, (1.5, 0.5))
        size = f"{dims['L'][0]:g} x {dims['W'][0]:g} mm, {dims['H'][0]:g} mm tall, {dims['lordosis'][0]:g} deg"
        extra_dims = (f"    \"tooth_pitch\": Dim({tp}, \"est.: endplate teeth\", \"+-0.4\"),\n"
                      f"    \"tooth_depth\": Dim({td}, \"est.\", \"+-0.2\"),\n")
        screws = p.get("screws", 0)
        if screws:
            sd = p.get("screw_d", (5.5 if kind == "alif" else 3.5, "est.: a typical integrated-screw size"))
            sunc = "exact" if "stated" in p["screw_src"] else "+-1"
            extra_dims += (f"    \"screws\": Dim({screws}, {q(p['screw_src'])}, {q(sunc)}, unit=\"count\"),\n"
                           f"    \"screw_hole_d\": Dim({sd[0]:g}, {q(sd[1])}, \"+-0.5\"),\n")
        geom = (f"body, h_low = medlib.cage_from_dims({q(kind)}, D[\"L\"], D[\"W\"], D[\"H\"], D[\"lordosis\"],\n"
                f"                                     tooth_pitch=D[\"tooth_pitch\"], tooth_depth=D[\"tooth_depth\"]"
                + (", screws=int(D[\"screws\"]), screw_d=D[\"screw_hole_d\"]" if screws else "") + ")\n")
        plausible = ["outline", "graft window" + ("s and side windows" if kind == "lateral" else ""), "endplate teeth",
                     "inserter hole (where the wall is tall enough)"] + (["integrated screw holes"] if screws else []) + \
                    ["the porous lattice is drawn solid in the envelope"]
        if kind == "expandable":
            plausible.append("drawn collapsed; the expansion mechanism is not modeled")
        method = ("Generated by `_research/gen_wave3_builds.py`: a " + {"alif": "D-shaped (ALIF)", "cervical": "rounded-rectangle (cervical)",
                  "lateral": "long rounded-rectangle (lateral)", "bullet": "bullet-nosed (PLIF/TLIF)", "banana": "curved (TLIF banana)",
                  "expandable": "rounded-rectangle (expandable, collapsed)", "column": "rounded-rectangle column (corpectomy)",
                  "flat": "flat rounded-rectangle (SI joint)"}[kind] +
                  " outline extruded and cut by a lordosis wedge (`medlib.cage_from_dims`), with a graft window, endplate "
                  "teeth and an inserter hole" + (", and integrated screw holes through the anterior face" if screws else "") + ".")
        min_wall, min_hole, sec, view = 0.6, 3.0, ("y" if kind == "bullet" else "x"), ((1, 1.3, 0.9) if screws else (1, -1.3, 0.9))
        still = ["window sizes and positions", "tooth form", "inserter thread", "porous lattice"] + guessed + \
                (["screw angles and positions"] if screws else [])
    g = p["grade"]
    reason = {"B": "the modeled size's envelope is stated in a public record (GUDID or the 510(k) summary); windows, teeth and holes are plausible",
              "C": "part of the envelope is stated (" + ", ".join(k for k, v in dims.items() if v[2]) + "); the rest is typical",
              "D": "no size is stated in the sources read; a typical envelope for this kind of implant"}[g]
    cert = clean(r.get("certification") or "", 140)
    rep = h.get("representative_size") or ""
    if rep and not rep.lower().startswith("no size"):
        m = re.match(r"GUDID record '(.*?)'", rep)
        modeled = (m.group(1).replace(" | ", ": ") if m else re.sub(r"\s*\(.*?\)\s*$", "", rep)).strip()
        name = f"{clean(modeled, 80)}; modeled {size} (3D-printed {material(r)})"
    else:
        name = f"{clean(product, 70)}: typical {kind_label(kind)}, {size} (3D-printed {material(r)})"
    doc = (f'"""{product}: {kind_label(kind)} ({process(r)}; {cert}).\n'
           f"Reconstruction for issue 579, grade {g}: {reason}.\n"
           f"Written by _research/gen_wave3_builds.py from the research row's hints; edit freely (the generator keeps "
           f"an existing build.py).\nRun with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)\n"
           f'"""\n')
    src = (doc +
           "import sys\nfrom pathlib import Path\n\n"
           "HERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE.parent / \"_lib\"))\n"
           "from refpart import Dim, Part  # noqa: E402\nimport medlib  # noqa: E402\n\n"
           "SLUG = HERE.name\nS = medlib.sources_from_catalog(SLUG)\nd = {\n" + "\n".join(lines) + "\n" + extra_dims + "}\n"
           "D = {k: float(v.value) for k, v in d.items()}\n" + geom +
           "part = Part(\n"
           f"    slug=SLUG, name={q(name)},\n"
           f"    catalog_id=SLUG, material={q(material(r))}, process={q(process(r))},\n"
           f"    grade={q(g)}, grade_reason={q(reason)},\n"
           "    sources=S, dims=d,\n"
           f"    plausible={q(plausible)},\n"
           f"    pins_down={q(stated_list or ['none: no size is stated in the sources read'])},\n"
           f"    still_guessed={q(still)},\n"
           f"    min_wall={min_wall}, min_hole={min_hole}, section_axis={q(sec)},"
           + (f" section_at={dims['L'][0] * 0.2:.2f}," if kind == "lateral" else "") + "\n"
           f"    method={q(method)},\n"
           f"    print_note={q('{fit} ' + ('Lay it on its side; the ring teeth, cannula and fenestrations are the features to check.' if kind == 'si-screw' else 'Lay it on an endplate; the teeth, the graft window and any screw holes are the features to check.'))},\n"
           f"    role={q(ROLE[kind] + (' Its integrated screws fix it to the vertebrae without a separate plate.' if p.get('screws') else ''))},\n"
           f"    view={view},\n"
           ")\n"
           "medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))\n")
    path.parent.mkdir(exist_ok=True)
    path.write_text(src)
    return f"{kind} {g} {size}" + (f" screws {p['screws']}" if p.get("screws") else "")


def kind_label(kind):
    return {"alif": "anterior lumbar interbody cage", "cervical": "cervical interbody cage", "lateral": "lateral lumbar interbody cage",
            "bullet": "posterior lumbar interbody cage", "banana": "curved TLIF cage", "expandable": "expandable lumbar cage",
            "column": "corpectomy cage", "flat": "SI joint implant", "si-screw": "SI joint fusion screw"}[kind]


if __name__ == "__main__":
    slugs = [s.strip() for s in Path(sys.argv[1]).read_text().splitlines() if s.strip()]
    force = "--force" in sys.argv
    for s in slugs:
        print(f"{s[:52]:52s} {write_build(s, force)}")
