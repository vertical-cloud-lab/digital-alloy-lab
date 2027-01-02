"""Tests for the tools that resumed issue 464's died pKGFN runs on ORC: the replay of a logged run
(``pkgfn_replay.py``, ``step3.py run --replay-log``) and ``step3.py``'s output that waits out a
full file quota (``--quota-safe``).

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/orc/test_resume.py``.
"""

from __future__ import annotations

import errno
import os
from pathlib import Path
from types import SimpleNamespace

import pytest
import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import pkgfn_lpbf as pl
from benchmarks.partial_kgfn.batch.mcmc_network import synthetic_saas_model
from benchmarks.partial_kgfn.orc import pkgfn_replay as rp
from benchmarks.partial_kgfn.orc import step3
from benchmarks.partial_kgfn.utils import construct_obs_set

torch.set_default_dtype(torch.double)

SHORT = {**pl.SETTINGS, "n_init": 6, "fantasies": 4, "chunk": 4, "grid": 16, "inner_local": 8, "n_cand": 4,
         "warmup": 0, "samples": 0, "thinning": 1, "rec_starts": 1, "atomization_cost": 200.0}


def _synthetic(monkeypatch):
    """pKGFN on synthetic node models (no NUTS) from a 6-point design."""
    def models(prob, X, Y, seed=0):
        tX, tY = construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)
        return [synthetic_saas_model(tX[k], tY[k], num_draws=4, seed=seed + k) for k in range(prob.n_nodes)]

    def initial_fit(prob, seed, init_dir, n_init):
        X = draw_sobol_samples(bounds=prob.bounds, n=n_init, q=1, seed=seed).squeeze(-2)
        Y = prob.evaluate(X)
        return X, Y, models(prob, X, Y), 0.0

    def fit(train_X, train_Y, seed, warmup=0, samples=0, thinning=1):
        return synthetic_saas_model(train_X, train_Y, num_draws=4, seed=seed % 1000)

    monkeypatch.setattr(pl, "initial_fit", initial_fit)
    monkeypatch.setattr(pl, "fit_node", fit)


def _steps(capsys):
    return [ln for ln in capsys.readouterr().out.splitlines() if "lpbf pkgfn seed" in ln]


def test_replay_repeats_a_logged_run_and_carries_on(monkeypatch, tmp_path, capsys):
    _synthetic(monkeypatch)
    args = SimpleNamespace(**{**SHORT, "max_batches": 5})
    full = pl.run_pkgfn_lpbf(0, args, 0.7282, None)
    lines = _steps(capsys)
    assert len(lines) == 5
    # three complete steps, then a fourth line cut short as a process dying mid-write leaves it
    (tmp_path / "run_seed0.log").write_text("\n".join(lines[:3] + [lines[3][:-9]]) + "\n")
    assert len(rp.read_replay_log(tmp_path / "run_seed0.log", 0)) == 3
    res = rp.run_replay(0, args, 0.7282, None, str(tmp_path / "run_seed{seed}.log"))
    # the same steps, printed the same way apart from the times
    assert [ln.split(", acq")[0] for ln in _steps(capsys)] == [ln.split(", acq")[0] for ln in lines]
    keys = ("cost", "group", "parent", "own", "kind", "kg_per_cost", "regret_recommended", "regret_refined",
            "x_refined", "spend", "n_eval")
    for a, b in zip(full["history"], res["history"]):
        assert all(a.get(k) == b.get(k) for k in keys)
    assert [e.get("replayed", False) for e in res["history"][1:]] == [True] * 3 + [False] * 2
    assert res["records"] == full["records"]
    assert res["replay"]["steps"] == 3 and res["replay"]["replayed"] == 3 and res["replay"]["exact"] == 3
    # a repeated step only searches the logged group, and its wall-clock is the logged one
    h = res["history"][1]
    assert h["by_group"][h["group"]] == full["history"][1]["by_group"][h["group"]]
    assert all(v == {"n": 0} for g, v in h["by_group"].items() if g != h["group"])
    logged = rp.read_replay_log(tmp_path / "run_seed0.log", 0)
    assert res["history"][3]["wall"] == pytest.approx(sum(float(s["acq"]) + float(s["fit"]) for s in logged))


def test_replay_stops_at_a_step_that_differs_from_its_log(monkeypatch, tmp_path, capsys):
    _synthetic(monkeypatch)
    args = SimpleNamespace(**{**SHORT, "max_batches": 2})
    pl.run_pkgfn_lpbf(0, args, 0.7282, None)
    lines = _steps(capsys)
    head, tail = lines[1].split("regret rec ")
    rec = float(tail.split()[0])
    log = tmp_path / "bad_seed0.log"
    log.write_text("\n".join([lines[0], head + "regret rec " + f"{rec + 0.01:.4f}" + tail[len(tail.split()[0]):]]))
    with pytest.raises(SystemExit, match="step 2 differs from its log"):
        rp.run_replay(0, args, 0.7282, None, str(log))
    # a knowledge gradient that differs stops the run when the step is chosen, before it is evaluated
    head, tail = lines[1].split("(kg/cost ")
    log.write_text("\n".join([lines[0], head + "(kg/cost 1e-09" + tail[tail.index(")"):]]))
    with pytest.raises(SystemExit, match="step 2 differs from its log: kg/cost"):
        rp.run_replay(0, args, 0.7282, None, str(log))


def test_quota_safe_output_keeps_what_a_full_quota_refuses(tmp_path):
    refuse = {"n": 2}

    def write(fd, data):
        if refuse["n"]:
            refuse["n"] -= 1
            raise OSError(errno.EDQUOT, "Disk quota exceeded")
        return os.write(fd, data[:7])  # short writes too

    fd = os.open(tmp_path / "run.log", os.O_WRONLY | os.O_CREAT)
    s = step3.QuotaSafeStream(fd, write=write)
    for line in ("step 1\n", "step 2\n", "step 3\n"):
        assert s.write(line) == len(line)  # never raises for the quota
    s.flush()
    os.close(fd)
    assert (tmp_path / "run.log").read_text() == "step 1\nstep 2\nstep 3\n"
    assert s.refused == 2 and s.pending == b""
    bad = step3.QuotaSafeStream(fd)  # closed: any other error is raised as before
    with pytest.raises(OSError):
        bad.write("x")


def test_result_file_waits_out_a_full_quota(monkeypatch, tmp_path):
    real, refuse, slept = Path.write_text, {"n": 3}, []

    def write_text(self, *a, **kw):
        if refuse["n"]:
            refuse["n"] -= 1
            raise OSError(errno.EDQUOT, "Disk quota exceeded")
        return real(self, *a, **kw)

    monkeypatch.setattr(Path, "write_text", write_text)
    path = tmp_path / "q1" / "pending_seed0.json"
    assert step3.write_when_possible(path, '{"a": 1}', wait=5.0, sleep=slept.append) == 3
    assert path.read_text() == '{"a": 1}' and slept == [5.0] * 3
    assert not path.with_suffix(".tmp").exists()
    refuse["n"] = 1
    monkeypatch.setattr(Path, "write_text", lambda self, *a, **kw: (_ for _ in ()).throw(OSError(errno.EACCES, "no")))
    with pytest.raises(OSError):
        step3.write_when_possible(path, "{}", sleep=slept.append)
