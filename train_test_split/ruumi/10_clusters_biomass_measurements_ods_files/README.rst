.. _clusters_for_train_test_validation_split:

Selection of fields/spatial split
=================================

Here we select the fields from ruumi and ruumi unknown diligence that
we want to distribute between train, test and validation datasets.
Agrinet data are assumed to be assigned to the training set.

We clustered the fields starting from the geojson files created in section :ref:`creating_single_geojson_file`
We used qgis to select the clusters and then we saved the results in excel files.
I noticed that when passing between qgis and excel,
the measurements get reshuffled and the dates in a different representation

We try to do the train/test/validation split trying to accomplish the following criteria:

1) training on all regions
2) test on all regions
3) validate on all regions
4) test and validate on recent time periods
5) test and validate on all seasons

Inspecting the cleaned agrinet, ruumi and diligent data derived in section :ref:`cleaning_geojson_files`  using qgis,
we notice that agrenet data is almost uniformely distributed in Ireland and UK,
and the last data are in September 2021 (see section :ref:`temporal_distribution_cleaned_geojson_files`)
Therefore we choose to assign agrinet to the training dataset and we don't need to distinguish clusters for it

Moreover we notice that Ruumi diligent data are in a spot in ireland and mostly in west England.
Ruumi unknown diligence are quite distributed in UK.

We notice that Ruumi unkwnown diligence don't overlap with ruumi diligent data.
Agrinet overlaps just somewhere in Ireland with Ruumi unknown diligence.
Therefore we use this overlapping Ruumi unknown diligence data for training.
We use the other Ruumi diligent and Ruumi unknown diligence data,
for validation and test datasets.
The clusters of ruumi diligent and ruumi unknown diligence that were assigned either to training,
test and validation dataset .ods files can be found on the google drive folder
`BLOSSOM/test-training-data/train-validation-test-split/clusters`

We notice that Ruumi diligent and Ruumi unknown diligence data start in February 2021
(see section :ref:`temporal_distribution_cleaned_geojson_files`)

W