.. _generating_train_test_validation_split:

Train/Test/Validation split
===========================

We use the clusters derived in :ref:`clusters_for_train_test_validation_split`

As an additional remark, Ruumi unknown diligence data overlaps both in space and time with agrinet data in Ireland.
Therefore we use overlapping Ruumi unknown diligence data for training,
and for later dates that are not present in agrinet data, we assign  Ruumi unknown diligence data for the overlapping field
to the test set, neglecting 1 month of data between train and test, to avoid some possible correlation effect.
When checking the selection, we find out that the overlapping Ruumi unknown diligence data overlaps perfectly also in time,
so there is no data that goes to the test set from this selection.

The current code reads the clusters and merges them with the agrinet, ruumi known and ruumi unknown diligence data
obtained from the merged dataset geojson files.
Maybe the current code could be streamlined by just reading the clusters,
and saving the geometries and the dates that to a geojson file,
avoiding the merge with the  agrinet, ruumi known and ruumi unknown diligence data obtained from the merged dataset geojson files.
The merge than would be needed later to add the source information and the biomass
(even if also those could be added directly after reading the clusters)

The output train/validation/test geojson files can be found on the google drive folder
`BLOSSOM/test-training-data/train-validation-test-split/train-validation-test-biomass-geojson-files/`




