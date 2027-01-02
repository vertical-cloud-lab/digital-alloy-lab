#!/usr/bin/env python3
"""Scheil and equilibrium solidification of the lab's atomized powders, with open CALPHAD databases.

SIMULATION. pycalphad + scheil with MatCalc's open databases: mc_al v2.032 (pycalphad/binder
re-encoding, from the ORCHID project repository) for the Al alloys and mc_ni v2.036 (matcalc.at) for
the nickel-aluminum bronze. Both files are downloaded on first use and checked against the SHA-256
recorded by PR 238 (branch claude/issue-235-20261105-0233, arroyave-orchid-tools/pycalphad-al-cu/),
whose loading patches are reused unchanged: the GP_MAT order-disorder link is removed from mc_al, and
mc_ni is converted to the TDB subset pycalphad parses (syntax only, no number changed; the function
below is copied from that branch's onr_yip_run_calphad_ref.py).

Known limits, from PR 238's README: the mc_ni liquidus of C63000 is 50-70 K above the handbook value
(1,054 C) because Cu-Al-Ni-Fe interactions are missing; its primary phase (NiAl-type kappa) is
probably an artifact. Treat the NAB numbers as a qualitative phase sequence. The Al-Si results match
TCAL literature values to about 1 K (PR 238).

Compositions (wt %): 4047 and 6063 are nominal mid-specification, because no chemistry of those
lots exists; NAB uses the EDS composition of powder lot k7m2q9 (caliber PR 28, 20 kV area scan); the
AlSi10Mg row is the commercial powder that the Utah coupons were printed from (PR 238's
powder-certificate composition), kept as a reference.

    python scheil_powders.py            # writes ../data/scheil/*.csv
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
import time
import urllib.request
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data" / "scheil"
CACHE = Path(os.environ.get("FM_TDB_CACHE", "/tmp/fm_tdb"))

TDBS = {
    "mc_al": dict(file="mc_al_v2.032.pycalphad.tdb",
                  url="https://raw.githubusercontent.com/orchid-calphad/orchid-project.org/main/data/databases/binder/mc_al_v2.032.pycalphad.tdb",
                  sha256="54624a7b064106333d541d2a5e81d972d8a83a549f6ecee8ead2aa66900d6d20",
                  license="ODbL 1.0 / DbCL 1.0"),
    "mc_ni": dict(file="mc_ni_v2036.tdb",
                  url="https://www.matcalc.at/images/stories/Download/Database/mc_ni_v2036.tdb",
                  sha256="84ba813156e1f7d8bde495d74420319afec03572b981f6b56103807f305313ab",
                  license="ODbL 1.0 / DbCL 1.0"),
}
MW = {"AL": 26.9815385, "SI": 28.0855, "MG": 24.305, "FE": 55.845, "MN": 54.938044, "CU": 63.546,
      "NI": 58.6934}
P0 = 101325.0

# mc_al metastable precipitates, clusters and helper phases (PR 238's list), excluded from both
# equilibrium and Scheil
METASTABLE_MC_AL = {
    "GP_MAT", "GP_MGSI", "MGSI_B_P", "MG5SI6_B_DP", "PRE_B_DP", "B_PRIME_L", "B_PRIME_H", "BETA_DP",
    "AL_B_DP", "TH_DP_GPB", "THETA_PRIME", "U1_PHASE", "U2_PHASE", "CL_CUMG0", "CL_CUMG1", "CL_MGSI",
    "CL_ALMGSI", "L12AL3ZR", "ALMGZN_GP", "ETA_P_ALMGZN", "ALCRSI", "FCCAL", "FCCMG", "FCCSI"}
# mc_ni phases plausible in Cu-Al-Ni-Fe-Mn (PR 238 / ONR YIP choice)
PHASES_MC_NI = ["LIQUID", "FCC_A1", "BCC_A2", "NIAL", "GAMMA_PRIME", "HCP_A3"]

ALLOYS = [
    dict(key="al4047", label="Al 4047 (nominal Al-12Si)", db="mc_al", dep="AL", wt={"SI": 12.0},
         basis="nominal mid-spec; lot chemistry not measured"),
    dict(key="al4047_fe", label="Al 4047 + 0.4 Fe (nominal)", db="mc_al", dep="AL", wt={"SI": 12.0, "FE": 0.4},
         basis="nominal, Fe at half its 0.8 % limit; lot chemistry not measured"),
    dict(key="al6063", label="Al 6063 (nominal)", db="mc_al", dep="AL", wt={"SI": 0.4, "MG": 0.675, "FE": 0.2},
         basis="nominal mid-spec; lot chemistry not measured"),
    dict(key="alsi10mg", label="AlSi10Mg (commercial powder, reference)", db="mc_al", dep="AL",
         wt={"SI": 9.92, "MG": 0.291, "FE": 0.137}, basis="powder certificate composition used by PR 238"),
    dict(key="nab_k7m2q9", label="NAB C63000, lot k7m2q9 (EDS)", db="mc_ni", dep="CU",
         wt={"AL": 9.2, "NI": 5.33, "FE": 3.42, "MN": 0.14}, basis="EDS 20 kV area scan of the powder (caliber PR 28)"),
]

# --------------------------------------------------------------------------------------------- TDBs
KEEP = {"ELEMENT", "SPECIES", "FUNCTION", "TYPE_DEFINITION", "PHASE", "CONSTITUENT", "PARAMETER",
        "TEMP_LIM", "DEFINE_SYSTEM_DEFAULT", "DEFAULT_COMMAND"}
ABBREV = {"PARA": "PARAMETER", "PARAM": "PARAMETER", "FUNC": "FUNCTION", "FUNCT": "FUNCTION",
          "CONST": "CONSTITUENT", "TYPE_DEF": "TYPE_DEFINITION", "ELEM": "ELEMENT", "SPEC": "SPECIES"}
PARAM_TYPES = {"G", "L", "TC", "BMAGN"}
PARAM_RE = re.compile(r"^PARAMETER\s+(\w+)\(\s*([^,;:()]+?)\s*,\s*([^;()]+?)\s*;\s*(\d+)\s*\)\s")


def clean_tdb_text(raw, elements=None):
    """MatCalc TDB -> the TDB subset pycalphad parses. Syntax only; no number is changed.
    (Copied from PR 238's onr_yip_run_calphad_ref.py.)"""
    keep_el = None if elements is None else {e.upper() for e in elements} | {"VA", "*"}
    txt = raw.replace("\r", "").encode("ascii", "ignore").decode("ascii")
    lines = [l.split("$", 1)[0] for l in txt.split("\n")]
    cmds = []
    for c in " ".join(lines).split("!"):
        cmds.extend(re.split(r"\s(?=PARAMETER\s+\w+\()", c))
    order_disorder = {}
    used = set()
    for c in cmds:
        t = c.split()
        if len(t) == 4 and t[0].upper() == "ATTACH_CONTRIBUTION" and t[3].upper() == "ORDER_DISORDER":
            order_disorder[t[1].upper()] = t[2].upper()
        if len(t) > 2 and t[0].upper() == "PHASE":
            used.update(t[2])
    free = [ch for ch in "QXZJKUWY1234567" if ch not in used]
    od_char, out = {}, []
    for ordered, disordered in order_disorder.items():
        od_char[ordered] = free.pop(0)
        out.append(f"TYPE_DEFINITION {od_char[ordered]} GES A_P_D {ordered} DIS_PART {disordered} !")
    for c in cmds:
        c = re.sub(r"\s+", " ", c).strip()
        if not c:
            continue
        kw = ABBREV.get(c.split(" ", 1)[0].upper(), c.split(" ", 1)[0].upper())
        if kw not in KEEP:
            continue
        c = kw + c[len(c.split(" ", 1)[0]):]
        if kw in ("PHASE", "CONSTITUENT"):
            c = c.split(">", 1)[0].strip()
        if kw == "PHASE":
            t = c.split()
            if t[1].upper() in od_char:
                t[2] += od_char[t[1].upper()]
                c = " ".join(t)
        if kw == "PARAMETER":
            m = PARAM_RE.match(c)
            if not m:
                toks = set(re.findall(r"[A-Z][A-Z]?", c.split(")", 1)[0].split("(", 1)[-1].upper()))
                if keep_el is not None and not toks <= keep_el:
                    continue
                raise ValueError("malformed PARAMETER in the requested subsystem: " + c[:120])
            if m.group(1).upper() not in PARAM_TYPES:
                continue
            if keep_el is not None:
                species = {s.strip().rstrip("%").upper() for sub in m.group(3).split(":") for s in sub.split(",")}
                if not species <= keep_el:
                    continue
        c = re.sub(r"REF:\s*(\S+)", r"REF_\1", c)
        out.append(c + " !")
    return "\n".join(out) + "\n"


def get_tdb(key: str) -> Path:
    meta = TDBS[key]
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / meta["file"]
    if not path.exists():
        print(f"downloading {meta['url']}", flush=True)
        req = urllib.request.Request(meta["url"], headers={"User-Agent": "pycalphad script"})
        with urllib.request.urlopen(req, timeout=120) as r:
            path.write_bytes(r.read())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != meta["sha256"]:
        raise RuntimeError(f"{path}: sha256 {digest} does not match {meta['sha256']}")
    return path


def load_db(key: str):
    from pycalphad import Database
    raw = get_tdb(key).read_text(encoding="latin-1" if key == "mc_ni" else "utf-8", errors="ignore")
    if key == "mc_al":
        a = "TYPE_DEFINITION ^ GES A_P_D GP_MAT DIS_PART FCC_A1 !"
        assert a in raw
        raw = raw.replace(a, "$ GP_MAT order-disorder link removed")
        raw = raw.replace("PHASE GP_MAT %^", "PHASE GP_MAT %")
        return Database.from_string(raw, fmt="tdb")
    return Database.from_string(clean_tdb_text(raw, ["AL", "CU", "FE", "MN", "NI"]), fmt="tdb")


# ------------------------------------------------------------------------------------ thermodynamics
def wt_to_x(wt: dict) -> dict:
    n = {k: w / MW[k] for k, w in wt.items() if w > 0}
    s = sum(n.values())
    return {k: n[k] / s for k in n}


def setup(db, alloy):
    from pycalphad.core.utils import filter_phases, unpack_species
    wt = dict(alloy["wt"])
    wt[alloy["dep"]] = 100.0 - sum(wt.values())
    els = sorted(wt)
    comps = els + ["VA"]
    if alloy["db"] == "mc_al":
        phases = [p for p in filter_phases(db, unpack_species(db, comps)) if p not in METASTABLE_MC_AL]
    else:
        phases = filter_phases(db, unpack_species(db, comps), [p for p in PHASES_MC_NI if p in db.phases])
    return comps, phases, wt_to_x(wt), wt


def eq_scan(db, comps, phases, x, dep, T_K):
    """Equilibrium phase amounts (moles of formula units, normalized) at each temperature."""
    from pycalphad import equilibrium, variables as v
    conds = {v.T: [float(t) for t in T_K], v.P: P0, v.N: 1.0}
    conds.update({v.X(e): x[e] for e in sorted(x) if e != dep})
    eq = equilibrium(db, comps, phases, conds)
    ph = eq.Phase.values.reshape(-1, eq.Phase.shape[-1])
    npv = eq.NP.values.reshape(-1, eq.NP.shape[-1])
    X = eq.X.values.reshape(-1, eq.X.shape[-2], eq.X.shape[-1])
    els = [str(c) for c in eq.component.values]
    rows = []
    for i, T in enumerate(T_K):
        r = {"T_C": float(T) - 273.15}
        for j, p in enumerate(ph[i]):
            if p == "" or not np.isfinite(npv[i][j]):
                continue
            name = phase_label(str(p), {e: float(X[i][j][k]) for k, e in enumerate(els)})
            r[name] = r.get(name, 0.0) + float(npv[i][j])
        rows.append(r)
    return pd.DataFrame(rows).fillna(0.0)


def phase_label(phase: str, xx: dict) -> str:
    """Name composition sets the way the literature does (NAB labels from PR 238)."""
    if phase == "LIQUID":
        return "liquid"
    if xx.get("CU", 0) > 0.3 or xx.get("NI", 0) > 0.2:
        if phase == "FCC_A1":
            return "alpha (fcc)" if xx.get("CU", 0) > 0.5 else "fcc (Fe/Ni-rich)"
        if phase in ("BCC_A2", "BCC_B2"):
            if xx.get("CU", 0) > 0.5:
                return "beta (Cu-rich bcc)"
            return "kappa Fe-rich bcc" if xx.get("FE", 0) >= xx.get("NI", 0) else "kappa NiAl-type bcc"
        if phase == "NIAL":
            return "kappa NiAl (B2)"
        if phase == "GAMMA_PRIME":
            return "gamma' Ni3Al"
    names = {"FCC_A1": "(Al)", "SI_DIAMOND_A4": "Si", "DIAMOND_A4": "Si", "MG2SI_B": "Mg2Si",
             "ALFESI_T6": "beta-AlFeSi", "ALFESI_T5": "alpha-AlFeSi", "PI_ALFEMGSI": "pi-AlFeMgSi",
             "AL13FE4": "Al13Fe4", "ALCRFEMNSI": "alpha-Al(Fe,Mn)Si", "AL6MN": "Al6(Mn,Fe)"}
    return names.get(phase, phase)


def scheil(db, comps, phases, x, dep, start_K):
    from pycalphad import variables as v
    from scheil import simulate_scheil_solidification
    comp = {v.X(e): x[e] for e in sorted(x) if e != dep}
    res = simulate_scheil_solidification(db, comps, phases, comp, start_K, step_temperature=1.0)
    T = np.array(res.temperatures) - 273.15
    df = pd.DataFrame({"T_C": T, "fraction_solid": np.array(res.fraction_solid)})
    for ph, cum in res.cum_phase_amounts.items():
        if np.max(cum) > 1e-6:
            df["cum_" + phase_label(ph, {"CU": 1.0} if dep == "CU" and ph != "LIQUID" else {})] = np.array(cum)
    return df, bool(res.converged)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    dbs = {}
    rows = []
    for a in ALLOYS:
        t0 = time.time()
        if a["db"] not in dbs:
            dbs[a["db"]] = load_db(a["db"])
        db = dbs[a["db"]]
        comps, phases, x, wt = setup(db, a)
        if a["db"] == "mc_al":
            T_hi, T_lo = 700.0 + 273.15, 450.0 + 273.15
        else:
            T_hi, T_lo = 1200.0 + 273.15, 550.0 + 273.15
        T = np.arange(T_hi, T_lo - 1e-9, -2.0)
        eqf = eq_scan(db, comps, phases, x, a["dep"], T)
        eqf.to_csv(OUT / f"{a['key']}_equilibrium.csv", index=False, float_format="%.5g")
        liq = eqf["liquid"] if "liquid" in eqf else pd.Series(np.zeros(len(eqf)))
        i_liq = int(np.argmax(liq.to_numpy() < 1 - 1e-4))
        i_sol = int(np.argmax(liq.to_numpy() < 1e-4))
        eq_liquidus = float(eqf["T_C"].iloc[i_liq - 1]) if i_liq > 0 else np.nan
        eq_solidus = float(eqf["T_C"].iloc[i_sol]) if (liq.to_numpy() < 1e-4).any() else np.nan
        primary = [c for c in eqf.columns if c not in ("T_C", "liquid") and eqf[c].iloc[i_liq] > 1e-6]
        sch, conv = scheil(db, comps, phases, x, a["dep"], eq_liquidus + 273.15 + 5.0)
        sch.to_csv(OUT / f"{a['key']}_scheil.csv", index=False, float_format="%.5g")
        Tz, fs = sch["T_C"].to_numpy(), sch["fraction_solid"].to_numpy()
        first = float(Tz[np.argmax(fs > 1e-4)])
        rt = eqf.iloc[-1]
        row = dict(key=a["key"], alloy=a["label"], database=a["db"], composition_wt="; ".join(f"{k} {v:.3g}" for k, v in sorted(wt.items())),
                   composition_basis=a["basis"], eq_liquidus_C=round(eq_liquidus, 1), eq_solidus_C=round(eq_solidus, 1),
                   eq_freezing_range_K=round(eq_liquidus - eq_solidus, 1), eq_primary_phase=", ".join(primary),
                   scheil_first_solid_C=round(first, 1), scheil_terminal_C=round(float(Tz[-1]), 1),
                   scheil_final_fs=round(float(fs[-1]), 4), scheil_converged=conv,
                   scheil_freezing_range_K=round(first - float(Tz[-1]), 1))
        for f in (0.5, 0.9, 0.99):
            row[f"scheil_T_fs{int(f * 100):02d}_C"] = round(float(np.interp(f, fs, Tz)), 1) if fs[-1] >= f else np.nan
        row["scheil_phases"] = ", ".join(c[4:] for c in sch.columns if c.startswith("cum_"))
        row[f"eq_phases_at_{rt['T_C']:.0f}C"] = "; ".join(f"{c} {rt[c]:.3f}" for c in eqf.columns if c not in ("T_C",) and rt[c] > 1e-4)
        row["wall_s"] = round(time.time() - t0, 1)
        rows.append(row)
        print(row, flush=True)
    s = pd.DataFrame(rows)
    s.to_csv(OUT / "summary.csv", index=False)
    meta = pd.DataFrame([dict(database=k, file=v["file"], sha256=v["sha256"], url=v["url"], license=v["license"]) for k, v in TDBS.items()])
    meta.to_csv(OUT / "databases_used.csv", index=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
