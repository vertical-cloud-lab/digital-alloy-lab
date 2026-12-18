"""Issue 490: the build data sit on a partition of the Pi's card and a timer copies them to the cloud (recovery.md
§3.1 and §7.3). These check that the upload's rclone patterns match the names ftctl really writes: everything goes up
except the run lock, a held build's request file and write_durably's temporary files. They also check that the
recovery doc's paths agree with each other."""
import fnmatch
import os
import pathlib
import re

import pytest

from ftctl import runlock

DOC = (pathlib.Path(__file__).resolve().parents[1] / "recovery.md").read_text()


def unit(name):
    m = re.search(r"```ini\n# /etc/systemd/system/" + re.escape(name) + r"\n(.*?)```", DOC, re.S)
    assert m, f"recovery.md has no {name}"
    return m.group(1)


SERVICE = unit("ft1-upload.service")
EXEC = re.search(r"^ExecStart=(.*)$", SERVICE, re.M).group(1)
EXCLUDES = re.findall(r'--exclude "([^"]+)"', EXEC)


def uploaded(name):
    """rclone's --exclude "*.x" in a flat folder: the pattern matches the file's name ('*' stops at '/')."""
    return not any(fnmatch.fnmatchcase(name, p) for p in EXCLUDES)


def test_everything_a_build_writes_goes_up_but_its_lock_request_and_temporary_files(rig, monkeypatch):
    r = rig()
    replaced = []
    real = os.replace
    monkeypatch.setattr(runlock.os, "replace", lambda a, b: (replaced.append(pathlib.Path(a).name), real(a, b)))
    r.run(3)
    files = sorted(p.name for p in pathlib.Path(r.log.dir).iterdir())
    assert {f"{r.log.name}-events.jsonl", f"{r.log.name}-state.json", f"{r.log.name}-summary.json",
            f"{r.log.name}.h5", r.sup.lock_path.name} <= set(files)
    assert [f for f in files if not uploaded(f)] == [r.sup.lock_path.name]
    assert replaced and not any(uploaded(t) for t in replaced)          # the state file's temporary copies
    assert not uploaded(r.sup.request_path.name)                        # written by `ftctl resume` in a hold


def test_the_upload_reads_the_folder_that_builds_and_resumes_write():
    src = EXEC.split()[2]
    assert EXEC.split()[:2] == ["/usr/bin/rclone", "copy"]              # copy: nothing is deleted anywhere
    assert src == "/srv/ft1/builds"
    assert f"python -m ftctl resume --out {src} " in DOC                # §6's take-up
    assert f"--out {src}`" in DOC                                       # §3.1's rule for every build


@pytest.mark.parametrize("needle", [
    "Environment=RCLONE_CONFIG=/srv/ft1/rclone.conf",                   # rclone's tokens on the data partition
    "ExecStartPost=/usr/bin/touch /srv/ft1/last-upload",                # the start-of-day check's time stamp
    "RequiresMountsFor=/srv/ft1",
])
def test_the_service_keeps_its_state_on_the_data_partition(needle):
    assert needle in SERVICE


def test_the_doc_sets_up_the_same_paths_it_checks():
    assert "export RCLONE_CONFIG=/srv/ft1/rclone.conf" in DOC
    assert "ls -l /srv/ft1/last-upload" in DOC
    assert "sudo mkfs.ext4 -L ft1data ${CARD}3" in DOC
    assert "echo 'LABEL=ft1data /srv/ft1 ext4 " in DOC
    # the data partition's start is given: sfdisk's default start is the first free gap, before the boot partition
    assert 'echo "start=$((P2END + 1)), type=83" | sudo sfdisk -a $CARD' in DOC
    assert "OnUnitInactiveSec=5min" in unit("ft1-upload.timer")         # one run at a time
