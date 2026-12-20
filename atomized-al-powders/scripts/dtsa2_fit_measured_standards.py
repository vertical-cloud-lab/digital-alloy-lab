# Jython 2.7 script for NIST DTSA-II Polaris 2026-10-07 (EPQ 15.1.58). Run with scripts/run_dtsa2.sh.
#
# Issue 159, Dec 20 update: fits the powder spectra against Ronnie's MEASURED MgO, Al and Si standards (posted in
# vertical-cloud-lab/caliber issue 12; copies in ../data/standards-2026-11/), instead of standards simulated by DTSA-II.
# The standards are bulk and were measured on the same SEM and EDAX Octane Plus: MgO and Si on Nov 11, Al on Nov 13,
# 3.29-3.96 nA. MgO is entered as MgO (Mg 0.6030, O 0.3970 by mass), as in Ronnie's reports.
#
# (The standards' Duane-Hunt limits are fitted in oct26_session.py: DTSA-II's own routine returns 0 for these files.)
# 1. The Dec 17 spectra at 5 keV against the 5 kV standards. This is the same as Ronnie's Dec 18 requant of his
#    5 kV copies (the copies differ from the originals only in #BEAMKV), so the k-ratios can be compared with the
#    ones printed in "5kV edited Al Atomized samples Dec 17 2026.pdf".
# 2. The Dec 17 spectra at 15 keV (the header's energy) against the 15 kV standards: Ronnie's original Dec 17 run,
#    reproduced from the raw spectra. Physically wrong (the beam was at 5 kV), kept only to check the pipeline.
# 3. Controls at 5 keV, same standards: polished and powder AlSi10Mg (Aug 19, Sep 16, Sep 23), the Al standard of
#    Nov 13 as an unknown, and the Oct 26 and Oct 28 powder spectra (Oct 26 header says 20 kV; its beam was 5 kV).
#    These files carry no probe current, so 3.2 nA is assumed (the SEM's record for Aug 19, Oct 28 and Dec 17);
#    only their normalized compositions are meaningful.
#
# Writes ../data/dtsa2/measured_standards_quant.csv
import os
import sys

import java.io.File as File
import gov.nist.microanalysis.EPQLibrary as epq
import gov.nist.microanalysis.EPQLibrary.Detector as epd
import gov.nist.microanalysis.EPQTools as ept

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
DATA = os.path.join(HERE, "..", "data")
STD = os.path.join(DATA, "standards-2026-11")
DEC17 = os.path.join(DATA, "edx-2026-12-17")
BOX = os.path.join(DATA, "box-2026-12-19", "spectra")
OUT = os.path.join(DATA, "dtsa2")
if not os.path.isdir(OUT):
    os.makedirs(OUT)

TOA = 35.0  # deg; the take-off angle at the ~10 mm working distance all of these were measured at
RESO = float(os.environ.get("DET_RESO_EV", "127.9"))  # Mn Ka FWHM of the model detector; 127.9 eV (the standards'
# header, 7.68 us amp time) reproduces Ronnie's k-ratios; 130.4 eV (the Dec 17 header, 1.92 us) moves them by up to 1.5 %
DET = epd.EDSDetector.createSDDDetector(4096, 5.0, RESO)
EL = [epq.Element.Mg, epq.Element.Al, epq.Element.Si]
STD_COMP = {epq.Element.Mg: epq.Composition([epq.Element.Mg, epq.Element.O], [0.6030, 0.3970]),
            epq.Element.Al: epq.Composition([epq.Element.Al], [1.0]),
            epq.Element.Si: epq.Composition([epq.Element.Si], [1.0])}
STD_FILE = {5: {epq.Element.Mg: "MgO_5kV.msa", epq.Element.Al: "Al_5kV.msa", epq.Element.Si: "Si_5kV.msa"},
            15: {epq.Element.Mg: "MgO_15kV.msa", epq.Element.Al: "Al_15kV.msa", epq.Element.Si: "Si_15kV.msa"}}
DEC17_NAMES = ["9fxeqt_cluster", "9fxeqt_broad", "c3k0n5_cluster", "c3k0n5_broad",
               "u23y78_cluster", "u23y78_broad", "4yghtr_cluster", "4yghtr_broad"]
CONTROLS = ["2026-08-19_AlSi10Mg_polished_5kV", "2026-09-16_AlSi10Mg_5kV_100s", "2026-09-16_AlSi10Mg_5kV_200s",
            "2026-09-23_AlSi10Mg_5kV_47s", "2026-09-23_AlSi10Mg_5kV_380s", "2026-11-13_Al_standard_5kV",
            "2026-10-26_9fxeqt_area", "2026-10-26_4yghtr_spot", "2026-10-26_4yghtr_broad",
            "2026-10-28_u23y78_area", "2026-10-28_lo7ty1_area", "2026-10-28_by02uy_area", "2026-10-28_09pol5_area"]
ASSUMED_NA = 3.2


def read(path, e0=None, probe_na=None):
    s = ept.SpectrumFile.open(File(path))[0]
    p = s.getProperties()
    p.setDetector(DET)
    p.setNumericProperty(epq.SpectrumProperties.TakeOffAngle, TOA)
    if e0 is not None:
        p.setNumericProperty(epq.SpectrumProperties.BeamEnergy, e0)
    if probe_na is not None:
        p.setNumericProperty(epq.SpectrumProperties.ProbeCurrent, probe_na)
    return s


def num(s, prop, default=float("nan")):
    try:
        return s.getProperties().getNumericProperty(prop)
    except Exception:  # noqa: E722 (property missing)
        return default


def quantifier(kv):
    q = epq.QuantifyUsingStandards(DET, kv * 1000.0)
    for el in EL:
        q.addStandard(el, STD_COMP[el], read(os.path.join(STD, STD_FILE[kv][el])))
    return q


def kratios(res):
    out = {}
    try:
        krs = res.getUnknown().getProperties().getKRatioProperty(epq.SpectrumProperties.KRatios)
        for xrts in krs.keySet():
            el = xrts.getElement()
            out[el] = (krs.getKRatio(xrts), krs.getError(xrts))
    except Exception, e:  # noqa: E999 (Jython 2.7)
        print("no k-ratios: %s" % e)
    return out


def quantify(q, spec):
    res = q.compute(spec)
    c = res.getComposition()
    kr = kratios(res)
    wf = [c.weightFraction(el, False) for el in EL]
    dwf = [c.weightFractionU(el, False).uncertainty() for el in EL]
    return wf, dwf, kr, (res.getWarningMessage() or "")


def main():
    rows = ["set,spectrum,E0_keV,probe_nA,probe_from,k_Mg,dk_Mg,k_Al,dk_Al,k_Si,dk_Si,Mg_wf,Al_wf,Si_wf,"
            "dMg_wf,dAl_wf,dSi_wf,sum,Mg_norm,Al_norm,Si_norm,warning"]

    def row(label, name, kv, s, probe_from):
        wf, dwf, kr, warn = quantify(qs[kv], s)
        tot = sum(wf)
        k = [kr.get(el, (float("nan"), float("nan"))) for el in EL]
        rows.append("%s,%s,%.1f,%.2f,%s,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%s" % (
            label, name, kv, num(s, epq.SpectrumProperties.ProbeCurrent), probe_from,
            k[0][0], k[0][1], k[1][0], k[1][1], k[2][0], k[2][1], wf[0], wf[1], wf[2], dwf[0], dwf[1], dwf[2],
            tot, wf[0] / tot, wf[1] / tot, wf[2] / tot, warn.replace(",", ";").replace("\n", " ")))
        print(rows[-1])

    qs = {5: quantifier(5), 15: quantifier(15)}
    for name in DEC17_NAMES:  # the header's probe current (3.32 nA, Ronnie's Faraday-cup reading)
        row("dec17_5kV_vs_5kV_standards", name, 5, read(os.path.join(DEC17, name + ".msa"), e0=5.0), "header")
    for name in DEC17_NAMES:
        row("dec17_15kV_header_vs_15kV_standards", name, 15, read(os.path.join(DEC17, name + ".msa"), e0=15.0), "header")
    for name in CONTROLS:
        row("controls_5kV_vs_5kV_standards", name, 5,
            read(os.path.join(BOX, name + ".msa"), e0=5.0, probe_na=ASSUMED_NA), "assumed 3.2 nA")
    open(os.path.join(OUT, "measured_standards_quant.csv"), "w").write("\n".join(rows) + "\n")


main()
