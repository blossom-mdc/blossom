#!/usr/bin/env python3

import sys
import os
import argparse
import json

from pathlib import Path

import pandas as pd
import geopandas

from sklearn import preprocessing
from sklearn.ensemble import RandomForestRegressor

from sklearn.linear_model import LinearRegression

sys.path.append("../../")
from utils import (evaluation, time_series_plots, build_model,
                   fit_quantile_models, predict_quantiles)

"""
Read features set
"""

features = ["vv_db_median", "vh_db_median",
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
           "reflectance_B2_median", "reflectance_B3_median", "reflectance_B4_median", "reflectance_B5_median", "reflectance_B6_median", "reflectance_B8_median", "reflectance_B11_median", "reflectance_B12_median",
           "reflectance_B2_std", "reflectance_B3_std", "reflectance_B4_std", "reflectance_B5_std", "reflectance_B6_std", "reflectance_B8_std", "reflectance_B11_std", "reflectance_B12_std",
            ]

"""
Parse args
"""
parser = argparse.ArgumentParser(description="Train biomass models on Rothamsted dataset.")
parser.add_argument(
    "--train-path", type=str,
    default="../../../train_test_split/ruumi/40_ruumi_sar_and_optical/output/ml_training_data.parquet",
    help="Path to training dataset parquet",
)
parser.add_argument(
    "--val-path", type=str,
    default="../../../train_test_split/ruumi/40_ruumi_sar_and_optical/output/ml_validation_data.parquet",
    help="Path to validation dataset parquet",
)
parser.add_argument(
    "--test-path", type=str,
    default="../../../train_test_split/ruumi/40_ruumi_sar_and_optical/output/ml_test_data.parquet",
    help="Path to test dataset parquet",
)
parser.add_argument(
    "--rothamsted-full-path", type=str,
    default="../../../ml_dataset/output/rothamsted/dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
    help="Path to the full rothamsted dataset parquet",
)
parser.add_argument(
    "--output_path", type=str,
    default="./output/",
    help="Output path."
    )
args = parser.parse_args()

output_folder = args.output_path
Path(output_folder).mkdir(parents=True, exist_ok=True)
"""
Read datasets
"""
ml_training_dataset_full = geopandas.read_parquet(args.train_path)
ml_validation_dataset_full = geopandas.read_parquet(args.val_path)
ml_test_dataset_full = geopandas.read_parquet(args.test_path)
rothamsted_full = geopandas.read_parquet(args.rothamsted_full_path)

biomass_measurements_date_column = "measurement_date"
rothamsted_full[biomass_measurements_date_column] = (
    pd.to_datetime(rothamsted_full[biomass_measurements_date_column],
                   utc=True))

"""
Remove default 1500 value for the biomass 
"""
ml_training_dataset_full = ml_training_dataset_full[
    ml_training_dataset_full.measured_biomass_kg_ha != 1500]
ml_validation_dataset_full = ml_validation_dataset_full[
    ml_validation_dataset_full.measured_biomass_kg_ha != 1500]

ml_test_dataset_full = ml_test_dataset_full[
    ml_test_dataset_full.measured_biomass_kg_ha != 1500]

"""
Distinguishing orbits
"""
s1_orbits = ["all", "ascending", "descending"]
df_results = pd.DataFrame({"setting":[], "rmse_val": [], "rmse_difference_train_val": [], "interval_coverage_val": []})
for orbit in s1_orbits:
    # selecting train/val data
    if orbit == "ascending":
        train = ml_training_dataset_full[ml_training_dataset_full['sat:orbit_state']=="ascending"]
        val = ml_validation_dataset_full[ml_validation_dataset_full["sat:orbit_state"] == "ascending"]
        test = ml_test_dataset_full[ml_test_dataset_full["sat:orbit_state"] == "ascending"]
        rothamsted = rothamsted_full[rothamsted_full["sat:orbit_state"] == "ascending"]
    elif orbit == "descending":
        train = ml_training_dataset_full[ml_training_dataset_full['sat:orbit_state'] == "descending"]
        val = ml_validation_dataset_full[ml_validation_dataset_full["sat:orbit_state"] == "descending"]
        test = ml_test_dataset_full[ml_test_dataset_full["sat:orbit_state"] == "descending"]
        rothamsted = rothamsted_full[rothamsted_full["sat:orbit_state"] == "descending"]
    elif orbit == "all":
        train = ml_training_dataset_full.copy(deep=True)
        val = ml_validation_dataset_full.copy(deep=True)
        test = ml_test_dataset_full.copy(deep=True)
        rothamsted = rothamsted_full.copy(deep=True)

    # Drop nan for gradient boosting
    train = train[features + ["geometry", "measurement_date",
                              "measured_biomass_kg_ha"]].dropna()
    val = val[features + ["geometry", "measurement_date",
                          "measured_biomass_kg_ha"]].dropna()
    test = test[features + ["geometry", "measurement_date",
                          "measured_biomass_kg_ha"]].dropna()
    rothamsted = rothamsted[features + ["geometry", "measurement_date",
                          "measured_biomass_kg_ha"]].dropna()

    # Scale features
    normal_features = ["vv_db_median",
                       "vh_db_median",
                       "reflectance_B7_median"]
    non_normal_features = ['local_incidence_angle_median',
                           "local_incidence_angle_std",
                           "vv_db_std", "vh_db_std",
                           "soil_moisture",
                           "ndvi_median", "evi_median",
                           "ndmi_median",
                           "evi_std", "ndvi_std",
                           "ndmi_std",
                           "reflectance_B7_std",
                           ]

    standard_scaler_features = preprocessing.StandardScaler()
    standard_scaler_features.fit(train[normal_features])
    train[normal_features] = (
        standard_scaler_features.transform(train[normal_features]))
    val[normal_features] = (
        standard_scaler_features.transform(val[normal_features]))
    test[normal_features] = (
        standard_scaler_features.transform(test[normal_features]))
    rothamsted[normal_features] = (
        standard_scaler_features.transform(rothamsted[normal_features]))

    power_transformer_features = preprocessing.StandardScaler()
    power_transformer_features.fit(train[non_normal_features])
    train[non_normal_features] = (
        power_transformer_features.transform(train[non_normal_features]))
    val[non_normal_features] = (
        power_transformer_features.transform(val[non_normal_features]))
    test[non_normal_features] = (
        power_transformer_features.transform(test[non_normal_features]))
    rothamsted[non_normal_features] = (
        power_transformer_features.transform(rothamsted[non_normal_features]))

    hyperparameters_trials = [{"max_depth": 2,
                               "n_estimators": 100,
                               "min_samples_split": 100}]

    for hyperparameters in hyperparameters_trials:
        # Train model
        # Point prediction (squared error, i.e. conditional mean)
        model = build_model(hyperparameters)
        model.fit(train[features], train["measured_biomass_kg_ha"])

        # Quantile regression: one model per quantile (5%, 50%, 95%)
        quantile_models = fit_quantile_models(hyperparameters, train[features], train["measured_biomass_kg_ha"])

        # Predicting with the fitted model
        predicted_biomass_training = model.predict(train[features])
        quantiles_training = predict_quantiles(quantile_models, train[features])
        predicted_biomass_validation = model.predict(val[features])
        quantiles_validation = predict_quantiles(quantile_models, val[features])
        predicted_biomass_test = model.predict(test[features])
        quantiles_test = predict_quantiles(quantile_models, test[features])
        predicted_biomass_roathmstead = model.predict(rothamsted[features])
        quantiles_roathmstead = predict_quantiles(quantile_models, rothamsted[features])

        # Evaluation with metrics and plots used in thomas' notebook
        metrics_train = evaluation(
            y_true=train["measured_biomass_kg_ha"].values,
            y_pred=predicted_biomass_training,
            quantile_predictions=quantiles_training,
            dataset="train_{}".format(orbit),
            title="",
            output_path=os.path.join(
                args.output_path,
                "density_plot_{}_{}_dataset.png".format("training", orbit)
            )
        )
        metrics_val = evaluation(
            y_true=val["measured_biomass_kg_ha"].values,
            y_pred=predicted_biomass_validation,
            quantile_predictions=quantiles_validation,
            dataset="validation_{}".format(orbit),
            title="",
            output_path=os.path.join(
                args.output_path,
                "density_plot_{}_{}_dataset.png".format("validation", orbit))
        )
        _ = evaluation(y_true=test["measured_biomass_kg_ha"].values,
                       y_pred=predicted_biomass_test,
                       quantile_predictions=quantiles_test,
                       dataset="test_{}".format(orbit),
                       title="",
                       output_path=os.path.join(
                           args.output_path,
                           "density_plot_{}_{}_dataset.png".format("test", orbit))
                       )
        _ = evaluation(y_true=rothamsted["measured_biomass_kg_ha"].values,
                       y_pred=predicted_biomass_roathmstead,
                       quantile_predictions=quantiles_roathmstead,
                       dataset="rothamsted_{}".format(orbit),
                       title="",
                       output_path=os.path.join(
                           args.output_path,
                           "density_plot_{}_{}_dataset.png".format("rothamsted", orbit))
                       )
        df_one_trial = pd.DataFrame({"setting": [orbit + "_" + json.dumps(hyperparameters)],
                                     "rmse_val": [metrics_val["rmse"]],
                                     "rmse_difference_train_val": [metrics_val["rmse"] - metrics_train["rmse"]],
                                     "interval_coverage_val": [metrics_val["interval_coverage"]]})
        df_results = pd.concat([df_results, df_one_trial])

    del train
    del val
    del test
    del rothamsted

df_results.to_csv(os.path.join(output_folder,"results.csv"))
