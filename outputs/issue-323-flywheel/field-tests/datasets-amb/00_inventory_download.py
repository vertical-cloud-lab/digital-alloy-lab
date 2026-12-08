"""Inventory and download the LUT "High-Speed Machinery" AMB collection on Harvard Dataverse.

Collection: https://dataverse.harvard.edu/dataverse/luthstdata (alias luthstdata), mirrored in part on
Mendeley Data, doi:10.17632/6pyh35bjmx.1. Paper: Rayhan et al. 2025, IEEE Access 13, 116491-116507,
doi:10.1109/ACCESS.2025.3586026.

Usage:  python -I 00_inventory_download.py <download dir, e.g. /tmp/data/amb> <out dir (this folder)>

Walks the collection with the public Dataverse API (no key), writes inventory.csv (one row per file, plus
one row per empty sub-collection) to <out dir>, and downloads every file (the whole collection is
about 26 MB) to <download dir>/files/<dataset>/, checking the MD5 Dataverse lists. Tabular files that
Dataverse ingested (.tab) are fetched in their original upload format (?format=original) as well.
Nothing downloaded is executed.
"""
import csv
import hashlib
import json
import os
import sys
import urllib.request

API = "https://dataverse.harvard.edu/api"
UA = {"User-Agent": "Mozilla/5.0 (research data download)"}
ROOT = "luthstdata"


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def fetch(url, path):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def field(v, name):
    for f in v["metadataBlocks"]["citation"]["fields"]:
        if f["typeName"] == name:
            return f["value"]
    return None


def main(dl_dir, out_dir):
    os.makedirs(os.path.join(dl_dir, "meta"), exist_ok=True)
    rows = []
    top = get_json(f"{API}/dataverses/{ROOT}/contents")["data"]
    for sub in top:
        assert sub["type"] == "dataverse", sub
        sub_info = get_json(f"{API}/dataverses/{sub['id']}")["data"]
        items = get_json(f"{API}/dataverses/{sub['id']}/contents")["data"]
        if not items:
            rows.append(dict(sub_collection=sub["title"], sub_alias=sub_info.get("alias"),
                             dataset_doi="", dataset_title="(empty sub-collection)",
                             notes=(sub_info.get("description") or "").strip()))
        for it in items:
            if it["type"] != "dataset":
                continue
            doi = f"doi:{it['authority']}/{it['identifier']}"
            d = get_json(f"{API}/datasets/:persistentId/?persistentId={doi}")["data"]
            with open(os.path.join(dl_dir, "meta", it["identifier"].split("/")[-1] + ".json"), "w") as f:
                json.dump(d, f, indent=1)
            v = d["latestVersion"]
            desc = " ".join(x["dsDescriptionValue"]["value"] for x in (field(v, "dsDescription") or []))
            lic = (v.get("license") or {}).get("name", v.get("termsOfUse") or "")
            for fm in v["files"]:
                df = fm["dataFile"]
                ddir = os.path.join(dl_dir, "files", it["identifier"].split("/")[-1])
                os.makedirs(ddir, exist_ok=True)
                url = f"{API}/access/datafile/{df['id']}"
                local = os.path.join(ddir, df["filename"])
                fetch(url, local)
                ok = md5(local) == df["checksum"]["value"]
                note = ""
                if df.get("tabularData"):
                    # For ingested tables Dataverse lists the MD5 of the ORIGINAL upload, not of the .tab.
                    orig = os.path.join(ddir, df.get("originalFileName") or df["filename"] + ".orig")
                    fetch(url + "?format=original", orig)
                    ok = md5(orig) == df["checksum"]["value"]
                    note = (f"ingested by Dataverse; md5 is of the original upload {os.path.basename(orig)} "
                            f"({os.path.getsize(orig)} B, sha256 {sha256(orig)}), which was also fetched")
                rows.append(dict(
                    sub_collection=sub["title"], sub_alias=sub_info.get("alias"),
                    dataset_doi=doi, dataset_title=field(v, "title"),
                    dataset_version=f"{v.get('versionNumber')}.{v.get('versionMinorNumber')}",
                    release_time=v.get("releaseTime"), licence=lic, dataset_description=desc.strip(),
                    file_id=df["id"], filename=df["filename"], content_type=df.get("contentType"),
                    size_bytes=df.get("filesize"), md5=df["checksum"]["value"], md5_ok=ok,
                    sha256=sha256(local), restricted=fm.get("restricted"),
                    file_description=(fm.get("description") or df.get("description") or "").strip(),
                    download_url=url, notes=note))
                print(f"{doi}  {df['filename']:45s} {df.get('filesize'):>10}  md5 ok={ok}", flush=True)
    cols = ["sub_collection", "sub_alias", "dataset_doi", "dataset_title", "dataset_version", "release_time",
            "licence", "dataset_description", "file_id", "filename", "content_type", "size_bytes", "md5",
            "md5_ok", "sha256", "restricted", "file_description", "download_url", "notes"]
    with open(os.path.join(out_dir, "inventory.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    tot = sum(int(r.get("size_bytes") or 0) for r in rows)
    print(f"{len([r for r in rows if r.get('filename')])} files, {tot} bytes in total")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
