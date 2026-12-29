import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from multiprocessing import Pool
import own_model as m
CASES = [
    dict(tag='E_A_225_159_030_eps015', P=225, th=1.59e-3, a0=0.30, eps0=0.15),
    dict(tag='E_A_225_159_030_base', P=225, th=1.59e-3, a0=0.30),
    dict(tag='E_A_225_152_030_eps015', P=225, th=1.52e-3, a0=0.30, eps0=0.15),
    dict(tag='E_A_180_152_030_eps015', P=180, th=1.52e-3, a0=0.30, eps0=0.15),
]
if __name__ == '__main__':
    with Pool(4) as p:
        for r in p.map(m._job, CASES, chunksize=1):
            print(r['tag'], 'through', r['t_through'], 'back_end', round(r['back_axis_end_K'], 1), 'front_end', round(r['front_end_K']), 'back_sol_t', r['t_back_solidus'])
