"""Lay out round 3's simulation the way study-rev-a1/README.md says (circuit_a1.py beside copies of kicad/ and sim/,
faults_a1.py in sim/spice/) in a scratch folder, and import it. Nothing in round3/ or the ordered board's files is edited.
With GATE_CHECK set in the environment, every ngspice run goes through numerics.py's check."""
import importlib, os, pathlib, shutil, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]                      # .../scan-controller


def load(root=None):
    root = pathlib.Path(root or os.environ.get("GATE_SCRATCH") or (pathlib.Path(tempfile.gettempdir()) / "gate-review-r3"))
    if not (root / "sim" / "spice" / "faults_a1.py").exists():
        root.mkdir(parents=True, exist_ok=True)
        for d in ("kicad", "sim"):
            shutil.copytree(SC / d, root / d, dirs_exist_ok=True)
        shutil.copy(SC / "study-rev-a1" / "round3" / "circuit_a1.py", root / "circuit_a1.py")
        shutil.copy(SC / "study-rev-a1" / "round3" / "faults_a1.py", root / "sim" / "spice" / "faults_a1.py")
        (root / "sim" / "spice" / "out").mkdir(exist_ok=True)
    sys.path.insert(0, str(root / "sim" / "spice"))
    argv, sys.argv = sys.argv, ["x"]
    try:
        A = importlib.import_module("faults_a1")
    finally:
        sys.argv = argv
    if os.environ.get("GATE_CHECK"):          # numerics.py: check every state change, finer steps where one fails
        import numerics
        numerics.attach(A.f)
    return A.f, A
