#!/usr/bin/env python3

import os
import sys
import argparse

import geopandas
import pandas as pd
from datetime import datetime, timezone


parser = argparse.ArgumentParser(description="Temporal train/val/test split.")
parser.add_argument(
    "--ml-dataset-path",
    type=str,
    default="../../../ml_dataset/output/rothamsted/dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet",
)
parser.add_argument(
    "--date-column",
    type=str,
    default="measurement_date",
)
parser.add_argument("--train-start", type=str, default="2018-01-01")
parser.add_argument("--train-end", type=str, default="2021-12-31")
parser.add_argument("--val-start", type=str, default="2022-02-01")
parser.add_argument("--val-end", type=str, default="2023-03-01")
parser.add_argument("--test-start", type=str, default="2023-04-01")
parser.add_argument("--test-end", type=str, default="2024-12-31")
parser.add_argument(
    "--output-train",
    type=str,
    default="./output/train.parquet",
)
parser.add_argument(
    "--output-val",
    type=str,
    default="./output/val.parquet",
)
parser.add_argument(
    "--output-test",
    type=str,
    default="./output/test.parquet",
)
args = parser.parse_args()


"""
Read ML dataset
"""
ml_dataset = geopandas.read_parquet(args.ml_dataset_path)

biomass_measurements_date_column = args.date_column

ml_dataset[biomass_measurements_date_column] = pd.to_datetime(
    ml_dataset[biomass_measurements_date_column],
    utc=True
)


"""
Train, Val and test split
"""

train_start = datetime.fromisoformat(args.train_start).replace(tzinfo=timezone.utc)
train_end = datetime.fromisoformat(args.train_end).replace(tzinfo=timezone.utc)

val_start = datetime.fromisoformat(args.val_start).replace(tzinfo=timezone.utc)
val_end = datetime.fromisoformat(args.val_end).replace(tzinfo=timezone.utc)

test_start = datetime.fromisoformat(args.test_start).replace(tzinfo=timezone.utc)
test_end = datetime.fromisoformat(args.test_end).replace(tzinfo=timezone.utc)


train = ml_dataset[
    (ml_dataset[biomass_measurements_date_column] >= train_start) &
    (ml_dataset[biomass_measurements_date_column] <= train_end)
]

val = ml_dataset[
    (ml_dataset[biomass_measurements_date_column] >= val_start) &
    (ml_dataset[biomass_measurements_date_column] <= val_end)
]

test = ml_dataset[
    (ml_dataset[biomass_measurements_date_column] >= test_start) &
    (ml_dataset[biomass_measurements_date_column] <= test_end)
]


"""
Save to file
"""

os.makedirs(os.path.dirname(args.output_train), exist_ok=True)
os.makedirs(os.path.dirname(args.output_val), exist_ok=True)
os.makedirs(os.path.dirname(args.output_test), exist_ok=True)

train.to_parquet(args.output_train)
val.to_parquet(args.output_val)
test.to_parquet(args.output_test)
