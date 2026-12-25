"""Standard BO through Ax's public API with Ax's defaults (issue 655, planner 1).

Seven continuous parameters on [0, 1] and one objective, the true objective of a design
carried through all four stages ($4,210 per new alloy). The five shared starting
experiments are attached as completed trials; Ax's default generation strategy then
counts them as its initialization (use_existing_trials_for_initialization=True) and goes
straight to its BoTorch node. Nothing about the model, scaling, acquisition or optimizer
is set here; `ax_choices()` records what Ax used.

Custom code: only the loop that turns Ax's trial into a $4,210 lab run, because Ax has no
notion of this lab's costs and inventory.
"""

from __future__ import annotations

import json
import logging
import time
import warnings
from pathlib import Path

import torch

from common import HERE, initial, run_record, versions

PARAMS = ["zn_mg", "cu", "zr", "sc", "atomizer", "power", "speed"]
OBJ = "strength_net"


def make_client(d):
    from ax import Client, RangeParameterConfig

    client = Client()
    client.configure_experiment(
        name="bofn_prelim_standard_bo",
        parameters=[RangeParameterConfig(name=p, parameter_type="float", bounds=(0.0, 1.0)) for p in PARAMS],
    )
    client.configure_optimization(objective=OBJ)
    for x, y in d.full:  # the five shared starting experiments
        idx = client.attach_trial(parameters={p: float(v) for p, v in zip(PARAMS, x)})
        client.complete_trial(trial_index=idx, raw_data={OBJ: float(y)})
    return client


def ax_choices(client):
    """What Ax picked for the last generated trial: node, model, transforms, acquisition, optimizer."""
    gs = client._generation_strategy
    exp = client._experiment
    gr = exp.trials[max(exp.trials)].generator_runs[0]
    out = {"generation_strategy": gs.name, "node": gr._generation_node_name, "generator_key": gr._generator_key, "generator_kwargs": {k: repr(v) for k, v in (gr._generator_kwargs or {}).items()}}
    try:
        adapter = gs.adapter
        gen = adapter.generator
        sur = gen.surrogate
        m = sur.model
        out["adapter_transforms"] = [t.__name__ if isinstance(t, type) else type(t).__name__ for t in adapter.transforms.values()] if hasattr(adapter, "transforms") else None
        out["botorch_model"] = type(m).__name__
        out["covar_module"] = repr(m.covar_module).split("\n")[0]
        out["outcome_transform"] = type(getattr(m, "outcome_transform", None)).__name__
        out["input_transform"] = type(getattr(m, "input_transform", None)).__name__
        out["likelihood"] = type(m.likelihood).__name__
        out["noise"] = float(m.likelihood.noise.mean()) if hasattr(m.likelihood, "noise") else None
        out["lengthscale"] = [round(float(v), 4) for v in m.covar_module.lengthscale.reshape(-1)] if hasattr(m.covar_module, "lengthscale") else None
        acqf = getattr(gen, "_botorch_acqf_class", None) or getattr(gen, "botorch_acqf_class", None)
        out["acquisition"] = acqf.__name__ if acqf is not None else None
        out["optimizer_kwargs"] = {k: (v if isinstance(v, (int, float, str, bool, type(None))) else repr(v)) for k, v in (gr.gen_metadata or {}).items() if k not in ("expected_acquisition_value",)}
        out["expected_acquisition_value"] = (gr.gen_metadata or {}).get("expected_acquisition_value")
    except Exception as e:  # recording must never stop a run
        out["error"] = repr(e)
    return out


def model_state(client):
    try:
        m = client._generation_strategy.adapter.generator.surrogate.model
        return {k: v.detach().clone() for k, v in m.state_dict().items()}
    except Exception as e:
        return {"error": repr(e)}


def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print):
    torch.manual_seed(seed)
    truth, d, lab = initial(kappa, seed)
    client = make_client(d)
    rec = run_record(d)
    rec.add("init")
    it = 0
    cost = sum(v for v in (10.0, 1500.0, 2500.0, 200.0))
    choices = []
    while d.spent + cost <= budget:
        it += 1
        t0 = time.time()
        (idx, params), = client.get_next_trials(max_trials=1).items()
        t_gen = time.time() - t0
        x = torch.tensor([params[p] for p in PARAMS])
        lab.full_eval(x)
        y = d.full[-1][1]
        client.complete_trial(trial_index=idx, raw_data={OBJ: float(y)})
        ch = ax_choices(client)
        choices.append(ch)
        rec.add("full", x=x, extra={"t_gen_s": round(t_gen, 2), "node": ch.get("node"), "acqf_value": ch.get("expected_acquisition_value")})
        log(f"ax k{kappa:g} s{seed} it {it:2d} ${d.spent:7.0f} y {y:.4f} best {rec.rows[-1]['best_validated']:.4f} node {ch.get('node')} {t_gen:.1f}s")
        if ckpt_dir is not None and it % 5 == 0:
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            torch.save({"it": it, "model_state": model_state(client), "choices": ch}, ckpt_dir / f"it{it:03d}.pt")
    if ckpt_dir is not None:
        ckpt_dir.mkdir(parents=True, exist_ok=True)
        client.save_to_json_file(str(ckpt_dir / "ax_client.json"))
    out = rec.result("ax_ei", kappa, seed, budget)
    out["ax_choices_first"] = choices[0] if choices else None
    out["ax_choices_last"] = choices[-1] if choices else None
    out["ax_nodes"] = [c.get("node") for c in choices]
    out["versions"] = versions()
    return out


if __name__ == "__main__":
    import argparse

    from common import run_cells

    ap = argparse.ArgumentParser()
    ap.add_argument("--kappas", nargs="+", type=float, default=[1.0])
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    run_cells("ax_ei", run, a.kappas, a.seeds, a.workers)
