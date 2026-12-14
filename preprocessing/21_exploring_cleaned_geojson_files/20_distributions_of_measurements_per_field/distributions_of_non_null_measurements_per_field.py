import sys


import geopandas
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append("../../10_exploring_geojson_files/")
from utils import add_statistics


"""
Initializing statistics df
"""

"""
Reading  geojson files
"""

agrinet_geo_df =\
    geopandas.read_file("../../20_cleaning_geojson_files/output/agrinet.geojson")

ruumi_diligent_geo_df = geopandas.read_file(
    "../../20_cleaning_geojson_files/output/ruumi_diligent.geojson")

ruumi_unknown_diligence_geo_df = (
    geopandas.read_file(
        "../../20_cleaning_geojson_files/output/ruumi_unknown_diligence.geojson"
    )
)

"""
Dropna on biomass
"""

agrinet_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                      inplace=True)
ruumi_diligent_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                             inplace=True)
ruumi_unknown_diligence_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                                      inplace=True)

"""
Counting and making statistics on non null measurements per fields 
for agrinet, ruumi diligent and ruumi unknown diligence
"""

quantiles = [0, .05, .25, .5, .75, .95, 1]
geometry_column = "geometry"


agrinet_non_null_entries_per_field_quantiles = (
    agrinet_geo_df[[geometry_column]].groupby(
        [agrinet_geo_df[geometry_column].to_wkt()], as_index=False
    ).count().quantile(quantiles))
agrinet_non_null_entries_per_field_quantiles.rename(columns={geometry_column:"agrinet"},
                         inplace=True)

ruumi_diligent_non_null_entries_per_field_quantiles = (
    ruumi_diligent_geo_df[[geometry_column]].groupby(
        [ruumi_diligent_geo_df[geometry_column].to_wkt()], as_index=False
    ).count().quantile(quantiles))
ruumi_diligent_non_null_entries_per_field_quantiles.rename(
    columns={geometry_column:"ruumi_diligent"}, inplace=True)


ruumi_unknown_diligence_non_null_entries_per_field_quantiles = (
    ruumi_unknown_diligence_geo_df[[geometry_column]].groupby(
        [ruumi_unknown_diligence_geo_df[geometry_column].to_wkt()], as_index=False
    ).count().quantile(quantiles))
ruumi_unknown_diligence_non_null_entries_per_field_quantiles.rename(
    columns={geometry_column:"ruumi_unknown_diligence"}, inplace=True)

"""
Concatenating the statistics of the three datasets and saving the result
"""

df_statistics = pd.concat(
    [agrinet_non_null_entries_per_field_quantiles,
     ruumi_diligent_non_null_entries_per_field_quantiles,
     ruumi_unknown_diligence_non_null_entries_per_field_quantiles],
    axis=1
)

df_statistics.to_csv("./output/statistics.csv")