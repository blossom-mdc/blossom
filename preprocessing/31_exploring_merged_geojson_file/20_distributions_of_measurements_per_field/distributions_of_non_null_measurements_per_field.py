import sys


import geopandas
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append("../../10_exploring_geojson_files/")
from utils import add_statistics


"""
Reading  geojson files
"""

merged_datasets =\
    geopandas.read_file("../../30_creating_single_geojson_file_with_biomass_labels/output/merged_datasets.geojson")

"""
Counting and making statistics on non null measurements per fields 
for the merged dataset
"""

quantiles = [0, .05, .25, .5, .75, .95, 1]
geometry_column = "geometry"


non_null_entries_per_field_quantiles = (
    merged_datasets[[geometry_column]].groupby(
        [merged_datasets[geometry_column].to_wkt()], as_index=False
    ).count().quantile(quantiles))
non_null_entries_per_field_quantiles.rename(columns={geometry_column:"merged_datasets"},
                         inplace=True)

"""
Concatenating the statistics of the three datasets and saving the result
"""

non_null_entries_per_field_quantiles.to_csv("./output/statistics.csv")