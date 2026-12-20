# Jython 2.7 script for NIST DTSA-II Polaris 2026-10-07 (EPQ 15.1.58). Run with scripts/run_dtsa2.sh.
#
# Issue 159, Dec 20: can the shape of the particles make Mg read high? Monte Carlo (NISTMonte Gen3) of the
# emitted Mg Ka, Al Ka, Si Ka and O Ka from
#   flat         a flat, polished surface of the alloy, beam normal to it (the reference),
#   sphere       a 60 um sphere of the alloy on carbon, with the beam rastered evenly over the whole sphere,
#   sphere+MgO   the same sphere under a MgO skin of the given thickness,
#   flat+MgO     the flat surface under the same skin.
# The detector is DTSA-II's default SDD at 35 deg elevation, 50 mm away, azimuth 0 (+x). Only characteristic
# emission is counted (no secondary fluorescence; Al Ka fluoresces Mg K by a few % at most).
#
# The raster: 8 equal-area rings (r/R = sqrt((k + 0.5) / 8)) x 9 azimuths from 0 (toward the detector) to 180 deg
# (away from it). The other half of the sphere is the mirror image, so azimuths 22.5-157.5 count twice.
# Every beam position runs the same number of trajectories, so the weighted mean is the rastered intensity.
#
# Usage: run_dtsa2.sh dtsa2_sphere_mc.py <out.csv> <e0_keV> <n_traj_per_position> <case> [<case> ...]
#   case = flat:6063 | sphere:6063 | sphere:6063:MgO:5 (skin thickness in nm) | flat:6063:MgO:5
# Writes one row per case and line: case, alloy, geometry, skin, skin_nm, e0_keV, n_positions, n_traj, line,
# emitted, generated (both per the accumulator's dose normalization; only ratios between cases are used).
import math
import sys
import time

import gov.nist.microanalysis.EPQLibrary as epq
import gov.nist.microanalysis.EPQLibrary.Detector as epd
import gov.nist.microanalysis.NISTMonte as nm
import gov.nist.microanalysis.NISTMonte.Gen3 as nm3
import gov.nist.microanalysis.Utility as epu


def material(pairs, rho_g_cc):
    els = [getattr(epq.Element, e) for e, _ in pairs]
    return epq.Material(epq.Composition(els, [w for _, w in pairs]), epq.ToSI.gPerCC(rho_g_cc))


# Bulk compositions (wt fraction): 6063 as in dtsa2_requant.py (Si and Mg mid-range of the Aluminum Association
# limits, Fe at a typical level). 4047 is Al-12Si-0.1Mg only: its Fe, Cu, Mn and Zn (1.45 % together in
# dtsa2_requant.py) triple the run time and barely change how Mg, Al and Si Ka are absorbed; every result here is a
# ratio of a sphere (or skin) to a flat surface of the same composition.
ALLOY = {
    "6063": material([("Al", 0.9874), ("Si", 0.0040), ("Mg", 0.0068), ("Fe", 0.0018)], 2.69),
    "4047": material([("Al", 0.8790), ("Si", 0.1200), ("Mg", 0.0010)], 2.66),
}
SKIN = {"MgO": material([("Mg", 0.6030), ("O", 0.3970)], 3.58)}
CARBON = material([("C", 1.0)], 1.4)  # the tape under the particle
RADIUS = 30.0e-6  # m; 60 um across, near the lots' number D50. Far larger than the 0.4 um (5 kV) or 2.6 um (15 kV) range

LINES = [("Mg", epq.Element.Mg), ("Al", epq.Element.Al), ("Si", epq.Element.Si), ("O", epq.Element.O)]
XRTS = [epq.XRayTransition(el, epq.XRayTransition.KA1) for _, el in LINES]

DET = epd.EDSDetector.createSDDDetector(4096, 5.0, 130.4)  # elevation 35 deg, azimuth 0, 50 mm, optimal WD 20 mm
ORIGIN = epq.SpectrumUtils.getSamplePosition(DET.getProperties())

N_RING, N_AZ = 8, 9
POSITIONS = []  # (x, y, weight) in units of the radius
for k in range(N_RING):
    u = math.sqrt((k + 0.5) / N_RING)
    for j in range(N_AZ):
        phi = math.pi * j / (N_AZ - 1)
        POSITIONS.append((u * math.cos(phi), u * math.sin(phi), 1.0 if j in (0, N_AZ - 1) else 2.0))


def run(e0, n_traj, build, x=0.0, y=0.0):
    monte = nm.MonteCarloSS()
    beam = nm.GaussianBeam(1.0e-9)
    beam.setCenter([ORIGIN[0] + x, ORIGIN[1] + y, -0.099])
    monte.setElectronGun(beam)
    monte.setBeamEnergy(epq.ToSI.keV(e0))
    build(monte, monte.getChamber())
    ch = nm3.CharacteristicXRayGeneration3.create(monte)
    xrt = nm3.XRayTransport3.create(monte, DET, ch)
    acc = nm3.XRayAccumulator3(XRTS, "Characteristic", 1.0e-9)
    xrt.addXRayListener(acc)
    monte.runMultipleTrajectories(n_traj)
    return [(acc.getEmitted(t), acc.getGenerated(t)) for t in XRTS]


def builder(geometry, alloy, skin, skin_m):
    mat = ALLOY[alloy]
    if geometry == "flat":
        def build(monte, chamber):
            top = ORIGIN
            if skin:
                monte.addSubRegion(chamber, SKIN[skin], nm.MultiPlaneShape.createFilm(
                    [0.0, 0.0, -1.0], epu.Math2.plus(ORIGIN, [0.0, 0.0, skin_m]), skin_m))
                top = epu.Math2.plus(ORIGIN, [0.0, 0.0, 2.0 * skin_m])  # as DTSA-II's coatedSubstrate
            monte.addSubRegion(chamber, mat, nm.MultiPlaneShape.createSubstrate([0.0, 0.0, -1.0], top))
        return build

    def build(monte, chamber):
        r_out = RADIUS + skin_m
        center = epu.Math2.plus(ORIGIN, [0.0, 0.0, r_out])
        parent = chamber
        if skin:
            parent = monte.addSubRegion(chamber, SKIN[skin], nm.Sphere(center, r_out))
        monte.addSubRegion(parent, mat, nm.Sphere(center, RADIUS))
        monte.addSubRegion(chamber, CARBON, nm.MultiPlaneShape.createSubstrate(
            [0.0, 0.0, -1.0], epu.Math2.plus(ORIGIN, [0.0, 0.0, 2.0 * r_out])))
    return build


def main():
    out, e0, n_traj = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    rows = []
    for case in sys.argv[4:]:
        parts = case.split(":")
        geometry, alloy = parts[0], parts[1]
        skin = parts[2] if len(parts) > 2 else ""
        skin_nm = float(parts[3]) if len(parts) > 3 else 0.0
        build = builder(geometry, alloy, skin, skin_nm * 1.0e-9)
        t0 = time.time()
        if geometry == "flat":
            # same trajectories per run as each raster position, repeated to match the raster's total
            res = [run(e0, n_traj, build) for _ in range(N_RING)]
            w = [1.0] * len(res)
            npos = 1
        else:
            r_out = RADIUS + skin_nm * 1.0e-9
            res = [run(e0, n_traj, build, x * r_out, y * r_out) for x, y, _ in POSITIONS]
            w = [p[2] for p in POSITIONS]
            npos = len(POSITIONS)
        sw = sum(w)
        for i, (name, _) in enumerate(LINES):
            em = sum(wi * r[i][0] for wi, r in zip(w, res)) / sw
            ge = sum(wi * r[i][1] for wi, r in zip(w, res)) / sw
            rows.append("%s,%s,%s,%s,%g,%g,%d,%d,%s,%.8g,%.8g" % (case, alloy, geometry, skin, skin_nm, e0, npos,
                                                                n_traj, name, em, ge))
        sys.stderr.write("%s at %g keV: %.0f s\n" % (case, e0, time.time() - t0))
    f = open(out, "w")
    f.write("case,alloy,geometry,skin,skin_nm,e0_keV,n_positions,n_traj_per_position,line,emitted,generated\n")
    f.write("\n".join(rows) + "\n")
    f.close()


main()
