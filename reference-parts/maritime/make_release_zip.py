"""Pack every reconstruction's STEP and STL, and the FT-1 print pieces, into one zip for the draft release
`reference-parts-maritime` (issue 574), with a sha256 manifest inside and a `.sha256` file beside it.

    python make_release_zip.py [out_dir]          (default /tmp/reference-parts-maritime-release)

Build every part first (`python3 _lib/runbuild.py <slug> ...`) and cut the print pieces
(`python make_print_sections.py <slug>`); the STEP and STL files are not kept in git. The script stops if a part
folder lacks its STEP or STL, or a print piece's preview has no STEP or STL beside it. Paths inside the zip are the
same as in `reference-parts/maritime/`.
"""
import datetime as dt
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "reference-parts-maritime"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    files, missing = [], []
    for y in sorted(HERE.glob("*/part.yaml")):
        d, slug = y.parent, y.parent.name
        for ext in ("step", "stl"):
            p = d / f"{slug}.{ext}"
            (files if p.exists() else missing).append(p)
        for png in sorted((d / "print").glob("*.png")) if (d / "print").is_dir() else []:
            for ext in ("step", "stl"):
                p = png.with_suffix(f".{ext}")
                (files if p.exists() else missing).append(p)
    if missing:
        sys.exit("missing (build or cut these first):\n" + "\n".join(str(m.relative_to(HERE)) for m in missing))
    commit = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                            text=True).stdout.strip()
    now = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d %H:%M UTC")
    manifest = "".join(f"{sha256(p)}  {p.relative_to(HERE).as_posix()}\n" for p in files)
    n_parts = len(list(HERE.glob("*/part.yaml")))
    n_pieces = sum(1 for p in files if p.parent.name == "print") // 2
    readme = (
        f"Maritime and naval AM reference parts: STEP and STL files (issue 574)\n\n"
        f"Built {now} from branch commit {commit} of vertical-cloud-lab/digital-alloy-lab, folder\n"
        f"reference-parts/maritime/. {n_parts} reconstructions (<slug>/<slug>.step and .stl, full scale, mm) and\n"
        f"{n_pieces} FT-1 print pieces (<slug>/print/<piece>.step and .stl). MANIFEST.sha256 lists every file.\n\n"
        "These are reconstructions from public sources, graded A-D in each part's part.yaml (A the maker's CAD,\n"
        "B a dimensioned drawing or stated dimensions, C photos scaled from a known dimension, D an envelope or a\n"
        "typical part of its class). They are not the makers' CAD. Each part's build.py regenerates its files.\n"
    )
    zpath = out_dir / f"{NAME}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("README.txt", readme)
        z.writestr("MANIFEST.sha256", manifest)
        for p in files:
            z.write(p, p.relative_to(HERE).as_posix())
    (out_dir / f"{NAME}.zip.sha256").write_text(f"{sha256(zpath)}  {NAME}.zip\n")
    (out_dir / "MANIFEST.sha256").write_text(manifest)
    print(f"{zpath}: {zpath.stat().st_size / 1e6:.1f} MB, {len(files)} files ({n_parts} parts, {n_pieces} print pieces)")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/reference-parts-maritime-release"))
