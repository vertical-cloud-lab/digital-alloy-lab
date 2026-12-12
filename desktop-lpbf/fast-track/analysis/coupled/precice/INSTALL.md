# preCICE v3 coupling toolchain on this runner (2026-12-12)

Two routes were built. The Docker image is the one to use; the host build is a fallback for
Python-only coupling (it has no CalculiX or OpenFOAM adapter).

## A. Docker image `dal-precice:2406` (primary)

Contents: OpenFOAM v2406 (opencfd/openfoam-dev:2406, Ubuntu 24.04 noble), preCICE 3.5.0
(release .deb, built with MPI, PETSc mapping and Python actions), `ccx_preCICE`
(CalculiX 2.20 + adapter v2.20.2, release .deb), OpenFOAM adapter v1.4.0 (built from the
release tarball into `$FOAM_SITE_LIBBIN`), pyprecice 3.5.0 + mpi4py 4.1.2 + numpy in
`/opt/venv` (on PATH). Image ID `9b5d827e7f81`, 3.33 GB.

### Downloads (build context /tmp/precice-build/docker)

```bash
mkdir -p /tmp/precice-build/docker && cd /tmp/precice-build/docker
B=https://github.com/precice
curl -fsSL -O $B/precice/releases/download/v3.5.0/libprecice3_3.5.0_noble.deb
curl -fsSL -O $B/calculix-adapter/releases/download/v2.20.2/calculix-precice3_2.20.2-1_amd64_noble.deb
curl -fsSL -O $B/openfoam-adapter/releases/download/v1.4.0/openfoam-adapter-1.4.0-OpenFOAMv1812-v2606-newer.tar.gz
sha256sum -c - <<'EOF'
b813f6e0cdb9ae940734ad09802b5bdec615f0b139fca451ca53d742a6c24872  libprecice3_3.5.0_noble.deb
a95804768d7fec9f3bc52cabd404a36709fbd0955ae330e4c8877041ae1af6b0  calculix-precice3_2.20.2-1_amd64_noble.deb
399c89ab0fc5dfcff87f77433dddb60d4de0b2071de9b78b0e756e4079fd6a21  openfoam-adapter-1.4.0-OpenFOAMv1812-v2606-newer.tar.gz
EOF
```

(The two .deb sums match the `.sha256` files published with the releases.)

### Build (2.5 min)

```bash
sudo -n docker build -t dal-precice:2406 /tmp/precice-build/docker     # Dockerfile is in that directory
```

### Run

The image's entrypoint `/openfoam/run` sources `/usr/lib/openfoam/openfoam2406/etc/bashrc` and
needs `-c '<shell string>'` for anything more than one command.

```bash
sudo -n docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp --cpus=2 \
  -v /tmp/precice-build:/work dal-precice:2406 -c '<commands>'
```

Run-time environment inside the container (all set by the image, nothing to export):
- preCICE: `/usr/lib/x86_64-linux-gnu/libprecice.so.3`, tools in `/usr/bin` (`precice-version`,
  `precice-config-validate`), `pkg-config libprecice` works.
- `ccx_preCICE` in `/usr/bin`; it reads `config.yml` from its working directory.
  Set `OMP_NUM_THREADS=1` (done in the test's run.sh) to keep it on one core.
- OpenFOAM adapter: `$FOAM_SITE_LIBBIN/libpreciceAdapterFunctionObject.so`
  (`/usr/lib/openfoam/openfoam2406/site/2406/platforms/linux64GccDPInt32Opt/lib`, on
  `LD_LIBRARY_PATH` once the bashrc is sourced); load it from `controlDict` with
  `libs ("libpreciceAdapterFunctionObject.so");` and a `system/preciceDict`.
- Python: `PATH=/opt/venv/bin:$PATH` (`import precice`).
- MPI: Open MPI 4.1.6 (`mpirun -np 2 <solver> -parallel` works with preCICE inside the container).

Participants of one case run in the same container: `/tmp/precice-build/scripts/run_coupled.py`
starts each participant's `run.sh` and waits for all of them
(`participant-dir:-parallel` passes `-parallel` to that run.sh).

### Validation runs

```bash
# 1. CalculiX <-> Python Robin "fluid", serial-implicit + IQN-ILS, checked against the 1D answer
/tmp/precice-build/test-cht/run.sh

# 2. OpenFOAM (buoyantPimpleFoam) <-> CalculiX: preCICE tutorial flow-over-heated-plate-two-meshes
/tmp/precice-build/scripts/setup_fohp_two_meshes_iqn.sh 1        # IQN-ILS variant, full 1 s
sudo -n docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp --cpus=2 -v /tmp/precice-build:/work dal-precice:2406 \
  -c 'python3 /work/scripts/run_coupled.py /work/cases/flow-over-heated-plate-two-meshes-iqn fluid-openfoam solid-calculix'
#    original Aitken version: scripts/setup_fohp_two_meshes.sh 0.3, case cases/flow-over-heated-plate-two-meshes
#    fluid on 2 MPI ranks: CASE_NAME=fohp-two-meshes-iqn-parallel scripts/setup_fohp_two_meshes_iqn.sh 0.1,
#    then ... run_coupled.py /work/cases/fohp-two-meshes-iqn-parallel fluid-openfoam:-parallel solid-calculix

# 3. Two OpenFOAM fluids + CalculiX solid, implicit multi-coupling (heat-exchanger-simplified, 0.2 s)
/tmp/precice-build/scripts/setup_hx_simplified.sh 0.2
sudo -n docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp --cpus=2 -v /tmp/precice-build:/work dal-precice:2406 \
  -c 'python3 /work/scripts/run_coupled.py /work/cases/heat-exchanger-simplified fluid-top-openfoam fluid-bottom-openfoam solid-calculix'
```

Tutorial sources: precice/tutorials `master` at 98a78fe2 (2024-04-16), sparse checkout in
`/tmp/precice-build/src/tutorials-dl/tutorials`.

Results (2026-12-12):

| Case | Windows | Iterations per window | Wall time |
|---|---|---|---|
| test-cht (CalculiX + Python Robin, IQN-ILS) | 50 x 2 s | 4, then 3 (to window 18), 2 (to window 23), then 1 | 3 s |
| flow-over-heated-plate-two-meshes, Aitken | 30 x 0.01 s | 5,5,4,4,4,4,3, then 2 | 53 s |
| same, IQN-ILS | 100 x 0.01 s | 5, then 3 (to window 11), then 2 | 150 s |
| same, IQN-ILS, fluid on 2 MPI ranks | 10 x 0.01 s | 5, then 3 | 26 s |
| heat-exchanger-simplified (3 participants, IQN-ILS) | 20 x 0.01 s | 26, then 4-17 | 104 s |

All windows converged in every run. test-cht steady state: wall temperature 350.000000 K
(analytical 350 K), heat flux 10000.0000 W/m^2 (analytical 10000), heat entering at the fixed
face 1.000000 W (analytical q A = 1 W), nodal profile along z exact to the printed digits.
Sign convention confirmed by that run: `Heat-Flux` read by `ccx_preCICE` (applied as `*DFLUX`)
is positive into the solid; written `Heat-Flux` is positive out of the solid.

## B. Host build (fallback: preCICE + pyprecice only)

```bash
sudo apt-get -o APT::Architecture-Variants="" install -y --no-install-recommends \
  libeigen3-dev libxml2-dev libboost-dev libboost-log-dev libboost-program-options-dev \
  libboost-test-dev libboost-thread-dev libboost-filesystem-dev \
  libspooles-dev libarpack2-dev libyaml-cpp-dev gfortran bzip2 wget git
sudo mkdir -p /opt/precice && sudo chown runner:runner /opt/precice
git clone --depth 1 --branch v3.5.0 https://github.com/precice/precice.git /tmp/precice-build/src/precice-3.5.0
mkdir -p /tmp/precice-build/src/precice-3.5.0/build && cd /tmp/precice-build/src/precice-3.5.0/build
cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/opt/precice \
  -DPRECICE_FEATURE_PETSC_MAPPING=OFF -DPRECICE_FEATURE_PYTHON_ACTIONS=OFF -DBUILD_TESTING=OFF
make -j2 && make install          # 1.5 min (GCC 15.2, Boost 1.90, CMake 4.5.1)
export PKG_CONFIG_PATH=/opt/precice/lib/pkgconfig LD_LIBRARY_PATH=/opt/precice/lib PATH=/opt/precice/bin:$PATH
pkg-config --modversion libprecice                     # 3.5.0
PIP_TIMEOUT=600 PIP_RETRIES=2 /tmp/venv/bin/pip install pyprecice==3.5.0   # + mpi4py 4.1.2
/tmp/venv/bin/python -c "import precice; print(precice.get_version_information())"
```

Run-time environment on the host: `LD_LIBRARY_PATH=/opt/precice/lib` (also
`PATH=/opt/precice/bin:$PATH` for the tools). Not built on the host: the CalculiX adapter and
the OpenFOAM adapter for OpenFOAM 14 (dropped in favor of the Docker image; the downloaded
sources are in `/tmp/precice-build/src/dl-ccx` and `/tmp/precice-build/src/dl-adapters`).
