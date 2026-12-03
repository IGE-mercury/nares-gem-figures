# A Week Without Wind — figure code

Code for the figures and Movie S1 of *A Week Without Wind: Investigating an Autumn Atmospheric Mercury Minimum in Nares Strait* (Mattio et al., submitted to *Tellus B*), except the box-model figures (10.5281/zenodo.XXXXXXXX) and the trajectory diagnostics (10.5281/zenodo.24785117). Overview of all records: 10.5281/zenodo.24686650.

## Reproducing

```bash
conda env create -f environment.yml
conda activate nares-gem
bash run.sh
```

`run.sh` runs `code/00_download_data.py`, which downloads every input (see below), then the scripts and notebooks in `code/`. Outputs are written to `figures/`.

| Paper | File | Produced by |
|---|---|---|
| Fig. 1 | `fig_map` | `01_map.ipynb` |
| Fig. 2 | `fig_boxmodel_schematic` | `04_boxmodel_schematic.py` |
| Fig. 3 | `fig_event` | `02_observation_figures.ipynb` |
| Fig. 4 | `fig_regional` | `02_observation_figures.ipynb` |
| Figs. S1–S3 | `figS_webcam`, `figS_fogbank`, `figS_camera_classes` | `08_photo_figures.py` |
| Fig. S6 | `figS_revisit` | `05_revisit.ipynb` |
| Movie S1 | `movieS1_revisit.mp4` | `06_revisit_movie.ipynb` |
| Text S1 (trap A–B differences) | printed, and `figS_traps` | `11_trap_comparison.py` |
| — | `figS_event_13sep` (transient minimum of 13 September, not in the paper) | `07_event_13sep.ipynb` |

Supplementary figure numbers follow the submitted manuscript.

### Inputs downloaded by `00_download_data.py`

| Input | Source |
|---|---|
| Tekran GEM, camera classification, Villum GEM, sea ice along the track, ERA5 boundary-layer-height subset (Copernicus CDS, doi:10.24381/cds.adbb2d47), photographs | data record 10.5281/zenodo.24785046 |
| Ship meteorology (1 min) | Amundsen Science ATS, ERDDAP dataset `amundsen13391`, doi:10.5884/13391 |
| Ship navigation, 12–13 Sep 2024 (1 Hz averaged to 1 min) | Amundsen Science NAV, `amundsen12447`, doi:10.5884/12447 |
| Hourly gaseous mercury at Alert, 2024 | ECCC Data Catalogue, doi:10.18164/e1df5764-1eec-4a9f-9c03-f515b396b717 |

No Copernicus account is needed; to verify the ERA5 copy against the CDS, run `python code/00_download_data.py --check-era5` with your own key in `~/.cdsapirc` (<https://cds.climate.copernicus.eu/how-to-api>).

The map notebook also downloads Natural Earth land and glaciated areas (public domain) and the ETOPO 2022 15″ relief subset (NOAA NCEI, doi:10.25921/fd45-gt74).

## The revisit test in brief

`05_revisit.ipynb` compares GEM at the same place on two visits (11 September and the night of 12–13 September). Each second-visit sample is paired with at most one first-visit sample within 3 km (Hungarian algorithm on distance; 1–5 km tested), and the same-place difference is compared with the change predicted, for the same two times, by the time-only relaxation fit.

## Licence

Code: MIT. Cite the article and this record.
