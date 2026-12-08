#!/usr/bin/env bash
# Downloads for the issue-323 data-set slice. Each source goes into its own
# fresh directory under /tmp/data (never the repo). Files are data only:
# nothing downloaded here is executed. Checksums are the ones seen on 2026-12-04.
set -euo pipefail
UA="Mozilla/5.0 (research data download)"

# 1. Fraunhofer EAS unbalance data (Mey et al. 2020), CC BY 4.0, Fordatis.
#    Version 151.2 = v1 zip, csv only (2,671,806,282 bytes). v2 (handle 151.3, 2.88 GB) adds npy features.
mkdir -p /tmp/data/fraunhofer && cd /tmp/data/fraunhofer
curl -fsSL -A "$UA" -o README.md "https://fordatis.fraunhofer.de/bitstream/fordatis/151.2/3/README.md"
curl -sSI -L -A "$UA" "https://fordatis.fraunhofer.de/bitstream/fordatis/151.2/1/fraunhofer_eas_dataset_for_unbalance_detection_v1.zip" | grep -i content-length
curl -fsSL -A "$UA" --retry 3 -C - -o fraunhofer_eas_dataset_for_unbalance_detection_v1.zip \
  "https://fordatis.fraunhofer.de/bitstream/fordatis/151.2/1/fraunhofer_eas_dataset_for_unbalance_detection_v1.zip"
echo "75b6641242ecf11f8d2093ba768415f05067226538d0061f9cbfb71dd3d9e640  fraunhofer_eas_dataset_for_unbalance_detection_v1.zip" | sha256sum -c

# 2. NIMS fatigue data, Agrawal et al. 2014 (IMMI 3:8, doi:10.1186/2193-9772-3-8), Additional file 1.
#    The article page (link.springer.com) serves a JavaScript bot challenge to curl; the
#    supplementary file itself is on Springer's static-content host. Not redistributed here.
mkdir -p /tmp/data/nims && cd /tmp/data/nims
curl -fsSL -A "$UA" -o 40192_2013_16_MOESM1_ESM.xlsx \
  "https://static-content.springer.com/esm/art%3A10.1186%2F2193-9772-3-8/MediaObjects/40192_2013_16_MOESM1_ESM.xlsx"
echo "f073acd98261ee8a7bb45892a992e7cdf645ed0e74e46983b84d9a47e574d04b  40192_2013_16_MOESM1_ESM.xlsx" | sha256sum -c

# 3./4. matminer data sets (fetched by the scripts via matminer.datasets.load_dataset):
#    matbench_steels      https://ml.materialsproject.org/projects/matbench_steels.json.gz
#    elastic_tensor_2015  (figshare URL inside matminer's dataset_metadata.json)
mkdir -p /tmp/data/matminer

# 5. MPEA data set (Borg et al. 2020, Sci. Data 7:430), repo licence Apache-2.0, commit d31e2510.
mkdir -p /tmp/data/mpea && cd /tmp/data/mpea
curl -fsSL -o MPEA_dataset.csv \
  "https://raw.githubusercontent.com/CitrineInformatics/MPEA_dataset/d31e2510cccc3fb9e79d43ad62652f64ef8c2c5e/MPEA_dataset.csv"
echo "c5504d93fd324d1be26cf814d0694ee9ee95578d68a0b38aba6813b939fa2c5d  MPEA_dataset.csv" | sha256sum -c

# Run (from any directory; scripts live in this folder, data paths are arguments):
#   S=outputs/issue-323-flywheel/field-tests/datasets-ml
#   python -I $S/01_matbench_steels.py /tmp/data/matminer $S
#   python -I $S/02_nims_fatigue.py /tmp/data/nims/40192_2013_16_MOESM1_ESM.xlsx $S
#   python -I $S/03_elastic_tensors.py /tmp/data/matminer $S
#   python -I $S/04a_unbalance_features.py /tmp/data/fraunhofer/fraunhofer_eas_dataset_for_unbalance_detection_v1.zip /tmp/data/fraunhofer_feat
#   python -I $S/04b_unbalance_analysis.py /tmp/data/fraunhofer_feat $S
#   python -I $S/05_mpea.py /tmp/data/mpea/MPEA_dataset.csv $S
