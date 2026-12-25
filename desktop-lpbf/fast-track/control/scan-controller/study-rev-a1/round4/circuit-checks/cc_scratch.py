#!/usr/bin/env python3
"""Scratch copy of the simulation decks for one design folder (issue 551, PR 653, round 4 circuit checks).

    python3 cc_scratch.py <name> <design folder or design.py> [--board <file.kicad_pcb>]

Builds $CIRCUIT_CHECKS_SCRATCH/<name>/ (default /tmp/r4-circuit-checks/<name>/):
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
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r4-circuit-checks"))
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

    # ---- Q2 -------------------------------------------------------------------------------------------------
    q2 = P["Q2"].value
    if q2 not in FETS:
        raise SystemExit(f"Q2 is {q2!r}: no model data for it in cc_scratch.FETS (add its data sheet numbers)")
    fet = FETS[q2]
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
    if o20 != o21:
        raise SystemExit("U20 and U21 are different parts: the decks hold one optocoupler model for both")
    if o20 not in OPTOS:
        raise SystemExit(f"U20/U21 are {o20!r}: no model data in cc_scratch.OPTOS (add its data sheet numbers)")
    opto = OPTOS[o20]
    if opto:
        i_s = f"{led_is(opto['vf10_max']):.3g}"
        ift, ioff = opto["ift_typ"], opto["if_off_max"]
        S.sub("sim/spice/models.py", ".model dled d is=1e-20 n=1.7 rs=4\n", f".model dled d is={i_s} n=1.7 rs=4\n",
              f"U20/U21 = {o20} in gate.py and permit.py: LED at the maximum V_F, {opto['vf10_max']} V at 10 mA (was "
              f"1.86 V at 10 mA in the model, for Everlight's 1.8 V maximum). {opto['source']}", "model")
        S.sub("sim/spice/models.py", "Bon on 0 V = I(Vs) > 3.75m ? 1 : 0\n", f"Bon on 0 V = I(Vs) > {ift * 1e3:g}m ? 1 : 0\n",
              f"U20/U21 = {o20} in gate.py and permit.py: output switches at the typical threshold current, "
              f"{ift * 1e3:g} mA (was 3.75 mA; Everlight 2.5 typ, both 5 mA maximum). {opto['source']}", "model")
        S.sub("sim/spice/faults_models.py", ".model dled6 d is=1e-20 n=1.7 rs=4\n", f".model dled6 d is={i_s} n=1.7 rs=4\n",
              f"U20/U21 = {o20} in the fault deck: LED at the maximum V_F, {opto['vf10_max']} V at 10 mA. {opto['source']}",
              "model")
        S.sub("sim/spice/faults.py", "def build(fault=None, pull=None, vth=1.5, ift=3.75e-3, uvh=2.2, uvl=1.2):",
              f"def build(fault=None, pull=None, vth=1.5, ift={ift:g}, uvh=2.2, uvl=1.2):",
              f"fault deck, nominal run: U20/U21 switch at {ift * 1e3:g} mA of LED current, the typical threshold "
              f"(was 3.75 mA). {opto['source']}", "model")
        S.sub("sim/spice/faults.py", "kw = dict(vth=0.81, ift=1e-3, uvh=1.3, uvl=1.0)",
              f"kw = dict(vth=0.81, ift={ioff:g}, uvh=1.3, uvl=1.0)",
              f"fault deck, low-threshold rerun: U20/U21 switch at {ioff * 1e6:g} uA, the highest LED current the data "
              f"sheet still calls off (was 1 mA, an estimate for the Everlight part; the typical part now switches at "
              f"{ift * 1e3:g} mA, so 1 mA is no longer a lower bound). The high-threshold rerun keeps 5 mA, the "
              f"maximum of both parts. {opto['source']}", "model")
        S.sub("sim/spice/faults.py", "tt = sustained(m0 & (y > 1e-3) & (y < 5e-3))",
              f"tt = sustained(m0 & (y > {ioff:g}) & (y < 5e-3))",
              f"fault deck, 'indeterminate' test: an LED current between {ioff * 1e6:g} uA and 5 mA for 1 us or more "
              f"(was 1 to 5 mA), for the same reason", "scoring")
        handled["U20"] = handled["U21"] = o20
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
                handled[ref] = "in the fault deck (written from design.py); in no other deck"
            else:
                fitted_new.append(ref)
                not_modeled.append(dict(ref=ref, change=f"new part ({d['value']}): its pads are bridge candidates, but "
                                                        "the part itself is in no deck; its open joints and any "
                                                        "bridge onto a net the fault deck lacks are reported as not run"))
        elif d["change"] == "removed":
            if ref == "J9":
                handled[ref] = "removed; taken out of the fault deck's part list (it wrote no line there)"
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
