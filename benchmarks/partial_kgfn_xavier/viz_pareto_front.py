import torch
import matplotlib.pyplot as plt
import sys
import numpy as np

filename = sys.argv[1]
trial = sys.argv[2]

data = torch.load(f"results/{filename}/fast_pKGFN/trial_{trial}.pt", weights_only=False)
print(list(data.keys()))
print(data["node_selected"])
# outputs = data[""]
# for data in data["node_selected"]:
outputs = data["train_Y"][-1]
outputs = outputs.numpy()
objs_at_best_designs = np.array(data["obj_at_best_designs"])
print(objs_at_best_designs.shape)
objs_at_best_designs = objs_at_best_designs.reshape(objs_at_best_designs.shape[0], -1)
print(outputs.shape)
plt.scatter(outputs[:32, 0], outputs[:32, 1], c="r", label="Initial")
plt.scatter(objs_at_best_designs[:, 0], objs_at_best_designs[:, 1], c="b", label="Test Points")
plt.xlabel("y1")
plt.ylabel("y2")
plt.title(f"{filename}, trial {trial}")
plt.legend()
# print(objs_at_best_designs)
plt.savefig("testing_pKGFN_pareto_9.png")