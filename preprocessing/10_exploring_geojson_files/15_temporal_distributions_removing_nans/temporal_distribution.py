import os
import sys

import geopandas
import pandas as pd
import matplotlib.pyplot as plt


sys.path.append("../")
from utils import add_statistics

"""
Read data
"""
input_folder = "../00_input_geojson_files/"

agrinet_geo_df = geopandas.read_file(
    os.path.join(input_folder, "merged_biomass_data_Agrinet.geojson")
)

ruumi_diligent_geo_df = geopandas.read_file(
    os.path.join(input_folder,
                 "diligent_farmers_2025-05-13T11_54_18_diligent_farmers.geojson")
)


ruumi_unknown_diligence_geo_df = geopandas.read_file(
    os.path.join(input_folder,
                 "ruumidiligence_unknown_2025-05-19T15_37_54.7270_ruumidiligence_unknown.geojson")
)

"""
Removing rows for which biomass is NaN
"""

agrinet_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                      inplace=True)
ruumi_diligent_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                             inplace=True)
ruumi_unknown_diligence_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                                      inplace=True)

"""
Transform temporal column to datetime
"""

date_column = "measurement_date"

agrinet_geo_df[date_column] = (
    pd.to_datetime(agrinet_geo_df[date_column]))
agrinet_geo_df.sort_values(by=date_column, inplace=True)


ruumi_diligent_geo_df[date_column] = (
    pd.to_datetime(ruumi_diligent_geo_df[date_column]))
ruumi_diligent_geo_df.sort_values(by=date_column, inplace=True)


ruumi_unknown_diligence_geo_df[date_column] = (
    pd.to_datetime(ruumi_unknown_diligence_geo_df[date_column]))
ruumi_unknown_diligence_geo_df.sort_values(by=date_column, inplace=True)


"""
Generate statistics
"""
columns = ["nonnull_values_count", "min", "0.05_quantile", "0.25_quantile",
           "0.5_quantile", "0.75_quantile", "0.95_quantile", "max"]
df_statistics = pd.DataFrame(columns=columns)

df_statistics = add_statistics(input_geo_df=agrinet_geo_df,
                               column=date_column,
                               source_name="agrinet",
                               output_df= df_statistics)

df_statistics = add_statistics(input_geo_df=ruumi_diligent_geo_df,
                               column=date_column,
                               source_name="ruumi diligent",
                               output_df= df_statistics)

df_statistics = add_statistics(input_geo_df=ruumi_unknown_diligence_geo_df,
                               column=date_column,
                               source_name="ruumi unknown diligence",
                               output_df= df_statistics)


df_statistics[columns[1:]] = (
    df_statistics[columns[1:]].apply(lambda x: pd.to_datetime(x, utc=True)))

df_statistics[columns[1:]] = df_statistics[columns[1:]].apply(
    lambda x: x.dt.strftime('%Y-%m-%d %H:%M')
)

df_statistics.to_csv("./output/statistics.csv")
