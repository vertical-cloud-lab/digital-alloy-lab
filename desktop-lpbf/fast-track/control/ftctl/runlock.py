"""An OS lock on <log dir>/<name>.lock for the life of a supervisor run (issue 490).

The kernel drops the lock when the process ends for any reason: a crash, a kill, or a power cut that takes the PC
down. So `python -m ftctl resume` can tell a supervisor that is still running, and reads its request file, from a
state file left behind by one that died: "running" or "held" with nobody holding the lock is a build to take up again
from its state file. fcntl.flock on Linux and macOS, msvcrt.locking on Windows (the machine's PC, for the RTC DLL).
A lock file on a network share may not lock: keep the log directory on a local file system that keeps its writes
(under the $35,000 cap, a partition of the Pi's SD card that its read-only root leaves writable; a timer copies the
folder to the cloud, which is never the live folder: control/recovery.md §3.1 and §7.3).

write_durably() writes the state and request files so that a power cut leaves the old file or the new one, never a
torn or empty one."""
from __future__ import annotations

import os
import pathlib

try:
    import fcntl
except ImportError:                                     # Windows
    fcntl = None
    import msvcrt


class RunLock:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self._fh = None

    @property
    def held(self) -> bool:
        return self._fh is not None

    def acquire(self) -> bool:
        """True once this process holds the lock; False if another process (or another RunLock here) holds it."""
        if self._fh is not None:
            return True
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fh = open(self.path, "a+")
        try:
            if fcntl is not None:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            else:
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            fh.close()
            return False
        try:
            fh.seek(0)
            fh.truncate()
            fh.write(f"{os.getpid()}\n")
            fh.flush()
        except OSError:
            pass
        self._fh = fh
        return True

    def release(self) -> None:
        if self._fh is None:
            return
        try:
            if fcntl is not None:
                fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
            else:
                self._fh.seek(0)
                msvcrt.locking(self._fh.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        finally:
            self._fh.close()
            self._fh = None


def held_elsewhere(path) -> bool:
    """True while another process holds the lock at path: its supervisor is running."""
    lk = RunLock(path)
    if lk.acquire():
        lk.release()
        return False
    return True


def write_durably(path, text: str) -> None:
    """Write text to path through a temporary file beside it: flushed and fsync'd, renamed over path, then the folder
    fsync'd (POSIX), so the rename itself survives a power cut. On Windows the rename alone is atomic."""
    path = pathlib.Path(path)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    if os.name == "posix":
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
