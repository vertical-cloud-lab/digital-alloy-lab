"""DIII-D: printed tungsten capillary porous structure (CPS) holding liquid lithium, exposed at the divertor strike point
in a new DiMES head (S1, S2). Grade C: S2 (CC BY 4.0, read in full) draws the head in section (fig. 2b) and photographs
it after exposure with a 50 mm scale bar (fig. 2c), and its text gives the 1.5 mm porous top layer, the 1.5 mm
thermocouple hole ending 0.5 mm under the surface, and the 0.7 g lithium capacity. Everything else is scaled from the
two figures. The model is the printed tungsten: the stainless steel base it sits on is shown as the conical seat and
central bore it fills. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Lithium transport and stability in capillary porous structures exposed to tokamak divertor conditions "
           "(APS DPP 2025, invited UI04.5)", "APS Division of Plasma Physics", "2025-11",
           "https://meetings-archive.aps.org/dpp/2025/ui04/5",
           "copyrighted, cited only (page behind a browser check; read via search summary)",
           "AM W CPS with Li at the strike point"),
    Source("S2", "Overview of advanced plasma-facing materials testing for Fusion Pilot Plants at DIII-D (Nucl. Mater. "
           "Energy 46, 102064)", "Sandia, PPPL, General Atomics and partners", "2026",
           "https://doi.org/10.1016/j.nme.2026.102064",
           "CC BY 4.0 (read in full from OSTI's public copy, osti.gov/biblio/3013633; figures from the publisher's "
           "image files; not redistributed here)",
           "fig. 2b section drawing, fig. 2c photo with a 50 mm scale bar, the porous layer, thermocouple hole, lithium "
           "fill and exposure conditions"),
    Source("S3", "Using 3D-printed tungsten to optimize liquid metal divertor targets for flow and thermal stresses "
           "(Nucl. Fusion 59, 054001)", "Eindhoven University of Technology, DIFFER and partners", "2019",
           "https://doi.org/10.1088/1741-4326/ab0a76",
           "copyrighted, cited only (not read: the repository copy sits behind a browser check)",
           "the tree-like channel design S2 says the CPS follows"),
]
d = {
    "dia": Dim(50.0, "S2 fig. 2c: the 50 mm scale bar spans the head (DiMES heads are about 48 mm)", "+-2"),
    "height": Dim(25.2, "S2 fig. 2b, scaled from the diameter: 27.1 mm head less the 1.9 mm steel base plate", "+-3"),
    "cover_d": Dim(36.0, "S2 fig. 2c: the exposed CPS disk, 0.72 of the head diameter", "+-2"),
    "cover_t": Dim(1.5, "S2: fine porous 1.5 mm top layer (pores about 23 um), drawn solid here", "+-0"),
    "ledge": Dim(1.0, "est.: ledge the cover sits on, so the reservoir is 2 mm narrower", "+-0.5"),
    "chan_h": Dim(5.0, "S2 fig. 2b, scaled: height of the tree-like channel layer", "+-1"),
    "chan_pitch": Dim(3.8, "S2 fig. 2b, scaled: about 11 channels across the drawn section", "+-0.8"),
    "chan_d_bot": Dim(2.6, "est.: channel width where it meets the reservoir", "+-1"),
    "chan_d_top": Dim(0.5, "est.: channel width under the porous layer", "+-0.3"),
    "res_gap": Dim(0.4, "est.: open reservoir under the channels, sized so channels and reservoir hold about 0.5 g of "
                        "lithium and a 30 % porous top layer about 0.25 g, near S2's 0.7 g capacity", "+-0.3"),
    "tube_d": Dim(3.8, "S2 fig. 2b, scaled: the steel base's central tube, up to the porous layer", "+-0.5"),
    "tc_d": Dim(1.5, "S2: dedicated hole for a 1.5 mm thermocouple", "+-0"),
    "tc_depth": Dim(0.5, "S2: thermocouple tip 0.5 mm beneath the surface", "+-0"),
    "cone_r": Dim(13.2, "S2 fig. 2b, scaled: base radius of the steel cone the support sits on", "+-1.5"),
    "cone_ang": Dim(45.0, "S2 fig. 2b, scaled: cone flank angle from the base plane", "+-5", unit="deg"),
    "skirt_h": Dim(4.4, "S2 fig. 2b, scaled: the steel base's vertical skirt under the cone, above its 1.9 mm plate",
                   "+-1"),
    "groove_top": Dim(12.5, "S2 fig. 2b, scaled: top of the side groove above the support's base", "+-1.5"),
    "groove_r": Dim(4.5, "S2 fig. 2b, scaled: rounded top of the groove, which steps in to the neck", "+-1.5"),
    "flange_h": Dim(3.1, "S2 fig. 2b, scaled: bottom flange", "+-1"),
    "flange_r": Dim(24.5, "S2 fig. 2b, scaled: bottom flange radius", "+-1"),
}
D, H = d["dia"].value, d["height"].value
R = D / 2
rc, tc = d["cover_d"].value / 2, d["cover_t"].value
rr = rc - d["ledge"].value
ch, cp, cdb, cdt = (d[k].value for k in ("chan_h", "chan_pitch", "chan_d_bot", "chan_d_top"))
gap = d["res_gap"].value
rt, rtc, tcd = d["tube_d"].value / 2, d["tc_d"].value / 2, d["tc_depth"].value
rcone, cang, skirt = d["cone_r"].value, d["cone_ang"].value, d["skirt_h"].value
gt, gr, fh, fr = (d[k].value for k in ("groove_top", "groove_r", "flange_h", "flange_r"))
neck = R - gr

z_cov = H - tc  # underside of the porous layer
z_ch0 = z_cov - ch  # bottom of the channel layer
z_res = z_ch0 - gap  # floor of the reservoir
z_cone_base = skirt  # cone base, on top of the skirt
z_cone_apex = z_cone_base + (rcone - rt) * math.tan(math.radians(cang))  # where the cone flank meets the tube

# outer profile of the printed support, revolved about z (r, z), from the axis at the top round to the axis at the
# cone apex; the cone seat and its vertical skirt form the inside of the revolve
prof = (cq.Workplane("XZ").moveTo(0, H).lineTo(R, H).lineTo(R, gt)
        .radiusArc((neck, gt - gr), -gr)  # a cove: the center sits outside the part
        .lineTo(neck, fh).lineTo(fr, fh).lineTo(fr, 0).lineTo(rcone, 0).lineTo(rcone, z_cone_base)
        .lineTo(rt, z_cone_apex).lineTo(0, z_cone_apex).close())
body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
assert body.val().isValid(), "revolve"
# reservoir: an open disk under the channels; channel layer: tapered channels on a square grid, wide at the reservoir
res = cq.Workplane("XY").workplane(offset=z_res).circle(rr).extrude(gap + 0.01)
n = int(rr / cp) + 1
cones = []
for i in range(-n, n + 1):
    for j in range(-n, n + 1):
        x, y = i * cp, j * cp
        rho = math.hypot(x, y)
        if rho < rt + cdb / 2 + 0.5 or rho > rr - cdb / 2 - 0.2:  # 0.5 mm from the tube bore; bases inside the reservoir
            continue
        cones.append(cq.Solid.makeCone(cdb / 2, cdt / 2, ch + 0.02, cq.Vector(x, y, z_ch0 - 0.01), cq.Vector(0, 0, 1)))
tools = [res.val()] + cones
# central bore for the steel tube up to the porous layer, then the thermocouple hole to 0.5 mm under the surface
tools.append(cq.Solid.makeCylinder(rt, z_cov - z_cone_apex + 0.5, cq.Vector(0, 0, z_cone_apex - 0.5)))
tools.append(cq.Solid.makeCylinder(rtc, H - tcd - z_cov + 0.5, cq.Vector(0, 0, z_cov - 0.5)))
cut = tools[0].fuse(*tools[1:]).clean()
body = body.cut(cq.Workplane("XY").add(cut))
sol = body.val()
assert sol.isValid() and len(body.solids().vals()) == 1, "single valid solid"
void_li = (math.pi * rr ** 2 * gap + sum(c.Volume() for c in cones)) / 1000.0  # cm3, channel tops closed by the layer
li_layer = math.pi * rc ** 2 * tc * 0.30 / 1000.0  # cm3 if the porous layer is 30 % open (est.)
print(f"{len(cones)} channels; channels and reservoir {void_li:.2f} cm3 = {void_li * 0.534:.2f} g, porous layer "
      f"{li_layer * 0.534:.2f} g at 30 % (S2: 0.7 g capacity)")

part = Part(
    slug="diii-d-am-tungsten-lithium-capillary-porous-structure",
    name="DIII-D printed tungsten capillary porous structure for liquid lithium, DiMES head (grade C)",
    catalog_id="diii-d-am-tungsten-lithium-capillary-porous-structure", material="W",
    process="Laser powder bed (S2 says selective laser sintering for the porous layer)", grade="C",
    grade_reason="S2 (CC BY 4.0) draws the head in section and photographs it with a 50 mm scale bar; its text gives "
                 "the 1.5 mm porous layer, the 1.5 mm thermocouple hole 0.5 mm under the surface and the 0.7 g "
                 "lithium capacity. The rest is scaled from the two figures.",
    sources=S, dims=d,
    plausible=["the channels as straight tapered holes on a square grid (S2 draws tree-like channels)",
               "the reservoir gap and channel sizes, set so the voids hold about 0.7 g of lithium",
               "the groove and flange proportions"],
    pins_down=["printed tungsten CPS filled with lithium, exposed at DIII-D's divertor strike point (S1, S2)",
               "about 50 mm across, 36 mm exposed lithium surface (S2 fig. 2c)",
               "removable 1.5 mm porous tungsten top layer with pores about 23 um (S2)",
               "tree-like channels from a lithium reservoir (S2, after S3), on a stainless steel base with a central "
               "tube and cone (S2 fig. 2b)",
               "1.5 mm thermocouple hole ending 0.5 mm beneath the surface; 0.5 g of lithium in a 0.7 g capacity (S2)"],
    still_guessed=["the channel branching (drawn as single tapered holes)", "heights to about +-3 mm"],
    min_wall=0.8, min_hole=cdt, section_axis="y", section_at=0.0,
    method="The printed support is a revolve of the outline in S2 fig. 2b, scaled so the head is 50 mm across (fig. "
           "2c): a 25.2 mm body with a rounded side groove stepping in to a neck, a 3.1 mm bottom flange, and a 45 "
           "degree conical seat with a skirt where the steel base sits. Under the 1.5 mm porous cover (drawn solid) "
           "a 5 mm layer of 48 tapered channels, 2.6 mm wide at the reservoir and 0.5 mm under the cover on a 3.8 "
           "mm grid, rises from a 0.4 mm open reservoir 34 mm across. Channels and reservoir hold about 0.5 g of "
           "lithium and a 30 % porous cover about 0.25 g, close to S2's 0.7 g capacity. A 3.8 mm bore takes the steel tube up to the cover and the 1.5 mm thermocouple hole ends "
           "0.5 mm under the surface.",
    print_note="50 mm across and 25 mm tall: too tall for FT-1 whole. Two full-size pieces fit the T3 bed: the top 10 "
               "mm as a half disk (porous cover, channels, reservoir and rim), and a 10 mm slab through the axis laid "
               "on its side, which shows the whole outline with the cone seat. The 0.5 mm channel tips are below "
               "FT-1's 0.8 mm powder-clearing flag, so the half disk is a channel-resolution test. Tungsten needs a "
               "heated bed; FT-1 prints a steel surrogate.",
    section_suggestion="the top 10 mm as a 50 x 25 mm half disk, full size",
    role="Porous tungsten surface that holds liquid lithium in place under divertor plasma.",
    view=(1, -1.2, 1.0),
)
finish(part, body, HERE)
