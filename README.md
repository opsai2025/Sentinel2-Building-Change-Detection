# Sentinel-2 Building Change Detection

A Persian-language Streamlit application for exploring building changes over time using Sentinel-2 imagery and Google Earth Engine. Draw a study area, process monthly imagery, and compare building predictions across dates.

## How it works

1. Choose a date range and draw and save an area on the map.
2. Earth Engine supplies cloud-masked Sentinel-2 composites; the pipeline checks imagery, fills gaps where possible, and prepares image patches.
3. A U-Net++ segmentation network predicts building probabilities for each month. The results view compares dates and provides maps and downloads.

The model is `segmentation_models_pytorch.UnetPlusPlus` with a `timm-efficientnet-b8` encoder, 12 input channels, one output class, and SCSE decoder attention. Inference runs on CPU. The input bands are B1, B2, B3, B4, B5, B6, B7, B8, B8A, B9, B11 and B12; patches are 224 × 224 pixels. Predictions depend on image availability and cloud cover and should be independently checked before use in decisions.

## Example: Tehran, August–November 2024

These screenshots show a real-data preview for an approximately 2.24 × 2.24 km area in central Tehran. Four Sentinel-2 scenes were processed with this repository's trained model and classification code, then displayed with the application's Streamlit components. The preview was assembled with preloaded scenes and predictions; it does **not** show a complete run of the normal Earth Engine download and monthly-compositing workflow. See [example details and data sources](docs/example-tehran.md).

**Study area** — the selected region on the interactive map.

![Study area selected on the Tehran map](docs/tehran-area.png)

**Monthly predictions** — natural-color imagery alongside the model's building masks.

![Four months of Sentinel-2 imagery and building classifications](docs/tehran-classification.png)

**Change analysis** — the application's comparison and potential-change maps. The highlighted pixels are model predictions, not independently verified construction.

![Change-analysis metrics and comparison maps](docs/tehran-change.png)

## Requirements

- 64-bit Python 3.11 on Windows or Linux and enough memory and disk space for the model and imagery.
- Internet access, an Earth Engine-enabled Google Cloud project and an account or service account authorized to use it.
- Access to the [trained model on Google Drive](https://drive.google.com/file/d/1_8jOOSXnELA-xOGW0DKgRMo6RvnJYV5_/view?usp=drive_link). The checkpoint is not included in this repository.

The pinned dependencies in `requirements.txt` include Streamlit, PyTorch CPU, segmentation-models-pytorch, rasterio, Earth Engine and mapping libraries. Installation can take time because some packages are large.

## Run the demo / Streamlit UI

```bash
git clone https://github.com/opsai2025/Sentinel2-Building-Change-Detection.git
cd Sentinel2-Building-Change-Detection
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on Linux or `.venv\Scripts\Activate.ps1` in PowerShell, then run:

```bash
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501). Run the command from the repository root. There is one application entry point; the interactive UI is the demo.

### Earth Engine authentication

The app uses existing Earth Engine credentials or starts interactive authentication when needed. Alternatively, set `GOOGLE_EARTH_ENGINE_KEY_BASE64` to the base64-encoded JSON service-account key, and optionally `GOOGLE_CLOUD_PROJECT` to the enabled project ID. These can be environment variables or entries in a local `.env` file. Grant the service account access to the Earth Engine-enabled project. Keep credentials and `.env` private and never commit them.

### Model checkpoint

The app looks for `best_model_version_Unet++_v02_e8.pt` in the repository root. If missing, it attempts to download the linked model automatically. Alternatively download the Drive file yourself and save it under that exact name. The checkpoint must match the architecture described above and contain a PyTorch state dictionary, either directly or under `model_state_dict`. If download fails, check Drive sharing permissions and connectivity; if loading fails, check checkpoint compatibility. Only load checkpoints from a trusted source.

## Using the interface

The first tab selects the analysis dates and region and starts monthly processing. Use the map drawing tools to define and save a region; processing may take substantial time. The second tab analyzes changes after monthly predictions are available. Depending on the selected view and available results, the UI offers imagery, classifications, change maps and downloadable images or GeoTIFFs. The end date is exclusive.

## Code guide

| Path | Responsibility |
| --- | --- |
| `app.py` | Streamlit entry point and session setup |
| `building_change/ui.py` | Persian interface, maps, controls and results |
| `building_change/model.py` | Earth Engine authentication, checkpoint download and model loading |
| `building_change/earth_engine.py`, `downloads.py` | Sentinel-2 collection, cloud masking, composites and downloads |
| `building_change/raster.py`, `patches.py` | Raster checks, patch preparation and prediction |
| `building_change/pipeline.py`, `analysis.py` | Time-series orchestration, change analysis and exports |
| `building_change/constants.py`, `config.py`, `session.py` | Processing settings, local environment and session state |
| `building_change/assets.py`, `dependencies.py` | Embedded UI fonts and shared dependencies |

## Checks and limitations

Run `python -m unittest test_authentication` for authentication unit checks. Full processing requires working Earth Engine access, the matching checkpoint and suitable imagery. The interface requires a network connection for map baselayers. The code uses cloud probability 50, gap-fill masked percentage 20 and maximum zero percentage 1.0; refer to `constants.py` for the executable settings.
