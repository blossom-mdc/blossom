Processing of satellite images
==============================

- **Goal**:

  - allow creation of ML datasets
  - allow inference with a trained model
- Input: shapefile/geojson of labels (polygon and date).
- Output: geotif tiles for each modality (and date) in directories for each tile.

- What are the reasons for the specific pipeline? How would other options/ways look like?
  Why weren't they used?

.. figure:: ./tiling-grid-british-isles.png

    Tiling grid from the British Isles (UK+Ireland). This grid is generated with the script
    ``04_create_quadkeys_vectorfile.py`` with a zoom level of 10. Each tile has an edge length of ca. 20-25km.


.. figure:: ./selected-tiles-grid.png

    Selected tiles, for which biomass measurements exists. Not tiling all images avoids saving unnecessary images.


.. figure:: ./processed-satellite-images.png

    Processed satellite images using the SNAP graphs.

.. figure:: ./processed-satellite-image-tiles.png

    Two example tiles of the dataset, one Sentinel-1 SAR (left) and one optical Sentinel-2 (right).
    The optical data has holes/data gaps, for positions with clouds/cloud shadows/
    unusable data. In the optical S2 image, missing data is marked in red for better visibility.


Image download / Determine which images have to be downloaded
--------------------------------------------------------------

* get the biomass labels file as geojson, which contains many polygons with dates
  (required columns/fields: measurement_date, geometry)
  TODO: insert example image
* to reduce the amount of geometries, cluster them spatially
* to reduce the amount of dates and get date ranges for which images should be
  downloaded, analyse all dates of a cluster and infer a time period to use.
  multiple time periods can be created, if there is a temporal gap in the data (eg.
  only data of summer 2020 and 2021 available, so downloading autumn to spring 2020/21
  is unnecessary)
* this results in a file with spatially and temporally aggregated features for which
  images should be downloaded. ``scripts/05_aggregate_labels.py``
  TODO insert example image
* using this file, all suitable image IDs are retrieved (from sentinelhub) and stored
  in a seperate file. a possible improvement would be to use CDSE, as images are
  downloaded from there. ``scripts/10_query_metadata.py``
* all images provided by their image ID are downloaded. ``scripts/20_download_images_cdsetool.py``
* To access CDSE an account is needed and a authentification token has to be created.
  A tutorial can be found here: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Overview/Authentication.html.
  Mainly, one has to navigate to https://shapps.dataspace.copernicus.eu/dashboard/#/account/settings  create a new
  OAuth Token and save client id and secret into the file ``~/.netrc``.


Satellite image processing
--------------------------

- **Input Sentinel-1 GRD from CDSE**:

  - does standard processing, Terrain Correction, Terrain flattening, gamma0
  - see SNAP graph ``snap-graphs/s1-grd-processing-db-TConly.xml`` and ``snap-graphs/s1-grd-processing-db-TFonly.xml``
  - split into two graphs, because that is supposed to be faster (see pyroSAR: https://pyrosar.readthedocs.io/en/latest/general/snap.html#workflow-splitting)
  - output with pattern ``{original_ID_without_.SAFE}_TF_TC.tif`` (example: ``S1B_IW_GRDH_1SDV_20200925T063031_20200925T063056_023528_02CB1E_6A4E_COG_TF_TC.tif``)
  - output bands: VV_gamma0_lin, VH_gamma0_lin, local_incidence_angle, layover_shaddow_mask


- **Input Sentinel-2 L2A from CDSE**:

  - most processing done, as it is Level-2A/Bottom of Atmosphere corrected data
  - using SNAP all bands are resampled to 10m pixel spacing (see ``snap-graphs/s2-to-10mtif.xml``)
  - output bands: B2, B3, B4, B5, B6, B7, B8, B8A, B11, B12, quality_scene_classification (=SCL)
  - reflectance bands are processing baseline 5.0, so the values 1000 and 11000 equal 0% and 100% reflectance,
    respectively.
  - scene qualification layer has classification of each pixel of the scene, mainly clouds, shadows, water, (non-)
    vegetated. See enum in TODO link to ``utils.SCLClass`` and TODO link

- Image processing is scheduled using SLURM array jobs. For this, ``slurm-batch-jobs/submit-array-processing-jobs.py``
  is called to start an array job. It checks, which files have to be processed, writes them to a disk and starts the
  SLURM array jobs ``slurm-batch-jobs/process-s1-TF-TC-array.sh`` or ``slurm-batch-jobs/process-s2-array.sh``.
  These two SLURM/bash scripts are run multiple times by SLURM with different task ids (``SLURM_ARRAY_TASK_ID``). With
  this id, the actual image for processing is decided and ``process-s1-TF-TC.sh`` or ``process-s2-raw-to-tif.sh``
  started. These start SNAP/gpt with the required processing graphs and when a GeoTiff is created, compress that, create
  overviews using ``gdaladdo`` for faster visualization in QGIS, and lastly write the correct band names into the
  GeoTiff metadata.

- **All processed images are put into one folder**

- **Tiling**

  * all images are tiled to reduce their overall size and allow faster accessing when
    looking for overlapping images with a given geometry: instead of looking at all images
    just determine in which tile the geometry is in and load data from there.
  * for S2, cloudy/unusable pixels (cloud, cirrus, cloud shadow, ...) is masked directly
    with NaN, which reduces required storage space. As this is done using the SCL band
    the quality is not too good, but this is the quickest way and other methods also don't
    work perfectly for all cases.
    TODO: add photo of suboptimal cloud filtering.
  * Quadkeys: XYZ, we use zoom level 10, which results in images of ca. 22-25km edge length (for UK/Ireland, this
    depends on location). A geojson file with the polygons/shapes of the quadkeys for the British Isles was created
    with ``satellite_image_processing/scripts/04_create_quadkeys_vectorfile.py``


Feature extraction
------------------

* List all Features (as table, with links to methods). Get the docstring from there to
  avoid duplication? So that "output is dtype with value range and masking with NaN" just
  appears in the docstring and is copied from there into the documentation.
* TODO why are the specific features used?
* statistical field measures: mean, median, min, max, 5% and 95% quantiles, std, pixel count. (TODO see python method XY)
* TODO example image cloud masking
* TODO example output


List of Scripts
---------------

.. list-table:: Overview of all the used scripts
   :widths: 25 25 25 25
   :header-rows: 1

   * - script
     - (main) inputs
     - processing steps
     - outputs
   * - ``04_create_quadkeys_vectorfile.py``
     - nothing (hardcoded)
     - for a region/bounding box and given zoom level
       calculate all the xyz/quadkey tiles that are
       inside that
     - geojson file with the tiles and fields
       ``x``, ``y``, ``z``, ``quadkey``, ``utm_crs``
   * - ``05_aggregate_labels.py``
     - biomass labels geojson
       (geometry, measurement date)
     - aggregate the labels
       spatially and temporally
     - geojson with aggregated shapes
       (geometry, start_date, end_date)
   * - ``10_query_metadata.py``
     - geojson of (geometry, start/end date)
     - from CDSE, retrieve all
       S1 and S2 image IDs
       with their metadata
     - geojson with image data
       (footprints, id, metadata)
   * - ``20_download_images_cdsetool.py``
     - geojson with image ids
     - connect to CDSE and download
       all images that were
       not downloaded yet
     - directory filled with images (typical: ``$DATA_DIR/satellite-imagery/``)
       filenames typically start with "S1A_*.zip" or "S2A_*.zip".
   * - ``slurm-batch-jobs/submit-array-processing-jobs.py --job-script=".../slurm-batch-jobs/process-s1-TF-TC-array.sh" ...``
     - 1. directory with downloaded images
       2. filepattern to select images (``S1*_GRDH_*.SAFE.zip``)
       3. SNAP graph
     - standard stuff: TF, TC, compression
       linear scale
       TODO: intensity/amplitude
     - directory filled with processed images as GeoTIFF (typical: ``$DATA_DIR/processed-satellite-imagery/``)
       pattern: ``*_TF_TF.tif``
   * - ``slurm-batch-jobs/submit-array-processing-jobs.py --job-script=".../slurm-batch-jobs/process-s2-array.sh" ...``
     - 1. directory with downloaded images
       2. filepattern to select images (``S2*_MSIL2A_*.SAFE.zip``)
       3. SNAP graph
     - converting to GeoTIFF and resampling all bands to 10m pixel spacing
     - directory filled with processed images as GeoTIFF (typical: ``$DATA_DIR/processed-satellite-imagery/``)
   * - ``41_all_processed_images_to_tiles.py``
     - directory of extracted
       feature GeoTIFFs
     - tile big scenes of features
       into smaller images
       skip empty tiles
       for S2: discard cloud-covered tiles
       reproject to local UTM grid
     - directory filled with tiles
       pattern: ``quadkey/quadkey_YYYYMMDD_original_image_id.tif``
   * - ``50_build_ml_dataset_processed_images.py``
     - directory of processed
       satellite image tiles
     - calculate features from satellite images
       extract pixels and their statistics
       per field
     - CSV/GeoJSON of extracted features
       for each biomass measurement
       and location/date
