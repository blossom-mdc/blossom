import sys


import geopandas
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append("../")
from utils import add_statistics


"""
Initializing statistics df
"""

df_statistics = pd.DataFrame(columns=["agrinet",
                                      "ruumi_diligent",
                                      "ruumi_unknown_diligence"
                                      ]
                             )

"""
Reading  geojson files
"""

agrinet_geo_df =\
    geopandas.read_file("../00_input_geojson_files/merged_biomass_data_Agrinet.geojson")

ruumi_diligent_geo_df = geopandas.read_file(
    "../00_input_geojson_files/diligent_farmers_2025-05-13T11_54_18_diligent_farmers.geojson")

ruumi_unknown_diligence_geo_df = (
    geopandas.read_file(
        "../00_input_geojson_files/ruumidiligence_unknown_2025-05-19T15_37_54.7270_ruumidiligence_unknown.geojson"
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
print(df_statistics)
df_statistics.to_csv("./output/statistics.csv")