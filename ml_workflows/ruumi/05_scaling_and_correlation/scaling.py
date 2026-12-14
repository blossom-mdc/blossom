import sys
import os
import json

import geopandas
import pandas as pd
import datetime
from sklearn import preprocessing
import matplotlib.pyplot as plt
import seaborn as sns


"""
Aux
"""

def scatter_plot(df, column_name_for_x_axis, column_name_for_y_axis, dataset):
    """
    dataset is a string that can be either training, validation or test
    """
    sns.scatterplot(data=df, x=column_name_for_x_axis,
                    y=column_name_for_y_axis)
    plt.title("{} dataset".format(dataset))
    plt.savefig('./output/{}_{}_{}_dataset.png'.format(
        column_name_for_x_axis, column_name_for_y_axis, dataset))
    plt.clf()


"""
Read ML training, validation and test datasets
"""
ml_training_dataset =\
    geopandas.read_file(
        "../../../train_test_split/ruumi/40_ruumi_sar_and_optical/output/ml_training_data.geojson"
    )

ml_validation_dataset =\
    geopandas.read_file(
        "../../../train_test_split/ruumi/40_ruumi_sar_and_optical/output//ml_validation_data.geojson"
    )

"""
Columns
"""
columns = ["vv_db_median", "vh_db_median",
           'local_incidence_angle_median',
           "vv_db_std", "vh_db_std",
           'local_incidence_angle_std',
           "ndvi_median",
           "ndmi_median",
           "evi_median",
           "reflectance_B7_median",
           "ndvi_std",
           "ndmi_std",
           "evi_std",
           "reflectance_B7_std",
           "soil_moisture",
            "reflectance_B2_median", "reflectance_B3_median", "reflectance_B4_median", "reflectance_B5_median",
            "reflectance_B6_median", "reflectance_B8_median", "reflectance_B11_median", "reflectance_B12_median",
            "reflectance_B2_std", "reflectance_B3_std", "reflectance_B4_std", "reflectance_B5_std",
            "reflectance_B6_std", "reflectance_B8_std", "reflectance_B11_std", "reflectance_B12_std",
            "measured_biomass_kg_ha"
            ]

features = [column for columns if column != "measured_biomass_kg_ha"]

"""
Drop NaN
"""
ml_training_dataset = ml_training_dataset[columns].dropna()
ml_validation_dataset = ml_validation_dataset[columns].dropna()

"""
Plotting correlation matrix in validation data before scaling
"""

cmap = sns.diverging_palette(230, 20, as_cmap=True)
sns.heatmap(ml_validation_dataset[columns].corr(),
            vmin=-1, vmax=1, annot=True, cmap=cmap)
plt.tight_layout()
plt.savefig('./output/correlation_validation_before_scaling.png')
plt.clf()

standard_scaler = preprocessing.StandardScaler()
standard_scaler.fit(ml_training_dataset[features])

features_scaled_training = standard_scaler.transform(ml_training_dataset[features])
features_scaled_validation = standard_scaler.transform(ml_validation_dataset[features])

features_scaled_training = pd.DataFrame(data=features_scaled_training, columns=features)
features_scaled_validation = pd.DataFrame(data=features_scaled_validation, columns=features)

for feature in features:
    features_scaled_training[[feature]].hist(bins=20)
    plt.savefig('./output/{}_scaled_training.png'.format(feature))
plt.clf()
for feature in features:
    features_scaled_validation[[feature]].hist(bins=20)
    plt.savefig('./output/{}_scaled_validation.png'.format(feature))
plt.clf()

"""
Scaling the target
"""
power_transformer = preprocessing.PowerTransformer()
power_transformer.fit(ml_training_dataset[["measured_biomass_kg_ha"]])

biomass_scaled_training = (
    power_transformer.transform(ml_training_dataset[["measured_biomass_kg_ha"]])
)
biomass_scaled_validation = (
    power_transformer.transform(ml_validation_dataset[["measured_biomass_kg_ha"]])
)

scaled_dataset_training = features_scaled_training.copy(deep=True)
scaled_dataset_training["biomass"] = biomass_scaled_training
scaled_dataset_training[["biomass"]].hist(bins=20)
plt.savefig('./output/biomass_scaled_training.png')

plt.clf()
scaled_dataset_validation = features_scaled_validation.copy(deep=True)
scaled_dataset_validation["biomass"] = biomass_scaled_validation
scaled_dataset_validation[["biomass"]].hist(bins=20)
plt.savefig('./output/biomass_scaled_validation.png')
plt.clf()



"""
Checking correlation
"""
cmap = sns.diverging_palette(230, 20, as_cmap=True)
sns.heatmap(scaled_dataset_training.corr(), vmin=-1, vmax=1, annot=True,
            cmap=cmap)
plt.tight_layout()
plt.savefig('./output/correlation_training.png')
plt.clf()

cmap = sns.diverging_palette(230, 20, as_cmap=True)
sns.heatmap(scaled_dataset_validation.corr(), vmin=-1, vmax=1, annot=True,
            cmap=cmap)
plt.tight_layout()
plt.savefig('./output/correlation_validation.png')
plt.clf()

"""
Scatter plots among features and among most correlated features and target
"""

scatter_plot(scaled_dataset_training, column_name_for_x_axis="vh_db_median",
             column_name_for_y_axis="vv_db_median", dataset="training")
scatter_plot(scaled_dataset_validation, column_name_for_x_axis="vh_db_median",
             column_name_for_y_axis="vv_db_median", dataset="validation")

scatter_plot(scaled_dataset_training, column_name_for_x_axis="vh_db_median",
             column_name_for_y_axis="biomass", dataset="training")
scatter_plot(scaled_dataset_validation, column_name_for_x_axis="vh_db_median",
             column_name_for_y_axis="biomass", dataset="validation")

scatter_plot(scaled_dataset_training, column_name_for_x_axis="vv_db_median",
             column_name_for_y_axis="biomass", dataset="training")
scatter_plot(scaled_dataset_validation, column_name_for_x_axis="vv_db_median",
             column_name_for_y_axis="biomass", dataset="validation")

