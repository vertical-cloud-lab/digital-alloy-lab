# dal-precice:2406
# OpenFOAM v2406 (openfoam.com) + preCICE v3.5.0 + CalculiX 2.20 preCICE adapter v2.20.2
# + OpenFOAM preCICE adapter v1.4.0 + pyprecice 3.5.0 (venv at /opt/venv, on PATH).
#
# Build context: a folder holding this file (the .deb files and the adapter tarball sit next to
# this file; their sha256 sums were checked against the release's .sha256 files).
#   sudo -n docker build -t dal-precice:2406 <that folder>
FROM opencfd/openfoam-dev:2406

ARG DEBIAN_FRONTEND=noninteractive
USER root

# preCICE (library, headers, pkg-config, tools) and ccx_preCICE from the release .debs;
# apt resolves their dependencies (Boost 1.83, libxml2, yaml-cpp, SPOOLES, ARPACK, ...).
COPY libprecice3_3.5.0_noble.deb calculix-precice3_2.20.2-1_amd64_noble.deb /tmp/debs/
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      /tmp/debs/libprecice3_3.5.0_noble.deb \
      /tmp/debs/calculix-precice3_2.20.2-1_amd64_noble.deb \
      pkg-config python3 python3-dev python3-venv python3-pip \
 && rm -rf /var/lib/apt/lists/* /tmp/debs \
 && precice-version && command -v ccx_preCICE

# pyprecice (built against the installed libprecice) in a venv that is on PATH
ENV MAKEFLAGS=-j2
RUN python3 -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir numpy \
 && /opt/venv/bin/pip install --no-cache-dir pyprecice==3.5.0 \
 && /opt/venv/bin/python -c "import precice; print(precice.get_version_information())"
ENV PATH=/opt/venv/bin:$PATH

# OpenFOAM preCICE adapter, built into $FOAM_SITE_LIBBIN (already on LD_LIBRARY_PATH
# once etc/bashrc is sourced, which /openfoam/run does) so every user of the image finds it.
COPY openfoam-adapter-1.4.0-OpenFOAMv1812-v2606-newer.tar.gz /tmp/ofa.tar.gz
RUN mkdir -p /tmp/ofa && tar xzf /tmp/ofa.tar.gz -C /tmp/ofa \
 && cd /tmp/ofa/openfoam-adapter-1.4.0 \
 && bash -c 'source /usr/lib/openfoam/openfoam2406/etc/bashrc >/dev/null 2>&1 || true; \
      mkdir -p "$FOAM_SITE_LIBBIN"; \
      export PRECICE_OPENFOAM_TARGET_DIR="$FOAM_SITE_LIBBIN" WM_NCOMPPROCS=2; \
      ./Allwmake; \
      test -f "$FOAM_SITE_LIBBIN/libpreciceAdapterFunctionObject.so" || { tail -40 wmake.log; exit 1; }; \
      ldd -r "$FOAM_SITE_LIBBIN/libpreciceAdapterFunctionObject.so" | grep -E "precice|not found"' \
 && rm -rf /tmp/ofa /tmp/ofa.tar.gz
