"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md out of their reconstructions.

(Copied from vertical-cloud-lab/aerospace-am-reference-parts at commit 561a5fa for the defense-land field,
digital-alloy-lab issue 575. Changes: the SECTIONS table lists this field's parts.)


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

# name, kind ("whole" | "box" | "cyl"), params (model mm; an optional "view" sets the preview direction), scale, what it tests
SECTIONS = {
    "ria-jmtc-m249-sight-adjustment-tool": [
        ("whole-part", "whole", {}, 1.0,
         "the whole provisioned tool at full size, lying flat: the T-handle's 1.8 mm slots and the 1.6 mm tip slot; "
         "in 316L, the stainless the real tool was printed in"),
    ],
    "usmc-mtvr-lvsr-steering-wheel-removal-tool-metal-am": [
        ("center-strip-88x47x11", "box", dict(x0=-44, x1=44, y0=-23.5, y1=23.5, z0=-1, z1=11), 1.0,
         "a full-size strip through the puller plate's center: the plate, the raised hub, the center hole and the "
         "roots of both bolt bosses with their bores (11 of the plate's 22 mm height)"),
    ],
    "usmc-m1a1-abv-air-cleaner-impeller": [
        ("blade-slice-108x47x11", "box", dict(x0=-54, x1=54, y0=-23.5, y1=23.5, z0=40, z1=51), 1.0,
         "an 11 mm slice across the impeller at mid-height, full size: the hub and bore with the twisted blades "
         "crossing the cut (thin, inclined free edges)"),
    ],
    "aedc-tunnel9-refractory-petal-orifice-liner": [
        ("petal-flare-wall-29x47x11", "box", dict(x0=10, x1=39, y0=-23.5, y1=23.5, z0=65.2, z1=76.3), 1.0,
         "the top 11 mm of the liner wall at full size, where the four-lobed petal flare opens toward the orifice "
         "(a sloped inner face; geometry only, since FT-1 does not print refractory metals)"),
    ],
    "ria-jmtc-m113a3-fuel-shutoff-arm-lpbf": [
        ("whole-part-0.68x", "whole", {}, 0.68,
         "the whole arm at 0.68x in AlSi10Mg (Rock Island printed it by LPBF to replace a cast aluminum arm; the "
         "printed alloy is not stated): the split clamp boss, the arm and the two lugs with their cross holes"),
    ],
    "m113-wheel-bearing-cover-spee3d-australian-army-2021": [
        ("flange-corner-46x46x11", "box", dict(x0=9, x1=56, y0=9, y1=56, z0=-1, z1=11), 1.0,
         "a full-size corner of the cover: the bolted flange with one corner bolt hole and the foot of the raised "
         "boss"),
    ],
    "spee3d-pc22-m109-specialist-bolt-tool": [
        ("ring-segment-55x47x11", "box", dict(x0=-1, x1=54, y0=-23.5, y1=23.5, z0=-1, z1=11), 1.0,
         "a full-size segment of the socket ring: about half its circumference with two hex flats, 11 of its 20 mm "
         "thickness (a thick aluminum section: distortion and flatness)"),
    ],
    "tnarng-mrap-battle-lock-handle-cold-spray": [
        ("whole-part-0.58x", "whole", {}, 0.58,
         "the whole handle at 0.58x in 316L (the real one is stainless): the joggled bar and the rounded-square "
         "drive hole"),
    ],
    "gdls-titanium-cable-guard-ebm": [
        ("whole-part-0.17x", "whole", {}, 0.17,
         "the whole guard at 0.17x: the bent tube's wall comes down to about half a millimeter, a thin curved "
         "shell built with no internal supports"),
    ],
    "land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024": [
        ("foot-slice-108x45x11", "box", dict(x0=-54, x1=54, y0=-23.5, y1=23.5, z0=-1, z1=11), 1.0,
         "the bottom 11 mm of the mount at full size: its foot with the bolt holes"),
    ],
    "usmc-aav-steel-yoke-shifter-dmls": [
        ("whole-part-0.27x", "whole", {}, 0.27, "the whole shift fork at 0.27x"),
    ],
    "ria-jmtc-bdrf-four-lug-bearing-cover": [
        ("lug-strip-47x57x11", "box", dict(x0=-23.5, x1=23.5, y0=36, y1=97, z0=-1, z1=11), 1.0,
         "a full-size radial strip through one lug: the bore's edge, the 8 mm flange with the foot of the machined "
         "spigot, and the lug with its bolt hole (a BDR&F temporary-use part, approved through TACOM)"),
    ],
    "fdf-mt-lb-fastener-lpbf": [
        ("back-wall-42x11x40", "box", dict(x0=-22, x1=22, y0=-11, y1=1, z0=-1, z1=41), 1.0,
         "the back 11 mm of the bracket at full size, lying on its back: the upright wall with its two small holes, "
         "its rounded top corners and the root of the rib (the real part was LPBF, in maraging or stainless steel)"),
    ],
    # the other four Finnish MT-LB spares (added 2026-12-18): LPBF in service, like FT-1, but grade D (sizes estimated)
    "fdf-mt-lb-fuel-valve-handle-lpbf": [
        ("hub-arms-108x28x8", "box", dict(x0=-54, x1=54, y0=-15, y1=15, z0=-1, z1=9), 1.0,
         "the handle's middle 108 mm at full size and full thickness, lying flat: the hub with its square drive "
         "socket and most of both arms (the real handle was LPBF, in maraging or stainless steel)"),
    ],
    "fdf-mt-lb-rear-door-interior-handle-lpbf": [
        ("hub-arm-roots-72x47x11", "box", dict(x0=-17, x1=55, y0=-32, y1=15, z0=-1, z1=11), 1.0,
         "the hub cut at 11 mm, with its keyed bore, and the roots of both arms, at full size; the hub's cross hole "
         "sits above the cut "
         "(the real handle was LPBF, in maraging or stainless steel)"),
    ],
    "fdf-mt-lb-air-firing-hatch-retainer-lpbf": [
        ("bent-end-75x46x11", "box", dict(x0=106, x1=182, y0=-42, y1=5, z0=-1, z1=11), 1.0,
         "the bent end at full size, 11 of its 12 mm thick: the bend, the small hole past it and the catch tooth "
         "hanging from the lower edge (the real retainer was LPBF, in maraging or stainless steel)"),
    ],
    "fdf-mt-lb-pulley-lpbf": [
        ("rim-slice-98x46x11", "box", dict(x0=-51, x1=51, y0=9.5, y1=20.5, z0=-1, z1=46), 1.0,
         "an 11 mm slab just outside the bore, lying on its side: the rim with its groove profile, the dished web "
         "and the root of the hub tube's wall, all in section "
         "(the real pulley was LPBF, in maraging or stainless steel)"),
    ],
    "eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339": [
        ("pressure-face-strip-47x105x11", "box", dict(x0=-23.5, x1=23.5, y0=-91, y1=15, z0=-1, z1=11), 1.0,
         "a full-size strip of the pressure face from across the bore to the rim: both slot rings and the spot face, "
         "in AlSi10Mg, the alloy and process (LPBF) of the real plate"),
    ],
    "ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod": [
        ("shank-108x14x11", "box", dict(x0=86, x1=194, y0=-17, y1=18, z0=-6, z1=14), 1.0,
         "the flat shank at full size with its raised lettering, the pointed end and the start of the neck, lying "
         "flat (a BDR&F temporary-use part with a TACOM part number)"),
    ],
    "au-army-bulk-fuel-module-hinge-spee3d-mount-bundey-2020": [
        ("top-flange-47x47x11", "box", dict(x0=-23.5, x1=23.5, y0=-23.5, y1=23.5, z0=59.2, z1=71), 1.0,
         "the hinge's top flange at full size, upside down on its face: the four corner holes, the seal recess and "
         "blind bore, and the root of the tongue (the real hinge is cold-sprayed aluminum bronze, machined)"),
        ("base-strip-70x47x11", "box", dict(x0=-36, x1=36, y0=-27.2, y1=19.8, z0=-1, z1=11), 1.0,
         "a full-size strip of the base plate: two corner bolt holes and the feet of both lugs and the ramped web"),
    ],
    "aslav-m242-gunners-ratchet-spee3d-1cssb-2020": [
        ("jaw-end-78x47x10", "box", dict(x0=-40, x1=40, y0=-1, y1=46, z0=-1, z1=11), 1.0,
         "the jaw end at full size, lying flat: the open-end jaw turned 15 deg and the two small holes either side"),
        ("ratchet-head-51x46x10", "box", dict(x0=-27, x1=27, y0=229.2, y1=277, z0=-1, z1=11), 1.0,
         "the ratchet head at full size, lying flat: the oval seat for the commercial ratchet insert and the drive "
         "bore"),
    ],
    "bundeswehr-wiweb-diesel-generator-valve-cover-slm-alsi10mg": [
        ("gasket-corner-47x47x11", "box", dict(x0=52, x1=99.5, y0=-89.5, y1=-42.5, z0=-1, z1=11), 1.0,
         "a front corner of the cover at full size, standing on its gasket face: the 4.5 mm wall, the lip and a "
         "corner bolt boss with its hole, in AlSi10Mg like the WIWeB part (its size is an estimate)"),
    ],
    "rbsl-challenger-3-counterbored-block-metal-paste-17-4ph": [
        ("center-47x47x11", "box", dict(x0=-23.5, x1=23.5, y0=-23.5, y1=23.5, z0=3, z1=15), 1.0,
         "the middle of the center block at full size, the top 11 mm: the shallow counterbore and the through hole, "
         "as RBSL printed them in 17-4PH paste (sizes estimated)"),
    ],
    "rbsl-challenger-3-bossed-plate-metal-paste-17-4ph": [
        ("whole-part-0.7x", "whole", {}, 0.7,
         "the whole plate at 0.7x: four holes, two of them in the raised bosses on one edge"),
        ("boss-corner-25x25x14", "box", dict(x0=15.5, x1=40.5, y0=6.5, y1=31.5, z0=-1, z1=15), 1.0,
         "one boss corner at full size: the 6.5 mm boss wall around an 11 mm hole, standing on the 5 mm plate"),
    ],
    "rbsl-land-rover-brake-pedal-metal-paste-17-4ph-four-sections": [
        ("pad-corner-46x27x10", "box", dict(x0=-6, x1=41, y0=-31, y1=-3, z0=-1, z1=11), 1.0,
         "a corner of the pad at full size: the 3.5 mm rim and eight 6 mm holes through the 3 mm floor, the kind of "
         "section RBSL printed and welded"),
    ],
    "bae-hagglunds-waam-obsolete-cast-spare-pipe-bracket": [
        ("plate-boss-corner-45x46x11", "box", dict(x0=-111, x1=-65, y0=12, y1=59, z0=-1, z1=11), 1.0,
         "a full-size corner of the seal plate with one square boss, its 13 mm bolt hole and the foot of the boss "
         "wall: the square bosses and plate corners the thesis adopted for WAAM (a steel part; FT-1 prints it as a "
         "316L or 17-4PH proxy)"),
    ],
    "purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector": [
        ("swirler-slice-47x47x11", "box", dict(x0=-23.5, x1=23.5, y0=-23.5, y1=23.5, z0=20.5, z1=31.5), 1.0,
         "the swirler at full size: ten 1.6 mm vanes inclined 35 degrees between the center tube and a 1.6 mm shroud "
         "ring, built up under the face plate's overhang, with arcs of the body wall at the corners (a Hastelloy X "
         "part; FT-1 prints it as a 316L proxy)"),
    ],
    "nurol-makina-metalworm-waam-armored-vehicle-connection-component": [
        ("ear-strip-11x47x107", "box", dict(x0=-1, x1=11, y0=-23.5, y1=23.5, z0=34, z1=142), 1.0,
         "a full-size 47 mm strip of the ear, 11 mm thick from its outer face: the rounded top, the stepped hole "
         "(spot face, bushing counterbore and bore) and the ear's root on the base, laid flat on T3 (the real part is "
         "WAAM steel; FT-1 prints a 316L or 17-4PH stand-in)"),
    ],
    "meltio-eda-am-village-tank-track-wrench-17-4ph": [
        ("head-face-47x70x11", "box", dict(x0=-23.5, x1=23.5, y0=7, y1=18, z0=-35, z1=35), 1.0,
         "the outer 11 mm of the octagonal head at full size, 47 mm wide: the 36 mm cross bore (printed upright, the "
         "hole's axis vertical), the side walls left beside it and the chamfered octagon corners (the real tool is "
         "wire-laser DED 17-4PH, machined; FT-1 prints the geometry in 316L or 17-4PH)"),
    ],
    "ria-jmtc-boiler-water-pump-valve-cover": [
        ("face-strip-19204-108x47x10", "box", dict(x0=-43, x1=65, y0=131, y1=178, z0=-1, z1=10, view=(0.5, -0.6, -1.0)), 1.0,
         "a full-size strip of the flange face through the raised '19204' (the CAGE code), 10 mm deep: the machined "
         "rim, the 3 mm recessed as-printed band and its 19 mm characters raised 1.5 mm, which test lettering on a "
         "downward-facing recess when printed face down, or plain relief face up (the real cover's alloy is not "
         "published; the model assumes 316L, which FT-1 prints)"),
    ],
    "spee3d-pc22-hemtt-tie-down-bow-shackle": [
        ("eye-leg-top-108x47x11", "box", dict(x0=47, x1=155, y0=60, y1=107, z0=10, z1=21), 1.0,
         "the top 11 mm of one leg and its eye at full size, 47 mm wide, printed cut face down: the oval leg's "
         "rounded top running into the eye boss's flat face (trimmed to the plate's width) and its 30 mm machined "
         "pin bore (the real shackle is cold-sprayed Al 6061; FT-1's AlSi10Mg tests the geometry, not a load "
         "rating)"),
    ],
    "spee3d-pc22-cvrt-main-drive-sprocket": [
        ("tooth-90x47x11", "box", dict(x0=-45, x1=45, y0=196, y1=243.5, z0=-1, z1=11), 1.0,
         "one full tooth at full size on a strip of the ring below it, 11 of the ring's 13 mm thick: the sloped "
         "flanks, the flat tip and the root arcs either side, the surfaces the track's pins bear on (the real ring is "
         "cold-sprayed Al 6061; FT-1's AlSi10Mg tests the geometry). Two teeth span about 127 mm, more than T3 holds"),
    ],
    "bae-hagglunds-cv90-final-gear-hub-am": [
        ("radial-slice-108x47x11", "box", dict(x0=50, x1=158, y0=-5.5, y1=5.5, z0=-70, z1=-23), 1.0,
         "an 11 mm radial slice of the hub at full size, from 23 to 70 mm below the flange top, printed lying on "
         "its cut face: the splined sleeve with a spline tooth, the 28 mm annular groove and its floor, the "
         "stepped outer wall left near-net, and the root of the flange (the real hub is wire-arc DED, then machined; "
         "its alloy is not published and the model assumes a steel; FT-1 prints the profile in 316L or 17-4PH)"),
    ],
    "uva-scramjet-am-inconel718-cavity-flameholder-insert": [
        ("cavity-plate-60x38x10", "box", dict(x0=-16, x1=44, y0=-19, y1=19, z0=-9.5, z1=1), 1.0,
         "the full-size cavity plate, 9.5 mm deep under the flow surface: the step, the 3 x 18 mm cavity, the 22.5 "
         "degree ramp with its four 0.8 mm fuel injectors, three hollow cooling volumes behind 1.27 mm skins (open "
         "through their coolant passages, so the powder can be cleared) and the tap and thermocouple holes, standing "
         "on the top of the strut; the plate's overhangs need supports (the real part is LPBF IN718; FT-1's 316L "
         "tests the geometry)"),
    ],
    # added 2026-12-18
    "arl-m1-abrams-af96-turbine-impeller-fan": [
        ("hub-slice-108x47x11", "box", dict(x0=-54, x1=54, y0=-23.5, y1=23.5, z0=-5.5, z1=5.5), 1.0,
         "an 11 mm slice across the middle of the hub at full size: the keyed 25 mm bore, the hub wall and the roots "
         "of the blades that cross the strip, cut where they lean at 50 degrees (a generic fan, grade D; the real "
         "one was a 2019 LPBF proof of concept in AF96 steel, the alloy family anchor 2's campaign screens)"),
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
            # a piece may set "view" in its params to show a feature on its underside; the cut ignores it
            img, _ = _vtk_render(stl, tuple(p.get("view", (1.0, -1.2, 0.9))), size=(520, 420))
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
