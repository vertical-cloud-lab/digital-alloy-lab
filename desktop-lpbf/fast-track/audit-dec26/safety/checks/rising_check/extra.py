import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from multiprocessing import Pool
import own_model as m
CASES = [
    dict(tag='A_180_152_040', P=180, th=1.52e-3, a0=0.40),
    dict(tag='A_225_152_035', P=225, th=1.52e-3, a0=0.35),
    dict(tag='A_225_152_040', P=225, th=1.52e-3, a0=0.40),
    dict(tag='A_225_152_030_R40', P=225, th=1.52e-3, a0=0.30, R=0.04),
    dict(tag='A_360_198_035_fine', P=360, th=1.98e-3, a0=0.35, nz=12, dr0=0.2e-3),
    dict(tag='A_360_159_035_fine', P=360, th=1.59e-3, a0=0.35, nz=12, dr0=0.2e-3),
    dict(tag='B_360_159_035', P=360, th=1.59e-3, a0=0.35, remove=True),
    dict(tag='B_360_198_035_fine', P=360, th=1.98e-3, a0=0.35, remove=True, nz=14, dr0=0.2e-3),
    dict(tag='A_360_152_035', P=360, th=1.52e-3, a0=0.35),
    dict(tag='A_360_190_035', P=360, th=1.90e-3, a0=0.35),
    dict(tag='A_360_198_035_R40', P=360, th=1.98e-3, a0=0.35, R=0.04),
    dict(tag='A_180_152_035_R40', P=180, th=1.52e-3, a0=0.35, R=0.04),
    dict(tag='A_090_152_040_t900', P=90, th=1.52e-3, a0=0.40, t_end=900.0),
    dict(tag='A_180_152_035_t900', P=180, th=1.52e-3, a0=0.35, t_end=900.0),
    dict(tag='A_225_152_030_t600', P=225, th=1.52e-3, a0=0.30, t_end=600.0),
    dict(tag='A_360_198_035_const', P=360, th=1.98e-3, a0=0.35, const_abs=True, t_end=120.0),
]
if __name__ == '__main__':
    with Pool(4) as p:
        p.map(m._job, CASES, chunksize=1)
