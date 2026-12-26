#!/usr/bin/env python3
"""Scratch copy of the simulation decks for one design folder (issue 551, round 6 circuit checks; round 4's, PR 653).

    python3 cc_scratch.py <name> <design folder or design.py> [--board <file.kicad_pcb>]

Builds $CIRCUIT_CHECKS_SCRATCH/<name>/ (default /tmp/r6-circuit-checks/<name>/):
    kicad/design.py, kicad/scan-controller.kicad_pcb      the design under test (copies)
    sim/spice/*.py                                        copies of sim/spice's scripts, with the substitutions below
    gate/*.py                                             copies of review/gate's supply.py, q2_margin.py, spice.py,
                                                          numerics.py, with the substitutions below
    sim/spice/out/faults_board.json                       bridge candidates read from the design's own board
    setup.json                                            what changed against rev A, and every substitution made

Nothing outside the scratch folder and this folder's out/ is written. The decks have some part models and values
typed in (the 2N7002's threshold, the Everlight 6N137, the 100 k pull-downs). For each part whose value in the
design's design.py differs from rev A's, the table below gives the text that goes into the scratch copy. A changed
part with no entry is listed under `changes_not_modeled` and printed: the decks then still hold rev A's part there.
"""
import importlib.util
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]                       # .../scan-controller
ST = SC / "study-rev-a1"
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r6-circuit-checks"))
REV_A_DESIGN = SC / "kicad" / "design.py"
REV_A_BOARD = SC / "kicad" / "scan-controller.kicad_pcb"
VT27 = 0.025865                            # kT/q at ngspice's default 27 C

# ---------------------------------------------------------------------------------------------------------------
# part data by the value in design.py. None = the part the decks already hold (no substitution).
FETS = {
    "2N7002": None,
    "BSS138P": dict(
        source="data sheet: Nexperia BSS138P (Table 7, Fig. 12, Fig. 13), read in part-checks/REPORT.md section 3",
        vth250=dict(min=0.9, typ=1.2, max=1.5, max_0C=1.57, max_m40C=1.68, min_70C=0.76, min_85C=0.71),
        rds5=dict(typ=1.0, max=2.0), cgs="34p", cgd="4p", ciss="38p"),
}
OPTOS = {
    "6N137S": None,
    "6N137S-TA1-L": dict(
        source="data sheet: Lite-On 6N137-L series DS70-2008-0035 Rev. D, read in part-checks/REPORT.md section 2",
        ift_typ=1.35e-3, ift_max=5e-3, if_off_max=250e-6, vf10_typ=1.38, vf10_max=1.70, vol_max_13mA=0.60,
        tp_typ=40e-9, tp_max_25C=75e-9, tp_max_m40_85C=100e-9, ioh_max=100e-6),
}

# round 6: U20 is an isolated gate driver in place of the gate optocoupler. Numbers by the value in design.py.
ISOLATORS = {
    "UCC5304DWVR": dict(
        source="data sheet: TI UCC5304 SLUSDV5B (April 2020), numbers as read for round 6 (issue 551)",
        von_i=dict(min=2.55, typ=2.7, max=2.85), voff_i=dict(min=2.35, typ=2.5, max=2.65),      # VCCI lockout, V
        von_o=dict(min=5.0, typ=5.5, max=5.9), voff_o=dict(min=4.7, typ=5.2, max=5.6),          # VDD lockout, V
        vih=dict(min=1.6, typ=1.8, max=2.0), vil=dict(min=0.8, typ=1.0, max=1.25),              # IN thresholds, V
        thold_i=dict(min=0.0, typ=40e-6, max=59e-6),      # output low this long after VCCI rises (no minimum given: 0)
        thold_o=dict(min=0.0, typ=22e-6, max=35e-6),      # the same after VDD rises
        tfall=dict(min=0.0, max=1e-6),                    # "<1 us" before the outputs are held low after a supply falls
        td=dict(min=0.0, typ=28e-9, max=40e-9),           # propagation delay, each edge (no minimum given: 0)
        pwd_max=5.5e-9, tpw_min=dict(typ=10e-9, max=20e-9), rin_pd=200e3, roh=5.0, rol=0.55,
        vclamp=dict(typ=1.5, max=2.1),                    # unpowered output with current forced in (2.1 V at 200 mA)
        ivcci_max=2.0e-3, ivdd_max=1.8e-3),
}
# UCC5304 as one subcircuit for every deck (pins in package order: 1 IN, 2 and 3 VCCI, 4 GND, 5 and 6 VSS, 7 OUT,
# 8 VDD). A threshold model built from the data sheet numbers above, not TI's model:
#  - both supply lockouts with their hysteresis; each side is enabled `thold` after its lockout releases and stays
#    enabled `tfall` after it trips (an RC timer read at half: a trip shorter than tfall does not disable it);
#  - IN: thresholds with hysteresis, 200 kohm to GND (an open input reads low). While the VCCI lockout is tripped
#    (the input side then still runs for `tfall`) the thresholds are vihu / vilu: the same numbers unless a deck
#    sets them, which is how "the thresholds are unspecified under the lockout" is tried;
#  - OUT = IN while both sides are enabled, after `td` (an RC read at half, so td is exact for a step; 1 ns at least);
#    5 ohm to VDD when high, 0.55 ohm to VSS when low;
#  - output side not enabled (lockout, power-up hold or no supply): with vun = 0 only the active clamp, modeled as
#    nothing below vcl - 0.3 V and 1.5 ohm above it (200 mA at vcl), so the pin floats on its loads below that; with
#    vun > 0 a 1 ohm source of vun volts, whatever VDD is (vun = 2.1: the data sheet only promises "below 2.1 V", so
#    this is the worst the pin may do; cc_supply6.py and cc_supply.py run with it);
#  - pins 2-3 and pins 5-6 are joined inside by 1 mohm (assumed: the data sheet gives each pair one name).
# Not in the model: the minimum input pulse width (every pulse passes: the unsafe side), pulse-width distortion
# (5.5 ns maximum), supply currents (2.0 mA and 1.8 mA maximum), common-mode transients.
# In a B source ngspice puts a parameter's value in as text, so each parameter stands alone inside its braces there.
U5304_SUB = """.subckt u5304 inp vcci1 vcci2 gndi vss1 vss2 out vdd params: voni=2.7 voffi=2.5 vono=5.5 voffo=5.2 vih=1.8 vil=1.0 vihu=1.8 vilu=1.0 tholdi=40u tholdo=22u tfall=1u td=28n roh=5 rol=0.55 vcl=1.5 vun=0
Rvc vcci1 vcci2 1m
Rvs vss1 vss2 1m
Rpd inp gndi 200k
Bhi hi 0 V = V(inp,gndi) > (V(uim) > 0.5 ? {vih} : {vihu}) ? 1 : (V(inp,gndi) < (V(uim) > 0.5 ? {vil} : {vilu}) ? 0 : (V(him) > 0.5 ? 1 : 0))
Rhi hi him 1k
Chi him 0 1p
Bui ui 0 V = V(vcci1,gndi) > {voni} ? 1 : (V(vcci1,gndi) < {voffi} ? 0 : (V(uim) > 0.5 ? 1 : 0))
Rui ui uim 1k
Cui uim 0 1p
Buo uo 0 V = V(vdd,vss1) > {vono} ? 1 : (V(vdd,vss1) < {voffo} ? 0 : (V(uom) > 0.5 ? 1 : 0))
Ruo uo uom 1k
Cuo uom 0 1p
Bei 0 ei I = V(uim) > 0.5 ? (1 - V(ei)) * 0.6931e-9 / max({tholdi}, 1e-9) : -V(ei) * 0.6931e-9 / max({tfall}, 1e-9)
Cei ei 0 1n
Beo 0 eo I = V(uom) > 0.5 ? (1 - V(eo)) * 0.6931e-9 / max({tholdo}, 1e-9) : -V(eo) * 0.6931e-9 / max({tfall}, 1e-9)
Ceo eo 0 1n
Blg lg 0 V = (V(ei) > 0.5 && V(eo) > 0.5 && V(him) > 0.5) ? 1 : 0
Rlg lg lgd 1k
Clg lgd 0 {max(td, 1e-9) / 693.1}
Bh vdd out I = V(lgd) > 0.5 ? V(vdd,out) / {roh} : 0
Bl out vss1 I = V(eo) > 0.5 ? (V(lgd) > 0.5 ? 0 : V(out,vss1) / {rol}) : ({vun} > 0 ? V(out,vss1) - {vun} : max(0, V(out,vss1) - ({vcl} - 0.3)) / 1.5)
.ends
"""


def fet_level1(vth250, rds5):
    """Level-1 MOSFET (as the decks use) that carries 250 uA at V_GS = vth250 and has rds5 ohm at V_GS = 5 V."""
    vto = vth250
    for _ in range(40):
        kp = 1.0 / (rds5 * (5.0 - vto))
        vto = vth250 - math.sqrt(2 * 250e-6 / kp)
    return round(vto, 4), round(kp, 4)


def led_is(vf10, n=1.7, rs=4.0):
    """Saturation current of the decks' LED model (n 1.7, 4 ohm) for a forward voltage vf10 at 10 mA."""
    return 0.01 * math.exp(-(vf10 - 0.01 * rs) / (n * VT27))


def public_path(q):
    """A path as out/ may name it: inside the repo, relative to the scan-controller folder; outside it (a design
    folder under /tmp), only its last two parts."""
    if not q:
        return q
    q = str(q)
    if q.startswith(str(SC) + "/"):
        return q[len(str(SC)) + 1:]
    return "a design folder outside the repository: " + "/".join(pathlib.Path(q).parts[-2:])


def load_design(path, modname):
    spec = importlib.util.spec_from_file_location(modname, str(path))
    m = importlib.util.module_from_spec(spec)
    sys.modules[modname] = m
    spec.loader.exec_module(m)
    return m


def spice_value(v):
    """design.py value -> SPICE number text (as faults.py's part_lines does)."""
    t = v.split()[0]
    if t.endswith("R"):
        return t[:-1]
    return t.replace("M", "Meg")


def design_diff(new, old):
    """What differs between two design modules, part by part."""
    A = {p.ref: p for p in old.PARTS}
    B = {p.ref: p for p in new.PARTS}
    out = []
    for ref in sorted(set(A) | set(B)):
        a, b = A.get(ref), B.get(ref)
        if a is None:
            out.append(dict(ref=ref, change="new part", value=b.value, pins=dict(b.pins), dnp=bool(b.dnp),
                            footprint=b.footprint))
            continue
        if b is None:
            out.append(dict(ref=ref, change="removed", value=a.value))
            continue
        d = {}
        for k in ("value", "pins", "footprint", "dnp", "lcsc", "mpn"):
            va, vb = getattr(a, k, None), getattr(b, k, None)
            if va != vb:
                d[k] = [va, vb]
        if d:
            out.append(dict(ref=ref, change="changed", **d))
    return out


class Subs:
    """Exact-text substitutions in the scratch copies. Each must match the expected number of times, or the run stops:
    a deck that changed upstream is then noticed instead of silently keeping rev A's value."""

    def __init__(self, root):
        self.root, self.rows = root, []

    def sub(self, rel, old, new, why, kind, count=1):
        p = self.root / rel
        t = p.read_text()
        n = t.count(old)
        if n != count:
            raise SystemExit(f"substitution failed in {rel}: expected {count} match(es) of {old!r}, found {n}")
        p.write_text(t.replace(old, new))
        self.rows.append(dict(file=rel, old=old, new=new, why=why, kind=kind))

    def add(self, rel, text, why, kind):
        """Text added at the end of a scratch copy (a new model)."""
        p = self.root / rel
        p.write_text(p.read_text().rstrip("\n") + "\n\n" + text)
        self.rows.append(dict(file=rel, old="(added at the end of the file)", new=text, why=why, kind=kind))


def round6_gate(S, P, iso, handled):
    """Round 6's gate circuit in the scratch decks: U20 an isolated gate driver (U5304_SUB) in place of the gate
    optocoupler, with a divider at its input (R12, R39) and one from its output to GATE_L (R31, R33); no Q2; U27's
    IN+ on GATE_L and IN- on NARM. The four resistor values are read from design.py."""
    src = iso["source"]
    val = P["U20"].value
    r12, r39, r31, r33 = (spice_value(P[r].value) for r in ("R12", "R39", "R31", "R33"))
    for rel, var in (("sim/spice/models.py", "U5304"), ("sim/spice/faults_models.py", "U5304")):
        S.add(rel, "# " + val + " (circuit-checks/cc_scratch.py, U5304_SUB): a threshold model from its data sheet numbers\n"
              + var + ' = """' + U5304_SUB + '"""\n',
              f"U20 = {val}: one subcircuit for every deck. Both lockouts with hysteresis (VCCI 2.7 / 2.5 V, VDD 5.5 / 5.2 V "
              "typical), enabled 40 us (VCCI) and 22 us (VDD) after a lockout releases and for 1 us after it trips, IN "
              "thresholds 1.8 / 1.0 V with a 200 kohm pull-down, 28 ns delay, 5 ohm high and 0.55 ohm low, and only a "
              f"clamp above 1.2 V while not enabled. {src}", "model")
    S.add("sim/spice/faults_models.py", "ALL = ALL + U5304\n", "fault deck: U20's model is part of every deck", "model")
    # ---- gate.py ------------------------------------------------------------------------------------------------
    g = "sim/spice/gate.py"
    S.sub(g, "             M.MONO, M.AND2, M.AND3, M.OPTO, M.UCC,\n", "             M.MONO, M.AND2, M.AND3, M.OPTO, M.UCC, M.U5304,\n",
          "gate.py: U20's model in the deck", "model")
    S.sub(g, "U57_TD = {1e-9: 1.2e-9, 3e-9: 2.5e-9, 4e-9: 4.1e-9}\n",
          "U57_TD = {1e-9: 1.2e-9, 3e-9: 2.5e-9, 4e-9: 4.1e-9}\n"
          "# round 6 (circuit-checks/cc_scratch.py): U20's delay at each optocoupler corner, and GATE_L's capacitance\n"
          f"ISO_TD = {{20e-9: {iso['td']['min']}, 40e-9: {iso['td']['typ']}, 75e-9: {iso['td']['max']}}}\nCGATEL = \"10p\"\nCGIN = \"5p\"\n",
          f"gate.py: U20's propagation delay by corner: short 0 (no minimum in the data sheet; 1 ns in the model), "
          f"typical {iso['td']['typ'] * 1e9:g} ns, long {iso['td']['max'] * 1e9:g} ns (and that maximum with the optocoupler's "
          "limit over temperature). U21 keeps the optocoupler's 20 / 40 / 75 ns. GATE_L carries 10 pF (estimate: 35 mm of "
          "0.2 mm track over a pour, two vias and U27's pin) and GATE_IN 5 pF (estimate: U20's pin and a short track; "
          f"its input capacitance is not among the data sheet numbers in hand); cc_gate.py varies both. {src}", "model")
    S.sub(g, '             "R12 gfin a20 150", f"XU20 a20 0 ngate gl opto td={otd:.3g}",\n'
             '             "R21 arm a21 150", f"XU21 a21 0 narm gl opto td={otd:.3g}",\n'
             '             "R20p v5l ngate 1k", "R21p v5l narm 1k",\n'
             '             "R2p v5l arml 10k", M.nmos_inst("Q2", "arml", "narm", "gl", qc),\n'
             '             f"XU27 v12l gl arml ngate gout ucc td={utd:.3g}",\n',
          f'             "R12 gfin gin {r12}", "R39 gin 0 {r39}", f"Cgin gin 0 {{CGIN}}",\n'
          '             f"XU20 gin vcc vcc 0 gl gl giso v12l u5304 td={ISO_TD.get(otd, ISO_TD[75e-9]):.3g}",\n'
          f'             "R31 giso gatel {r31}", "R33 gatel gl {r33}", f"Cgatel gatel gl {{CGATEL}}",\n'
          '             "R21 arm a21 150", f"XU21 a21 0 narm gl opto td={otd:.3g}",\n'
          '             "R21p v5l narm 1k", "CQ1g narm gl 35p",\n'
          '             f"XU27 v12l gl gatel narm gout ucc td={utd:.3g}",\n',
          f"gate.py, round 6's gate channel: R12 ({r12}) from GATE_FINAL to GATE_IN and R39 ({r39}) from GATE_IN to GND "
          f"(with U20's 200 kohm, IN gets 0.81 of GATE_FINAL); U20 on +3V3 and +12V_L; R31 ({r31}) from its output to "
          f"GATE_L and R33 ({r33}) from GATE_L to GND_L (with U27's 230 kohm, IN+ gets 0.32 of U20's output); no Q2; "
          "U27's IN+ on GATE_L and IN- on NARM (U21's output with R32). NARM carries Q1's gate, 35 pF (30 + 5 pF, "
          "models.py's 2N7002): Q2's gate, which the deck held there, is gone. Values from design.py", "circuit")
    S.sub(g, 'f"v(ngate,gl) v(narm,gl) v(arml,gl) v(gpin,gl) v(vcc) v(v12l,gl)"))',
          'f"v(giso,gl) v(narm,gl) v(gatel,gl) v(gpin,gl) v(vcc) v(v12l,gl)"))',
          "gate.py's saved vectors: GATE_ISO_OUT and GATE_L in place of NGATE and ARM_L (those nets are gone)", "circuit")
    # ---- permit.py ----------------------------------------------------------------------------------------------
    pm = "sim/spice/permit.py"
    S.sub(pm, "         M.MONOD, M.SINV, M.DFF, M.NOR2, M.AND2, M.AND3, M.EL357, M.OPTO, M.UCC,\n",
          "         M.MONOD, M.SINV, M.DFF, M.NOR2, M.AND2, M.AND3, M.EL357, M.OPTO, M.UCC, M.U5304,\n",
          "permit.py: U20's model in the deck", "model")
    S.sub(pm, "opto=20e-9, ucc=4e-9,", f"opto=20e-9, iso={iso['td']['min']}, ucc=4e-9,",
          "permit.py, fast corner: U20's delay 0 (no minimum in the data sheet; 1 ns in the model)", "model")
    S.sub(pm, "opto=75e-9, ucc=23e-9,", f"opto=75e-9, iso={iso['td']['max']}, ucc=23e-9,",
          f"permit.py, slow corner: U20's delay {iso['td']['max'] * 1e9:g} ns, its maximum. {src}", "model")
    S.sub(pm, '         "R12 gfin a20 150", f"XU20 a20 0 ngate gl opto td={d[\'opto\']:.3g}", "R31 v5l ngate 1k",\n'
              '         "R13 arm a21 150", f"XU21 a21 0 narm gl opto td={d[\'opto\']:.3g}", "R32 v5l narm 1k",\n'
              '         "R33 v5l arml 10k", M.nmos_inst("Q2", "arml", "narm", "gl", d["fet"]),\n'
              '         f"XU27 v12l gl arml ngate gout ucc td={d[\'ucc\']:.3g}",\n',
          f'         "R12 gfin gin {r12}", "R39 gin 0 {r39}", "Cgin gin 0 5p",\n'
          '         f"XU20 gin vcc vcc 0 gl gl giso v12l u5304 td={d[\'iso\']:.3g}",\n'
          f'         "R31 giso gatel {r31}", "R33 gatel gl {r33}", "Cgatel gatel gl 10p",\n'
          '         "R13 arm a21 150", f"XU21 a21 0 narm gl opto td={d[\'opto\']:.3g}", "R32 v5l narm 1k", "CQ1g narm gl 35p",\n'
          '         f"XU27 v12l gl gatel narm gout ucc td={d[\'ucc\']:.3g}",\n',
          "permit.py, round 6's gate channel (as gate.py's: both dividers from design.py, 5 pF on GATE_IN and 10 pF on "
          "GATE_L as estimates)", "circuit")
    # ---- analog.py ----------------------------------------------------------------------------------------------
    S.sub("sim/spice/analog.py", '        "CQ2gs narm 0 30p",\n', '        "RU27inm v12l narm 200k",\n',
          "analog.py: Q2's gate (30 pF) is gone from NARM; U27's IN- is there now, with its 200 kohm pull-up to +12V_L "
          "(data sheet). Its input capacitance is not among the data sheet numbers in hand and is left out", "circuit")
    # ---- faults.py ----------------------------------------------------------------------------------------------
    f = "sim/spice/faults.py"
    S.sub(f, '"U57", "U20", "U21", "Q2",\n', '"U57", "U20", "U21",\n', "fault deck: no Q2 in round 6", "scope")
    S.sub(f, '    **{(u, p): None for u in ("U20", "U21") for p in ("5", "8")},\n',
          '    **{("U21", p): None for p in ("5", "8")}, **{("U20", p): None for p in ("2", "3", "4", "5", "6", "8")},\n',
          "fault list: U20's supply pins are 2 and 3 (VCCI), 4 (GND), 5 and 6 (VSS) and 8 (VDD); their open joints are "
          "reasoned from the data sheet like the other parts' supply pins", "scope")
    S.sub(f, '    if ref in ("U20", "U21"):\n        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 9)) + " o6n137"]\n',
          '    if ref == "U20":       # round 6: UCC5304 (pins 1 IN, 2-3 VCCI, 4 GND, 5-6 VSS, 7 OUT, 8 VDD)\n'
          '        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 9)) + " u5304 vih={g20h} vil={g20l} vihu={g20h} vilu={g20l}"]\n'
          '    if ref == "U21":\n        return [f"X{ref} " + " ".join(nd(str(i)) for i in range(1, 9)) + " o6n137"]\n',
          "fault deck: U20 is the UCC5304 subcircuit, every pin a port, so a bridge or an open lands on the real pin", "model")
    S.sub(f, '    L = [f"* gate-chain single-fault deck: {fault_id(fault, pull)} (issue 551; generated by faults.py)",\n'
             '         f".param vth={vth} ift={ift} uvh={uvh} uvl={uvl} rhi=37.5 rlo=23", FM.ALL]\n',
          f'    g20 = ({iso["vih"]["min"]}, {iso["vil"]["min"]}) if vth < 1.2 else (({iso["vih"]["max"]}, {iso["vil"]["max"]}) if vth > 1.8 '
          f'else ({iso["vih"]["typ"]}, {iso["vil"]["typ"]}))\n'
          '    L = [f"* gate-chain single-fault deck: {fault_id(fault, pull)} (issue 551; generated by faults.py)",\n'
          '         f".param vth={vth} ift={ift} uvh={uvh} uvl={uvl} rhi=37.5 rlo=23 g20h={g20[0]} g20l={g20[1]}", FM.ALL]\n',
          f"fault deck: U20's IN thresholds follow the run: typical ({iso['vih']['typ']} / {iso['vil']['typ']} V) in the "
          f"nominal run, their minimums ({iso['vih']['min']} / {iso['vil']['min']} V) in the rerun where every input reads "
          f"high early, their maximums ({iso['vih']['max']} / {iso['vil']['max']} V) in the other. {src}", "model")
    S.sub(f, '    "ngate": "v(n_NGATE)", "narm": "v(n_NARM)", "arml": "v(n_ARM_L)", "gdrvl": "v(n_GATE_DRV_L)",\n',
          '    "gatel": "v(n_GATE_L)", "narm": "v(n_NARM)", "giso": "v(n_GATE_ISO_OUT)", "gin": "v(n_GATE_IN)", "gdrvl": "v(n_GATE_DRV_L)",\n',
          "fault deck's saved vectors: GATE_L, GATE_ISO_OUT and GATE_IN; NGATE and ARM_L are gone", "circuit")
    S.sub(f, '"led_d62": "i(VD62)", "iu20": "i(v.xu20.vs)", "iu21": "i(v.xu21.vs)",', '"led_d62": "i(VD62)", "iu21": "i(v.xu21.vs)",',
          "fault deck: U20 has no LED current any more", "circuit")
    S.sub(f, '               "pok", "permit", "btn", "in1", "in2", "in4"]\nLASER_NODES = ["ngate", "arml"]\n',
          '               "pok", "permit", "btn", "in1", "in2", "in4", "gin"]\nLASER_NODES = ["gatel", "narm"]\n',
          "fault deck, 'indeterminate' test: GATE_IN (U20's input: 0.8 V is its lowest low threshold and 2.0 V its highest "
          "high threshold, the same band as the LVC inputs) joins the logic nets; U27's inputs are now GATE_L and NARM "
          "(1.2 to 2.2 V), where they were NGATE and ARM_L. NARM was Q2's gate before and was not in the test", "scoring")
    S.sub(f, '    for k in ("iu20", "iu21"):\n', '    for k in ("iu21",):\n',
          "fault deck, 'indeterminate' test: only U21 has an LED current", "scoring")
    S.sub(f, '"pok", "btn", "ngate", "narm", "arml",\n', '"pok", "btn", "gatel", "narm",\n',
          "fault deck, 'latent' test: the laser-side nodes compared with the no-fault run are GATE_L and NARM (were NGATE, "
          "NARM and ARM_L)", "scoring")
    S.sub(f, 'NC_PINS = {("U20", "1"), ("U20", "4"), ("U21", "1"), ("U21", "4")}', 'NC_PINS = {("U21", "1"), ("U21", "4")}',
          "fault list: U20's pins 1 and 4 are IN and GND now, not no-connects", "scope")
    S.sub(f, '"U20": ["6"], "U21": ["6"],', '"U20": ["7"], "U21": ["6"],', "fault list: U20's output is pin 7", "scope")
    S.sub(f, '    ("U27", "2"): ("indeterminate", "the gate driver\'s GND pin open: its ground can float up through the input "\n'
             '                                    "protection when ARM_L and NGATE are both high (armed, gate off); only its bias "\n',
          '    ("U20", "2"): _U20_VCCI, ("U20", "3"): _U20_VCCI, ("U20", "5"): _U20_VSS, ("U20", "6"): _U20_VSS,\n'
          '    ("U20", "4"): ("fail-safe", "U20\'s input-side GND pin open: its supply current can then return only through IN "\n'
          '                                "(its protection diode) into R39 and R12. With GATE_FINAL low, IN sits a diode drop "\n'
          '                                "under the part\'s own ground and reads low. With GATE_FINAL high the part\'s ground "\n'
          '                                "must rise above GATE_IN plus a diode drop before any current returns, which leaves "\n'
          '                                "the input side less than its lockout needs: the data sheet gives the output as low "\n'
          '                                "with VCCI under its lockout. The gate cannot come on (estimate from the data "\n'
          '                                "sheet\'s tables; the open-ground case itself is not in it)"),\n'
          '    ("U20", "8"): ("fail-safe", "U20\'s VDD pin open: the output side is unpowered, and the data sheet promises only "\n'
          '                                "that the output is then clamped below 2.1 V. R31 and R33 put 0.32 of that on "\n'
          '                                "U27\'s IN+: 0.67 V at most, under its 1.0 V minimum low threshold, so U27 reads "\n'
          '                                "low and the gate cannot come on (data sheet; calculated)"),\n'
          '    ("U27", "2"): ("indeterminate", "the gate driver\'s GND pin open: its ground can float up through the input "\n'
          '                                    "protection when GATE_L and NARM are both high (a request while disarmed); only its bias "\n',
          "fault list: U20's six supply-pin opens, reasoned from the data sheet. For one of the two VCCI pins or one of "
          "the two VSS pins the pair is assumed joined inside the package (the data sheet gives each pair one name): the "
          "other pin, on the same net on the board, then carries the current. U27's GND-pin text names round 6's nets",
          "scope")
    S.sub(f, 'GND_REASON = {\n',
          '_U20_VCCI = ("no effect", "one of U20\'s two VCCI pins open: the pair is assumed joined inside the package (the data "\n'
          '                          "sheet gives pins 2 and 3 one name) and both pads are on +3V3, so the other pin carries "\n'
          '                          "the 2 mA. If they were not joined inside, the input side would be unpowered and the "\n'
          '                          "output low (data sheet): fail-safe (estimate)")\n'
          '_U20_VSS = ("no effect", "one of U20\'s two VSS pins open: the pair is assumed joined inside the package (the data "\n'
          '                         "sheet gives pins 5 and 6 one name) and both pads are on GND_L, so the other pin carries "\n'
          '                         "the return current. If they were not joined inside, the output stage would have no "\n'
          '                         "ground and could not hold GATE_ISO_OUT low: indeterminate, as with U27\'s GND pin "\n'
          '                         "(estimate)")\n'
          'GND_REASON = {\n', "fault list: the texts for U20's paired supply pins", "scope")
    S.sub(f, '    "dangerous", "abce",\n'
             '    "U27\'s output (GATE_DRV_L) is tied to its own IN- (NGATE). With ARM_L high, OUT high pulls IN- high, which turns "\n'
             '    "OUT low, and so on: the driver oscillates at its loop delay (13 ns typical, D; tens of MHz) and overpowers R31 "\n'
             '    "and the 6N137, so GATE_OUT carries a mid-level or a fast square wave whenever ARM is up, whatever GATE_REQ, the "\n'
             '    "permits or T_max say; the watchdogs still drop ARM_L. The ngspice run of this oscillator did not finish in 25 "\n'
             '    "min and was stopped. Bench step 3 finds it (TP44 not 0 V, +12V_L current up)")}\n',
          '    "latent", "",\n'
          '    "Round 6: U27\'s output (GATE_DRV_L) is tied to its own IN-, which is NARM now. With GATE_L low the output is "\n'
          '    "low and holds NARM low: the gate stays off, but Q1\'s gate is low too, so the analog clamp is lifted all the "\n'
          '    "time, and U27 reads \'armed\' whatever U21 does (the laser-side arm channel is lost). With GATE_L high, OUT "\n'
          '    "high pulls IN- high, which turns OUT low, and so on: the driver oscillates at its loop delay (13 ns typical, "\n'
          '    "D; tens of MHz) against U21 and R32, so GATE_OUT carries a mid-level or a fast square wave while GATE_FINAL "\n'
          '    "is high, and only then: GATE_REQ, the permits, T_max and the watchdogs still act through GATE_FINAL (U13 "\n'
          '    "needs ARM). U21\'s output sees up to 12 V (7 V rated). Not simulated: the oscillator does not finish (rev A\'s "\n'
          '    "run was stopped after 25 min); this class is reasoned (estimate). In round 4 the same bridge was rated "\n'
          '    "dangerous, because U27\'s IN+ was the arm signal there and the oscillation ran whenever ARM was up")}\n',
          "fault list: U27 pins 4-5 bridged is not simulated in any round (the deck oscillates and does not finish). Its "
          "reasoned class is rewritten for round 6's wiring, where IN- is NARM and IN+ is the request", "scope")
    S.sub(f, "        'step 3 (E): with D6 on and GATE_REQ low, TP44 is not 0 V. U27 drives its own IN-, so it oscillates '\n"
             "        'or sits at a few volts while armed, and is low only while disarmed'\n",
          "        'step 4 (E): with a gate requested, TP44 is not a clean 12 V level: U27 drives its own IN- (NARM), so it '\n"
          "        'oscillates or sits at a few volts; NARM reads low with D6 dark'\n",
          "fault list: the bench step that finds the U27 4-5 bridge, for round 6's wiring (estimate)", "scope")
    # ---- numerics.py: U20's three states join the check ---------------------------------------------------------
    n = "gate/numerics.py"
    S.sub(n, '         "ucc": "vdd vss inp inn out"}\n', '         "ucc": "vdd vss inp inn out", "u5304": "inp vcci1 vcci2 gndi vss1 vss2 out vdd"}\n',
          "numerics.py: U20's ports", "state check")
    S.sub(n, '         "ucc": ["hpm", "hnm", "uvm"]}\n', '         "ucc": ["hpm", "hnm", "uvm"], "u5304": ["him", "uim", "uom"]}\n',
          "numerics.py: U20's three states (input hysteresis and the two lockouts)", "state check")
    S.sub(n, '        x = f"x{ref.lower()}."\n        vss = V(pin["vss"])\n',
          '        x = f"x{ref.lower()}."\n'
          '        if sub == "u5304":               # round 6\'s U20 (circuit-checks/cc_scratch.py)\n'
          '            g20 = re.search(r"g20h=(\\S+) g20l=(\\S+)", deck)\n'
          '            vin, vci, vdo = V(pin["inp"]) - V(pin["gndi"]), V(pin["vcci1"]) - V(pin["gndi"]), V(pin["vdd"]) - V(pin["vss1"])\n'
          '            check(f"{ref} IN hysteresis", d[x + "him"], vin > float(g20.group(1)), vin < float(g20.group(2)))\n'
          f'            check(f"{{ref}} VCCI lockout", d[x + "uim"], vci > {iso["von_i"]["typ"]}, vci < {iso["voff_i"]["typ"]})\n'
          f'            check(f"{{ref}} VDD lockout", d[x + "uom"], vdo > {iso["von_o"]["typ"]}, vdo < {iso["voff_o"]["typ"]})\n'
          '            continue\n'
          '        vss = V(pin["vss"])\n',
          "numerics.py: U20's input hysteresis and both lockouts may change state only with a cause at the part's own "
          "pins, like every other state in the deck (the same test, the same finer-step rerun)", "state check")
    handled.update(
        U20=f"{val}: U5304_SUB in gate.py, permit.py and the fault deck; cc_supply.py and cc_supply6.py hold it too",
        R12=f"{r12} from GATE_FINAL to GATE_IN in gate.py, permit.py and the fault deck (the fault deck reads values and nets from design.py)",
        R39=f"{r39} from GATE_IN to GND in gate.py, permit.py and the fault deck",
        R31=f"{r31} from U20's output to GATE_L in gate.py, permit.py and the fault deck",
        R33=f"{r33} from GATE_L to GND_L in gate.py, permit.py and the fault deck",
        U27="IN+ on GATE_L and IN- on NARM in gate.py, permit.py and the fault deck",
        Q2="removed, and taken out of gate.py, permit.py and the fault deck; analog.py loses its gate capacitance on NARM")
    S.rows.append(dict(file="gate/supply.py, gate/q2_margin.py", old="(not used)", new="(not used)", kind="scope",
                       why="round 6 has no Q2: supply.py's deck and q2_margin.py's table do not apply. cc_supply.py runs "
                           "supply.py's waveforms on cc_supply6.py's deck of round 6's circuit instead"))


def build(name, design_path, board_path=None, quiet=False):
    design_path = pathlib.Path(design_path).resolve()
    if design_path.is_dir():
        board_path = pathlib.Path(board_path).resolve() if board_path else design_path / "scan-controller.kicad_pcb"
        design_path = design_path / "design.py"
    board_path = pathlib.Path(board_path).resolve() if board_path else None
    root = SCRATCH / name
    assert str(root).startswith("/tmp/") or "CIRCUIT_CHECKS_SCRATCH" in os.environ, root
    if root.exists():
        shutil.rmtree(root)
    (root / "kicad").mkdir(parents=True)
    (root / "sim" / "spice" / "out").mkdir(parents=True)
    (root / "gate" / "out").mkdir(parents=True)
    shutil.copy(design_path, root / "kicad" / "design.py")
    if board_path:
        shutil.copy(board_path, root / "kicad" / "scan-controller.kicad_pcb")
    for p in (SC / "sim" / "spice").glob("*.py"):
        shutil.copy(p, root / "sim" / "spice" / p.name)
    for n in ("supply.py", "q2_margin.py", "spice.py", "numerics.py"):
        shutil.copy(ST / "review" / "gate" / n, root / "gate" / n)

    old = load_design(REV_A_DESIGN, "cc_design_rev_a")
    new = load_design(root / "kicad" / "design.py", f"cc_design_{re.sub(r'[^A-Za-z0-9_]', '_', name)}")
    P = {p.ref: p for p in new.PARTS}
    diff = design_diff(new, old)
    S = Subs(root)
    handled, not_modeled = {}, []

    # ---- which gate circuit: rev A's to round 4's (two optocouplers, Q2) or round 6's (U20 an isolated driver) ----
    iso = ISOLATORS.get(P["U20"].value)
    if iso:
        want = dict(U20={"1": "GATE_IN", "2": "+3V3", "3": "+3V3", "4": "GND", "5": "GND_L", "6": "GND_L", "7": "GATE_ISO_OUT",
                         "8": "+12V_L"},
                    U27={"1": "+12V_L", "2": "GND_L", "3": "GATE_L", "4": "NARM", "5": "GATE_DRV_L"})
        bad = [f"{r} pins {dict(P[r].pins)}" for r, v in want.items() if dict(P[r].pins) != v]
        bad += [f"{r} is still in the design" for r in ("Q2",) if r in P]
        bad += [f"{r} is not in the design" for r in ("R12", "R39", "R31", "R33", "R32") if r not in P]
        bad += [f"{r} is on {sorted(P[r].pins.values())}" for r, v in (("R31", {"GATE_ISO_OUT", "GATE_L"}), ("R12", {"GATE_FINAL", "GATE_IN"}),
                                                                      ("R39", {"GATE_IN", "GND"}), ("R33", {"GATE_L", "GND_L"}),
                                                                      ("R32", {"+5V_L", "NARM"})) if r in P and set(P[r].pins.values()) != v]
        if bad:
            raise SystemExit("U20 is an isolated gate driver, but the rest is not round 6's gate circuit: " + "; ".join(bad))
    elif "Q2" not in P:
        raise SystemExit(f"no Q2 in the design and U20 is {P['U20'].value!r}: no model data in cc_scratch.ISOLATORS")
    # ---- Q2 -------------------------------------------------------------------------------------------------
    q2 = P["Q2"].value if "Q2" in P else None
    if q2 and q2 not in FETS:
        raise SystemExit(f"Q2 is {q2!r}: no model data for it in cc_scratch.FETS (add its data sheet numbers)")
    fet = FETS[q2] if q2 else None
    if fet:
        typ = fet_level1(fet["vth250"]["typ"], fet["rds5"]["typ"])
        wst = fet_level1(fet["vth250"]["max"], fet["rds5"]["max"])
        S.sub("sim/spice/models.py", "    p = nmos_params(corner)\n",
              f"    p = nmos_params(corner)\n    if name == \"Q2\":      # {q2} (circuit-checks/cc_scratch.py)\n"
              f"        p = dict(vto={typ[0]}, kp={typ[1]}) if corner == \"typ\" else dict(vto={wst[0]}, kp={wst[1]})\n",
              f"Q2 = {q2} in gate.py, permit.py and faults.py: level-1 model fitted to 250 uA at the threshold and to "
              f"R_DSon at V_GS 5 V. 'typ' = 1.2 V, 1 ohm (was 2N7002: vto 1.8 V, 2.6 ohm); 'worst' = 1.5 V, 2 ohm "
              f"(was vto 2.5 V, 7.5 ohm). Q1 keeps the 2N7002. {fet['source']}", "model")
        S.sub("sim/spice/models.py", "            f\"C{name}gs {g} {s} 30p\\nC{name}gd {g} {d} 5p\\n\"",
              "            f\"C{name}gs {g} {s} \" + (\"%s\" if name == \"Q2\" else \"30p\") + f\"\\nC{name}gd {g} {d} \" + (\"%s\" if name == \"Q2\" else \"5p\") + \"\\n\""
              % (fet["cgs"], fet["cgd"]),
              f"Q2's capacitances: C_gs {fet['cgs']}F, C_gd {fet['cgd']}F (C_iss 38 pF, C_rss 4 pF typical; was 30 pF "
              f"and 5 pF). {fet['source']}", "model")
        kp_max = round(1.0 / (fet["rds5"]["max"] * (5.0 - fet["vth250"]["max"])), 4)
        S.sub("gate/supply.py", "    kp = 1 / (2.6 * 3.2)\n", f"    kp = {kp_max}      # {q2}, 2 ohm at V_GS 5 V\n",
              f"supply.py's Q2: kp {kp_max} A/V2 (R_DSon 2 ohm maximum at V_GS 5 V with the 1.5 V maximum threshold; "
              f"was 0.1202, the 2N7002 at 2.6 ohm). With it the model FET carries 250 uA at "
              f"{math.sqrt(2 * 250e-6 / kp_max):.3f} V above the threshold given to the deck. {fet['source']}", "model")
        S.sub("gate/supply.py", "\"CQ2 narm 0 40p\"", f"\"CQ2 narm 0 {fet['ciss']}\"",
              f"supply.py's Q2 gate capacitance: C_iss {fet['ciss']}F typical (was 40 pF). {fet['source']}", "model")
        handled["Q2"] = q2
    # ---- U20, U21 -------------------------------------------------------------------------------------------
    o20, o21 = P["U20"].value, P["U21"].value
    if iso:
        o20 = o21                                              # round 6: the optocoupler model is U21's alone
    if o20 != o21:
        raise SystemExit("U20 and U21 are different parts: the decks hold one optocoupler model for both")
    if o20 not in OPTOS:
        raise SystemExit(f"U20/U21 are {o20!r}: no model data in cc_scratch.OPTOS (add its data sheet numbers)")
    opto = OPTOS[o20]
    who = "U21" if iso else "U20/U21"
    if opto:
        i_s = f"{led_is(opto['vf10_max']):.3g}"
        ift, ioff = opto["ift_typ"], opto["if_off_max"]
        S.sub("sim/spice/models.py", ".model dled d is=1e-20 n=1.7 rs=4\n", f".model dled d is={i_s} n=1.7 rs=4\n",
              f"{who} = {o20} in gate.py and permit.py: LED at the maximum V_F, {opto['vf10_max']} V at 10 mA (was "
              f"1.86 V at 10 mA in the model, for Everlight's 1.8 V maximum). {opto['source']}", "model")
        S.sub("sim/spice/models.py", "Bon on 0 V = I(Vs) > 3.75m ? 1 : 0\n", f"Bon on 0 V = I(Vs) > {ift * 1e3:g}m ? 1 : 0\n",
              f"{who} = {o20} in gate.py and permit.py: output switches at the typical threshold current, "
              f"{ift * 1e3:g} mA (was 3.75 mA; Everlight 2.5 typ, both 5 mA maximum). {opto['source']}", "model")
        S.sub("sim/spice/faults_models.py", ".model dled6 d is=1e-20 n=1.7 rs=4\n", f".model dled6 d is={i_s} n=1.7 rs=4\n",
              f"{who} = {o20} in the fault deck: LED at the maximum V_F, {opto['vf10_max']} V at 10 mA. {opto['source']}",
              "model")
        S.sub("sim/spice/faults.py", "def build(fault=None, pull=None, vth=1.5, ift=3.75e-3, uvh=2.2, uvl=1.2):",
              f"def build(fault=None, pull=None, vth=1.5, ift={ift:g}, uvh=2.2, uvl=1.2):",
              f"fault deck, nominal run: {who} switch at {ift * 1e3:g} mA of LED current, the typical threshold "
              f"(was 3.75 mA). {opto['source']}", "model")
        S.sub("sim/spice/faults.py", "kw = dict(vth=0.81, ift=1e-3, uvh=1.3, uvl=1.0)",
              f"kw = dict(vth=0.81, ift={ioff:g}, uvh=1.3, uvl=1.0)",
              f"fault deck, low-threshold rerun: {who} switch at {ioff * 1e6:g} uA, the highest LED current the data "
              f"sheet still calls off (was 1 mA, an estimate for the Everlight part; the typical part now switches at "
              f"{ift * 1e3:g} mA, so 1 mA is no longer a lower bound). The high-threshold rerun keeps 5 mA, the "
              f"maximum of both parts. {opto['source']}", "model")
        S.sub("sim/spice/faults.py", "tt = sustained(m0 & (y > 1e-3) & (y < 5e-3))",
              f"tt = sustained(m0 & (y > {ioff:g}) & (y < 5e-3))",
              f"fault deck, 'indeterminate' test: an LED current between {ioff * 1e6:g} uA and 5 mA for 1 us or more "
              f"(was 1 to 5 mA), for the same reason", "scoring")
        handled["U21"] = o20
        if not iso:
            handled["U20"] = o20
    if iso:
        round6_gate(S, P, iso, handled)
    # ---- R8, R9 (gate.py types them in; faults.py reads design.py) --------------------------------------------
    r8, r9 = spice_value(P["R8"].value), spice_value(P["R9"].value)
    if (r8, r9) != ("100k", "100k"):
        S.sub("sim/spice/gate.py", "\"RGRQ greq 0 100k\", \"RHBP hb 0 100k\",",
              f"\"RGRQ greq 0 {r8}\", \"RHBP hb 0 {r9}\",",
              f"gate.py: R8 = {r8}, R9 = {r9} (were 100k). The deck drives GATE_REQ and WD_HB from ideal sources, so "
              "these only load the sources there; the fault deck has the Pico's pad resistance and reads R8 and R9 "
              "from design.py", "value")
        handled["R8"], handled["R9"] = r8, r9
    # deck constants that are typed in and must still match the design (not changed in round 4): stop if they differ
    for ref, want in (("R31", "1k"), ("R32", "1k"), ("R33", "10k"), ("R34", "100"), ("R35", "10k"), ("R12", "150"),
                      ("R13", "150")):
        if iso and ref in ("R12", "R31", "R33"):
            continue                                           # round 6: these three go into the decks from design.py
        got = spice_value(P[ref].value)
        if got != want:
            not_modeled.append(dict(ref=ref, change=f"value {got}, but gate.py, permit.py and supply.py have {want} typed in"))
    # ---- parts that are new in this design ---------------------------------------------------------------------
    sys.path.insert(0, str(root / "sim" / "spice"))
    deck_scope = set(re.findall(r"\"([A-Z]+[0-9]+)\"", (root / "sim" / "spice" / "faults.py").read_text().split("def node")[0]))
    extra_pads, dnp_new, fitted_new = [], [], []

    def deck_kind(ref):
        """How faults.py's part_lines can write a new part: its generic lines cover resistors, capacitors and EL357N
        optocouplers named U4x; a green LED and a small-signal diode need one more line each."""
        v = P[ref].value
        if ref.startswith("R") or ref.startswith("C"):
            return "passive"
        if ref.startswith("U4") and v.startswith("EL357"):
            return "opto"
        if ref.startswith("D") and v.startswith("LED"):
            return "led"
        if ref.startswith("D") and v.startswith("1N4148"):
            return "diode"
        return None

    new_fitted = [d["ref"] for d in diff if d["change"] == "new part" and not d["dnp"]]
    removed = [d["ref"] for d in diff if d["change"] == "removed"]
    in_deck = {r: deck_kind(r) for r in new_fitted} if new_fitted and all(deck_kind(r) for r in new_fitted) else {}
    if in_deck:
        fp = "sim/spice/faults.py"
        optos = sorted(r for r, k in in_deck.items() if k == "opto")
        others = sorted(r for r, k in in_deck.items() if k != "opto")
        q = lambda refs: "".join(f', "{r}"' for r in refs)        # noqa: E731
        why = ("fault deck: the new parts " + ", ".join(sorted(in_deck)) + " are written into the netlist from design.py "
               "like the other field inputs' parts (IN1 to IN3), so their bridges and open joints are simulated")
        if optos:
            S.sub(fp, '"U27", "U41", "U42", "U43", "U44"]\n', f'"U27", "U41", "U42", "U43", "U44"{q(optos)}]\n', why, "scope")
            S.sub(fp, 'if r in ("U41", "U42", "U43", "U44"):', f'if r in ("U41", "U42", "U43", "U44"{q(optos)}):',
                  "fault deck: an opened pin of the new optocoupler is pulled like those of U41 to U44 (LED side to the "
                  "field side's rails, transistor side to the logic side's)", "scope")
        if others:
            S.sub(fp, '"R41", "R42", "R43", "R44", "D41", "D42", "D43"]\n',
                  f'"R41", "R42", "R43", "R44", "D41", "D42", "D43"{q(others)}]\n', why, "scope")
        rails = {"+3V3", "+5V_L", "+12V_L", "+5V", "GND", "GND_L"}
        dec = sorted(r for r in others if r.startswith("C") and set(P[r].pins.values()) <= rails)
        if dec:
            S.sub(fp, '"C47", "C48", "C49",\n              "C50"}', f'"C47", "C48", "C49",\n              "C50"{q(dec)}}}',
                  "fault list: the new capacitors " + ", ".join(dec) + " sit between a supply and its ground, so an open "
                  "joint on one is rated like the other decoupling capacitors' (latent, estimate: the deck's rails are "
                  "ideal); their bridge (the supply shorted to ground) is simulated", "scope")
        leds = sorted(r for r, k in in_deck.items() if k == "led")
        if leds:
            S.sub(fp, 'if ref in ("D5", "D6", "D9", "D60", "D61", "D62", "D41", "D42", "D43"):',
                  f'if ref in ("D5", "D6", "D9", "D60", "D61", "D62", "D41", "D42", "D43"{q(leds)}):',
                  "fault deck: the new LED uses the deck's green LED model (3.1 V at 5 mA, as D41 to D43)", "model")
        diodes = sorted(r for r, k in in_deck.items() if k == "diode")
        if diodes:
            tup = "(" + "".join(f'"{r}", ' for r in diodes) + ")"
            S.sub(fp, '    if ref in ("JP2", "J9"):\n        return []',
                  f'    if ref in {tup}:      # pin 1 cathode, pin 2 anode (KiCad D symbol)\n'
                  '        return [f"D{ref} {nd(\'2\')} {nd(\'1\')} d4148", ".model d4148 d is=2.52n n=1.752 rs=0.568 bv=100 ibv=100u"]\n'
                  '    if ref in ("JP2", "J9"):\n        return []',
                  "fault deck: a 1N4148W line for the new protection diode (a textbook 1N4148 model: model)", "model")
        # the new field terminal: held at 0 V (nothing pressed), like the bench with nothing wired to it
        old_nets = {n for q2 in old.PARTS for n in q2.pins.values()}
        new_nets = sorted({n for r in in_deck for n in P[r].pins.values() if n and n not in old_nets and n.startswith("FIN")})
        if new_nets:
            S.sub(fp, '"VF3 n_FIN3 0 24",\n', '"VF3 n_FIN3 0 24", ' + ", ".join(f'"V{n} n_{n} 0 0"' for n in new_nets) + ",\n",
                  "fault deck stimulus: the new field terminal (" + ", ".join(new_nets) + ") is held at 0 V: no press on "
                  "the new input. The deck's RESET presses stay where they are, on SW2 across BTN_RC", "stimulus")
    if removed:
        for r in removed:
            if r == "J9":
                S.sub("sim/spice/faults.py", '"JP2", "SW2", "J9", "D60"', '"JP2", "SW2", "D60"',
                      "fault deck: J9 is not in this design (it wrote no line in the deck: an open header)", "scope")
    for d in diff:
        ref = d["ref"]
        if d["change"] == "new part":
            extra_pads.append(ref)
            if d["dnp"]:
                dnp_new.append(ref)
                handled[ref] = "not fitted: its pads are bridge candidates, no part in any deck"
            elif ref in in_deck:
                handled.setdefault(ref, "in the fault deck (written from design.py); in no other deck")
            else:
                fitted_new.append(ref)
                not_modeled.append(dict(ref=ref, change=f"new part ({d['value']}): its pads are bridge candidates, but "
                                                        "the part itself is in no deck; its open joints and any "
                                                        "bridge onto a net the fault deck lacks are reported as not run"))
        elif d["change"] == "removed":
            if ref == "J9":
                handled[ref] = "removed; taken out of the fault deck's part list (it wrote no line there)"
            elif ref in handled:
                pass
            else:
                not_modeled.append(dict(ref=ref, change="removed from the design; the decks still hold it"
                                        if ref in deck_scope else "removed (not in any deck)"))
        elif ref not in handled:
            circuit = {k: v for k, v in d.items() if k in ("value", "pins", "dnp")}
            if circuit:
                not_modeled.append(dict(ref=ref, change=f"changed {circuit}",
                                        in_fault_deck=ref in deck_scope,
                                        note="the fault deck reads values and pins from design.py; gate.py, permit.py "
                                             "and supply.py do not"))
            else:
                handled[ref] = "no circuit change (" + ", ".join(k for k in d if k not in ("ref", "change")) + ")"
    if extra_pads:
        lst = "[" + ", ".join(f'"{r}"' for r in extra_pads) + "]"
        S.sub("sim/spice/faults_board.py", "SCOPE = ICS + PASSIVES + TPS + [\"A1\"]\n",
              f"SCOPE = ICS + PASSIVES + TPS + [\"A1\"] + {lst}\n",
              f"bridge candidates: the pads of the parts that are new in this design ({', '.join(extra_pads)}) are "
              "read from the board like those of the chain's parts", "scope")
    if dnp_new or fitted_new:
        ins = ""
        if dnp_new:
            st = "{" + ", ".join(f'"{r}"' for r in dnp_new) + "}"
            ins += (f"        elif ref in {st}:\n            f[\"estimate\"] = (\"no effect\", \"not fitted (dnp in "
                    "design.py): two bare pads, no joint to open\")\n")
        if fitted_new:
            st = "{" + ", ".join(f'"{r}"' for r in fitted_new) + ",}"
            ins += (f"        elif ref in {st}:\n            f[\"estimate\"] = (\"not run\", \"a part of this design that "
                    "the fault deck does not model: its open joints are not simulated\")\n")
        S.sub("sim/spice/faults.py", "        elif ref in (\"JP2\", \"J9\"):\n", ins + "        elif ref in (\"JP2\", \"J9\"):\n",
              "fault list: an open joint on a part that is not fitted (" + (", ".join(dnp_new) or "none") + ") is not a "
              "fault; an open joint on a new part that the deck does not model (" + (", ".join(fitted_new) or "none")
              + ") is reported as not run", "scope")
    # ---- run-time limits (no model change) ---------------------------------------------------------------------
    S.sub("gate/numerics.py", "capture_output=True, text=True, timeout=1200, cwd=td)",
          "capture_output=True, text=True, timeout=int(os.environ.get(\"CC_DECK_TIMEOUT\", \"1200\")), cwd=td)",
          "numerics.py: the per-deck time limit can be set from the environment (CC_DECK_TIMEOUT, seconds); a deck "
          "that hits it is reported as not run", "run time")
    # ---- bridge candidates from this design's board ------------------------------------------------------------
    board = None
    if board_path:
        r = subprocess.run([sys.executable, "-B", "faults_board.py"], cwd=root / "sim" / "spice", capture_output=True,
                           text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        if r.returncode != 0 or not (root / "sim" / "spice" / "out" / "faults_board.json").exists():
            raise SystemExit("faults_board.py failed on this board:\n" + (r.stdout + r.stderr)[-2000:])
        B = json.loads((root / "sim" / "spice" / "out" / "faults_board.json").read_text())
        board = dict(file=str(board_path), read=r.stdout.strip().splitlines()[-1], pads=len(B["pads"]),
                     neighbor_pairs=len(B["neighbor_pairs"]), close_pairs=len(B["close_pairs"]),
                     pads_with_via=B["pads_in_scope_with_via"])
    info = dict(name=name, design=str(design_path), board=str(board_path) if board_path else None,
                parts=len(new.PARTS), differs_from_rev_a=diff, handled=handled, changes_not_modeled=not_modeled,
                substitutions=S.rows, bridge_candidates=board)
    (root / "setup.json").write_text(json.dumps(info, indent=1, default=str) + "\n")
    (HERE / "out").mkdir(exist_ok=True)
    rel = public_path                                           # no machine or scratch paths in out/
    pub = dict(info, design=rel(design_path), board=rel(board_path),
               differs_from_rev_a=[d for d in diff if d["change"] != "changed" or any(k in d for k in ("value", "pins", "dnp"))],
               part_numbers_only=[d["ref"] for d in diff if d["change"] == "changed" and not any(k in d for k in ("value", "pins", "dnp"))])
    if board:
        pub["bridge_candidates"] = dict(board, file=rel(board_path))
    (HERE / "out" / f"setup_{name}.json").write_text(json.dumps(pub, indent=1, default=str) + "\n")
    if not quiet:
        circ = [d["ref"] for d in diff if d["change"] != "changed" or any(k in d for k in ("value", "pins", "dnp"))]
        print(f"{name}: {len(circ)} parts differ from rev A in the circuit ({', '.join(circ) or 'none'}), {len(diff) - len(circ)} "
              f"in part numbers only; {len(S.rows)} substitutions; board: {board and board['read']}")
        for d in not_modeled:
            print("  NOT MODELED:", d)
    return info


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        raise SystemExit(__doc__)
    b = a[a.index("--board") + 1] if "--board" in a else None
    build(a[0], a[1], b)
