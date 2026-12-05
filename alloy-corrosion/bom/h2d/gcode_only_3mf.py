#!/usr/bin/env python3
"""Write a G-code-only copy of a sliced .gcode.3mf, for Bambu Studio to send to a printer as it is.

    python gcode_only_3mf.py h2d-corrosion-all.gcode.3mf /tmp/send/h2d-corrosion-all.gcode.3mf

Why: the .gcode.3mf that make_h2d_plate.py writes holds the meshes as well as the plate's G-code. Bambu
Studio opens such a file as a project, and once it changes the printer settings (on 2026-12-01 it asked
which nozzle to use, because the H2D had a 0.4 mm and a 0.6 mm nozzle in) it wants to slice the plate
again, with its own settings instead of the script's. A .gcode.3mf with no meshes is what Studio itself
uploads to a printer (SaveStrategy::SkipModel). Studio opens one in its preview-only mode, and *Print
plate* then sends that very file (Plater::priv using_exported_file), so the printer runs the script's
G-code byte for byte.

The copy keeps every entry except the meshes (3D/Objects/, 3D/_rels/) and Metadata/cut_information.xml.
3D/3dmodel.model keeps its metadata with empty <resources> and <build>, and Metadata/model_settings.config
keeps each plate's own metadata (name, filament map, G-code file) without its objects and instances.
Metadata/plate_1.gcode and its .md5 are copied unchanged.
"""
import re
import sys
import zipfile

SKIP = re.compile(r"^(3D/Objects/|3D/_rels/|Metadata/cut_information\.xml$)")


def main(src: str, dst: str) -> None:
    zin = zipfile.ZipFile(src)
    with zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED, allowZip64=True) as zout:
        for info in zin.infolist():
            name = info.filename
            if SKIP.match(name):
                continue
            data = zin.read(name)
            if name == "3D/3dmodel.model":
                s = data.decode()
                s = re.sub(r"<resources>.*?</resources>", "<resources>\n </resources>", s, flags=re.S)
                s = re.sub(r"<build>.*?</build>", "<build/>", s, flags=re.S)
                s = re.sub(r"<build\s[^>]*>.*?</build>", "<build/>", s, flags=re.S)
                data = s.encode()
            elif name == "Metadata/model_settings.config":
                s = data.decode()
                s = re.sub(r"\s*<object id=\"\d+\">.*?</object>", "", s, flags=re.S)
                s = re.sub(r"\s*<model_instance>.*?</model_instance>", "", s, flags=re.S)
                s = re.sub(r"\s*<assemble>.*?</assemble>", "", s, flags=re.S)
                data = s.encode()
            zout.writestr(info, data)
    print("wrote", dst)


if __name__ == "__main__":
    main(*sys.argv[1:3])
