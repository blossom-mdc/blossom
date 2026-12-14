import sys


import geopandas
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append("../../10_exploring_geojson_files/")
from utils import add_statistics

"""
Initializing statistics df
"""

df_statistics = pd.DataFrame(columns=["nonnull_values_count",
                                        "min",
                                        "0.05_quantile", "0.25_quantile",
                                        "0.5_quantile", "0.75_quantile",
                                        "0.95_quantile",
                                        "max"
                                      ]
                             )

merged_datasets =\
    geopandas.read_file("../../30_creating_single_geojson_file_with_biomass_labels/output/merged_datasets.geojson")

df_statistics = add_statistics(input_geo_df=merged_datasets,
                               column="measured_biomass_kg_ha",
                               source_name="merged_datasets",
                               output_df= df_statistics)

df_statistics.to_csv("./output/statistics.csv")

