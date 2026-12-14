import os
import sys

import geopandas
import pandas as pd
import matplotlib.pyplot as plt


sys.path.append("../../../preprocessing/10_exploring_geojson_files/")
from utils import add_statistics

"""
Read data
"""

training = (
    geopandas.read_file("../../30_train_test_val_split/10_training_set/output/training.geojson")
)

validation = (
    geopandas.read_file("../../30_train_test_val_split/20_validation_set/output/validation.geojson")
)

test = (
    geopandas.read_file("../../30_train_test_val_split/30_test_set/output/test.geojson")
)

"""
Transform temporal column to datetime and sorting values
"""

date_column = "measurement_date"

training[date_column] = (
    pd.to_datetime(training[date_column]))
training.sort_values(by=date_column, inplace=True)

validation[date_column] = (
    pd.to_datetime(validation[date_column]))
validation.sort_values(by=date_column, inplace=True)

test[date_column] = (
    pd.to_datetime(test[date_column]))
test.sort_values(by=date_column, inplace=True)


"""
Generate statistics
"""
columns = ["nonnull_values_count", "min", "0.05_quantile", "0.25_quantile",
           "0.5_quantile", "0.75_quantile", "0.95_quantile", "max"]
df_statistics = pd.DataFrame(columns=columns)
df_statistics = add_statistics(input_geo_df=training,
                               column=date_column,
                               source_name="training",
                               output_df= df_statistics)
df_statistics = add_statistics(input_geo_df=validation,
                               column=date_column,
                               source_name="validation",
                               output_df= df_statistics)
df_statistics = add_statistics(input_geo_df=test,
                               column=date_column,
                               source_name="test",
                               output_df= df_statistics)

df_statistics[columns[1:]] = (
    df_statistics[columns[1:]].apply(lambda x: pd.to_datetime(x, utc=True)))

df_statistics[columns[1:]] = df_statistics[columns[1:]].apply(
    lambda x: x.dt.strftime('%Y-%m-%d %H:%M')
)

df_statistics.to_csv("./output/statistics.csv")
