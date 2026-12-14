import sys

import geopandas
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append("../../../preprocessing/10_exploring_geojson_files/")
from utils import add_statistics


"""
Reading  geojson files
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
Counting and making statistics on non null measurements per fields 
for the merged dataset
"""

quantiles = [0, .05, .25, .5, .75, .95, 1]
geometry_column = "geometry"

non_null_entries_per_field_quantiles_training = (
    training[[geometry_column]].groupby(
        [training[geometry_column].to_wkt()], as_index=False
    ).count().quantile(quantiles))
non_null_entries_per_field_quantiles_training.rename(columns={geometry_column:"training"},
                         inplace=True)

non_null_entries_per_field_quantiles_validation = (
    validation[[geometry_column]].groupby(
        [validation[geometry_column].to_wkt()], as_index=False
    ).count().quantile(quantiles))
non_null_entries_per_field_quantiles_validation.rename(columns={geometry_column:"validation"},
                         inplace=True)


non_null_entries_per_field_quantiles_test = (
    test[[geometry_column]].groupby(
        [test[geometry_column].to_wkt()], as_index=False
    ).count().quantile(quantiles))
non_null_entries_per_field_quantiles_test.rename(columns={geometry_column:"test"},
                         inplace=True)

"""
Concatenating the statistics of the three datasets and saving the result
"""
df_statistics = pd.concat(
    [non_null_entries_per_field_quantiles_training,
     non_null_entries_per_field_quantiles_validation,
     non_null_entries_per_field_quantiles_test],
    axis=1
)

df_statistics.to_csv("./output/statistics.csv")
