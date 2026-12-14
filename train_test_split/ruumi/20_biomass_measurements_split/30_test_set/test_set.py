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
test = geopandas.GeoDataFrame(columns=columns, geometry=geometry_column)

"""
Ruumi diligent
"""
# ireland
ruumi_diligent_ireland_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_diligent_ireland_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_diligent_ireland_test = (
    get_data_from_full_data_from_dataset(
        ruumi_diligent_ireland_test_cluster_data,
        ruumi_diligent_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_diligent_ireland_test],
              ignore_index=True),
    crs=ruumi_diligent_ireland_test.crs
)

# south west england
ruumi_diligent_south_west_england_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_diligent_south_west_england_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_diligent_south_west_england_test = (
    get_data_from_full_data_from_dataset(
        ruumi_diligent_south_west_england_test_cluster_data,
        ruumi_diligent_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_diligent_south_west_england_test],
              ignore_index=True),
    crs=test.crs
)

# west england
ruumi_diligent_west_england_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_diligent_west_england_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_diligent_west_england_test = (
    get_data_from_full_data_from_dataset(
        ruumi_diligent_west_england_test_cluster_data,
        ruumi_diligent_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_diligent_west_england_test],
              ignore_index=True),
    crs=test.crs
)

"""
Ruumi unknown diligence
"""

# between bath and london
ruumi_unknown_diligence_between_bath_and_london_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_between_bath_and_london_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_between_bath_and_london_test = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_between_bath_and_london_test_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_unknown_diligence_between_bath_and_london_test],
              ignore_index=True),
    crs=test.crs
)

# ireland
ruumi_unknown_diligence_ireland_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_ireland_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_ireland_test = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_ireland_test_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_unknown_diligence_ireland_test],
              ignore_index=True),
    crs=test.crs
)

# near gloucester
ruumi_unknown_diligence_near_gloucester_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_near_gloucester_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_near_gloucester_test = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_near_gloucester_test_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_unknown_diligence_near_gloucester_test],
              ignore_index=True),
    crs=test.crs
)

# near manchester
ruumi_unknown_diligence_near_manchester_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_near_manchester_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_near_manchester_test = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_near_manchester_test_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_unknown_diligence_near_manchester_test],
              ignore_index=True),
    crs=test.crs
)

# scotland
ruumi_unknown_diligence_scotland_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_scotland_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_scotland_test = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_scotland_test_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_unknown_diligence_scotland_test],
              ignore_index=True),
    crs=test.crs
)

#south of bristol
ruumi_unknown_diligence_south_of_bristol_test_cluster_data = read_data_from_clusters(
        path=os.path.join(clusters_path,
                          "ruumi_unknown_diligence_south_of_bristol_test.ods"),
        cluster_geometry_column=cluster_geometry_column,
        columns_to_read=columns_to_read,
        dataset_geometry_column=geometry_column)
ruumi_unknown_diligence_south_of_bristol_test = (
    get_data_from_full_data_from_dataset(
        ruumi_unknown_diligence_south_of_bristol_test_cluster_data,
        ruumi_unknown_diligence_geo_df,
        columns_to_merge_on
    ))
test = geopandas.GeoDataFrame(
    pd.concat([test, ruumi_unknown_diligence_south_of_bristol_test],
              ignore_index=True),
    crs=test.crs
)

"""
Saving to file
"""

test.to_file("./output/test.geojson", driver='GeoJSON')
