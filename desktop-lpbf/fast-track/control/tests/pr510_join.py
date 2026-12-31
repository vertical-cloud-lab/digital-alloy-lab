"""PR 510's supervisor (hold, resume, and the take-up of an ended build from its state file) joined to this
branch's XY2-100 driver and controller calls, for tests/test_xy2_pr510.py (the system review's S13).

PR 510 is not merged here. join() reads its `ftctl/` from git at a pinned commit and merges each file with this
work tree's copy in a temporary folder (`git merge-file`, three-way from the two branches' common ancestor). No
branch, index or work tree file is touched. Two lists below say what the join needs beyond what git merges by itself,
and they are the list of what PR 510 needs when the two branches meet:

- RESOLVE: where git finds a conflict, how it is settled;
- EXTRA: changes to code that only PR 510 has (its hold and its layer loop), for a controller with permits and
  latched faults of its own.

If either branch moves so that a conflict has no rule here, or a rule's text is no longer found, join() raises
JoinError and the test fails: the lists need another look.

None of this is a safety function.
"""
import hashlib
import pathlib
import shutil
import subprocess
import tempfile
from typing import Callable, Dict, List, Optional, Tuple

PR510 = "bda5bdc4b10640a3dc3d488ec1bd880942f4d211"   # origin/claude/ft1-ftctl-features-20261217 on 2026-12-25
BRANCH = "claude/ft1-ftctl-features-20261217"
CONTROL = pathlib.Path(__file__).resolve().parents[1]
REL = "desktop-lpbf/fast-track/control"


class JoinError(RuntimeError):
    pass


def _git(*args: str, check: bool = True, cwd: Optional[pathlib.Path] = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd or CONTROL, capture_output=True, check=check)


def missing(commit: str = PR510) -> Optional[str]:
    """Why the join can't be made here (None: it can): no git, or PR 510's commit isn't in this clone."""
    try:
        if _git("cat-file", "-e", commit + "^{commit}", check=False).returncode != 0:
            return (f"PR 510's commit {commit[:8]} is not in this clone: git fetch origin {BRANCH}")
        base = _git("merge-base", "HEAD", commit, check=False)
        if base.returncode != 0:
            return f"no common ancestor with PR 510's commit {commit[:8]} in this clone (a shallow clone?)"
        if base.stdout.decode().strip() == commit:
            return (f"PR 510's commit {commit[:8]} is already part of this branch: there is nothing left to join. Run "
                    "these cases on the branch's own supervisor and delete tests/pr510_join.py")
    except OSError as e:
        return f"git is not available: {e}"
    return None


# ---------------------------------------------------------------------------------------------------- conflicts
def _replace_once(text: str, old: str, new: str, what: str) -> str:
    if text.count(old) != 1:
        raise JoinError(f"{what}: expected one place reading {old!r}, found {text.count(old)}")
    return text.replace(old, new)


def _sim_imports(ours: str, theirs: str) -> str:
    """hw/sim.py: both branches added an import. Keep PR 510's lines and this branch's mode_faults import."""
    return theirs + "from .ipg import ylr_mode_faults\n"


def _layer_fields(ours: str, theirs: str) -> str:
    """logger.py: both branches appended columns to LAYER_FIELDS. PR 510's first, then this branch's three."""
    head, sep, tail = theirs.rpartition("]")
    if not sep:
        raise JoinError("logger.py: PR 510's LAYER_FIELDS no longer ends in this block")
    return head + "," + tail + ours


def _ours_is(ours: str, digest: str, what: str) -> None:
    """A rule that keeps PR 510's side of a conflict whole was written for one text on this branch's side. If this
    branch changes that text later, the rule would drop the change without a word: stop instead."""
    got = hashlib.sha256(ours.encode()).hexdigest()[:16]
    if got != digest:
        raise JoinError(f"{what}: this branch's side of the conflict is not the text the rule was written for "
                        f"(sha256 {got}, was {digest}). The rule keeps PR 510's side whole: check that nothing this "
                        "branch needs there is dropped, then update the digest in tests/pr510_join.py")


def _arm_start(ours: str, theirs: str) -> str:
    """supervisor.arm(): PR 510's docstring and its dew-point and pump steps; this branch's steps follow them and
    merge by themselves. This branch's side is only its docstring and the two prompts both branches have."""
    _ours_is(ours, ARM_START_OURS, "supervisor.arm()")
    return theirs


def _armed_event(ours: str, theirs: str) -> str:
    """supervisor.arm(): PR 510's _chain_watch line, and this branch's wording of the event."""
    line = [ln for ln in theirs.splitlines(True) if "_chain_watch" in ln]
    if len(line) != 1:
        raise JoinError("supervisor.arm(): PR 510's _chain_watch line is no longer in this block")
    return line[0] + ours


def _layer_body(ours: str, theirs: str) -> str:
    """PR 510 moved the layer loop's body into _layer(). Its version, with this branch's three calls in the scan
    block: the list loaded and started through scanctl, and the controller's report read after the wait."""
    _ours_is(ours, LAYER_BODY_OURS, "the layer loop's body")
    t = _replace_once(theirs, "planned = self.m.scan.load_layer(layer, self.cfg.laser)\n",
                      "planned = scanctl.load_list(self, k, layer)\n", "_layer(): the list's load")
    t = _replace_once(t, "        self.m.scan.start()\n", "        scanctl.start_list(self, k)\n", "_layer(): the list's start")
    return _replace_once(t, '        self.log.event("list", "END", f"layer {k}", card_s=self.m.scan.list_time())\n',
                         "        scanctl.after_list(self, k, row)\n"
                         '        self.log.event("list", "END", f"layer {k}", card_s=self.m.scan.list_time())\n',
                         "_layer(): the list's end")


# C-38 (the Dec 26 controls audit; PR 294's audit-fix branch): the lid and the E-stop count before the laser is armed.
# Its four places in supervisor.py meet four of PR 510's changes. Each rule keeps both.
def _c38_imports(ours: str, theirs: str) -> str:
    """supervisor.py's imports: PR 510's stroke import, and LAYER from states for C-38's LID_STATES."""
    return _replace_once(theirs, "from .states import S, StateMachine\n", "from .states import LAYER, S, StateMachine\n",
                         "supervisor.py: the states import")


def _c38_poll(ours: str, theirs: str) -> str:
    """poll(): PR 510's power, chain-watch, dew and link checks, then C-38's lid and E-stop check."""
    if "_check_lid_estop" not in ours:
        raise JoinError("poll(): C-38's check is no longer this branch's side of the conflict")
    return theirs + ours


def _c38_move(ours: str, theirs: str) -> str:
    """move(): PR 510's stroke sampling inside C-38's guard: the move is counted, the lid and the E-stop are asked about
    before the stage is commanded, the chain's state is noted (C-38 recheck: the chain opening on the way stops a move
    begun with it closed), and a fault raised in the wait stops the stage."""
    if ("self.moving += 1" not in ours or "self._chain_at_move = bool(" not in ours
            or "def done():" not in theirs):
        raise JoinError("move(): the two sides are no longer the texts this rule was written for")
    body = theirs.replace("            ax.stop()\n            raise Fault(Code.STAGE_FAULT",
                          "            raise Fault(Code.STAGE_FAULT")
    body = "".join(("    " + ln) if ln.strip() else ln for ln in body.splitlines(True))
    return ("        self.moving += 1\n"
            "        try:\n"
            "            self.poll()                 # C-38: the lid and the E-stop are asked about before the stage is "
            "commanded\n"
            "            self._chain_at_move = bool(self.snap.get(\"SAFETY_OK\"))      # and the chain opening on the "
            "way, if closed\n"
            + body +
            "        except Fault:                   # an overrun, or a fault raised inside the wait: this stage stops "
            "here,\n"
            "            try:                        # whoever catches the fault (run()'s safe stop, or a commissioning "
            "routine)\n"
            "                ax.stop()\n"
            "            except Exception as e:                               # noqa: BLE001\n"
            "                self.log.event(\"error\", \"MOVE_STOP\", f\"{ax.name}.stop: {e}\")\n"
            "            raise\n"
            "        finally:\n"
            "            self.moving -= 1\n"
            "            self._chain_at_move = False\n")


def _c38_home(ours: str, theirs: str) -> str:
    """home(): PR 510's resume-aware home, with C-38's poll between the state change and the first command."""
    if "self.poll()" not in ours:
        raise JoinError("home(): C-38's poll is no longer this branch's side of the conflict")
    return _replace_once(theirs, '{z0:.3f} mm")\n',
                         '{z0:.3f} mm")\n        self.poll()                     # C-38: the lid and the E-stop are '
                         'asked about before the stages are commanded\n', "home(): the state change")


# sha256 (16 hex digits) of this branch's side of the two conflicts whose rules keep PR 510's side whole (_ours_is)
ARM_START_OURS = "514378f7abf45686"
LAYER_BODY_OURS = "e4430d07df6409c5"

# file -> [(text found in either side of the conflict, rule)]
RESOLVE: Dict[str, List[Tuple[str, Callable[[str, str], str]]]] = {
    "ftctl/hw/sim.py": [("from .interfaces import ANALOG", _sim_imports)],
    "ftctl/logger.py": [('"scan_end"', _layer_fields)],
    "ftctl/supervisor.py": [("Operator closes the chain (SAFETY RESET)", _arm_start),
                            ('self.log.event("armed", "EMON"', _armed_event),
                            ("def _layer(self, k: int, first: bool)", _layer_body),
                            ("from .states import LAYER, S, StateMachine", _c38_imports),
                            ("self._check_lid_estop(t, s)", _c38_poll),
                            ("self.moving += 1", _c38_move),
                            ("# C-38: the lid and the E-stop are asked about before the stages are commanded",
                             _c38_home)],
}

# file -> [(what and why, old text, new text)], applied after the merge. Each old text must be found exactly once.
EXTRA: Dict[str, List[Tuple[str, str, str]]] = {
    "ftctl/supervisor.py": [
        ("build(): a refusal by the scan card in a layer keeps its own name and code (RTC_ERROR, SCANNER_FAULT, ...) "
         "when the hold takes it; PR 510's loop made it INTERNAL_ERROR, as any device's exception",
         "                except Exception as e:                       # noqa: BLE001 (a device's own exception)\n"
         "                    f = Fault(Code.INTERNAL_ERROR, f\"unexpected: {e!r}\", self.clock.now())\n",
         "                except Exception as e:                       # noqa: BLE001 (a device's own exception)\n"
         "                    f = (scanctl.refused(e, f\"layer {k}: scan card\", None, self.clock.now())\n"
         "                         if isinstance(e, ScanCardError) else\n"
         "                         Fault(Code.INTERNAL_ERROR, f\"unexpected: {e!r}\", self.clock.now()))\n"),
    ],
    # C-38 recheck (Dec 30): PR 510's monthly check opens the E-stop, the key, the lid and the beam tube on purpose, as
    # chain_proof_test does, so it runs with C-38's check exempt; without this C-38 ended it at its first device
    "ftctl/commission.py": [
        ("interlock_monitor_check(): renamed to its body, _interlock_monitor_check, for the wrapper below",
         "def interlock_monitor_check(sup, operate: Callable[[str, bool], None],\n",
         "def _interlock_monitor_check(sup, operate: Callable[[str, bool], None],\n"),
        ("interlock_monitor_check(): C-38's lid and E-stop check exempt while it runs (Supervisor.chain_test), the heaters "
         "switched off first as chain_proof_test does, and the safe stop on a fault that every commissioning routine has",
         "\n\ndef leak_test(sup",
         "\n\n@_safe_stop_on_fault\n"
         "def interlock_monitor_check(sup, *args, **kwargs) -> List[dict]:\n"
         "    \"\"\"The monthly check (_interlock_monitor_check) with C-38's lid and E-stop check exempt: it opens each device on\n"
         "    purpose, as chain_proof_test does, and like it switches the heaters off first (they stay off: heat again\n"
         "    afterwards). Nothing in it moves a stage.\"\"\"\n"
         "    if sup.heating:                      # as chain_proof_test does (the Dec 31 check): nothing heats with the lid open\n"
         "        sup.heaters(False)\n"
         "        sup.log.event(\"info\", \"MONTHLY_HEAT_OFF\", \"heaters off for the monthly interlock check: the lid is opened in it\")\n"
         "    sup.chain_test = True\n"
         "    try:\n"
         "        return _interlock_monitor_check(sup, *args, **kwargs)\n"
         "    finally:\n"
         "        sup.chain_test = False\n"
         "\n\ndef leak_test(sup"),
    ],
}


def _resolve(path: str, merged: str) -> Tuple[str, List[str]]:
    """Settle each conflict block (<<<<<<< ours ======= theirs >>>>>>>) by its rule."""
    out, used = [], []
    lines = merged.splitlines(True)
    i = 0
    while i < len(lines):
        if not lines[i].startswith("<<<<<<< "):
            out.append(lines[i])
            i += 1
            continue
        j = next(n for n in range(i, len(lines)) if lines[n].startswith("======="))
        e = next(n for n in range(j, len(lines)) if lines[n].startswith(">>>>>>> "))
        ours, theirs = "".join(lines[i + 1:j]), "".join(lines[j + 1:e])
        for key, rule in RESOLVE.get(path, []):
            if key in ours or key in theirs:
                out.append(rule(ours, theirs))
                used.append(key)
                break
        else:
            raise JoinError(f"{path}: a conflict with PR 510 that has no rule in tests/pr510_join.py, near line "
                            f"{i + 1} of the merge:\n{ours[:400]}\n=======\n{theirs[:400]}")
        i = e + 1
    return "".join(out), used


def join(dest: pathlib.Path, commit: str = PR510) -> dict:
    """Write the joined `ftctl/` under dest, with this branch's firmware host build, host-beat program and test rig
    beside it (dest/xy2-100, dest/tests/xy2rig.py). Returns what was done: the files by how they were joined, the
    conflicts settled and the extra changes."""
    dest = pathlib.Path(dest)
    base = _git("merge-base", "HEAD", commit).stdout.decode().strip()
    top = _git("rev-parse", "--show-toplevel").stdout.decode().strip()
    listed = _git("ls-tree", "-r", "--name-only", "--full-name", commit, "--", f"{REL}/ftctl",
                  cwd=pathlib.Path(top)).stdout.decode().split("\n")
    theirs_files = {p[len(REL) + 1:] for p in listed if p}
    ours_files = {str(p.relative_to(CONTROL)) for p in (CONTROL / "ftctl").rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts}

    def show(rev: str, path: str) -> Optional[bytes]:
        r = _git("show", f"{rev}:{REL}/{path}", check=False, cwd=pathlib.Path(top))
        return r.stdout if r.returncode == 0 else None

    done = dict(commit=commit, base=base, ours_only=[], theirs_only=[], same=[], merged=[], conflicts={}, extra=[])
    with tempfile.TemporaryDirectory(prefix="pr510_merge_") as tmp:
        tmp = pathlib.Path(tmp)
        for path in sorted(ours_files | theirs_files):
            o = (CONTROL / path).read_bytes() if path in ours_files else None
            t = show(commit, path) if path in theirs_files else None
            b = show(base, path)
            if t is None:
                if b is not None:
                    raise JoinError(f"{path}: PR 510 removed a file this branch still has")
                out, how = o, "ours_only"
            elif o is None:
                if b is not None:
                    raise JoinError(f"{path}: this branch removed a file PR 510 still has")
                out, how = t, "theirs_only"
            elif o == t or t == b:
                out, how = o, "same" if o == t else "merged"
            elif o == b:
                out, how = t, "merged"
            else:
                if b is None:
                    raise JoinError(f"{path}: both branches added this file, differently")
                for name, data in (("ours", o), ("base", b), ("theirs", t)):
                    (tmp / name).write_bytes(data)
                # merge.conflictStyle is set here: with a user's diff3 or zdiff3 each conflict gets a third part,
                # which _resolve() does not expect
                r = _git("-c", "merge.conflictStyle=merge", "merge-file", "-p", "-L", "ours", "-L", "base", "-L",
                         "theirs", str(tmp / "ours"), str(tmp / "base"), str(tmp / "theirs"), check=False, cwd=tmp)
                if r.returncode < 0 or r.returncode > 127:
                    raise JoinError(f"{path}: git merge-file failed: {r.stderr.decode()[:300]}")
                text, how = r.stdout.decode(), "merged"
                if r.returncode:
                    text, used = _resolve(path, text)
                    done["conflicts"][path] = used
                out = text.encode()
            if path in EXTRA:
                text = out.decode()
                for what, old, new in EXTRA[path]:
                    text = _replace_once(text, old, new, f"{path}: {what}")
                    done["extra"].append(f"{path}: {what}")
                out = text.encode()
            done[how].append(path)
            target = dest / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(out)
    for path, rules in RESOLVE.items():                      # a rule that settled nothing is stale: say so
        unused = [k for k, _ in rules if k not in done["conflicts"].get(path, [])]
        if unused:
            raise JoinError(f"{path}: no conflict with PR 510 for the rule(s) {unused}; tests/pr510_join.py is stale")
    shutil.copytree(CONTROL / "xy2-100" / "firmware", dest / "xy2-100" / "firmware",
                    ignore=shutil.ignore_patterns("build", "__pycache__"))
    shutil.copytree(CONTROL / "xy2-100" / "host-beat", dest / "xy2-100" / "host-beat",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (dest / "tests").mkdir(parents=True, exist_ok=True)
    shutil.copy(CONTROL / "tests" / "xy2rig.py", dest / "tests" / "xy2rig.py")
    return done
