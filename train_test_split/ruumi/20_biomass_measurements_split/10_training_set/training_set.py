import sys
import os

import geopandas
import pandas as pd
import datetime


sys.path.append("../")
from utils import read_data_from_clusters, get_data_from_full_data_from_dataset

"""
Read data
"""

merged_dataset =\
    geopandas.read_file("../../../../preprocessing/30_creating_single_geojson_file_with_biomass_labels/output/merged_datasets.geojson")
date_column = "measurement_date"
merged_dataset[date_column] = pd.to_datetime(merged_dataset[date_column], utc=True)

agrinet_geo_df = merged_dataset[merged_dataset["source"]=="agrinet"]
ruumi_diligent_geo_df = merged_dataset[merged_dataset["source"]=="ruumi_diligent"]
ruumi_unknown_diligence_geo_df = merged_dataset[merged_dataset["source"]=="ruumi_unknown_diligence"]


"""
Few more important settings
"""
biomass_column = "measured_biomass_kg_ha"
geometry_column = "geometry"
cluster_geometry_column = "wkt_geom"
columns_to_read = {"cluster_geometry": cluster_geometry_column}
columns_to_merge_on = [geometry_column]
clusters_path = "../../10_clusters_biomass_measurements_ods_files/"
"""
Initializing 
"""
columns = merged_dataset.columns
training = geopandas.GeoDataFrame(columns=columns, geometry=geometry_column)

"""
Adding agrinet data
"""
training = geopandas.GeoDataFrame(pd.concat([training, agrinet_geo_df],
                                            ignore_index=True),
                                   crs=agrinet_geo_df.crs)
"""
Adding ruumi unknown diligence to train
"""
ruumi_unknown_diligence_ireland_train_validation_cluster_data = (
    read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_ireland_train_and_validation.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
)
ruumi_unknown_diligence_ireland_train_validation = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_ireland_train_validation_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    )
)
ruumi_unknown_diligence_ireland_train = (
    ruumi_unknown_diligence_ireland_train_validation[
        ruumi_unknown_diligence_ireland_train_validation[
            date_column
        ]<=datetime.datetime(year=2021, month=9, day=22,
                             tzinfo=datetime.timezone.utc)
    ]
)
training = geopandas.GeoDataFrame(
    pd.concat([training, ruumi_unknown_diligence_ireland_train],
              ignore_index=True),
    crs=training.crs
)
"""
Add ruumi diligent from england
"""

ruumi_diligent_south_west_england_train_cluster_data = (
    read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_diligent_south_west_england_train.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
)
ruumi_diligent_south_west_england_train = (
    get_data_from_full_data_from_dataset(
        ruumi_diligent_south_west_england_train_cluster_data,
        ruumi_diligent_geo_df,
        columns_to_merge_on
    ))
training = geopandas.GeoDataFrame(
    pd.concat([training, ruumi_diligent_south_west_england_train],
              ignore_index=True),
    crs=training.crs
)
"""
Saving to file
"""
training.to_file("./output/training.geojson", driver='GeoJSON')
