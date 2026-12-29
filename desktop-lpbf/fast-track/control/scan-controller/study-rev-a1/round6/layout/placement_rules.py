#!/usr/bin/env python3
"""The placement gate's rules for round 6.

    python3 layout/placement_rules.py          # writes ../placement-rules.json

The placement review's rule file (review/placement/rules/scan-controller.json) is read and never changed. Six of its
rules name round 4's gate nets or U20's old pins, which round 6 no longer has, so the gate cannot evaluate them
("R12 has no pad on net OPTO_G_A"), and it has no rule for the three new parts, which its "coverage" check asks for.
This writes a copy with what round 6 changes and nothing else:
  - the six rules are written again for the same parts on round 6's nets, each with the kind, level and limits it had;
  - C47's rule now names the pin C47 really serves on the board, U23's pin 16, with the limits its old rule had;
  - C81, C82 and R39 get one rule each, with the limits the neighboring rules of the same kind have.
No limit of any other rule is touched. checks/run_checks.sh uses placement-rules.json when the source folder has it.
"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R6 = HERE.parent
SRC = R6.parent / "review" / "placement" / "rules" / "scan-controller.json"
OUT = R6 / "placement-rules.json"

BYPASS = {"max_gap_mm": 5.0, "max_path_mm": 10.0, "max_loop_mm": 20.0}        # what U20.8-bypass and C47's rule had
UCC = "UCC5304 data sheet (SLUSDV5B), layout: bypass capacitors close to the supply pins"
REPLACE = {
    "R12@OPTO_G_A~U20.2": {"id": "R12@GATE_IN~U20.1", "type": "near", "level": "info", "for": ["R12"],
                           "why": "upper resistor of the divider at the gate isolator's input", "source": "",
                           "a": "R12@GATE_IN", "b": "U20.1", "report_path": True},
    "U20.8-bypass": {"id": "U20.8-bypass", "type": "decouple", "level": "later", "for": [],
                     "why": "gate isolator's output-side bypass between pin 8 (VDD) and pin 5 (VSS)", "source": UCC,
                     "pin": "U20.8", "return": "U20.5", **BYPASS},
    "C47-serves-U20.8": {"id": "C82-serves-U20.8", "type": "decouple", "level": "later", "for": ["C82"],
                         "why": "C82 is the capacitor meant for this pin: gate isolator's output-side bypass between "
                                "pin 8 (VDD) and pin 5 (VSS)", "source": UCC,
                         "pin": "U20.8", "return": "U20.5", "cap": ["C82"], **BYPASS},
    "R31@NGATE~U20.6": {"id": "R31@GATE_ISO_OUT~U20.7", "type": "near", "level": "info", "for": ["R31"],
                        "why": "series resistor of the divider at the gate isolator's output", "source": "",
                        "a": "R31@GATE_ISO_OUT", "b": "U20.7", "report_path": True},
    "NGATE-run": {"id": "GATE_L-run", "type": "path", "level": "info", "for": [],
                  "why": "the divided gate signal from R31 to the gate driver's IN+", "source": "",
                  "from": "R31@GATE_L", "to": "U27.3"},
    "R33@ARM_L~U27.3": {"id": "R33@GATE_L~U27.3", "type": "near", "level": "info", "for": ["R33"],
                        "why": "lower resistor of the divider, at the gate driver's IN+", "source": "",
                        "a": "R33@GATE_L", "b": "U27.3", "report_path": True},
}
NEW = [
    {"id": "C47-serves-U23.16", "type": "decouple", "level": "later", "for": ["C47"],
     "why": "C47 is the capacitor on the feed of this pin: the SPI isolator's laser-side supply (pin 16, return pin 15)",
     "source": "the board: C47 has stood on U23 pin 16's feed since rev A", "pin": "U23.16", "return": "U23.15",
     "cap": ["C47"], **BYPASS},
    {"id": "C81-serves-U20.3", "type": "decouple", "level": "later", "for": ["C81"],
     "why": "C81 is the capacitor meant for this pin: gate isolator's input-side bypass between pins 2-3 (VCCI) and "
            "pin 4 (GND)", "source": UCC, "pin": "U20.3", "return": "U20.4", "cap": ["C81"], **BYPASS},
    {"id": "R39@GATE_IN~U20.1", "type": "near", "level": "info", "for": ["R39"],
     "why": "lower resistor of the divider at the gate isolator's input", "source": "",
     "a": "R39@GATE_IN", "b": "U20.1", "report_path": True},
]


def main():
    rules = json.loads(SRC.read_text())
    ids = [r["id"] for r in rules["rules"]]
    missing = [k for k in REPLACE if k not in ids]
    clash = [r["id"] for r in list(REPLACE.values()) + NEW if r["id"] in ids and r["id"] not in REPLACE]
    if missing or clash:
        raise SystemExit(f"the placement review's rules changed: missing {missing}, already there {clash}")
    for k, new in REPLACE.items():
        old = rules["rules"][ids.index(k)]
        same = [f for f in ("type", "level", "max_gap_mm", "max_path_mm", "max_loop_mm") if old.get(f) != new.get(f)]
        if same:
            raise SystemExit(f"{k}: the round 6 rule would change {same}")
    rules["rules"] = [REPLACE.get(r["id"], r) for r in rules["rules"]] + NEW
    rules["board"] = "FT-1 scan controller, rev A1 round 6 (issue 551, finding B1)"
    rules["notes"] = ("Written by round6/layout/placement_rules.py from review/placement/rules/scan-controller.json: "
                      f"{len(REPLACE)} rules written again for round 6's gate nets with their kind, level and limits "
                      f"unchanged ({', '.join(REPLACE)}), {len(NEW)} added ({', '.join(r['id'] for r in NEW)}). "
                      "Edit that script, not this file.")
    OUT.write_text(json.dumps(rules, indent=1) + "\n")
    print(f"{OUT.name}: {len(rules['rules'])} rules ({len(ids)} in the placement review's file, "
          f"{len(REPLACE)} written again, +{len(NEW)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
