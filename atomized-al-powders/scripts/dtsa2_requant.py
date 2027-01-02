# Jython 2.7 script for NIST DTSA-II Polaris 2026-10-07 (EPQ 15.1.58). Run with scripts/run_dtsa2.sh.
#
# Step 2 of reproducing Ronnie's Dec 17, 2026 DTSA-II analysis (issue 159). His measured MgO, Al and Si
# standard spectra are not in the attachments, so the standards here are simulated by DTSA-II itself for an
# SDD like the EDAX Octane Plus (130.4 eV at Mn Ka, 5 eV/channel, 35 deg take-off). For each of the eight
# spectra it:
#   1. computes the Duane-Hunt limit (the highest photon energy in the continuum = the electrons' landing energy);
#   2. filter-fits Mg, Al and Si against the simulated standards and runs XPP, at 15 keV (the header's
#      beam energy, as in Ronnie's report) and at the spectrum's own Duane-Hunt energy;
#   3. as a control, simulates nominal 4047 and 6063 at the same energy and quantifies them the same way.
# The absolute k-ratios depend on the simulated detector's solid angle, so only the normalized results compare.
#
# Writes ../data/dtsa2/requant.csv, duane_hunt_epq.csv and simulated_{5,15}keV.csv
import os
import sys

import java.io.File as File
import gov.nist.microanalysis.EPQLibrary as epq
import gov.nist.microanalysis.EPQLibrary.Detector as epd
import gov.nist.microanalysis.EPQTools as ept

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
DATA = os.path.join(HERE, "..", "data", "edx-2026-12-17")
OUT = os.path.join(HERE, "..", "data", "dtsa2")
if not os.path.isdir(OUT):
    os.makedirs(OUT)

NAMES = ["9fxeqt_cluster", "9fxeqt_broad", "c3k0n5_cluster", "c3k0n5_broad",
         "u23y78_cluster", "u23y78_broad", "4yghtr_cluster", "4yghtr_broad"]
TOA = 35.0
PROBE_NA = 3.32
EL = [epq.Element.Mg, epq.Element.Al, epq.Element.Si]

DET = epd.EDSDetector.createSDDDetector(4096, 5.0, 130.4)


def comp(pairs):
    els = [getattr(epq.Element, e) for e, _ in pairs]
    return epq.Composition(els, [w for _, w in pairs])


STD = {epq.Element.Mg: comp([("Mg", 0.6030), ("O", 0.3970)]),
       epq.Element.Al: comp([("Al", 1.0)]),
       epq.Element.Si: comp([("Si", 1.0)])}
# Nominal compositions (mid-range of the Aluminum Association limits; Fe at a typical level)
NOMINAL = {"4047 nominal": comp([("Al", 0.8640), ("Si", 0.1200), ("Fe", 0.0080), ("Mg", 0.0010), ("Cu", 0.0030),
                                 ("Mn", 0.0015), ("Zn", 0.0025)]),
           "6063 nominal": comp([("Al", 0.9874), ("Si", 0.0040), ("Mg", 0.0068), ("Fe", 0.0018)])}


def props(e0, lt=100.0):
    p = epq.SpectrumProperties()
    p.setNumericProperty(epq.SpectrumProperties.BeamEnergy, e0)
    p.setNumericProperty(epq.SpectrumProperties.ProbeCurrent, PROBE_NA)
    p.setNumericProperty(epq.SpectrumProperties.LiveTime, lt)
    p.setNumericProperty(epq.SpectrumProperties.TakeOffAngle, TOA)
    p.setDetector(DET)
    return p


def simulate(c, e0, lt=100.0):
    s = epq.SpectrumSimulator.Basic.generateSpectrum(c, props(e0, lt), True)
    s.getProperties().setDetector(DET)
    s.getProperties().setNumericProperty(epq.SpectrumProperties.TakeOffAngle, TOA)
    return s


def read(name):
    s = ept.SpectrumFile.open(File(os.path.join(DATA, name + ".msa")))[0]
    p = s.getProperties()
    p.setDetector(DET)
    p.setNumericProperty(epq.SpectrumProperties.TakeOffAngle, TOA)
    return s


def with_e0(s, e0):
    c = epq.SpectrumUtils.copy(s)
    c.getProperties().setNumericProperty(epq.SpectrumProperties.BeamEnergy, e0)
    c.getProperties().setDetector(DET)
    c.getProperties().setNumericProperty(epq.SpectrumProperties.TakeOffAngle, TOA)
    return c


_q = {}


def quantifier(e0):
    key = round(e0, 2)
    if key not in _q:
        q = epq.QuantifyUsingStandards(DET, e0 * 1000.0 if e0 < 100 else e0)
        for el in EL:
            q.addStandard(el, STD[el], simulate(STD[el], e0, 60.0))
        _q[key] = q
    return _q[key]


def quantify(spec, e0):
    q = quantifier(e0)
    r = q.compute(with_e0(spec, e0))
    c = r.getComposition()
    wf = [c.weightFraction(el, False) for el in EL]
    return wf, r.getWarningMessage()


def duane_hunt(spec):
    out = {}
    for nm in ("DefaultDuaneHunt", "LinearDuaneHunt", "AltDuaneHunt"):
        try:
            out[nm] = getattr(epq.DuaneHuntLimit, nm).compute(spec)
        except Exception, e:  # noqa: E999 (Jython 2.7)
            out[nm] = float("nan")
    return out


def main():
    dh_rows = ["spectrum,header_beam_keV,DefaultDuaneHunt_keV,LinearDuaneHunt_keV,AltDuaneHunt_keV"]
    rows = ["spectrum,E0_keV,Mg_wf,Al_wf,Si_wf,sum,Mg_norm,Al_norm,Si_norm,warning"]
    for name in NAMES:
        s = read(name)
        e_hdr = s.getProperties().getNumericProperty(epq.SpectrumProperties.BeamEnergy)
        dh = duane_hunt(s)
        dh_rows.append("%s,%.2f,%.3f,%.3f,%.3f" % (name, e_hdr, dh["DefaultDuaneHunt"] / 1.0,
                                                   dh["LinearDuaneHunt"], dh["AltDuaneHunt"]))
        print(dh_rows[-1])
    for e0 in (15.0, 5.0):
        for name in NAMES + list(NOMINAL.keys()):
            if name in NOMINAL:
                s = simulate(NOMINAL[name], e0, 110.0)
                label = name + " (simulated)"
            else:
                s = read(name)
                label = name
            wf, warn = quantify(s, e0)
            tot = sum(wf)
            rows.append("%s,%.1f,%.5f,%.5f,%.5f,%.5f,%.4f,%.4f,%.4f,%s" % (
                label, e0, wf[0], wf[1], wf[2], tot, wf[0] / tot, wf[1] / tot, wf[2] / tot,
                (warn or "").replace(",", ";").replace("\n", " ")))
            print(rows[-1])
    open(os.path.join(OUT, "duane_hunt_epq.csv"), "w").write("\n".join(dh_rows) + "\n")
    # Simulated reference spectra (characteristic lines + continuum, counts per 5 eV channel, 3.32 nA, 100 s live)
    sims = [("4047_nominal", NOMINAL["4047 nominal"]), ("6063_nominal", NOMINAL["6063 nominal"]),
            ("pure_Al", STD[epq.Element.Al])]
    for e0 in (5.0, 15.0):
        lines = ["energy_eV," + ",".join(n for n, _ in sims)]
        specs = [epq.SpectrumSimulator.Basic.generateSpectrum(c, props(e0, 100.0), True) for _, c in sims]
        for i in range(0, 3300):
            lines.append("%.1f," % (i * 5.0) + ",".join("%.3f" % sp.getCounts(i) for sp in specs))
        open(os.path.join(OUT, "simulated_%dkeV.csv" % int(e0)), "w").write("\n".join(lines) + "\n")
    open(os.path.join(OUT, "requant.csv"), "w").write("\n".join(rows) + "\n")


main()
