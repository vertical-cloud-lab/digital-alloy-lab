"""PicoScope 4824A acquisition, one layer at a time (issue 490; every-step video chapter 7; control/README.md §1.4).

Channels (Config.recorder.channels; io-list P-07 to P-09, R-02, R-03, R-05, L-06): A the coaxial photodiode, B the
acoustic emission sensor through its decoupler, C LASERON, D the layer marker (the RTC5's DIGITAL OUT1), E the
laser's analog power monitor, F the RTC5's BUSY. All on one sample clock.

How a layer is taken (Supervisor: arm() before the list starts, stop() after it ends):
- arm(): ps4000aRunStreaming at Config.recorder.sample_us, no trigger and no auto-stop, and a thread that calls
  ps4000aGetStreamingLatestValues in a loop; its callback copies each new block out of the driver's buffers and
  appends it to the layer's datasets in <name>-scope.h5 (chunked int16, the raw ADC counts, LZF-compressed);
- stop(): ps4000aStop, the thread joined, the layer's group closed with its attributes: the supervisor's time at
  arm (t0), the sample interval, the ranges and the counts-to-volts scale of each channel.
The marker's rising edge on D ties the recording to the layer's list, and LASERON's edges on C tie it to each vector
of the RTC5's own trace (§1.4), so the PC's time at arm only has to be good to a few ms.

Rates and size (estimates): 6 channels at 1 MS/s each (sample_us = 1) is 12 MB/s of raw counts, so a 3 s list is
about 36 MB before compression and a 300-layer build about 10 GB: keep it on the PC's data disk and move each build
off after it ends. The AE sensor's band runs to 400 kHz; a slower rate (sample_us 2 to 5) suits the photodiode alone.

The calls follow Pico Technology's picosdk-python-wrappers (ps4000aStreamingExample.py): ps4000aOpenUnit,
ps4000aSetChannel, ps4000aSetDataBuffer, ps4000aRunStreaming, ps4000aGetStreamingLatestValues with a
StreamingReadyType callback, ps4000aMaximumValue, ps4000aStop, ps4000aCloseUnit. `pip install picosdk` and Pico's
PicoSDK drivers on the PC. The ps module can be passed in (tests use a fake one).
"""
from __future__ import annotations

import ctypes
import threading
from typing import Dict, Optional

import numpy as np

from .interfaces import Recorder

RANGES_V = {0.01: "10MV", 0.02: "20MV", 0.05: "50MV", 0.1: "100MV", 0.2: "200MV", 0.5: "500MV", 1.0: "1V", 2.0: "2V",
            5.0: "5V", 10.0: "10V", 20.0: "20V", 50.0: "50V"}


def range_key(volts: float) -> str:
    """The 4824A's smallest input range that holds +/-volts (PS4000A_RANGE names)."""
    for v in sorted(RANGES_V):
        if v >= volts - 1e-9:
            return "PS4000A_" + RANGES_V[v]
    raise ValueError(f"{volts} V is over the 4824A's 50 V range")


class ScopeFile:
    """<name>-scope.h5: one group a layer (/layer_00012), a dataset a channel, attributes t0 (the supervisor's clock at
    the first sample), dt (s), and each channel's volts per count."""

    def __init__(self, path, rcfg, sample_s: float, source: str = "PicoScope 4824A"):
        import h5py
        self.f = h5py.File(path, "w")
        self.path = str(path)
        self.f.attrs["source"] = source
        self.f.attrs["sample_s"] = sample_s
        self.f.attrs["channels"] = ",".join(f"{c[0]}:{c[1]}" for c in rcfg.channels)
        self.ranges = {c[1]: float(c[3]) for c in rcfg.channels}
        self.sample_s = sample_s
        self.g = None

    def begin(self, layer: int, t0: float, scale: Dict[str, float]):
        name = f"layer_{layer:05d}"
        if name in self.f:                      # a layer redone after a hold keeps both takes
            k = 1
            while f"{name}_redo{k}" in self.f:
                k += 1
            name = f"{name}_redo{k}"
        self.g = self.f.create_group(name)
        self.g.attrs["layer"] = layer
        self.g.attrs["t0"] = t0
        self.g.attrs["dt"] = self.sample_s
        for ch, v in scale.items():
            self.g.create_dataset(ch, shape=(0,), maxshape=(None,), dtype="i2", chunks=(1 << 16,), compression="lzf")
            self.g[ch].attrs["volts_per_count"] = v
        return name

    def append(self, blocks: Dict[str, np.ndarray]):
        for ch, a in blocks.items():
            ds = self.g[ch]
            n = ds.shape[0]
            ds.resize((n + len(a),))
            ds[n:] = a

    def end(self) -> dict:
        g, self.g = self.g, None
        n = min((g[k].shape[0] for k in g), default=0)
        self.f.flush()
        return dict(group=g.name, samples=int(n), file=self.path)

    def write_layer(self, layer: int, t0: float, volts: Dict[str, np.ndarray]) -> dict:
        """A whole layer at once, from volts (the simulation): stored as counts of 1/32767 of each channel's range."""
        scale = {k: self.ranges.get(k, 10.0) / 32767.0 for k in volts}
        self.begin(layer, t0, scale)
        self.append({k: np.clip(np.round(v / scale[k]), -32767, 32767).astype("i2") for k, v in volts.items()})
        return self.end()

    def close(self):
        if self.f:
            self.f.close()
            self.f = None


class PicoScope4824A(Recorder):
    def __init__(self, rcfg, ps=None, functions=None, buffer_samples: int = 100_000):
        """rcfg: Config.recorder. ps: picosdk.ps4000a.ps4000a (or a fake); functions: picosdk.functions."""
        if ps is None:
            from picosdk.ps4000a import ps4000a as ps
        if functions is None:
            from picosdk import functions
        self.ps = ps
        self.fn = functions
        self.cfg = rcfg
        self.n = buffer_samples
        self.h = ctypes.c_int16()
        self.file: Optional[ScopeFile] = None
        self.bufs: Dict[str, np.ndarray] = {}
        self.scale: Dict[str, float] = {}
        self._thread = None
        self._run = threading.Event()
        self._lock = threading.Lock()
        self.overflow = 0
        self.opened = False

    def _ok(self, status):
        self.fn.assert_pico_ok(status)

    def open(self, path):
        ps = self.ps
        self._ok(ps.ps4000aOpenUnit(ctypes.byref(self.h), None))
        self.opened = True
        max_adc = ctypes.c_int16()
        self._ok(ps.ps4000aMaximumValue(self.h, ctypes.byref(max_adc)))
        for letter, name, coupling, volts in self.cfg.channels:
            ch = ps.PS4000A_CHANNEL[f"PS4000A_CHANNEL_{letter}"]
            rk = range_key(volts)
            self._ok(ps.ps4000aSetChannel(self.h, ch, 1, ps.PS4000A_COUPLING[f"PS4000A_{coupling}"],
                                          ps.PS4000A_RANGE[rk], 0.0))
            buf = np.zeros(self.n, dtype=np.int16)
            self._ok(ps.ps4000aSetDataBuffer(self.h, ch, buf.ctypes.data_as(ctypes.POINTER(ctypes.c_int16)), self.n,
                                             0, ps.PS4000A_RATIO_MODE["PS4000A_RATIO_MODE_NONE"]))
            self.bufs[name] = buf
            full = [v for v, k in RANGES_V.items() if "PS4000A_" + k == rk][0]
            self.scale[name] = full / max_adc.value
        self.file = ScopeFile(path, self.cfg, sample_s=self.cfg.sample_us * 1e-6)

    def _callback(self, handle, n, start, overflow, trigger_at, triggered, auto_stop, param):
        if overflow:
            self.overflow += 1
        if n > 0:
            self.file.append({k: b[start:start + n].copy() for k, b in self.bufs.items()})

    def _loop(self):
        ps = self.ps
        cb = ps.StreamingReadyType(self._callback)
        while self._run.is_set():
            with self._lock:
                ps.ps4000aGetStreamingLatestValues(self.h, cb, None)
            self._run.wait(0.002)
        with self._lock:                         # what the driver still holds
            ps.ps4000aGetStreamingLatestValues(self.h, cb, None)

    def arm(self, layer, t):
        ps = self.ps
        self.file.begin(layer, t, self.scale)
        interval = ctypes.c_int32(int(round(self.cfg.sample_us)))
        self._ok(ps.ps4000aRunStreaming(self.h, ctypes.byref(interval), ps.PS4000A_TIME_UNITS["PS4000A_US"], 0,
                                        int(self.cfg.max_layer_s / (self.cfg.sample_us * 1e-6)), 0, 1,
                                        ps.PS4000A_RATIO_MODE["PS4000A_RATIO_MODE_NONE"], self.n))
        self._run.set()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self, layer, t):
        if self._thread is None:
            return None
        self._run.clear()
        self._thread.join(timeout=5.0)
        self._thread = None
        self._ok(self.ps.ps4000aStop(self.h))
        out = self.file.end()
        out["overflow"] = self.overflow
        self.overflow = 0
        return out

    def close(self):
        try:
            if self._thread is not None:
                self.stop(-1, 0.0)
        finally:
            if self.opened:
                self.ps.ps4000aCloseUnit(self.h)
                self.opened = False
            if self.file is not None:
                self.file.close()
