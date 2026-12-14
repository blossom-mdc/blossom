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
biomass_column = "measured_biomass_kg_ha"
date_column = "measurement_date"
merged_dataset[date_column] = pd.to_datetime(merged_dataset[date_column], utc=True)

ruumi_diligent_geo_df = merged_dataset[merged_dataset["source"]=="ruumi_diligent"]
ruumi_unknown_diligence_geo_df = merged_dataset[merged_dataset["source"]=="ruumi_unknown_diligence"]


"""
Few more important settings
"""

geometry_column = "geometry"
cluster_geometry_column = "wkt_geom"
columns_to_read = {"cluster_geometry": cluster_geometry_column}
columns_to_merge_on = [geometry_column]
clusters_path = "../../10_clusters_biomass_measurements_ods_files/"

"""
Initializing 
"""
columns = merged_dataset.columns
validation =  geopandas.GeoDataFrame(columns=columns, geometry=geometry_column)

"""
ADDING ruumi diligent
"""

ruumi_diligent_england_validation_cluster_data = (
    read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_diligent_england_validation.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
)
ruumi_diligent_england_validation = (
    get_data_from_full_data_from_dataset(
        ruumi_diligent_england_validation_cluster_data,
        ruumi_diligent_geo_df,
        columns_to_merge_on
    ))
validation = geopandas.GeoDataFrame(
    pd.concat([validation, ruumi_diligent_england_validation],
              ignore_index=True),
    crs=ruumi_diligent_england_validation.crs
)
"""
Adding ruumi unknown diligence
"""

#britain
ruumi_unknown_diligence_britain_validation_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_britain_validation.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_britain_validation = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_britain_validation_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
validation = geopandas.GeoDataFrame(
    pd.concat([validation, ruumi_unknown_diligence_britain_validation],
              ignore_index=True),
    crs=validation.crs
)

#central england
ruumi_unknown_diligence_central_england_validation_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_central_england_validation.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_central_england_validation = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_central_england_validation_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
validation = geopandas.GeoDataFrame(
    pd.concat([validation, ruumi_unknown_diligence_central_england_validation],
              ignore_index=True),
    crs=validation.crs
)

#ireland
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
ruumi_unknown_diligence_ireland_validation = (
    ruumi_unknown_diligence_ireland_train_validation[
        ruumi_unknown_diligence_ireland_train_validation[
            date_column
        ]>=(datetime.datetime(year=2021, month=9, day=22,
                              tzinfo=datetime.timezone.utc) +
            datetime.timedelta(weeks=4)
            )
    ]
)
validation = geopandas.GeoDataFrame(
    pd.concat([validation, ruumi_unknown_diligence_ireland_validation],
              ignore_index=True),
    crs=validation.crs
)

# near cardiff
ruumi_unknown_diligence_near_cardiff_validation_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_near_cardiff_validation.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_near_cardiff_validation = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_near_cardiff_validation_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
validation = geopandas.GeoDataFrame(
    pd.concat([validation, ruumi_unknown_diligence_near_cardiff_validation],
              ignore_index=True),
    crs=validation.crs
)

#near milton keynes
ruumi_unknown_diligence_near_milton_keynes_validation_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_near_milton_keynes_validation.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_near_milton_keynes_validation = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_near_milton_keynes_validation_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
validation = geopandas.GeoDataFrame(
    pd.concat([validation, ruumi_unknown_diligence_near_milton_keynes_validation],
              ignore_index=True),
    crs=validation.crs
)

# near london
ruumi_unknown_diligence_south_of_london_validation_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_south_of_london_validation.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column
)
ruumi_unknown_diligence_south_of_london_validation = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_south_of_london_validation_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
validation = geopandas.GeoDataFrame(
    pd.concat([validation, ruumi_unknown_diligence_south_of_london_validation],
              ignore_index=True),
    crs=validation.crs
)
"""
Saving to file
"""

validation.to_file("./output/validation.geojson", driver='GeoJSON')
