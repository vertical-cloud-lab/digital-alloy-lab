#!/usr/bin/env python3
"""Write PROVENANCE.json for one ORC job or array task (issue 558 ablation study).

Records the Slurm job id, partition and node type (CPU model and GPU name, never the
hostname), UTC start and end, the repo commit, the command, the environment-lock hash,
and every input and output file with its size and sha256. Paths are written relative
to the run folder, so no home path or username lands in the record.
"""
import argparse, hashlib, json, os, platform, subprocess, sys
from pathlib import Path


def sha256(path, bufsize=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(bufsize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def rel(p, base):
    try:
        return str(Path(p).resolve().relative_to(Path(base).resolve()))
    except ValueError:
        return Path(p).name


def cpu_model():
    try:
        for line in open('/proc/cpuinfo'):
            if line.startswith('model name'):
                return line.split(':', 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def gpu_name():
    try:
        out = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version', '--format=csv,noheader'],
                             capture_output=True, text=True, timeout=20)
        return out.stdout.strip() or None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, help='task output folder')
    ap.add_argument('--base', required=True, help='run folder that paths are recorded relative to')
    ap.add_argument('--start', required=True)
    ap.add_argument('--end', required=True)
    ap.add_argument('--rc', type=int, required=True)
    ap.add_argument('--cmd', required=True)
    ap.add_argument('--commit', default='')
    ap.add_argument('--envlock', default='', help='environment lock file (pip freeze + module list)')
    ap.add_argument('--inputs', nargs='*', default=[])
    a = ap.parse_args()
    out = Path(a.out)
    rec = {
        'study': 'FT-1 ablation (issue 558)',
        'slurm_job_id': os.environ.get('SLURM_JOB_ID'),
        'slurm_array_job_id': os.environ.get('SLURM_ARRAY_JOB_ID'),
        'slurm_array_task_id': os.environ.get('SLURM_ARRAY_TASK_ID'),
        'partition': os.environ.get('SLURM_JOB_PARTITION'),
        'cpus': os.environ.get('SLURM_CPUS_ON_NODE') or os.environ.get('SLURM_CPUS_PER_TASK'),
        'node_type': {'cpu': cpu_model(), 'gpu': gpu_name()},
        'utc_start': a.start, 'utc_end': a.end, 'exit_code': a.rc,
        'commit': a.commit,
        'command': a.cmd.replace(str(Path(a.base).resolve()), '<run>').replace(os.path.expanduser('~'), '~'),
        'env_lock': None, 'inputs': [], 'outputs': [],
    }
    if a.envlock and Path(a.envlock).exists():
        rec['env_lock'] = {'file': rel(a.envlock, a.base), 'sha256': sha256(a.envlock)}
    for p in a.inputs:
        if Path(p).is_file():
            rec['inputs'].append({'path': rel(p, a.base), 'bytes': Path(p).stat().st_size, 'sha256': sha256(p)})
    for p in sorted(out.rglob('*')):
        if p.is_file() and p.name != 'PROVENANCE.json':
            rec['outputs'].append({'path': rel(p, a.base), 'bytes': p.stat().st_size, 'sha256': sha256(p)})
    (out / 'PROVENANCE.json').write_text(json.dumps(rec, indent=1))
    print(f'provenance: {len(rec["outputs"])} outputs, rc={a.rc}')


if __name__ == '__main__':
    sys.exit(main())
