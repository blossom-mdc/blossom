import sys
import os

import json

import geopandas
import pandas as pd
import datetime
import matplotlib.pyplot as plt


"""
Read ML training dataset
"""
ml_training_dataset =\
    geopandas.read_file(
        "../../../train_test_split/ruumi/40_ruumi_sar_and_optical/output/ml_training_data.geojson"
    )

ml_validation_dataset =\
    geopandas.read_file(
        "../../../train_test_split/ruumi/40_ruumi_sar_and_optical/output/ml_validation_data.geojson"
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
Make histograms
"""

for column in columns:
    ml_training_dataset[[column]].hist(bins=20)
    plt.savefig('./output/{}_training.png'.format(column))

for column in columns:
    ml_validation_dataset[[column]].hist(bins=20)
    plt.savefig('./output/{}_validation.png'.format(column))