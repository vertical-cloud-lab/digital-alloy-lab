Our lab at BYU is building FT-1, a small laser powder-bed fusion (LPBF) printer for aluminum alloy test pieces, with a 400 W fiber laser. At 1,070 nm aluminum is a mirror, and the scan head's f-theta lens can send a mirror's reflection straight back into the laser's fiber. This video is for the students building FT-1: why back reflection matters, where it comes from, which setup mistakes make it dangerous, and what the design and our procedures do about it.

Every number in it comes from two ray-tracing studies of FT-1's beam path (issue 451). Our own numbers are simulated, or estimates where the video says so, and none has been measured yet; a few are published values the studies cite, such as reflectances and damage limits. The renders are of the CAD model and the study's tracer, not photographs. Where the two place a part differently (the collimator), the renders follow the tracer.

Chapters
0:00 Why aluminum is the problem
1:35 Geometry is everything
2:52 The melt pool and the keyhole
4:13 The traps
5:46 Stray light
7:08 What we do about it
8:56 Checklist

Sources, in our public repository:
The study, with every number in this video (README sections 1-10): https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/501615ddee98/desktop-lpbf/analysis/optics/back-reflection/README.md
The tracer and the scripts behind the numbers: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/501615ddee98/desktop-lpbf/analysis/optics/back-reflection/sim/README.md
Script, scene list and the code that made this video: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/501615ddee98/desktop-lpbf/media/back-reflection/README.md
Questions and discussion: https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/451

Narration: Kokoro TTS (voice af_heart). Charts and animations: matplotlib. 3D renders: PyVista, from the FT-1 CAD and the study's tracer.
