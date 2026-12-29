#!/usr/bin/env python3
"""The placement gate's rules for round 4 with the fifth input (item 6).

    python3 layout/placement_rules.py          # writes ../placement-rules.json

The placement review's rule file (review/placement/rules/scan-controller.json) is read and never changed. This writes a
copy with what item 6 changes, and nothing else:
  - four rules for the new input's parts, the same kind and the same limits as inputs 1 to 3 have (series resistor at
    the terminal; LED at the optocoupler; reverse diode at the LED), and one for the filter capacitor C80 (at the
    reverse diode it sits across). Without them the gate's "coverage" check fails: a part no rule speaks for.
  - the rule "C64-J9" is taken out, because J9 is not on this board. C64's other rule (C64 at U53 pin 3) stays.
No limit of an existing rule is touched. With design.RESET_INPUT false the board needs no rules of its own and this
script writes nothing.
"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R4 = HERE.parent
sys.path.insert(0, str(R4))
import design as D  # noqa: E402

SRC = R4.parent / "review" / "placement" / "rules" / "scan-controller.json"
OUT = R4 / "placement-rules.json"

NEW = [
    {"id": "R45@FIN5~J4.6", "type": "near", "level": "later", "for": ["R45"],
     "why": "series resistor at the terminal: the run to the optocoupler carries limited current",
     "source": "practice", "a": "R45@FIN5", "b": "J4.6", "max_path_mm": 10.0},
    {"id": "D45@FL5~U45.1", "type": "near", "level": "later", "for": ["D45"],
     "why": "PERMIT RESET input's LED, in series with the optocoupler", "source": "practice",
     "a": "D45@FL5", "b": "U45.1", "max_gap_mm": 6.0, "max_path_mm": 10.0},
    {"id": "D55@FA5~D45@FA5", "type": "near", "level": "later", "for": ["D55"],
     "why": "reverse-protection diode across the PERMIT RESET input's LEDs", "source": "practice",
     "a": "D55@FA5", "b": "D45@FA5", "max_gap_mm": 6.0, "max_path_mm": 10.0},
    {"id": "C80@FA5~D55@FA5", "type": "near", "level": "later", "for": ["C80"],
     "why": "filter capacitor across the PERMIT RESET input's LEDs, at the diode it sits across (whole-machine "
            "review, point e)", "source": "review/system/7-changes.md",
     "a": "C80@FA5", "b": "D55@FA5", "max_gap_mm": 6.0, "max_path_mm": 10.0},
]
DROP = {"C64-J9": "J9 is not on this board"}


def main():
    if not getattr(D, "RESET_INPUT", False):
        if OUT.exists():
            OUT.unlink()
        print("design.RESET_INPUT is false: round 4 uses the placement review's rule file as it is")
        return 0
    rules = json.loads(SRC.read_text())
    ids = {r["id"] for r in rules["rules"]}
    missing = [k for k in DROP if k not in ids]
    clash = [r["id"] for r in NEW if r["id"] in ids]
    if missing or clash:
        raise SystemExit(f"the placement review's rules changed: missing {missing}, already there {clash}")
    rules["rules"] = [r for r in rules["rules"] if r["id"] not in DROP] + NEW
    rules["board"] = "FT-1 scan controller, rev A1 round 4 with the fifth input (issue 551)"
    rules["notes"] = ("Written by round4/layout/placement_rules.py from review/placement/rules/scan-controller.json: "
                      f"{len(NEW)} rules added for the PERMIT RESET input's parts, {len(DROP)} taken out "
                      f"({', '.join(f'{k}: {v}' for k, v in DROP.items())}). Edit that script, not this file.")
    OUT.write_text(json.dumps(rules, indent=1) + "\n")
    print(f"{OUT.name}: {len(rules['rules'])} rules ({len(ids)} in the placement review's file, +{len(NEW)}, -{len(DROP)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
