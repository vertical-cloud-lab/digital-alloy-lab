"""The control README's counts match the code (issue 493: it said 22 fault codes while faults.py had 26)."""
import pathlib
import re

from ftctl.faults import TABLE, Code
from ftctl.states import S

README = pathlib.Path(__file__).resolve().parents[1] / "README.md"


def test_readme_fault_code_count():
    text = README.read_text()
    said = [int(n) for n in re.findall(r"\b(\d+) fault codes\b", text)]
    assert said, "the README no longer states the number of fault codes"
    assert set(said) == {len(Code)}, f"README says {sorted(set(said))} fault codes; faults.Code has {len(Code)}"
    assert set(TABLE) == set(Code)                     # every code has its row in faults.TABLE
    rows = re.findall(r"^\| ([A-Z0-9_]+(?:, [A-Z0-9_]+)*) \|", text, flags=re.M)
    listed = {c for row in rows for c in row.split(", ") if c in Code.__members__}
    assert listed == set(Code.__members__), f"not in the README's fault table: {sorted(set(Code.__members__) - listed)}"


def test_readme_state_count():
    said = [int(n) for n in re.findall(r"\bthe (\d+) states\b", README.read_text())]
    assert said and set(said) == {len(S)}
