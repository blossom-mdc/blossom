.. _cleaning_geojson_files:

Cleaning geojson files
======================

Here we use the geojson files of :ref:`input_geojson_files` based on the statistics of the section :ref:`exploring_geojson_files` .

First, we drop all entries which have  NaN values for the biomass. There see that no NaN values for the biomass for agrinet.

Second we remove outliers, cosidering the statistics of section :ref:`biomass_distribution`.
We remove all entries with biomass value above 5000 since they seem to be outliers.
For ruumi diligent data and ruumi unknown diligence data, we remove all entries with biomass value below 500.

Finally, we remove fields which have less than 10 biomass measurements

For some reason, the column "management_events" in
ruumi diligent and ruumi unknown diligence seems lost
when saving the cleaned geojson file!!!!!! But it appears when loading the data in qgis and selecting the clusters
I think this happens because my current version of geopandas to_file or read_file method doesn't work with that column.

Moreover we notice that:
2) there is a column called "growth description" in a agrinet and a column called "management_events" in ruumi diligent and unkwnon diligence datasets.
it looks like the same thing, maybe we need to call them the same way
3) in agrinet there is an additional column called "comment", which is not present in ruumi datasets
4) "field_id" has less non-null entries than "geometry" for ruumi diligent and ruumi unknown diligence !!!!
