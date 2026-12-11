import json, numpy as np
Sz = np.array([[420.6, 381.9, 455.5, 779.4], [438.0, 503.1, 459.2, 768.1], [435.8, 585.7, 418.2, 384.4], [452.0, 770.6, 437.6, 605.6],
               [1002.0, 643.4, 1069.1, 328.1], [1057.0, 599.7, 1118.1, 344.1], [1065.0, 327.7, 1028.0, 501.9], [1028.0, 503.1, 1000.1, 637.0]])
Sy = np.array([[418.1, 365.6, 808.0, 333.3], [595.5, 363.8, 1039.6, 327.1], [461.3, 776.9, 865.8, 675.0], [672.9, 716.0, 836.8, 675.3],
               [426.6, 379.7, 595.8, 364.1], [673.2, 361.0, 466.9, 379.9], [658.2, 348.5, 420.6, 369.3], [804.4, 337.0, 664.4, 348.2],
               [478.1, 258.9, 391.9, 263.0], [478.2, 255.1, 390.7, 258.9]])
Sx = np.array([[360.1, 266.5, 415.1, 365.9], [929.7, 290.4, 791.6, 260.8], [1004.5, 306.4, 939.3, 292.4], [787.0, 260.0, 744.3, 251.2],
               [1038.0, 313.7, 1004.7, 306.6]])
def vp(S):
    A, b = [], []
    for x0, y0, x1, y1 in S:
        n = np.array([y1 - y0, -(x1 - x0)]); L = np.linalg.norm(n); n /= L
        A.append(n * np.sqrt(L)); b.append(n @ np.array([x0, y0]) * np.sqrt(L))
    A, b = np.array(A), np.array(b)
    v, *_ = np.linalg.lstsq(A, b, rcond=None)
    # residual: distance of each segment's endpoints to the line from its midpoint to v
    res = []
    for x0, y0, x1, y1 in S:
        m = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); d = v - m; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
        res += [abs((np.array([x0, y0]) - m) @ n), abs((np.array([x1, y1]) - m) @ n)]
    return v, float(np.sqrt(np.mean(np.square(res))))
Vx, ex = vp(Sx); Vy, ey = vp(Sy); Vz, ez = vp(Sz)
print("Vx", np.round(Vx, 1), ex, "\nVy", np.round(Vy, 1), ey, "\nVz", np.round(Vz, 1), ez)
def orthocenter(A, B, C):
    M = np.array([C - B, C - A]); rhs = np.array([(C - B) @ A, (C - A) @ B]); return np.linalg.solve(M, rhs)
p = orthocenter(Vx, Vy, Vz)
f2 = [-(Vx - p) @ (Vy - p), -(Vy - p) @ (Vz - p), -(Vz - p) @ (Vx - p)]
print("orthocenter", np.round(p, 1), "f from pairs", np.round(np.sqrt(np.abs(f2)), 1), np.sign(f2))
c = np.array([600.0, 450.0])
f2c = [-(Vx - c) @ (Vy - c), -(Vy - c) @ (Vz - c), -(Vz - c) @ (Vx - c)]
print("pp at center: f from pairs (x.y, y.z, z.x)", [round(float(np.sign(v) * np.sqrt(abs(v))), 1) for v in f2c])
# bootstrap: drop one segment at a time
fs = []
for S_name in ("x", "y", "z"):
    S = {"x": Sx, "y": Sy, "z": Sz}[S_name]
    for k in range(len(S)):
        SS = np.delete(S, k, 0)
        V = {"x": Vx, "y": Vy, "z": Vz}; V[S_name] = vp(SS)[0]
        try:
            pp = orthocenter(V["x"], V["y"], V["z"])
            fs.append((S_name, k, float(np.sqrt(abs(-(V["y"] - pp) @ (V["z"] - pp)))), pp.round(0).tolist()))
        except Exception:
            pass
for r in fs: print(r)
json.dump(dict(Vx=Vx.tolist(), Vy=Vy.tolist(), Vz=Vz.tolist(), pp=p.tolist()), open("/tmp/recon/work/front_vp.json", "w"))
