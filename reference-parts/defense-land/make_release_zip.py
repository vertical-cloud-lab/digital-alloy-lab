"""Zip every full-scale STEP and STL (and the print/ pieces) for the draft release `reference-parts-defense-land`.

    python make_release_zip.py            # writes /tmp/reference-parts-defense-land.zip and RELEASE_MANIFEST.csv

The meshes stay out of git (see .gitignore) so the field folder stays small; RELEASE_MANIFEST.csv (committed)
lists every file in the zip with its size and sha256, so a download can be checked against the repo.
Upload (from a session with a GitHub token):
    gh release create reference-parts-defense-land --draft --title "..." --notes-file ... /tmp/reference-parts-defense-land.zip
"""
import csv
import hashlib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path("/tmp/reference-parts-defense-land.zip")


def main():
    files = sorted(p for p in HERE.glob("*/**/*") if p.is_file() and p.suffix.lower() in (".step", ".stl")
                   and "_lib" not in p.parts)
    rows = []
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files:
            rel = p.relative_to(HERE)
            z.write(p, f"reference-parts-defense-land/{rel}")
            rows.append({"file": str(rel), "bytes": p.stat().st_size,
                         "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    with (HERE / "RELEASE_MANIFEST.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "bytes", "sha256"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} files, {sum(r['bytes'] for r in rows) / 1e6:.1f} MB raw -> {OUT} "
          f"({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
