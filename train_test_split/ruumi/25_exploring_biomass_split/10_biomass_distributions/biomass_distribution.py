import sys


import geopandas
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append("../../../preprocessing/10_exploring_geojson_files/")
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

training = (
    geopandas.read_file("../../30_train_test_val_split/10_training_set/output/training.geojson")
)
df_statistics = add_statistics(input_geo_df=training,
                               column="measured_biomass_kg_ha",
                               source_name="training",
                               output_df= df_statistics)
training[["measured_biomass_kg_ha"]].hist()
plt.savefig('./output/training.png')

validation = (
    geopandas.read_file("../../30_train_test_val_split/20_validation_set/output/validation.geojson")
)
df_statistics = add_statistics(input_geo_df=validation,
                               column="measured_biomass_kg_ha",
                               source_name="validation",
                               output_df= df_statistics)
validation[["measured_biomass_kg_ha"]].hist()
plt.savefig('./output/validation.png')

test = (
    geopandas.read_file("../../30_train_test_val_split/30_test_set/output/test.geojson")
)
df_statistics = add_statistics(input_geo_df=test,
                               column="measured_biomass_kg_ha",
                               source_name="test",
                               output_df= df_statistics)
test[["measured_biomass_kg_ha"]].hist()
plt.savefig('./output/test.png')

df_statistics.to_csv("./output/statistics.csv")
