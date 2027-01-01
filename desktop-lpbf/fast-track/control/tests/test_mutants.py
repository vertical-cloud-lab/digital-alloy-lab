"""The mutation harness (tests/mutants.py) in the suite: every deliberate bug still applies to the program as it is
now, and a quick run shows the campaign passing the unchanged program and catching three of the bugs by the rule each
was written for. The full table (every mutant, 400 builds each) is out/mutants.json; the pickup mutants need those
hundreds of builds, because only a few builds in a hundred cut a layer mid-scan."""
import pathlib

import pytest

import mutants

CONTROL = pathlib.Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("name", [n for n in mutants.MUTANTS if n != "none"])
def test_every_mutants_text_occurs_once_in_the_program(name):
    """A mutant whose text has gone, or now matches somewhere else, would test nothing or the wrong thing: the
    harness refuses it, and so does this."""
    _, _, rel, old, new, _ = mutants.MUTANTS[name]
    src = (CONTROL / rel).read_text()
    assert src.count(old) == 1, f"{name}: its text occurs {src.count(old)} times in {rel}"
    assert new != old


def test_the_campaign_passes_the_program_as_it_is(tmp_path):
    row = mutants.run_mutant("none", tmp_path, jobs=1, seed=11, trials=40)
    assert not row["caught"], row
    assert row["trials_flagged"] == 0 and row["violations"] == {}


@pytest.mark.parametrize("name, rule", [
    ("layer-height", "HEIGHT"),                   # the plate stepped by the wrong amount
    ("no-rehome", "moved before it was homed"),   # a resume after K8 dropped that doesn't home the stages
    ("plate-after-spread", "SPREAD"),             # the plate moved under the fresh layer
])
def test_the_campaign_catches_the_bug_by_its_own_rule(tmp_path, name, rule):
    row = mutants.run_mutant(name, tmp_path, jobs=1, seed=11, trials=40)
    assert row["caught"], row
    assert any(rule in k for k in row["violations"]), row["violations"]
