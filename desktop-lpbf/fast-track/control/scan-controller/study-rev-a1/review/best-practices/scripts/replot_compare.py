"""Re-plot the Gerbers and drill files from a board and compare them with a committed zip.

    python3 replot_compare.py board.kicad_pcb gerbers.zip workdir

Comment, attribute and date lines are dropped before comparing, since they differ between runs.
"""
import difflib
import json
import pathlib
import subprocess
import sys
import tempfile
import zipfile

LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def norm(text):
    out = []
    for line in text.replace("\r\n", "\n").split("\n"):
        if line.startswith(("G04", "%TF", "%TA", "%TO", "%TD", ";")) or not line.strip():
            continue
        out.append(line)
    return out


def main(pcb, zip_path, work):
    work = pathlib.Path(work)
    new = pathlib.Path(tempfile.mkdtemp(dir=work, prefix="replot-"))
    subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--no-x2",
                    "--no-netlist", "-o", str(new) + "/", pcb], check=True, capture_output=True)
    subprocess.run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
                    "--excellon-units", "mm", "-o", str(new) + "/", pcb], check=True, capture_output=True)
    res = []
    with zipfile.ZipFile(zip_path) as z:
        for name in sorted(z.namelist()):
            if name.endswith(".gbrjob"):
                continue
            old = norm(z.read(name).decode(errors="replace"))
            cand = new / name
            if not cand.exists():
                res.append(dict(file=name, status="no counterpart in the re-plot"))
                continue
            cur = norm(cand.read_text(errors="replace"))
            diff = [l for l in difflib.unified_diff(old, cur, lineterm="", n=0)]
            res.append(dict(file=name, lines_zip=len(old), lines_replot=len(cur), identical=old == cur, first_diff=diff[:8]))
    names_new = {p.name for p in new.iterdir() if not p.name.endswith(".gbrjob")}
    with zipfile.ZipFile(zip_path) as z:
        extra = sorted(names_new - set(z.namelist()))
    return dict(files=res, replot_only=extra)


if __name__ == "__main__":
    r = main(*sys.argv[1:4])
    for f in r["files"]:
        print(f"{f['file']:34s}", "identical" if f.get("identical") else f.get("status") or f"DIFFERENT {f['first_diff'][:4]}",
              f.get("lines_zip", ""), f.get("lines_replot", ""))
    print("only in the re-plot:", r["replot_only"])
    if len(sys.argv) > 4:
        json.dump(r, open(sys.argv[4], "w"), indent=1)
