"""Pack the release assets: the mesh bundle (assembled GLBs, animated .blend scenes, the anchor STLs, scene.json with
every component's grade), the stills bundle (labeled exploded stills, full-quality in-place frames, evidence panels),
the per-frame visibility CSVs, and the videos with their captions and chapters.

    python bundle.py           # reads $DAL571_OUT and $DAL571_BUNDLE, writes zips into $DAL571_OUT/release
"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("DAL571_OUT", "/tmp/dal571/out")
BUNDLE = os.environ.get("DAL571_BUNDLE", "/tmp/dal571/bundle")
AERO = os.environ.get("AERO_PARTS", "/tmp/aero")
REL = os.path.join(OUT, "release")
ORDER = ["p1_injector", "p2_tank", "p3_fuelnozzle", "p4_pylonbracket", "p5_kickbracket", "p6_horn"]
STL = {
    "P1-injector": "nasa-1-2k-shear-coax-injector-pc020/nasa-1-2k-shear-coax-injector-pc020.stl",
    "P2-tank": "sdl-velo3d-half-espa-titanium-propellant-tank/sdl-velo3d-half-espa-titanium-propellant-tank.stl",
    "P3-fuelnozzle": "ge-leap-fuel-nozzle-tip/ge-leap-fuel-nozzle-tip.stl",
    "P4-pylonbracket": "a350-xwb-pylon-bracket-arconic/a350-xwb-pylon-bracket-arconic.stl",
    "P5-kickbracket": "f22-cockpit-kick-panel-bracket/f22-cockpit-kick-panel-bracket.stl",
    "P6-horn": "polarcube-corrugated-feed-horn-118ghz/polarcube-corrugated-feed-horn-118ghz.stl",
}

README = """Mesh bundle for vertical-cloud-lab/digital-alloy-lab issue 571 (thread 2 of DAL issue 568)

<ID>-assembled.glb   the assembled scene, uncut, one node per component; each node's extras give the component's
                     label, role (anchor, occluder, context) and fidelity grade (A maker's CAD, B dimensioned or
                     stated, C scaled from photos, D envelope or plausible)
<ID>-assembly.blend  the animated assembly shot (Blender 4.5; ghost and highlight are per-object properties)
<ID>-tests.blend     the animated test sequence
<ID>-scene.json      the component list with grades and triangle count
anchors/             the anchor meshes, from vertical-cloud-lab/aerospace-am-reference-parts at 561a5fa (MIT)

Everything but the anchors is rebuilt from public dimensions in assemblies/scripts/ on the issue-571 branch. These
are reconstructions, not the makers' CAD.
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
    mz = os.path.join(REL, "assemblies-571-mesh-bundle.zip")
    with zipfile.ZipFile(mz, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", README)
        for p in ORDER:
            pid = json.load(open(os.path.join(OUT, p, "exploded", "scene.json")))["part"]
            for f in [os.path.join(BUNDLE, f"{pid}-assembled.glb"), os.path.join(BUNDLE, f"{pid}-assembly.blend"),
                      os.path.join(BUNDLE, f"{pid}-tests.blend")]:
                if os.path.exists(f):
                    z.write(f, os.path.basename(f))
            z.write(os.path.join(OUT, p, "exploded", "scene.json"), f"{pid}-scene.json")
            z.write(os.path.join(AERO, STL[pid]), f"anchors/{os.path.basename(STL[pid])}")
        lic = subprocess.run(["git", "-C", AERO, "show", "HEAD:LICENSE"], capture_output=True, text=True).stdout
        z.writestr("anchors/LICENSE-aerospace-am-reference-parts", lic)
    sz = os.path.join(REL, "assemblies-571-stills.zip")
    with zipfile.ZipFile(sz, "w", zipfile.ZIP_STORED) as z:
        for f in sorted(glob.glob(os.path.join(OUT, "stills", "*.png")) + glob.glob(os.path.join(OUT, "stills", "*-evidence.jpg"))):
            z.write(f, os.path.basename(f))
        for p in ORDER:
            pid = json.load(open(os.path.join(OUT, p, "exploded", "scene.json")))["part"]
            hero = os.path.join(OUT, p, "hero", "f0120.png")
            if os.path.exists(hero):
                z.write(hero, f"{pid}-in-place.png")
    vz = os.path.join(REL, "assemblies-571-visibility-per-frame.zip")
    with zipfile.ZipFile(vz, "w", zipfile.ZIP_DEFLATED) as z:
        for p in ORDER:
            pid = json.load(open(os.path.join(OUT, p, "exploded", "scene.json")))["part"]
            for shot in ("assembly", "tests"):
                f = os.path.join(OUT, p, shot, "visibility.csv")
                if os.path.exists(f):
                    z.write(f, f"{pid}-{shot}-visibility.csv")
            tl = os.path.join(OUT, p, "tests", "timeline.json")
            if os.path.exists(tl):
                z.write(tl, f"{pid}-tests-timeline.json")
    for f in sorted(glob.glob(os.path.join(OUT, "video", "*.mp4")) + glob.glob(os.path.join(OUT, "video", "*.srt"))
                    + glob.glob(os.path.join(OUT, "video", "*.chapters.txt"))):
        shutil.copy(f, REL)
    with open(os.path.join(REL, "SHA256SUMS"), "w") as fh:
        for f in sorted(os.listdir(REL)):
            if f != "SHA256SUMS":
                fh.write(f"{sha(os.path.join(REL, f))}  {f}\n")
    for f in sorted(os.listdir(REL)):
        print(f"{os.path.getsize(os.path.join(REL, f)) / 1e6:8.1f} MB  {f}")


if __name__ == "__main__":
    main()
