"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md out of their reconstructions.

Copied from vertical-cloud-lab/aerospace-am-reference-parts@561a5fa (`make_print_sections.py`) for digital-alloy-lab
issue 580; only the SECTIONS table differs (this field's parts).

    python make_print_sections.py <slug> [<slug> ...]     (CadQuery env; one part per call keeps memory bounded)

For each slug in SECTIONS this imports `<slug>/<slug>.step`, keeps the part inside a box or cylinder given in the
model's own coordinates (or the whole part), scales it if asked, and writes `<slug>/print/<name>.step`, `.stl`, a
preview `.png` and `<name>.json` (size, FT-1 bed and fit, fine features). The pieces are geometry for test prints:
cut faces are flat and open any internal channels they cross, which is what lets the powder out of a coupon.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import _vtk_render, ft1_fit  # noqa: E402

# name, kind ("whole" | "box" | "cyl"), params (model mm), scale, what it tests
SECTIONS = {
    "eos-cocr-sp2-dmls-molar-coping": [
        ("whole-coping", "whole", {}, 1.0,
         "the whole coping at full size: a 0.5 mm shell with a 50 um cement gap over a turned die, margin up; "
         "marginal gap and wall thickness compare directly with the study's DMLS copings"),
    ],
    "eos-sp2-dmls-3-unit-fdp-framework": [
        ("whole-framework", "whole", {}, 1.0,
         "the whole three-unit bridge framework at full size: two 0.5 mm abutment copings, a pontic and two "
         "connectors; connector cross-section and span distortion are what fit studies measure"),
    ],
    "bego-wirobond-slm-akers-clasp": [
        ("whole-clasp", "whole", {}, 1.0,
         "the whole clasp specimen at full size, lying down: two arms tapering to a 0.8 x 1.6 mm half-round tip "
         "over a mean molar, a rest and the 3 x 25 mm handle bar"),
    ],
    "chosun-slm-cocr-band-and-loop-space-maintainer": [
        ("whole-appliance", "whole", {}, 1.0,
         "the whole band-and-loop at full size: a 0.5 mm molar band with a 0.06 mm cement space and a 1.0 mm "
         "loop spanning 7 mm, built band-up"),
    ],
    "sisma-mysint100-cocr-monolithic-bracket-crown": [
        ("whole-pair", "whole", {}, 1.0,
         "both bracket crowns at full size: 0.5 mm copings with the bracket and tube printed on, and the 0.022 in "
         "(0.56 mm) archwire slot, near FT-1's limit"),
    ],
    "tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws": [
        ("whole-jaws", "whole", {}, 1.0,
         "the jaw pair at full size (12 x 5 x 4.6 mm): 1 mm 90 deg teeth, the cable slot and the axle bore; "
         "a batch fits the D25 sleeve"),
    ],
    "tudelft-bite-printed-2dof-laparoscopic-gripper": [
        ("whole-jaw", "whole", {}, 1.0,
         "the jaw (gripper 1) at full size, 24.3 x 5.0 x 5.0 mm: 0.5 mm teeth on a 1 mm pitch, a 1.7 mm head plate "
         "with a 0.4 mm cable-guide layer and 0.3 mm helical gear waves, drawn to the thesis' dimensioned drawing"),
    ],
    "tvgh-itri-uso-system-3p5mm-dcp-main-jig-cutting-blocks": [
        ("whole-jig-and-block", "whole", {}, 1.0,
         "the main jig and one cutting block at full size in 316L, FT-1's second powder: 1.2 mm saw slots "
         "with a 0.6 mm septum and a 60 deg slope; slot width and flatness after removal from the plate"),
    ],
    "western-u-cocr-focused-2d-antiscatter-grid": [
        ("corner-20mm", "box", dict(x0=75.36, x1=95.36, y0=60.71, y1=80.71, z0=0.0, z1=10.0), 1.0,
         "a 20 x 20 mm corner of the focused CoCr grid at full size, with its rim: 0.1 mm septa on a 1.1 mm "
         "pitch, 10 mm tall and tilted toward the focus (below FT-1's wall limit: how thin can it go)"),
    ],
    "wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator": [
        ("center-34mm", "cyl", dict(r=17.0, z0=0.0, z1=10.0), 1.0,
         "a 34 mm disk from the center of the hexagonal-hole collimator at full size: thin septa between "
         "parallel hex holes 10 mm deep, to clear of powder"),
    ],
    "rita-leibinger-tta-rapid-cpti-porous-cage": [
        ("proximal-14mm", "box", dict(x0=-11.0, x1=11.0, y0=-1.0, y1=17.0, z0=9.86, z1=24.86), 1.0,
         "the proximal 14 mm of the 9/16 TTA cage at full size, standing on its cut face: the full-width cap, two "
         "rows of slotted ears, the upper window and the lattice; strut size and pore clearing are the tests (the "
         "lattice is representative); the whole cage is 24 mm tall, too tall for FT-1 at full size"),
    ],
    "toolcraft-ifw-bone-drill-internal-cooling": [
        ("distal-100mm", "box", dict(x0=36.0, x1=136.0, y0=-4.0, y1=4.0, z0=-4.0, z1=4.0), 1.0,
         "the distal 100 mm of the 6 mm drill at full size lying flat on T3: the fluted part with the closed 1.2 mm "
         "coolant loop and its turn-back behind the point (flutes simplified); the loop has no outlet near the tip, "
         "so clearing its powder through the cut end is the test"),
    ],
    "sonova-phonak-virto-b-titanium-shell": [
        ("whole-shell", "whole", {}, 1.0,
         "the whole hearing-aid shell at full size on its side: a 0.2 mm wall, at FT-1's resolution limit"),
    ],
    "fastform-deskfab-x1-slm-cocr-personalized-bracket-invitro": [
        ("whole-bracket", "whole", {}, 1.0,
         "the whole premolar bracket at full size: a 0.48 x 0.66 mm slot, 2.00 mm long; S1 measured its SLM slots "
         "at 0.421 +- 0.032 mm high (36 brackets, DeskFab X1, 50 um layers), so slot height and wall angle compare "
         "directly with a published as-printed benchmark"),
    ],
    "nguyen-slm-cocr-customized-double-slot-lingual-bracket": [
        ("whole-bracket", "whole", {}, 1.0,
         "the whole lingual bracket at full size: two 0.457 x 0.635 mm slots at right angles on a 0.4 mm curved "
         "base; tests how small an open slot FT-1 holds in two orientations at once"),
    ],
    "glasgow-dmls-ti64-planar-twice-folded-ultrasonic-bone-cutter": [
        ("whole-front-mass", "whole", {}, 1.0,
         "the whole folded front mass at full size (26.5 x 10 x 10 mm), lying on its side on T3 or D40: five pillars "
         "with 0.5 mm gaps between them, the feature that cracked in the DMLS original, and a chisel with a 0.2 mm "
         "edge"),
    ],
    "endocon-weber-kp-endocupcut-17-4ph-acetabular-cup-extraction-blade": [
        ("whole-blade", "whole", {}, 1.0,
         "the whole long 54 mm blade insert at full size in 17-4PH, one of FT-1's steels, lying on its side: a "
         "1.5 x 8 mm blade curved in two directions on a 27 mm radius, a riser and a pinned block (form from the "
         "maker's catalog, sizes estimated, grade D); how far the curved strip springs after removal from the plate"),
    ],
    "philips-tungsten-2d-antiscatter-grid-cbct": [
        ("lateral-end-25mm", "box", dict(x0=118.13, x1=143.13, y0=-12.5, y1=12.5, z0=0.0, z1=10.0), 1.0,
         "the lower 10 mm of a 25 x 25 mm piece of the focused tungsten grid at full size: 0.1 mm septa on a "
         "2 mm pitch, tilted toward the 150 cm focus"),
    ],
    "infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup": [
        ("whole-mockup", "whole", {}, 1.0,
         "the whole helix heat-sink block at full size, 19.35 x 18 x 6 mm lying flat: 11 channels of 2.8 mm, each split "
         "by a 0.5 mm cross that turns half a turn over 18 mm, under 0.26 mm skins; powder removal from the 44 helical "
         "sub-channels is the test (the original is pure copper; FT-1 would use one of its alloys)"),
    ],
    "grosbois-3d-medical-racehorse-cervical-plate-and-cage": [
        ("screw-end-block", "box", dict(x0=31.9, x1=51.0, y0=-14.0, y1=14.0, z0=-11.0, z1=5.0), 1.0,
         "one screw end of the equine cervical plate at full size: the 11 mm deep block with its 8.8 mm foot, the "
         "outer pair of 7 mm screw holes through it and the rounded end, cut just past the inner screw; the deep "
         "block and the rounded underside are the test (the original is LPBF titanium, HIP-treated)"),
    ],
    "massey-ram-great-dane-titanium-radius-implant": [
        ("porous-slice-14.4mm", "box", dict(x0=149.3, x1=163.7, y0=-12.0, y1=12.0, z0=-21.0, z1=1.0), 1.0,
         "a 14.4 mm slice of the Great Dane radius implant's porous body with its plate at full size, cut midway "
         "between channel rows: three pitches of the 4.8 mm channel lattice with its open side and caudal pores under "
         "the 6 mm plate (a stand-in for the real honeycomb; the original is SLM Ti-6Al-4V)"),
    ],
    "scgh-perth-a357-slm-cyclotron-solid-target-holder": [
        ("front-head-10.9mm", "box", dict(x0=-8.45, x1=2.45, y0=-20.0, y1=20.0, z0=-20.0, z1=20.0), 1.0,
         "the front 10.9 mm of the A357 holder's head at full size, 33.6 mm round, standing on its cut face: the 16.6 mm "
         "target pocket inside a 2.45 mm rim, the 3 mm slot 1.5 mm behind the target with eleven 0.3 mm fins and 0.55 mm "
         "passages, the ends of both 45 deg water channels, an O-ring groove and the 1.6 mm thermocouple bore; clearing "
         "powder from the fin passages is the test (the original is SLM A357, an aluminum alloy)"),
    ],
    "nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis": [
        ("whole-trp", "whole", {}, 1.0,
         "the whole canine trochlear ridge prosthesis at full size, 18.5 x 11.3 x 2.0 mm lying on its side: a curved cap "
         "over a 0.75 mm press-fit plate with 17 holes of 0.7 mm on a 1.6 mm pitch (S1: plates 0.5-1 mm by dog size); "
         "the thin perforated plate and the hole sizes are the test"),
    ],
    "marburg-thm-truprint1000-316l-2d-proton-range-modulator": [
        ("pin-field-34mm", "cyl", dict(r=17.0, z0=0.0, z1=10.0), 1.0,
         "a 34 mm disk of the 316L modulator's pin field at full size with its 1 mm plate: about 100 pyramid pins "
         "8.9 mm tall on a 3 mm pitch, 0.49 mm flat tips and 0.54 mm grooves at the foot; pin profile and groove "
         "clearing are the tests, and a proton depth-dose scan shows any profile error"),
    ],
    "ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism": [
        ("segment-24bb-x3", "box", dict(x0=-0.01, x1=5.6064, y0=-2.0, y1=2.0, z0=-2.0, z1=2.0), 3.0,
         "the first 24 building blocks at 3x scale (7.7 mm across the flats, 10.2 mm corner to corner, 16.8 mm long) lying on their side in the paper's "
         "diamond orientation: 0.24 mm ring beams and 0.54 mm square wire holes, near FT-1's wall and hole lines, to "
         "test the design rather than the 80 um original"),
    ],
    "bak-kohler-equine-molar-extraction-forceps-bj-tool-heads": [
        ("whole-head", "whole", {}, 1.0,
         "the whole grasping head at full size on D40, standing on its outer face with the teeth up: 13 rows of "
         "1.1 mm pyramid teeth, the rounded tip and the obround connection stub (which BAK Kohler mills after "
         "sintering, so leave stock on it if the print is to fit a handle)"),
    ],
    "polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem": [
        ("distal-14mm", "box", dict(x0=0.0, x1=14.0, y0=-10.0, y1=10.0, z0=-1.0, z1=19.0), 1.0,
         "the distal 14 mm of the 18 mm hollow trial stem standing on its cut face: the ogive tip, its three "
         "11.5 x 4 mm powder openings, the 2 mm wall and the start of the three ribs; the study's 17-4PH stem "
         "showed a staircase on this curved surface and needed sintering supports"),
    ],
    "uptd-dresden-laser-sintered-aluminum-proton-ridge-filter": [
        ("two-ridge-strip", "box", dict(x0=-5.0, x1=5.0, y0=-30.0, y1=30.0, z0=0.0, z1=16.4), 1.0,
         "a 60 mm length of two ridges with their 3 mm base at full size, printed lying on its side so the 50-step "
         "profile is in the build plane: steps 0.27 mm tall, widths from 4.2 mm down to the 0.1 mm crest"),
    ],
}


def cut_piece(slug, name, kind, p, scale):
    shape = cq.importers.importStep(str(HERE / slug / f"{slug}.step"))
    if kind == "box":
        tool = cq.Workplane("XY").box(p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"], centered=False) \
            .translate((p["x0"], p["y0"], p["z0"]))
        shape = shape.intersect(tool)
    elif kind == "cyl":
        tool = cq.Workplane("XY").workplane(offset=p["z0"]).circle(p["r"]).extrude(p["z1"] - p["z0"])
        shape = shape.intersect(tool)
    solid = shape.val()
    if abs(scale - 1.0) > 1e-9:
        solid = solid.scale(scale)
    return cq.Workplane("XY").add(solid)


def main(slugs):
    import trimesh
    import yaml
    for slug in slugs:
        meta = yaml.safe_load((HERE / slug / "part.yaml").read_text())
        import re
        ff = " ".join(meta.get("ft1", {}).get("fine_features", []))
        mw = re.search(r"smallest wall ([0-9.]+) mm full size", ff)
        mh = re.search(r"smallest channel/hole ([0-9.]+) mm full size", ff)
        mw, mh = (float(mw.group(1)) if mw else None), (float(mh.group(1)) if mh else None)
        out = HERE / slug / "print"
        out.mkdir(exist_ok=True)
        for name, kind, p, scale, what in SECTIONS[slug]:
            piece = cut_piece(slug, name, kind, p, scale)
            step, stl, png = out / f"{name}.step", out / f"{name}.stl", out / f"{name}.png"
            cq.exporters.export(piece, str(step))
            bb = piece.val().BoundingBox()
            tol = max(0.01, max(bb.xlen, bb.ylen, bb.zlen) / 4000)
            cq.exporters.export(piece, str(stl), tolerance=tol, angularTolerance=0.15)
            m = trimesh.load(stl, force="mesh")
            if not m.is_watertight:  # fillets meeting at a point can leave zero-area triangles; drop them
                m.merge_vertices()
                m.update_faces(m.nondegenerate_faces(height=1e-9))
                m.remove_unreferenced_vertices()
                m.merge_vertices()
                if m.is_watertight:
                    m.export(stl)
            fit = ft1_fit(m.vertices, mw * scale if mw else None, mh * scale if mh else None)
            img, _ = _vtk_render(stl, (1.0, -1.2, 0.9), size=(520, 420))
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(5.2, 4.4), dpi=100)
            ax.imshow(img)
            ax.set_axis_off()
            ext = (m.bounds[1] - m.bounds[0]).round(1).tolist()
            ax.set_title(f"{slug}\n{name}: {ext[0]} x {ext[1]} x {ext[2]} mm; {fit['verdict'][:60]}", fontsize=7)
            fig.tight_layout()
            fig.savefig(png, facecolor="white")
            plt.close(fig)
            rec = {"slug": slug, "piece": name, "scale": scale, "tests": what, "extent_mm": ext,
                   "volume_mm3": round(float(piece.val().Volume()), 1), "watertight": bool(m.is_watertight),
                   "ft1_verdict": fit["verdict"], "ft1_best_bed": fit["best_bed"],
                   "fits_full_size_on": fit["fits_full_size_on"], "fine_features": fit["fine_features"],
                   "cut": {"kind": kind, **p}}
            (out / f"{name}.json").write_text(json.dumps(rec, indent=1))
            print(slug, name, ext, "watertight" if m.is_watertight else "NOT watertight", "|", fit["verdict"])


if __name__ == "__main__":
    main(sys.argv[1:] or list(SECTIONS))
