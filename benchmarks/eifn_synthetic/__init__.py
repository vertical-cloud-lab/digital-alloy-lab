"""Synthetic multi-objective function-network test problems for EIFN (issue #265)."""

from benchmarks.eifn_synthetic.five_node_mo_network import ZDT4, FiveNodeMOFunctionNetwork
from benchmarks.eifn_synthetic.training_data import node_training_data

__all__ = ["FiveNodeMOFunctionNetwork", "ZDT4", "node_training_data"]
