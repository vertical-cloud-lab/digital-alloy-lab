"""The system review's S13: hold, resume and the take-up of an ended build, with PR 510's supervisor joined to this
branch's XY2-100 driver, its controller calls (ftctl/scanctl.py), the controller (the Python fake and the firmware's
C core) and the scan board's permit latch as logic.

PR 510 is not merged here. tests/pr510_join.py makes the joined package in a temporary folder from PR 510's pinned
commit, and tests/pr510_scenarios.py runs the cases on it in a process of its own. Without that commit in the clone
(`git fetch origin claude/ft1-ftctl-features-20261217`) these tests are skipped.

What PR 510 needs is in pr510_join.py (RESOLVE and EXTRA), and in xy2-100/README.md §5.4.

None of this is a safety function.
"""
import json
import pathlib
import subprocess
import sys

import pytest

import pr510_join

HERE = pathlib.Path(__file__).resolve().parent
KINDS = pytest.mark.parametrize("kind", ["fake", "core"])
# (layer, complete, held, redo) of each row of the layer table
BUILT = [[0, 1, 0, 0], [1, 1, 0, 0], [2, 1, 0, 0], [3, 1, 0, 0]]
HELD_ON_1 = [[0, 1, 0, 0], [1, 0, 1, 0], [1, 1, 0, 1], [2, 1, 0, 0], [3, 1, 0, 0]]
TAKEN_UP = [[1, 1, 0, 1], [2, 1, 0, 0], [3, 1, 0, 0]]
# DECISION 20 (open; Sterling's to make). A lid opened in the middle of a layer once PR 510 joins: PR 510's hold stops
# everything, waits for SAFETY RESET and redoes the layer; C-38 (the lid and the E-stop before arming) ends the build
# with INTERLOCK_OPEN and the heaters off. The two cases "1a hold, lid" (fake and core) FAIL on the joined code until
# one is chosen. They are left failing on purpose. Don't mark them xfail, skip them, or change what they expect: the
# choice changes what the machine does with the lid open. The options and the recommended one, (c), are row 20 of
# desktop-lpbf/fast-track/audit-dec26/fixes/decisions.md on claude/desktop-lpbf-fast-track (PR 294), measured in
# audit-dec26/recheck/c38-recheck.md section 4 and c38-fable-check.md section 4 there.
DECISION_20 = ("DECISION 20 IS OPEN (Sterling's; decisions.md row 20 on PR 294's branch): the lid opened mid-layer. "
               "PR 510's hold would redo the layer; C-38 ended the build instead. This case fails until one is chosen "
               "(option (c) is recommended). It is left failing on purpose: it is not a merge mistake.")


@pytest.fixture(scope="module")
def joined(tmp_path_factory):
    why = pr510_join.missing()
    if why:
        pytest.skip(why)
    dest = tmp_path_factory.mktemp("pr510") / "control"
    done = pr510_join.join(dest)
    out = dest.parent / "cases.json"
    r = subprocess.run([sys.executable, str(HERE / "pr510_scenarios.py"), str(dest), str(out)], capture_output=True,
                       text=True, timeout=1200)
    assert r.returncode == 0, r.stderr[-3000:]
    return done, json.loads(out.read_text())


def case(joined, kind, name):
    cases = joined[1][kind]
    if cases is None:
        pytest.skip("no C compiler")
    r = cases[name]
    assert "error" not in r, r.get("traceback")
    return r


def left_clean(r, layers):
    """A run that built these layers and left the machine as a finished run should: no fault, every list run to its
    END by the controller's own report, the controller with no fault and disarmed, emission off."""
    assert r["result"] == "complete" and r["fault"] is None and r["layers_done"] == layers, r
    assert not r["controller_fault"] and not r["controller_armed"] and not r["emission"], r
    assert all(row[4] == 1 for row in r["rows"] if row[1]), r["rows"]     # complete rows: the report said END
    assert all(r["reset_presses"]) and r["prompts"].count("scan_reset") == len(r["reset_presses"])


def test_s13_what_the_join_needed(joined):
    """The three files git can't merge by itself, each conflict settled by a rule, and the changes to PR 510's own
    code: if this list changes, so does what PR 510 needs (xy2-100/README.md §5.4). supervisor.py's seven: three of
    this branch's, and four of C-38's (the lid and the E-stop before arming)."""
    done = joined[0]
    assert done["commit"] == pr510_join.PR510
    assert {"ftctl/hw/xy2.py", "ftctl/hw/beat.py", "ftctl/scanctl.py"} <= set(done["ours_only"])
    assert {k: len(v) for k, v in done["conflicts"].items()} == {"ftctl/hw/sim.py": 1, "ftctl/logger.py": 1,
                                                                 "ftctl/supervisor.py": 7}
    assert len(done["extra"]) == sum(len(v) for v in pr510_join.EXTRA.values()) == 3
    assert "ftctl/supervisor.py" in done["merged"] and "ftctl/hw/interfaces.py" in done["merged"]


@KINDS
def test_s13_a_plain_build_on_the_joined_code(joined, kind):
    r = case(joined, kind, "0 plain")
    left_clean(r, 3)
    assert r["holds"] == [] and r["reset_presses"] == [True] and r["lists_run"] == 3


@KINDS
@pytest.mark.parametrize("name, code, words, presses", [
    ("1a hold, lid", "INTERLOCK_OPEN", "the lid is open", 1),
    ("1c hold, relay", "O2_HIGH", "fault PERMIT (the O2 analyzer's relay opened)", 2),
    ("1e hold, gate-on limit", "RTC_ERROR", "the board's gate-on time limit", 2),
    ("1f hold, lost reply", "RTC_ERROR", "layer 1: scan card: no reply to STATUS", 1)])
def test_s13_a_layer_cut_short_is_held_once_and_redone(joined, kind, name, code, words, presses):
    """Hold on. Layer 1 is cut 0.3 s into its list: by the lid, by the board's O2 relay, by the board's own gate-on
    time limit, or by a lost reply from the controller. The build is held once under the fault's own name, and after
    the resume the layer is redone from its spread and runs to its END. The board's RESET is asked for again only
    where the latch cleared."""
    r = case(joined, kind, name)
    if name == "1a hold, lid" and r["result"] == "fault" and r["fault"] == "INTERLOCK_OPEN":
        pytest.fail(f"{DECISION_20} Got: {r['fault']}: {r['message']}", pytrace=False)   # labeled, and still a failure
    left_clean(r, 4)
    assert [(h["layer"], h["code"], h["next_layer"]) for h in r["holds"]] == [(1, code, 1)], r["holds"]
    assert words in r["holds"][0]["message"]
    assert [row[:4] for row in r["rows"]] == HELD_ON_1 and r["lists_run"] == 5
    assert len(r["reset_presses"]) == presses
    p = r["prompts"]
    last = {kind: len(p) - 1 - p[::-1].index(kind) for kind in set(p)}
    assert p.index("hold") < last["safety_reset"] < last["laser_start"]      # the resume, finished at the machine
    if "lid" not in name:
        assert p.index("hold") < p.index("resume_key_off") < last["safety_reset"]   # (the lid had opened the chain)
    if presses == 2:                                         # the second RESET: in the resume's arm(), after LASER START
        assert last["scan_reset"] > last["laser_start"]


@KINDS
def test_s13_a_permit_lost_between_layers_needs_no_hold(joined, kind):
    """Hold on. A burst of air after layer 1: the supervisor waits it out at the next layer's start, the board's
    latch has cleared meanwhile, and the RESET is asked for again there. No layer is held or redone."""
    r = case(joined, kind, "1b hold, o2")
    left_clean(r, 4)
    assert r["holds"] == [] and [row[:4] for row in r["rows"]] == BUILT
    assert r["reset_presses"] == [True, True] and r["lists_run"] == 4


@KINDS
def test_s13_a_hold_a_person_asked_for(joined, kind):
    """Hold on. A person asks for a hold while layer 1 is marked: the layer finishes, layer 2 is held and then done.
    The hold's STOP leaves the controller's STOPPED fault latched, and the resume's arm() clears it; the board's
    latch never cleared, so RESET is not asked for again."""
    r = case(joined, kind, "1d hold, asked")
    left_clean(r, 4)
    assert [(h["layer"], h["code"], h["next_layer"]) for h in r["holds"]] == [(2, "OPERATOR_HOLD", 2)]
    assert [row[:4] for row in r["rows"]] == [[0, 1, 0, 0], [1, 1, 0, 0], [2, 1, 0, 1], [3, 1, 0, 0]]
    assert r["reset_presses"] == [True] and r["lists_run"] == 4
    assert any("cleared its fault STOPPED" in text for text in r["controller_ready"])


@KINDS
def test_s13_the_host_beat_runs_through_a_hold(joined, kind):
    """S1 with S13: the same hold with the board's IN4 fed by the real chain (the supervisor's check-ins, the feeder,
    the beat Pico's program). The hold's loop polls once a second against the feeder's 2 s limit, so the beat never
    lapses in the 200 s of the hold and the board's latch stays set: RESET is not asked for again."""
    r = case(joined, kind, "1g hold, asked, the real host beat")
    left_clean(r, 4)
    assert [(h["layer"], h["code"]) for h in r["holds"]] == [(2, "OPERATOR_HOLD")]
    assert r["reset_presses"] == [True] and r["beat"]["expired"] == 0 and r["beat"]["fed"] > 2000, r["beat"]


@KINDS
@pytest.mark.parametrize("name, code, left, lists", [
    ("2a take-up, lid, same board", "INTERLOCK_OPEN", "INTERLOCK", 5),
    ("2a take-up, lid, spare board", "INTERLOCK_OPEN", "INTERLOCK", 3),
    ("2b take-up, relay, same board", "O2_HIGH", "PERMIT", 5)])
def test_s13_an_ended_build_is_taken_up_from_its_state_file(joined, kind, name, code, left, lists):
    """Hold off (the default). The build ends in layer 1 and leaves the controller's fault latched; the state file
    says layer 1 is next. The take-up (run(resume_layer=1)) asks for the board's RESET, clears the old fault,
    redoes layer 1 and finishes: on the same board as it was left, and on a spare one fitted first."""
    r = case(joined, kind, name)
    first, second = r["first_run"], r["take_up"]
    assert first["result"] == "fault" and first["fault"] == code and first["layers_done"] == 1
    assert first["controller_fault"] == left and not first["controller_armed"] and not first["emission"]
    assert r["state_file"]["next_layer"] == 1 and r["state_file"]["layers"] == [1, 2, 3]
    left_clean(second, 3)
    assert [row[:4] for row in second["rows"]] == TAKEN_UP and second["holds"] == []
    assert second["lists_run"] == lists                      # a spare board has run only the take-up's three
    assert len(second["reset_presses"]) == 2                 # the first run's, and the take-up's


@KINDS
def test_s13_the_monthly_interlock_check_runs_on_the_joined_code(joined, kind):
    """C-38 recheck: PR 510's monthly check opens the E-stop, the key, the lid and the beam tube on purpose. On the
    joined code C-38's lid and E-stop check ended it at the first device (INTERLOCK_OPEN, E-stop pressed in READY);
    the join's commission.py rule runs it with the check exempt, as chain_proof_test is, and the exemption ends with it.

    Dec 31: exempt and run hot, it left the plate heating at its setpoint with the lid open (this test used to expect
    `heating is True`). The rule now switches the heaters off before the first device is opened, as the Dec 31 check
    made chain_proof_test do, and they stay off."""
    r = case(joined, kind, "3 monthly interlock check, hot")
    assert r["fault"] is None, r
    assert r["rows"] == [[d, True, True, True] for d in ("estop", "key", "lid", "beam_tube")]
    assert r["chain_test"] is False and r["heating"] is False and r["heat_en"] is False


def test_s13_the_join_does_not_depend_on_the_users_conflict_style(tmp_path, monkeypatch):
    """With merge.conflictStyle set to diff3 in a user's git config, and the temporary folder inside a git repository
    (git merge-file reads the setting only there), each conflict carries a third part, the base, which the rules took
    for this branch's side: a conflict marker was then left in the joined files. The join sets the style itself."""
    import tempfile

    why = pr510_join.missing()
    if why:
        pytest.skip(why)
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    monkeypatch.setattr(tempfile, "tempdir", str(repo))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "merge.conflictStyle")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "diff3")
    dest = tmp_path / "control"
    pr510_join.join(dest)
    for p in (dest / "ftctl").rglob("*.py"):
        text = p.read_text()
        assert not any(mark in text for mark in ("|||||||", "<<<<<<<", ">>>>>>>")), p
        compile(text, str(p), "exec")


def test_s13_a_rule_that_keeps_pr510s_side_stops_if_this_branchs_side_changes():
    """Two rules settle a conflict by taking PR 510's side whole. Each was written for one text on this branch's
    side; a later change to that text here would be dropped without a word, so the rule stops the join instead."""
    with pytest.raises(pr510_join.JoinError) as e:
        pr510_join._arm_start("    def arm(self):\n        something_new()\n", "theirs")
    assert "not the text the rule was written for" in str(e.value)
    with pytest.raises(pr510_join.JoinError):
        pr510_join._layer_body("changed", "theirs")
