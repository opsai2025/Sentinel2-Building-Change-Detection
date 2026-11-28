# Tehran example: screenshot provenance

The screenshots in the README show a real-data preview centered near **35.690° N, 51.380° E** in Tehran. The area is a 224 × 224 pixel window at 10 m resolution (approximately 2.24 × 2.24 km), projected to UTM zone 39N (EPSG:32639).

## Data and processing

The example uses one Sentinel-2 Level-2A scene per month, selected from [Earth Search](https://earth-search.aws.element84.com/v1/) and hosted in the public Sentinel-2 cloud-optimized archive on AWS. The input is Copernicus Sentinel-2 data. These are single scenes, **not** the Earth Engine monthly cloud-masked composites used in the normal application workflow.

| Month | Acquisition date (UTC) | Scene |
| --- | --- | --- |
| August 2024 | 2024-08-04 | [S2A_39SWV_20240804_0_L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_39SWV_20240804_0_L2A) |
| September 2024 | 2024-09-03 | [S2A_39SWV_20240903_0_L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_39SWV_20240903_0_L2A) |
| October 2024 | 2024-10-08 | [S2B_39SWV_20241008_0_L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_39SWV_20241008_0_L2A) |
| November 2024 | 2024-11-22 | [S2A_39SWV_20241122_0_L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_39SWV_20241122_0_L2A) |

The 12 model bands were resampled to the common grid with nearest-neighbor resampling. Digital numbers were converted to reflectance using the catalog scale and offset, with negative values clipped to zero. The Sentinel-2 scene classification layer was checked for missing data, cloud, cloud shadow, snow and related invalid classes; none were flagged within this sample window. This check is not equivalent to the cloud masking or gap filling performed by the Earth Engine pipeline.

The checkpoint linked in the main README was loaded with `building_change.model.load_model`. Each image was passed to `classify_image_with_mask` and the application's thumbnail generator. A local preview harness loaded those real predictions into Streamlit session state and rendered the application's area-selection, classification and change-analysis components. It bypassed Earth Engine acquisition and does not demonstrate the application's full normal processing flow.

For the change image, the application used its default non-building/building probability thresholds of 0.1 and 0.9, with a minimum of two images before and after the transition. It flagged 368 of 50,176 pixels (0.73%) as potential changes. These are unvalidated model outputs, not confirmed new buildings. Map baselayer imagery is contextual and may be from a different date than the Sentinel-2 scenes.
