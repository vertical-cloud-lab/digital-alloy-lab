"""One place that builds the ASE calculator for each universal potential used here.

Model labels are the names used in results tables. All run on CPU.
The MACE models need the `a2-mace` environment; the others need `a2-generic`
(their e3nn pins conflict, which is why atomate2 itself splits them into
separate dependency groups).
"""
from __future__ import annotations

MODELS = {
    # label: (environment, description)
    "MACE-MP-0": ("a2-mace", "MACE medium, trained on MPtrj (PBE/PBE+U)"),
    "MACE-MPA-0": ("a2-mace", "MACE medium, trained on MPtrj + sAlex"),
    "MACE-OMAT-0": ("a2-mace", "MACE medium, trained on OMat24"),
    "CHGNet": ("a2-generic", "CHGNet 0.3.0, trained on MPtrj, predicts magnetic moments"),
    "SevenNet-0": ("a2-generic", "SevenNet-0 (11Jul2024), trained on MPtrj"),
    "SevenNet-MF-ompa": ("a2-generic", "SevenNet multi-fidelity, OMat24 + MPtrj + sAlex, MP-compatible head"),
    "MatterSim-1M": ("a2-generic", "MatterSim v1.0.0, 1M parameters"),
    "MatterSim-5M": ("a2-generic", "MatterSim v1.0.0, 5M parameters"),
    "ORB-v3-mpa": ("a2-generic", "ORB v3 conservative, infinite neighbours, MPtrj + Alexandria"),
}


def make_calculator(label: str):
    """Return an ASE calculator for `label` (see MODELS)."""
    if label == "MACE-MP-0":
        from mace.calculators import mace_mp

        return mace_mp(model="medium", default_dtype="float64", device="cpu")
    if label == "MACE-MPA-0":
        from mace.calculators import mace_mp

        return mace_mp(model="medium-mpa-0", default_dtype="float64", device="cpu")
    if label == "MACE-OMAT-0":
        from mace.calculators import mace_mp

        return mace_mp(model="medium-omat-0", default_dtype="float64", device="cpu")
    if label == "CHGNet":
        from chgnet.model.dynamics import CHGNetCalculator

        return CHGNetCalculator(use_device="cpu")
    if label == "SevenNet-0":
        from sevenn.calculator import SevenNetCalculator

        return SevenNetCalculator("7net-0", device="cpu")
    if label == "SevenNet-MF-ompa":
        from sevenn.calculator import SevenNetCalculator

        return SevenNetCalculator("7net-mf-ompa", modal="mpa", device="cpu")
    if label in ("MatterSim-1M", "MatterSim-5M"):
        from mattersim.forcefield import MatterSimCalculator

        size = label.split("-")[1]
        return MatterSimCalculator(load_path=f"MatterSim-v1.0.0-{size}.pth", device="cpu")
    if label == "ORB-v3-mpa":
        return orb_v3_mpa()
    raise ValueError(f"unknown model {label!r}")


def orb_v3_mpa(**_ignored):
    """ORB v3 (conservative, MPtrj + Alexandria) as an ASE calculator.

    A plain function so atomate2 can load it by import path: ORB is not in
    atomate2's `MLFF` enum, and its calculator needs a model object.
    """
    from orb_models.forcefield import pretrained
    from orb_models.forcefield.inference.calculator import ORBCalculator

    model, adapter = pretrained.orb_v3_conservative_inf_mpa(device="cpu", precision="float64")
    return ORBCalculator(model, adapter, device="cpu")


def atomate2_spec(label: str):
    """Return (force_field_name, calculator_kwargs) for atomate2's force-field makers.

    Models in atomate2's `MLFF` enum use it; the rest are loaded by import path,
    which atomate2 accepts as a monty-style dict.
    """
    from atomate2.forcefields import MLFF

    table = {
        "MACE-MP-0": (MLFF.MACE_MP_0, {"default_dtype": "float64"}),
        "MACE-MPA-0": (MLFF.MACE_MPA_0, {"default_dtype": "float64"}),
        "MACE-OMAT-0": (MLFF.MACE_MP_0, {"model": "medium-omat-0", "default_dtype": "float64"}),
        "CHGNet": (MLFF.CHGNet, {}),
        "SevenNet-0": (MLFF.SevenNet, {}),
        "SevenNet-MF-ompa": (MLFF.SevenNet, {"model": "7net-mf-ompa", "modal": "mpa"}),
        "MatterSim-1M": (MLFF.MatterSim, {"load_path": "MatterSim-v1.0.0-1M.pth"}),
        "MatterSim-5M": (MLFF.MatterSim, {"load_path": "MatterSim-v1.0.0-5M.pth"}),
        "ORB-v3-mpa": ({"@module": "mlip_calculators", "@callable": "orb_v3_mpa"}, {}),
    }
    return table[label]


def cache_atomate2_calculators() -> None:
    """Make atomate2 reuse a loaded model across jobs in this process.

    atomate2 builds a new calculator for every job, which is right on a cluster
    where each job is its own process. Here hundreds of small jobs run in one
    process, and reloading a model costs 3-10 s each time.
    """
    import json

    import atomate2.forcefields.utils as ffu

    original = ffu.ase_calculator
    cache: dict[str, object] = {}

    def cached(calculator_meta, default_dtype=None, **kwargs):
        key = json.dumps([str(calculator_meta), str(default_dtype), kwargs], sort_keys=True, default=str)
        if key not in cache:
            cache[key] = original(calculator_meta, default_dtype=default_dtype, **kwargs)
        return cache[key]

    ffu.ase_calculator = cached
