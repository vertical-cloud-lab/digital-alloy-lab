"""Pack the release assets: the mesh bundle (assembled GLBs, animated .blend scenes, the anchor STLs and the rebuilt
vane's STEP, scene.json with every component's grade), the stills bundle (labeled exploded stills, still-quality
in-place frames, evidence panels), the per-frame visibility CSVs, and the videos with their captions and chapters.

    python bundle.py           # reads $DAL637_OUT and $DAL637_BUNDLE, writes into $DAL637_OUT/release
"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.environ.get("DAL637_OUT", "/tmp/dal637/out")
BUNDLE = os.environ.get("DAL637_BUNDLE", "/tmp/dal637/bundle")
FIELD = os.environ.get("FIELD_MESHES", "/tmp/fieldmeshes/x")
VANE_DIR = os.path.join(HERE, "..", "vane", "psm-gtop7-abd900-am-row1-vane")
REL = os.path.join(OUT, "release")
ORDER = ["e1_burner", "e2_vane", "i1_cage", "i3_plate", "n1_nozzle", "n2_capsule"]
ANCHOR = {   # the anchor meshes: the field threads' releases (MIT) and this thread's vane rebuild
    "E1-h2-burner": [f"{FIELD}/energy/stuttgart-am-micro-injector-porous-pilot/stuttgart-am-micro-injector-porous-pilot.stl"],
    "E2-cooled-vane": [os.path.join(VANE_DIR, "psm-gtop7-abd900-am-row1-vane.stl"),
                       os.path.join(VANE_DIR, "psm-gtop7-abd900-am-row1-vane.step")],
    "I1-interbody-cage": [f"{FIELD}/medical-implants/stryker-tritanium-pl-cage/stryker-tritanium-pl-cage.stl"],
    "I3-patient-specific": [f"{FIELD}/medical-implants/kls-martin-ips-implants-mandibular-reconstruction/"
                            "kls-martin-ips-implants-mandibular-reconstruction.stl"],
    "N1-debris-filter": [f"{FIELD}/nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley/"
                         "westinghouse-am-bottom-nozzle-ambn-farley.stl"],
    "N2-irradiation-capsule": [f"{FIELD}/nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/"
                               "ornl-lpbf-316h-hfir-rabbit-irradiation-capsule.stl"],
}

README = """Mesh bundle for vertical-cloud-lab/digital-alloy-lab issue 637 (thread 2 of DAL issue 569)

<ID>-assembled.glb   the assembled scene, uncut, one node per component; each node's extras give the component's
                     label, role (anchor, occluder, context) and fidelity grade (A maker's CAD, B dimensioned or
                     stated, C scaled from photos or figures, D envelope or plausible)
<ID>-assembly.blend  the animated assembly shot (Blender 4.5; ghost and highlight are per-object properties)
<ID>-tests.blend     the animated test sequence, in thread 3's order (issue 638)
<ID>-scene.json      the component list with grades and triangle count
anchors/             the anchor meshes: the field threads' reconstructions (digital-alloy-lab PRs 589, 600 and 618,
                     MIT) and this thread's grade C rebuild of the E2 vane (STL and STEP)

Anatomy (I1 and I3 scenes): BodyParts3D 4.0, (c) The Database Center for Life Science, licensed under CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/), a reference adult body, not a patient; meshes scaled from mm,
smoothed with one subdivision level, cut and placed by this thread. The resections, the fibula flap and the hardware
are drawn by this thread (grade D). Everything else is rebuilt from public dimensions in assemblies/cross-field/scripts/ on the
issue-637 branch. These are reconstructions, not the makers' CAD.
"""


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    shutil.rmtree(REL, ignore_errors=True)
    os.makedirs(REL)
    mz = os.path.join(REL, "cross-field-mesh-bundle.zip")
    with zipfile.ZipFile(mz, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", README)
        for p in ORDER:
            pid = json.load(open(os.path.join(OUT, p, "exploded", "scene.json")))["part"]
            for f in [os.path.join(BUNDLE, f"{pid}-assembled.glb"), os.path.join(BUNDLE, f"{pid}-assembly.blend"),
                      os.path.join(BUNDLE, f"{pid}-tests.blend")]:
                if os.path.exists(f):
                    z.write(f, os.path.basename(f))
            z.write(os.path.join(OUT, p, "exploded", "scene.json"), f"{pid}-scene.json")
            for f in ANCHOR[pid]:
                z.write(f, f"anchors/{os.path.basename(f)}")
    sz = os.path.join(REL, "cross-field-stills.zip")
    with zipfile.ZipFile(sz, "w", zipfile.ZIP_STORED) as z:
        for f in sorted(glob.glob(os.path.join(OUT, "stills", "*.png")) + glob.glob(os.path.join(OUT, "stills", "*-evidence.jpg"))):
            z.write(f, os.path.basename(f))
        for p in ORDER:
            pid = json.load(open(os.path.join(OUT, p, "exploded", "scene.json")))["part"]
            hero = os.path.join(OUT, p, "inplace", "f0120.png")
            if os.path.exists(hero):
                z.write(hero, f"{pid}-in-place.png")
    vz = os.path.join(REL, "cross-field-visibility-per-frame.zip")
    with zipfile.ZipFile(vz, "w", zipfile.ZIP_DEFLATED) as z:
        for p in ORDER:
            pid = json.load(open(os.path.join(OUT, p, "exploded", "scene.json")))["part"]
            for shot in ("assembly", "inplace", "tests"):
                f = os.path.join(OUT, p, shot, "visibility.csv")
                if os.path.exists(f):
                    z.write(f, f"{pid}-{shot}-visibility.csv")
            tl = os.path.join(OUT, p, "tests", "timeline.json")
            if os.path.exists(tl):
                z.write(tl, f"{pid}-tests-timeline.json")
    for f in sorted(glob.glob(os.path.join(OUT, "video", "*.mp4")) + glob.glob(os.path.join(OUT, "video", "*.srt"))
                    + glob.glob(os.path.join(OUT, "video", "*.chapters.txt"))):
        shutil.copy(f, REL)
    wav = os.path.join(OUT, "compose", "full", "narration.wav")     # the full cut's voice track
    if os.path.exists(wav):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "96k",
                        os.path.join(REL, "cross-field-narration.m4a")], check=True)
    with open(os.path.join(REL, "SHA256SUMS"), "w") as fh:
        for f in sorted(os.listdir(REL)):
            if f != "SHA256SUMS":
                fh.write(f"{sha(os.path.join(REL, f))}  {f}\n")
    for f in sorted(os.listdir(REL)):
        print(f"{os.path.getsize(os.path.join(REL, f)) / 1e6:8.1f} MB  {f}")


if __name__ == "__main__":
    main()
