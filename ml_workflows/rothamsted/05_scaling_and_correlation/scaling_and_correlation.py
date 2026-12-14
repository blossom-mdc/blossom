import json

import pandas as pd
import geopandas

import matplotlib.pyplot as plt

import seaborn as sns
from sklearn import preprocessing


"""
Read ML training dataset
"""
train = geopandas.read_parquet(
    "../../../train_test_split/rothamstead/30_rothamsted_sar_and_optical/output/train.parquet"
)

val =\
    geopandas.read_parquet(
        "./../../train_test_split/rothamstead/30_rothamsted_sar_and_optical/output/val.parquet"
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

"""
Scaling
"""
plt.figure(figsize=(10, 10), dpi=100)
cmap = sns.diverging_palette(230, 20, as_cmap=True)
sns.heatmap(val[columns].corr(),
            vmin=-1, vmax=1, annot=True, cmap=cmap)
plt.tight_layout()
plt.savefig('./output/correlation_validation_before_scaling.png')
plt.clf()

minmax_scaler = preprocessing.MinMaxScaler()
minmax_scaler.fit(train[columns])

scaled_training = minmax_scaler.transform(train[columns])
scaled_validation = minmax_scaler.transform(val[columns])

scaled_training = pd.DataFrame(data=scaled_training, columns=columns)
scaled_validation = pd.DataFrame(data=scaled_validation, columns=columns)

"""
Checking correlation
"""
plt.figure(figsize=(10, 10), dpi=100)
cmap = sns.diverging_palette(230, 20, as_cmap=True)
sns.heatmap(scaled_training.corr(), vmin=-1, vmax=1, annot=True,
            cmap=cmap)
plt.tight_layout()
plt.savefig('./output/correlation_training.png')
plt.clf()

plt.figure(figsize=(10, 10), dpi=100)
cmap = sns.diverging_palette(230, 20, as_cmap=True)
sns.heatmap(scaled_validation.corr(), vmin=-1, vmax=1, annot=True,
            cmap=cmap)
plt.tight_layout()
plt.savefig('./output/correlation_validation.png')
plt.clf()

