#!/usr/bin/env python3

import os
import sys
import argparse
import json
from pathlib import Path

import pandas as pd
import geopandas

from sklearn import preprocessing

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
           "rvi_median", "cr_median", "rvi_std", "cr_std", "mean_slope_deg",
           "soil_moisture"]

"""
Parse args
"""
parser = argparse.ArgumentParser(description="Train biomass models on Rothamsted dataset.")
parser.add_argument("--train-path",  type=str,
    default="../../../train_test_split/rothamsted/20_rothamsted_only_sar/output/train.parquet",
    help="Path to training dataset parquet",
)
parser.add_argument("--val-path", type=str,
    default="../../../train_test_split/rothamsted/20_rothamsted_only_sar/output/val.parquet",
    help="Path to validation dataset parquet",
)
parser.add_argument("--test-path",  type=str,
    default="../../../train_test_split/rothamsted/20_rothamsted_only_sar/output/test.parquet",
    help="Path to test dataset parquet",
)
parser.add_argument("--output_path", type=str,
    default="./output/",
    help="Output path."
    )
args = parser.parse_args()


"""
Read ML training and validation datasets
"""
train_full = geopandas.read_parquet(args.train_path)
val_full = geopandas.read_parquet(args.val_path)
test_full = geopandas.read_parquet(args.test_path)

train_full = pd.concat([train_full, test_full], ignore_index=True, sort=False)

train_full = train_full[train_full["measured_biomass_kg_ha"]<=5000]
val_full = val_full[val_full["measured_biomass_kg_ha"]<=5000]
print("Filtered biomass values to be below 5000.")

Path(args.output_path).mkdir(parents=True, exist_ok=True)
output_folder_train = os.path.join(args.output_path, "training")
Path(output_folder_train).mkdir(parents=True, exist_ok=True)
output_folder_val = os.path.join(args.output_path, "validation")
Path(output_folder_val).mkdir(parents=True, exist_ok=True)

s1_orbits = ["all", "ascending", "descending"]
df_results = pd.DataFrame({"setting":[], "rmse_val": [], "rmse_difference_train_val": [], "interval_coverage_val": []})
for orbit in s1_orbits:
    # selecting train/val data
    if orbit == "ascending":
        train = train_full[train_full['sat:orbit_state']=="ascending"]
        val = val_full[val_full["sat:orbit_state"] == "ascending"]
    elif orbit == "descending":
        train = train_full[train_full["sat:orbit_state"] == "descending"]
        val = val_full[val_full["sat:orbit_state"] == "descending"]
    elif orbit == "all":
        train = train_full.copy(deep=True)
        val = val_full.copy(deep=True)

    # Drop na (for gradient boosting)
    train = train[features + ["geometry", "measurement_date",
                              "measured_biomass_kg_ha"]].dropna()
    val = val[features + ["geometry", "measurement_date",
                          "measured_biomass_kg_ha"]].dropna()

    #Scale features
    features_scaler = preprocessing.MinMaxScaler()
    features_scaler.fit(train[features])
    train[features] = features_scaler.transform(train[features])
    val[features] = features_scaler.transform(val[features])

    hyperparameters_trials = [{"max_depth": 1,
                               "n_estimators": 200,
                               "min_samples_split": 10},
                              {"max_depth": 2,
                               "n_estimators": 100,
                               "min_samples_split": 10},
                              {"max_depth": 2,
                               "n_estimators": 200,
                               "min_samples_split": 10},
                              {"max_depth": 2,
                               "n_estimators": 200,
                               "min_samples_split": 50}
                              ]
    for hyperparameters in hyperparameters_trials:
        #Train model
        # Point prediction (squared error, i.e. conditional mean)
        model = build_model(hyperparameters)
        model.fit(train[features], train["measured_biomass_kg_ha"])

        # Quantile regression: one model per quantile (5%, 50%, 95%)
        quantile_models = fit_quantile_models(hyperparameters, train[features], train["measured_biomass_kg_ha"])

        #Predicting with the fitted model
        predicted_biomass_training = model.predict(train[features])
        quantiles_training = predict_quantiles(quantile_models, train[features])
        predicted_biomass_validation = model.predict(val[features])
        quantiles_validation = predict_quantiles(quantile_models, val[features])


        #Evaluation with metrics and plots used in thomas' notebook
        metrics_train = evaluation(y_true=train["measured_biomass_kg_ha"].values,
                             y_pred=predicted_biomass_training.flatten(),
                             quantile_predictions=quantiles_training,
                             dataset=f"training_{orbit}",
                             title= "",
                             output_path=os.path.join(
                                 output_folder_train,
                                 "density_plot_{}_dataset_{}".format(
                                     orbit,
                                     json.dumps(hyperparameters)
                                 )
                             )
                                   )

        metrics_val = evaluation(y_true=val["measured_biomass_kg_ha"].values,
                                   y_pred=predicted_biomass_validation.flatten(),
                                   quantile_predictions=quantiles_validation,
                                   dataset=f"validation_{orbit}",
                                   title="",
                                   output_path=os.path.join(
                                       output_folder_val,
                                       "density_plot_{}_dataset_{}".format(
                                           orbit,
                                           json.dumps(hyperparameters)
                                       )
                                   )
                                   )
        df_one_trial = pd.DataFrame({"setting": [orbit + "_" + json.dumps(hyperparameters)],
                                     "rmse_val": [metrics_val["rmse"]],
                                     "rmse_difference_train_val": [metrics_val["rmse"] - metrics_train["rmse"]],
                                     "interval_coverage_val": [metrics_val["interval_coverage"]]}
                                    )
        df_results = pd.concat([df_results, df_one_trial])

    del train
    del val

df_results.to_csv(os.path.join(args.output_path,"results.csv"))
