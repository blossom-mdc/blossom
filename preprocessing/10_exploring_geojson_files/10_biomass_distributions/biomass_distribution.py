import sys


import geopandas
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append("../")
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

"""
Agrinet .geojson file exploration
"""
agrinet_geo_df =\
    geopandas.read_file("../00_input_geojson_files/merged_biomass_data_Agrinet.geojson")

df_statistics = add_statistics(input_geo_df=agrinet_geo_df,
                               column="measured_biomass_kg_ha",
                               source_name="agrinet",
                               output_df= df_statistics)

"""
Ruumi diligent .geojson file exploration
"""
ruumi_diligent_geo_df = geopandas.read_file(
    "../00_input_geojson_files/diligent_farmers_2025-05-13T11_54_18_diligent_farmers.geojson")

df_statistics = add_statistics(input_geo_df=ruumi_diligent_geo_df,
                               column="measured_biomass_kg_ha",
                               source_name="ruumi diligent",
                               output_df= df_statistics)

"""
Ruumi unknown diligence .geojson file exploration
"""
ruumi_unknown_diligence_geo_df = (
    geopandas.read_file(
        "../00_input_geojson_files/ruumidiligence_unknown_2025-05-19T15_37_54.7270_ruumidiligence_unknown.geojson"
    )
)

df_statistics = add_statistics(input_geo_df=ruumi_unknown_diligence_geo_df,
                               column="measured_biomass_kg_ha",
                               source_name="ruumi unknown diligence",
                               output_df= df_statistics)

"""
Save statistics to csv
"""

df_statistics.to_csv("./output/statistics.csv")
