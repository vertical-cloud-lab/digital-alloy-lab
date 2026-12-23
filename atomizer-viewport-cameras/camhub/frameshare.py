"""Share a camera's newest frame with other programs on the same machine, through shared memory.

One program owns the camera and publishes frames; any number of others read the newest one whenever they like,
without stopping or slowing the camera. Nothing here is specific to a camera, a lab or a project.

Reading (any program, any user, numpy only; OpenCV makes BGR conversion and saving faster):

    from frameshare import Reader
    cam = Reader("hq")                    # the feed's name, from the camera program's settings
    frame = cam.read()                    # newest full-size frame, H x W x 3 uint8 in B, G, R order
    gray = cam.read(fmt="gray")           # the Y plane: grayscale with no conversion at all
    meta = cam.meta                       # seq, wall-clock time (time_ns), size of the frame just read
    cam.still("/tmp/still.jpg")           # save the newest frame (JPEG, PNG, ... by extension)

    python3 frameshare.py hq still.jpg    # the same from a shell

Publishing (the camera program):

    pub = Publisher("hq", width, height)
    pub.wanted()                          # True if a reader asked since the last publish: copy only then
    pub.publish_i420(y, u, v)             # three planes, any row stride

How it works. /run/camhub/<name>.frames (world-readable) holds a 4 KiB header and three slots, each one whole
frame in packed I420 (YUV 4:2:0, Y then U then V, no row padding). The publisher writes a frame into a slot that
nobody is reading and that doesn't hold the newest frame, then stamps the slot with a sequence number. Every slot
is guarded by an open-file-description lock on its byte range: the publisher takes it without waiting and skips a
frame rather than wait, so a stuck reader can never hold the camera up; a reader holds it only while it copies,
and the kernel drops it if the reader dies. /run/camhub/<name>.want (world-writable, 8 bytes) is where readers
leave the time they asked for a frame, so the publisher copies frames only while someone reads them. read() waits
for a frame newer than the request (at most one camera frame, 33 ms at 30 fps).
"""
import fcntl
import mmap
import os
import struct
import sys
import time

import numpy as np

DIR = os.environ.get("FRAMESHARE_DIR", "/run/camhub")
MAGIC = b"FRMSHR01"
HEADER = 4096
NSLOTS = 3
# magic, width, height, nslots, slot_bytes, frame_bytes, writer pid, format
HEAD_FMT = "<8sIIIQQI8s"
SLOT_FMT = "<QQQ"  # seq, wall-clock time_ns, CLOCK_MONOTONIC ns
SLOT_TABLE = 256
F_OFD_SETLK = getattr(fcntl, "F_OFD_SETLK", 37)
F_OFD_SETLKW = getattr(fcntl, "F_OFD_SETLKW", 38)


def _lock(fd, start, length, kind, wait):
    # struct flock on 64-bit Linux: short l_type, short l_whence, off_t l_start, off_t l_len, pid_t l_pid (0 for OFD)
    arg = struct.pack("hhqqi4x", kind, os.SEEK_SET, start, length, 0)
    try:
        fcntl.fcntl(fd, F_OFD_SETLKW if wait else F_OFD_SETLK, arg)
        return True
    except (BlockingIOError, PermissionError):
        return False


def _unlock(fd, start, length):
    fcntl.fcntl(fd, F_OFD_SETLK, struct.pack("hhqqi4x", fcntl.F_UNLCK, os.SEEK_SET, start, length, 0))


def frame_bytes(width, height):
    return width * height * 3 // 2


class Publisher:
    def __init__(self, name, width, height, directory=DIR):
        if width % 2 or height % 2:
            raise ValueError("I420 needs an even width and height")
        os.makedirs(directory, exist_ok=True)
        self.name, self.width, self.height = name, width, height
        self.size = frame_bytes(width, height)
        self.slot_bytes = -(-self.size // 4096) * 4096
        path = os.path.join(directory, f"{name}.frames")
        tmp = path + f".{os.getpid()}.tmp"
        fd = os.open(tmp, os.O_RDWR | os.O_CREAT | os.O_TRUNC, 0o644)
        os.fchmod(fd, 0o644)  # whatever the umask
        os.ftruncate(fd, HEADER + NSLOTS * self.slot_bytes)
        self.fd = fd
        self.mm = mmap.mmap(fd, HEADER + NSLOTS * self.slot_bytes)
        struct.pack_into(HEAD_FMT, self.mm, 0, MAGIC, width, height, NSLOTS, self.slot_bytes, self.size,
                         os.getpid(), b"I420")
        os.replace(tmp, path)  # readers never see a half-made file
        want = os.path.join(directory, f"{name}.want")
        wfd = os.open(want, os.O_RDWR | os.O_CREAT, 0o666)
        try:
            os.fchmod(wfd, 0o666)
        except PermissionError:
            pass  # someone else's file from an earlier run: still writable by all
        if os.fstat(wfd).st_size < 8:
            os.pwrite(wfd, bytes(8), 0)
        self.want_fd = wfd
        self.seq, self.last_slot, self.last_publish_ns = 0, NSLOTS - 1, 0
        self.published = self.skipped = 0
        self.planes = [np.ndarray((h, w), np.uint8, self.mm, HEADER + s * self.slot_bytes + off)
                       for s in range(NSLOTS)
                       for off, (h, w) in [(0, (height, width)),
                                           (width * height, (height // 2, width // 2)),
                                           (width * height * 5 // 4, (height // 2, width // 2))]]

    def wanted(self, always=False):
        """True if a reader has asked for a frame since the last one was published."""
        if always:
            return True
        want_ns = struct.unpack("<Q", os.pread(self.want_fd, 8, 0))[0]
        return want_ns >= self.last_publish_ns

    def publish_i420(self, y, u, v):
        """Copy one frame (three planes, each h x w, any stride) into a free slot. False if every slot was busy."""
        for k in range(1, NSLOTS):
            s = (self.last_slot + k) % NSLOTS
            start = HEADER + s * self.slot_bytes
            if not _lock(self.fd, start, self.slot_bytes, fcntl.F_WRLCK, wait=False):
                continue
            try:
                for plane, src in zip(self.planes[3 * s:3 * s + 3], (y, u, v)):
                    np.copyto(plane, src)
                self.seq += 1
                now = time.monotonic_ns()
                struct.pack_into(SLOT_FMT, self.mm, SLOT_TABLE + 24 * s, self.seq, time.time_ns(), now)
            finally:
                _unlock(self.fd, start, self.slot_bytes)
            self.last_slot, self.last_publish_ns = s, now
            self.published += 1
            return True
        self.skipped += 1
        return False

    def close(self):
        self.planes = None  # views into the mapping must go before it can close
        self.mm.close()
        os.close(self.fd)
        os.close(self.want_fd)


class Reader:
    """Reads the newest frame of a feed that a Publisher (the camera program) shares."""

    def __init__(self, name, directory=DIR):
        self.name, self.directory = name, directory
        self.path = os.path.join(directory, f"{name}.frames")
        self.fd = self.mm = None
        self.meta = {}
        self.want_fd = None

    def _open(self):
        """(Re)open the feed's file: the camera program makes a new one each time it starts."""
        st = os.stat(self.path)
        if self.mm is not None and (st.st_ino, st.st_dev) == self.inode:
            return
        self.close()
        fd = os.open(self.path, os.O_RDONLY)
        try:
            size = os.fstat(fd).st_size
            mm = mmap.mmap(fd, size, prot=mmap.PROT_READ)
        except Exception:
            os.close(fd)
            raise
        magic, w, h, nslots, slot_bytes, size, pid, fmt = struct.unpack_from(HEAD_FMT, mm, 0)
        if magic != MAGIC:
            mm.close()
            os.close(fd)
            raise RuntimeError(f"{self.path} is not a frameshare feed")
        self.fd, self.mm, self.inode = fd, mm, (st.st_ino, st.st_dev)
        self.width, self.height, self.nslots, self.slot_bytes, self.size = w, h, nslots, slot_bytes, size
        self.want_fd = os.open(os.path.join(self.directory, f"{self.name}.want"), os.O_WRONLY)

    def _slots(self):
        return [struct.unpack_from(SLOT_FMT, self.mm, SLOT_TABLE + 24 * s) for s in range(self.nslots)]

    def read_i420(self, timeout=2.0, fresh=True):
        """The newest frame as packed I420 bytes ((h * 3 / 2) x w uint8), and its metadata in self.meta.

        fresh: wait for a frame taken after this call (at most one camera frame). Otherwise return the newest one
        already shared, which may be old if nobody has been reading."""
        deadline = time.monotonic() + timeout
        while True:
            try:
                self._open()
                break
            except (FileNotFoundError, ValueError):
                if time.monotonic() > deadline:
                    raise TimeoutError(f"no feed {self.path}: is the camera program running?")
                time.sleep(0.1)
        asked = time.monotonic_ns()
        os.pwrite(self.want_fd, struct.pack("<Q", asked), 0)
        while True:
            slots = self._slots()
            s = max(range(self.nslots), key=lambda i: slots[i][0])
            if slots[s][0] and (not fresh or slots[s][2] >= asked):
                start = HEADER + s * self.slot_bytes
                if _lock(self.fd, start, self.slot_bytes, fcntl.F_RDLCK, wait=False):  # never wait on a stuck writer
                    try:
                        seq, t_ns, mono = struct.unpack_from(SLOT_FMT, self.mm, SLOT_TABLE + 24 * s)
                        data = np.frombuffer(self.mm, np.uint8, self.size, start).copy()
                    finally:
                        _unlock(self.fd, start, self.slot_bytes)
                    if seq:
                        self.meta = {"seq": seq, "time_ns": t_ns, "width": self.width, "height": self.height,
                                     "age_s": (time.monotonic_ns() - mono) / 1e9}
                        return data.reshape(self.height * 3 // 2, self.width)
            if time.monotonic() > deadline:
                raise TimeoutError(f"no new frame from {self.name} in {timeout} s")
            time.sleep(0.002)
            if time.monotonic_ns() - asked > 500_000_000:  # keep asking, in case the camera program restarted
                os.pwrite(self.want_fd, struct.pack("<Q", time.monotonic_ns()), 0)
                try:
                    self._open()
                except (FileNotFoundError, ValueError):
                    pass

    def read(self, fmt="bgr", timeout=2.0, fresh=True):
        """The newest frame: fmt "bgr" (H x W x 3, OpenCV's order), "rgb", "gray" (H x W) or "i420"."""
        yuv = self.read_i420(timeout, fresh)
        if fmt == "i420":
            return yuv
        if fmt == "gray":
            return yuv[:self.height]
        if fmt not in ("bgr", "rgb"):
            raise ValueError(f"fmt {fmt!r}: use bgr, rgb, gray or i420")
        try:
            import cv2
            return cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420 if fmt == "bgr" else cv2.COLOR_YUV2RGB_I420)
        except ImportError:
            return i420_to_rgb(yuv, self.width, self.height, bgr=fmt == "bgr")

    def still(self, path, quality=92):
        """Save the newest frame to path (the format from its extension). Returns the frame's metadata."""
        frame = self.read("bgr")
        try:
            import cv2
            if not cv2.imwrite(path, frame, [cv2.IMWRITE_JPEG_QUALITY, quality]):
                raise RuntimeError(f"couldn't write {path}")
        except ImportError:
            from PIL import Image
            Image.fromarray(frame[:, :, ::-1]).save(path, quality=quality)
        return dict(self.meta)

    def close(self):
        if self.mm is not None:
            self.mm.close()
        for fd in (self.fd, self.want_fd):
            if fd is not None:
                os.close(fd)
        self.fd = self.mm = self.want_fd = None


def i420_to_rgb(yuv, width, height, bgr=False):
    """I420 to RGB (BT.601 full range, as picamera2 delivers) with numpy only: slow, for when OpenCV is missing."""
    y = yuv[:height].astype(np.float32)
    u = yuv[height:height + height // 4].reshape(height // 2, width // 2).astype(np.float32) - 128
    v = yuv[height + height // 4:].reshape(height // 2, width // 2).astype(np.float32) - 128
    u, v = u.repeat(2, 0).repeat(2, 1), v.repeat(2, 0).repeat(2, 1)
    rgb = np.stack([y + 1.402 * v, y - 0.344136 * u - 0.714136 * v, y + 1.772 * u], axis=-1)
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    return rgb[:, :, ::-1].copy() if bgr else rgb


def feeds(directory=DIR):
    """The names of the feeds shared on this machine."""
    try:
        return sorted(f[:-7] for f in os.listdir(directory) if f.endswith(".frames"))
    except FileNotFoundError:
        return []


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"usage: {sys.argv[0]} FEED OUT.jpg   (feeds here: {', '.join(feeds()) or 'none'})")
        sys.exit(2)
    meta = Reader(sys.argv[1]).still(sys.argv[2])
    print(f"saved {sys.argv[2]}: {meta['width']}x{meta['height']}, frame {meta['seq']}, "
          f"{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(meta['time_ns'] / 1e9))}")
