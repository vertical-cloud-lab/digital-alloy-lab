"""Hand check of the worst solder fault on the laser gate (issue 551, 2026-12-25): U57 pin 4 (GATE_FINAL) bridged to
pin 5 (+3V3). Written by the main agent, apart from faults.py, from the original models in models.py.

The chain from U57 to J3, as the schematic has it (kicad-cli 9.0.8 netlist of scan-controller.kicad_sch): U57
74LVC1G11 (1 GATE_DRV, 2 GND, 3 DWELL_WIN, 4 GATE_FINAL, 5 +3V3, 6 PERMIT) -> R12 150 ohm -> U20 6N137 LED -> NGATE
(R31 1 k to +5V_L) -> U27 UCC27517 IN-; ARM -> R13 150 ohm -> U21 -> NARM -> Q2 -> ARM_L (R33 10 k) -> U27 IN+;
U27 OUT -> R34 100 ohm -> GATE_OUT (R35 10 k), loaded here with 2 k for the laser's 6 mA input at 12 V.

    python3 handcheck_u57_bridge.py      # prints four cases; writes out/handcheck_u57_bridge.json
"""
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import models as M  # noqa: E402


def deck(bridge, greq):
    gd = 3.3 if greq else 0.0  # armed and permitted: GATE_DRV and the dwell window follow GATE_REQ
    return f"""* hand check: U57 pin 4 (GATE_FINAL) to pin 5 (+3V3), bridge={bridge}, GATE_REQ={'high' if greq else 'low'}
{M.AND3}
{M.OPTO}
{M.UCC}
V3 v3 0 3.3
V5 v5l 0 5
V12 v12l 0 12
Vgd gdrv 0 {gd}
Vdw dwin 0 {gd}
Vpm permit 0 3.3
Varm arm 0 3.3
XU57 gdrv dwin permit gfin v3 and3
{'Rbr gfin v3 0.01' if bridge else ''}
R15 gfin ledg 1k
D5 ledg 0 dled5
.model dled5 d is=1e-18 n=2.0
R12 gfin optga 150
XU20 optga 0 ngate 0 opto
R31 v5l ngate 1k
R13 arm optaa 150
XU21 optaa 0 narm 0 opto
R32 v5l narm 1k
{M.nmos_inst('Q2', 'arml', 'narm', '0')}
R33 v5l arml 10k
XU27 v12l 0 arml ngate gdrvl ucc
R34 gdrvl gout 100
R35 gout 0 10k
Rlas gout 0 2k
.control
tran 10n 20u 0 10n
meas tran vgout find v(gout) at=19u
meas tran vgfin find v(gfin) at=19u
meas tran ibr find i(V3) at=19u
.endc
.end
"""


def main():
    rows = []
    for bridge in (False, True):
        for greq in (False, True):
            f = pathlib.Path("/tmp/handcheck_u57.cir")
            f.write_text(deck(bridge, greq))
            r = subprocess.run(["ngspice", "-b", str(f)], capture_output=True, text=True, timeout=120)
            v = {k: float(x) for k, x in re.findall(r"^(vgout|vgfin|ibr)\s*=\s*([-+0-9.eE]+)", r.stdout, re.M)}
            row = dict(bridge=bridge, gate_req="high" if greq else "low", gate_final_V=round(v["vgfin"], 2),
                       gate_out_V=round(v["vgout"], 2), i_3v3_mA=round(-v["ibr"] * 1e3, 1))
            rows.append(row)
            print(row)
    out = dict(note="simulated (ngspice, models.py); armed and permitted; the +3V3 current is what the rail sources "
                    "into the bridge (the AND3 model's own output stage draws nothing from it)", cases=rows)
    (HERE / "out" / "handcheck_u57_bridge.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
