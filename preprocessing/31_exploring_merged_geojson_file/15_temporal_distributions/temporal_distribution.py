import os
import sys

import geopandas
import pandas as pd
import matplotlib.pyplot as plt


sys.path.append("../../10_exploring_geojson_files/")
from utils import add_statistics

"""
Read data
"""
merged_datasets =\
    geopandas.read_file("../../30_creating_single_geojson_file_with_biomass_labels/output/merged_datasets.geojson")


"""
Transform temporal column to datetime
"""

date_column = "measurement_date"

merged_datasets[date_column] = (
    pd.to_datetime(merged_datasets[date_column]))
merged_datasets.sort_values(by=date_column, inplace=True)



"""
Generate statistics
"""
columns = ["nonnull_values_count", "min", "0.05_quantile", "0.25_quantile",
           "0.5_quantile", "0.75_quantile", "0.95_quantile", "max"]
df_statistics = pd.DataFrame(columns=columns)

df_statistics = add_statistics(input_geo_df=merged_datasets,
                               column=date_column,
                               source_name="merged_datasets",
                               output_df= df_statistics)


df_statistics[columns[1:]] = (
    df_statistics[columns[1:]].apply(lambda x: pd.to_datetime(x, utc=True)))

df_statistics[columns[1:]] = df_statistics[columns[1:]].apply(
    lambda x: x.dt.strftime('%Y-%m-%d %H:%M')
)

df_statistics.to_csv("./output/statistics.csv")
