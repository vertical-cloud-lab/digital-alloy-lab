"""The 9 m shaft of Heerema's anchor-handling tug Husky (IMO 7708974), the tug that worked with the deepwater construction
vessel Balder, laser clad by Stork Gears & Services in its own workshop during a 43-day overhaul at Damen Shipyard
Rotterdam, before Balder sailed for a one-year project in Africa (S1; undated, and before Heerema replaced Husky with new
tugs ordered in 2013, S3). Grade D: S1 states only the length and the process, not which shaft it was or its diameter, so a
controllable-pitch propeller shaft of the tug's power is drawn: Husky has two MaK 16M453AK engines of 12,000 bhp in all
driving two controllable-pitch propellers (S2), and the diameter follows the class-rule shaft formula (S4) for one engine's
power at an assumed propeller speed. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from marine_shapes import propeller_shaft  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Overhaul project of Husky tugboat (reference page)", "Stork (Stork Gears & Services)", "undated (archived 2025-03-22)",
           "https://web.archive.org/web/20250322194157/https://www.stork.com/en/industries/references/overhaul-project-of-husky-tugboat",
           "copyrighted, cited only (the live page now returns 404; read from the Internet Archive's copy)",
           "Client 'Heerema Shipping', region 'Europe; Damen Shipyard Rotterdam', capability 'Gearboxes'; 'Heerema Shipping contacted "
           "Stork Gears & Services for preventive maintenance of the Balders' tugboat, called \"Husky MV\". The Balder had to set "
           "sail for Africa for a one year project, fast overhaul was neccessary in order to set sail in time.'; 'Lasercladding of "
           "the 9 metres shaft took place in our own workshop. We worked 24 hours a day, in order to complete the whole overhaul "
           "project within the fixed timeline of 43 days!'; scope: 'Overhaul of towing winches; Overhaul of level winders; Gearbox "
           "repair and replacement of bearings and Shaft repair through lasercladding'"),
    Source("S2", "Husky - IMO 7708974", "Scheepvaartwest", "2014-04-08", "https://scheepvaartwest.be/CMS/index.php/tugs/4131-husky-imo-7708974",
           "copyrighted, cited only",
           "anchor-handling tug launched as Triton by Niestern Sander, Delfzijl (yard 497), 18 March 1978, completed 17 May 1978; "
           "owner Heerema Marine Contractors; 60.46 m overall, 15.32 m breadth, 6.27 m draught; two MaK 16M453AK diesels of "
           "12,000 bhp (8,826 kW) in all at 600 rpm; two controllable-pitch propellers in nozzles; 160 t bollard pull"),
    Source("S3", "Heerema names second newbuild tug", "Offshore magazine", "2013-12-05",
           "https://www.offshore-mag.com/vessels/article/16772281/heerema-names-second-newbuild-tug", "copyrighted, cited only",
           "the newbuild tugs Kolga and Bylgia: 'Both were commissioned to replace Heerema's Husky and Retriever tugs, which had "
           "been in service for more than 30 years.' (bounds the overhaul's date)"),
    Source("S4", "Unified Requirements, machinery (UR M68: dimensions of propulsion shafts)", "IACS", "current",
           "https://iacs.org.uk/resolutions/unified-requirements/ur-m", "IACS, cited only",
           "the class-rule minimum diameter of a propulsion shaft, d = F k [(P/n0) (560/(UTS + 160))]^(1/3) mm for a solid shaft, "
           "with F = 100 for diesel installations and k = 1.22 for a propeller shaft with a flange-mounted propeller; used only "
           "for this model's estimated diameter"),
]
P_KW = 8826.0 / 2  # one of the two engines (S2)
N_PROP = 180.0  # rpm at the propeller: assumed, not stated
UTS = 600.0  # MPa: assumed forged shaft steel
D_RULE = 100.0 * 1.22 * ((P_KW / N_PROP) * (560.0 / (UTS + 160.0))) ** (1 / 3)  # about 320 mm
d = {
    "L": Dim(9000.0, "S1 stated: 'the 9 metres shaft'", "stated"),
    "D": Dim(round(D_RULE / 10) * 10, "est.: the class-rule shaft formula (S4) for one engine's 4,413 kW (S2) at an assumed "
                                      "180 rpm propeller speed and 600 MPa forged steel gives about 320 mm; the real shaft may "
                                      "be larger (class margins, ice class, or the rule for a keyed or tapered end)", "+-25 %"),
    "flange_od": Dim(700.0, "est.: an aft flange for the controllable-pitch hub, about 2.2 times the shaft (the Paglia Orba "
                            "shaft's flange is 2.5 times)", "+-25 %"),
    "flange_t": Dim(130.0, "est.: flange thickness, about 0.19 of its diameter", "+-40 %"),
    "bore": Dim(110.0, "est.: central bore for a controllable-pitch propeller's oil tube", "+-30 %"),
}
v = lambda k: float(d[k].value)
SHAPE = propeller_shaft(v("D"), v("L"), aft_flange=(v("flange_od"), v("flange_t")), bore=v("bore"))

part = Part(
    slug="stork-heerema-husky-tug-9m-shaft-laser-clad", sources=S, dims=d,
    name="9 m shaft of Heerema's anchor-handling tug Husky, laser clad by Stork Gears & Services during a 43-day overhaul at "
         "Damen Shipyard Rotterdam",
    catalog_id="stork-heerema-husky-tug-9m-shaft-laser-clad",
    material="HSLA steel",
    process="Laser cladding (DED) in Stork's workshop; machined after cladding (the alloy and layers are not stated)",
    grade="D",
    grade_reason="S1 states the length (9 m) and the process but not which shaft it was, its diameter or its ends, so a "
                 "controllable-pitch propeller shaft sized from the tug's power (S2) and the class-rule formula (S4) is drawn (a "
                 "stated length and a plausible shape).",
    plausible=["drawn as a controllable-pitch propeller shaft: S1 says only 'the 9 metres shaft', and Husky has two "
               "controllable-pitch propellers (S2); its towing winches and gearbox were overhauled in the same job (S1)",
               "Ø320 mm from the class-rule formula (S4) for one engine's 4,413 kW at an assumed 180 rpm and 600 MPa steel",
               "a 700 x 130 mm aft hub flange, a 110 mm oil-tube bore and a plain forward end (none stated)",
               "journals drawn at the body diameter; which surfaces were clad is not stated",
               "forged steel drawn as HSLA steel (7.85 g/cm3); not stated"],
    pins_down=["a 9 m shaft of Heerema's tug Husky, laser clad in Stork Gears & Services' workshop as part of the tug's overhaul "
               "at Damen Shipyard Rotterdam, done in 43 days so that Balder could sail for a one-year project in Africa (S1)",
               "Husky: a 60.46 m anchor-handling tug of 1978, two MaK 16M453AK engines (12,000 bhp in all), two controllable-pitch "
               "propellers in nozzles, 160 t bollard pull (S2)",
               "the overhaul came before Heerema replaced Husky and Retriever with two newbuild tugs, named in 2013 (S3)"],
    still_guessed=["which shaft it was", "its diameter, flange and bore", "the cladding alloy and the clad surfaces", "the year",
                   "whether a class surveyor was involved (S1 names none)"],
    min_wall=None, min_hole=110.0,
    section_axis="y", section_at=0.0, view=(0.4, -1.0, 0.45),
    role="Taken here as one of the anchor-handling tug's two propeller (tail) shafts: it carries a controllable-pitch propeller "
         "hub on its aft flange and the pitch-control oil tube in its bore. S1 does not say which shaft was clad.",
    method="One profile revolved with marine_shapes.propeller_shaft(): a 320 mm shaft 9,000 mm long with a 700 mm aft flange and "
           "a 110 mm central bore. The diameter is computed in build.py from the class-rule formula. The clad surfaces were "
           "machined back to size, so they lie inside the drawn surface and are not marked.",
    section_suggestion="a full-size 11 mm slab through a clad journal (cladding over the shaft steel, about 100 x 40 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of a clad journal (cladding over steel, up to 110 x 49 x 11 mm) fits "
               "T3; the part itself is a laser-cladding repair.",
    notes="Stork's reference page is undated and now returns 404 on stork.com (its certificate names another company); the "
          "Internet Archive copy of March 2025 was read. A second Stork reference, a fast pinion shaft repair for a Renk "
          "reduction gearbox, could not be read (the archive was offline), so whether it was marine or laser clad is unknown. "
          "The shaft's mass in the model (about 5.3 t) follows from the estimated diameter.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
