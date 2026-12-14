import numpy as np
import pandas as pd
import geopandas


def read_data_from_clusters(path, cluster_geometry_column, columns_to_read,
                            dataset_geometry_column):
    """
    This function is tailored to read clusters from 
    """

    del cluster_geometry_column

    if len(columns_to_read) > 1:
        raise ValueError("One has to read only the geometry column, "
                         "otherwisethey case cause either extra column or buggy data selection")

    df = pd.read_excel(path, usecols=list(columns_to_read.values()))
    df[dataset_geometry_column] = (
        geopandas.GeoSeries.from_wkt(df[columns_to_read["cluster_geometry"]])
    )
    df.drop(columns=columns_to_read["cluster_geometry"],
            inplace=True)
    return df


def get_data_from_full_data_from_dataset(cluster_data, dataset, columns_to_merge_on):
    if len(columns_to_merge_on) > 1:
        raise ValueError("One has to read only the geometry column, "
                         "otherwise it can end up with buggy data selection")
    cluster_data.drop_duplicates(subset=columns_to_merge_on, inplace=True)
    df = dataset.merge(cluster_data, how="inner", on=columns_to_merge_on)
    return df
