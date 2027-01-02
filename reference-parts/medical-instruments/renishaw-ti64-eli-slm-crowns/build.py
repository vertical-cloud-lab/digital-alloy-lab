"""SLM Ti-6Al-4V ELI crown substructures for an upper second premolar (15) and a lower first molar (36), from the
fit study of Ti6Al4V ELI crowns by SLM and milling (Materials 2022, CC BY 4.0), made from Renishaw Ti6Al4V ELI-0406 powder.
Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices). The paper states the
cement gaps and the chamfer angle but no tooth or crown dimensions, so the copings sit on mean tooth sizes (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "The Impact of Sintering Technology and Milling Technology on Fitting Titanium Crowns to Abutment Teeth "
           "(Materials 15(17):5835)", "Jagiellonian University group (see the paper)", "2022",
           "https://doi.org/10.3390/ma15175835", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods and Results: SLM crown substructures of Ti6Al4V ELI-0406 powder (Renishaw) on a premolar (15) and a "
           "molar (36); cement gap 0.045 mm in the chamfer zone and 0.085 mm internally; chamfer preparation with a "
           "constant 140 +- 4 deg opening angle; wall thickness and tooth sizes not stated"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)",
           "Nelson SJ (Elsevier)", "2015",
           "https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2",
           "copyrighted, cited only",
           "mean upper second premolar 6.5 x 9.0 mm and lower first molar 11.0 x 10.5 mm crowns (also in _lib/dental.py)"),
]
d = {
    "pm_md": Dim(6.5, "S2 table (mean): maxillary second premolar crown, mesiodistal", "+-0.5 mm"),
    "pm_bl": Dim(9.0, "S2 table (mean): maxillary second premolar crown, buccolingual", "+-0.5 mm"),
    "m_md": Dim(11.0, "S2 table (mean): mandibular first molar crown, mesiodistal", "+-0.5 mm"),
    "m_bl": Dim(10.5, "S2 table (mean): mandibular first molar crown, buccolingual", "+-0.5 mm"),
    "prep_frac": Dim(0.80, "est.: prepared tooth is about 80 % of the crown width at its base", "+-0.07", unit="ratio"),
    "prep_h": Dim(5.0, "est.: usual 4-5 mm axial height of a crown preparation", "+-1 mm"),
    "taper": Dim(6.0, "est.: usual 6 deg per-wall taper (S1 states only the 140 deg chamfer opening angle)", "+-2 deg",
                 unit="deg"),
    "gap_internal": Dim(0.085, "S1 (stated): cement gap 0.085 mm internally", "exact"),
    "gap_chamfer": Dim(0.045, "S1 (stated): cement gap 0.045 mm in the chamfer zone (not drawn separately: the model "
                              "uses the internal gap throughout, a 0.04 mm difference)", "exact"),
    "wall": Dim(0.5, "est.: usual minimum wall of an SLM titanium substructure (S1 does not state it)", "+-0.1 mm"),
    "spacing": Dim(14.0, "est.: the two copings are placed side by side 14 mm apart for the model; in the study they "
                         "were on different patients' abutments", "n/a"),
}
v = lambda k: float(d[k].value)
pm = dental.coping(v("pm_md") * v("prep_frac"), v("pm_bl") * v("prep_frac"), v("prep_h"), v("wall"),
                   taper_deg=v("taper"), top_round=1.0, cement_gap=v("gap_internal"))
mo = dental.coping(v("m_md") * v("prep_frac"), v("m_bl") * v("prep_frac"), v("prep_h"), v("wall"),
                   taper_deg=v("taper"), top_round=1.0, cement_gap=v("gap_internal"))
shape = pm.union(mo.translate((v("spacing"), 0, 0)))

part = Part(
    slug="renishaw-ti64-eli-slm-crowns",
    name="SLM Ti-6Al-4V ELI crown substructures, premolar and molar (Renishaw ELI-0406 powder; in-vitro fit study)",
    catalog_id="renishaw-ti64-eli-slm-crowns", material="Ti-6Al-4V ELI", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the cement gaps (0.085 mm internal, 0.045 mm at the chamfer) and the 140 deg chamfer angle "
                 "but no tooth or crown dimensions and no wall thickness. Tooth sizes are S2 means; the preparation "
                 "size, taper and 0.5 mm wall are typical values (estimates). The figures that show the crowns were "
                 "not scaled. Both crowns are drawn as copings, not full anatomic crowns.",
    sources=S, dims=d,
    plausible=["copings as simple elliptical lofts on 80 % preparations", "the 0.5 mm wall and 6 deg taper",
               "two crowns side by side, which the study never had"],
    pins_down=["the 0.085 mm internal cement gap and the Ti-6Al-4V ELI SLM route (S1)",
               "a premolar and a molar crown of mean size (S2)"],
    still_guessed=["the patients' real abutments and crown shapes", "wall thickness", "build orientation and supports"],
    min_wall=v("wall"), min_hole=None, section_axis="y", section_at=0.0, view=(1, -1.1, 0.9),
    role="The titanium substructure of a crown that is cemented on a prepared tooth. S1 compared how well SLM and milled "
         "titanium crown substructures fit their abutments; SLM fit was close to milling, better on the molar.",
    method="""
1. S1 gives the cement gaps and chamfer angle only; the teeth are an upper second premolar (6.5 x 9.0 mm) and a lower
   first molar (11.0 x 10.5 mm) of mean size (S2).
2. Each is an elliptical coping, 0.5 mm thick, over an 80 % preparation 5 mm tall with 6 deg walls, with S1's 0.085 mm
   cement gap inside.
3. The two copings are shown side by side 14 mm apart.
""",
    section_suggestion="both copings at full size (about 22 x 10 x 5.6 mm) on the T3 plate",
    print_note="""
Each coping is under 12 mm across and about 5.6 mm tall, so both print at full size on any FT-1 bed, on T3 together.
Print them open side down with internal supports. Walls of 0.5 mm are above FT-1's 0.40 mm line. Ti-6Al-4V ELI is the
real alloy; 316L or 17-4PH are FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
