import os
import sys

import geopandas
import pandas as pd
import matplotlib.pyplot as plt


"""
Read data
"""

input_folder = "../20_cleaning_geojson_files/output/"

agrinet_geo_df = geopandas.read_file(
    os.path.join(input_folder, "agrinet.geojson")
)

ruumi_diligent_geo_df = geopandas.read_file(
    os.path.join(input_folder,
                 "ruumi_diligent.geojson")
)

ruumi_unknown_diligence_geo_df = geopandas.read_file(
    os.path.join(input_folder,
                 "ruumi_unknown_diligence.geojson")
)

"""
Add source column
"""
agrinet_geo_df["source"] = "agrinet"
ruumi_diligent_geo_df["source"] = "ruumi_diligent"
ruumi_unknown_diligence_geo_df["source"] = "ruumi_unknown_diligence"

"""
Merge the three datasets and create a single geojson file
"""

df_list = [agrinet_geo_df, ruumi_diligent_geo_df,
           ruumi_unknown_diligence_geo_df]
merged_df = geopandas.GeoDataFrame(pd.concat(df_list, ignore_index=True),
                                   crs=df_list[0].crs)
merged_df.to_file("./output/merged_datasets.geojson", driver='GeoJSON')
