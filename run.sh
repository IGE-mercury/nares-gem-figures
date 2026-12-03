#!/usr/bin/env bash
# Download the inputs, then regenerate the outputs into figures/.
# Extra arguments go to the download script (e.g. --own-from DIR before the data record is public).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p figures/diagnostics
python code/00_download_data.py --only own ats nav alert era5 "$@"
cd code
python 04_boxmodel_schematic.py
python 08_photo_figures.py
python 11_trap_comparison.py
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3000 01_map.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3000 02_observation_figures.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3000 05_revisit.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3000 06_revisit_movie.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3000 07_event_13sep.ipynb
echo "done: outputs in figures/"
