"""Synthetic multi-objective function-network test problems for EIFN (issue #265)."""

from benchmarks.eifn_synthetic.five_node_mo_network import ZDT4, FiveNodeMOFunctionNetwork
from benchmarks.eifn_synthetic.realistic import (
    ConstraintSpec,
    FailureSpec,
    LiteratureSpec,
    NoiseSpec,
    RealisticCampaign,
    RealLikeConstraints,
)
from benchmarks.eifn_synthetic.training_data import node_training_data
from benchmarks.eifn_synthetic.tunable_network import TunableFiveNodeNetwork

__all__ = [
    "ConstraintSpec",
    "FailureSpec",
    "FiveNodeMOFunctionNetwork",
    "LiteratureSpec",
    "NoiseSpec",
    "RealLikeConstraints",
    "RealisticCampaign",
    "TunableFiveNodeNetwork",
    "ZDT4",
    "node_training_data",
]
