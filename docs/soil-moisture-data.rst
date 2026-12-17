Soil Moisture data
======================

Soil  moisture (SM) data influences SAR backscatter, therefore interesting to analyze and maybe use as model input.
Two possible data sources from ESA/Copernicus Land Monitoring Service (CLMS).

* Sentinel-1 Surface Soil Moisture (``ssm_europe_1km_daily_v1`` collection). Only S1 data used, probably long time
  series.
* Soil Water Index (``swi_europe_1km_daily_v1`` collection). data fusion approach named SCATSAR (Scatterometer-Synthetic
  Aperture Radar) algorithm using microwave radar data of Metop ASCAT and Sentinel-1 satellite sensors.
  Use v1, because it goes from

We use SWI as it has less artifacts than S1-SSM, is daily, and aggregated from two sensors.
The validation report reports, that it is more accurate/as higher correlation with in-situ soil moisture. [#f1]_


Two scripts are created:

* data retrieval and download: ``satellite_image_processing/scripts/23_query_download_clms_soil_moisture.py``
* extracting from the product files the time series data: ``models/src/datasets/build_dataset_timeseries_soil_moisture.py``

.. figure:: ./swi-time-series.png

    Timeseries of SWI data for one field of the Rothamsted dataset.

Soil Water Index
------------------

* DOI: https://sdi.eea.europa.eu/catalogue/srv/api/records/0929daf7-a0a3-4428-9bc1-cec6691e85d8
* Product user manual: https://land.copernicus.eu/en/technical-library/product-user-manual-soil-water-index/@@download/file
* each product contains multiple files:
  * SWI files for different T values
  * QFLAG (quality indicator) files for the different T values
  * SSF (soil state flag) file
* T parameter: kinda the soil depth. near-surface T=2, sub-surface T=15, deep soil layers T=100.
* SWI ranges from 0 to 100. DN in the file are 0 to 200 and have to be scaled. some values are special flag values
  (like SlopeMask (253) or WaterMask (251) values).
* quality indicator (0-100), DN has to be scaled as SWI.
* state flag indicates three states: 'Unfrozen' (1),  'Frozen' (2), and 'Temporary water' (3)

.. figure:: ./swi-map-uk-ireland.png

    Example map of the soil water index SWI for UK and Ireland.


.. [#f1] SWI Validation report, page 35.
    https://land.copernicus.eu/en/technical-library/validation-report-soil-water-index-version-1/@@download/file