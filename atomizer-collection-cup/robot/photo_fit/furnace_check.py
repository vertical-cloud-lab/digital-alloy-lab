import math, sys
import numpy as np
import trimesh
sys.path.insert(0, "/tmp/photoE_fit/scripts")
import fit as F
cam = np.load("/tmp/photoE_fit/cam2_fixed.npy"); f = 3000.0
sc = trimesh.load("/tmp/repowder_e80a925/repowder.glb", file_type="glb")
for name in ("furnace_body", "chamber_slots"):
    m = sc.geometry[name]
    uv, _ = F.project(cam, m.vertices, f)
    print(f"{name}: z {m.vertices[:,2].min():.0f}-{m.vertices[:,2].max():.0f}; projected x {uv[:,0].min():.0f} .. {uv[:,0].max():.0f}, y {uv[:,1].min():.0f} .. {uv[:,1].max():.0f}")
m = sc.geometry["chamber_slots"]
v = m.vertices
# each slot's x center: cluster the vertex x into groups
xs = np.sort(np.unique(np.round(v[:, 0], 1)))
groups = np.split(xs, np.where(np.diff(xs) > 8)[0] + 1)
cent = [g.mean() for g in groups]
print("slot centers x (mm):", np.round(cent, 0).tolist())
uv, _ = F.project(cam, np.c_[cent, np.full(len(cent), -121.0), np.full(len(cent), 700.0)], f)
print("slot centers at z 700 projected x:", np.round(uv[:, 0]).tolist(), " y:", np.round(uv[:, 1]).tolist())
