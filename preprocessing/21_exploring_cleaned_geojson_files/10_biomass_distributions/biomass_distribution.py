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

"""
Agrinet .geojson file exploration
"""
agrinet_geo_df =\
    geopandas.read_file("../../20_cleaning_geojson_files/output/agrinet.geojson")

df_statistics = add_statistics(input_geo_df=agrinet_geo_df,
                               column="measured_biomass_kg_ha",
                               source_name="agrinet",
                               output_df= df_statistics)

agrinet_geo_df[["measured_biomass_kg_ha"]].hist()
plt.savefig('./output/agrinet_biomass_measurements_histogram.png')

"""
Ruumi diligent .geojson file exploration
"""
ruumi_diligent_geo_df = geopandas.read_file(
    "../../20_cleaning_geojson_files/output/ruumi_diligent.geojson")

df_statistics = add_statistics(input_geo_df=ruumi_diligent_geo_df,
                               column="measured_biomass_kg_ha",
                               source_name="ruumi diligent",
                               output_df= df_statistics)

ruumi_diligent_geo_df[["measured_biomass_kg_ha"]].hist()
plt.savefig('./output/ruumi_diligent_biomass_measurements_histogram.png')

"""
Ruumi unknown diligence .geojson file exploration
"""
ruumi_unknown_diligence_geo_df = (
    geopandas.read_file(
        "../../20_cleaning_geojson_files/output/ruumi_unknown_diligence.geojson"
    )
)

df_statistics = add_statistics(input_geo_df=ruumi_unknown_diligence_geo_df,
                               column="measured_biomass_kg_ha",
                               source_name="ruumi unknown diligence",
                               output_df= df_statistics)

ruumi_unknown_diligence_geo_df[["measured_biomass_kg_ha"]].hist()
plt.savefig('./output/ruumi_uknown_diligence_biomass_measurements_histogram.png')

"""
Save statistics to csv
"""

df_statistics.to_csv("./output/statistics.csv")

