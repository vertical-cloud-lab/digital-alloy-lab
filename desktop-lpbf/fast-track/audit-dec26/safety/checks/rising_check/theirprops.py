"""My model run with the reviewed script's 304 property table and mesh, to separate property choice from coding."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from multiprocessing import Pool
import numpy as np
import own_model as m
Tcp = np.array([298, 373, 473, 573, 673, 773, 873, 973, 1073, 1173, 1273, 1373, 1473, 1573, 1673.0, 1727.0, 6000.0])
cp = np.array([480, 500, 530, 540, 560, 570, 595, 600, 620, 630, 640, 660, 670, 690, 700.0, 800.0, 800.0])
m.kT = np.array([298.0, 1673.0, 1727.0, 6000.0])
m.kV = np.array([14.8, 33.5, 28.0, 28.0])
_cpg = np.interp(m.Tg, Tcp, cp)
m.Hg = m.RHO * (np.concatenate([[0.0], np.cumsum(0.5 * (_cpg[1:] + _cpg[:-1]) * np.diff(m.Tg))]) + m.LAT * m.flg)
m.H_LIQ = float(np.interp(m.T_LIQ, m.Tg, m.Hg))
G = dict(nz=12, dr0=2.645e-3 / 16, r_fine=3 * 2.645e-3, growth=1.08, R=0.2, safety=0.7)
CASES = [
    dict(tag='TP_A_225_152_030_cell', P=225, th=1.52e-3, a0=0.30, face_extrap=False, **G),
    dict(tag='TP_A_180_152_035_cell', P=180, th=1.52e-3, a0=0.35, face_extrap=False, **G),
    dict(tag='TP_A_225_152_030_face', P=225, th=1.52e-3, a0=0.30, face_extrap=True, **G),
    dict(tag='TP_A_360_198_035_cell', P=360, th=1.98e-3, a0=0.35, face_extrap=False, **G),
    dict(tag='TP_A_360_198_035_face', P=360, th=1.98e-3, a0=0.35, face_extrap=True, **G),
    dict(tag='TP_A_360_159_035_cell', P=360, th=1.59e-3, a0=0.35, face_extrap=False, **G),
    dict(tag='TP_B_360_198_035_cell', P=360, th=1.98e-3, a0=0.35, face_extrap=False, remove=True, **G),
    dict(tag='TP_A_360_152_035_cell', P=360, th=1.52e-3, a0=0.35, face_extrap=False, **G),
    dict(tag='TP_A_090_152_040_cell', P=90, th=1.52e-3, a0=0.40, face_extrap=False, **G),
]
if __name__ == '__main__':
    with Pool(4) as p:
        p.map(m._job, CASES, chunksize=1)
