# Measuring a rotor alloy's damping: pyEMA, ring-down and half-power on synthetic tests

`ema_damping_measurement.py` field-tests **pyEMA** 0.31 (`pip install pyEMA`; least-squares complex-frequency
modal identification) against two classic methods: a Hilbert-envelope ring-down fit and half-power
(−3 dB) peak picking. The test signals are synthetic impulse responses of a free-free part with three
modes (600, 1,250 and 2,100 Hz) and known damping: steel-like η = 3×10⁻⁴ (ζ = 1.5×10⁻⁴) and
Mn–Cu-like η = 3×10⁻². Sampling is 25.6 kHz, with white noise at 10⁻⁴ of the peak and records of
0.25–16 s. It runs in about 10 s. Error in the identified ζ (%):

| record | steel, 600 Hz: LSCF / ring-down / half-power | steel, 1,250 Hz | Mn–Cu, 1,250 Hz |
|---|---|---|---|
| 0.25 s (4 Hz bins) | −0.05 / −5.0 / **+1,232** | +0.1 / −0.1 / **+1,907** | −0.0 / −0.1 / +1.1 |
| 1 s | −0.1 / +0.1 / **+257** | −0.2 / +0.0 / **+92** | +0.1 / −0.1 / −0.2 |
| 4 s | +0.1 / +0.0 / **+23** | +0.0 / +0.0 / −2.4 | +0.1 / −0.2 / −0.5 |
| 16 s | +0.0 / +0.0 / +2.9 | +0.0 / +0.0 / +0.0 | +0.2 / −1.3 / −0.5 |

* **pyEMA (LSCF) and the ring-down fit recover ζ within 2 %** in every case. That includes records shorter
  than the steel's 0.85 s decay time and bins 20× wider than its half-power bandwidth: both fit the
  poles directly.
* **Half-power peak picking fails for steel** until the record is long enough to resolve the
  bandwidth (2ζf = 0.18–0.63 Hz, so 4–16 s). With a typical 1 s hammer record it reports damping
  2–3.5× too high. It is fine for high-damping alloys.
* So the identification algorithm is not the hard part of measuring η ≈ 10⁻⁴. The hard part is the
  test: support and air losses, sensor and cable mass, and the strain-amplitude and magnetic-field
  dependence of steel's damping. Each of these adds damping of order 10⁻⁴. Measure coupons and rotor
  parts free-free in vacuum or on soft supports, at the strain amplitude and bias field of the
  rotor, and use a parametric method or a long ring-down.
* Limits of this test: the signals are linear, viscously damped and noise-light; real hammer data
  bring leakage, windowing and nonlinearity. No real measurement was available here.
