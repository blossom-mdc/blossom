#!/usr/bin/env python3

import os
import sys
import argparse

import geopandas
import pandas as pd
import datetime


parser = argparse.ArgumentParser(description="Split ML dataset into train/val/test.")

parser.add_argument("--ml-dataset-path", type=str,
    default="../../../ml_dataset/output/ruumi/dataset-all-buffer10-paired-biomass-s1-single-date-filtered.parquet",
)
parser.add_argument("--split-folder", type=str,
    default="../20_biomass_measurements_split/",
)
parser.add_argument("--training-file", type=str,
    default="10_training_set/output/training.geojson",
)
parser.add_argument("--validation-file", type=str,
    default="20_validation_set/output/validation.geojson",
)
parser.add_argument("--test-file", type=str,
    default="30_test_set/output/test.geojson",
)

parser.add_argument("--output-training-parquet", type=str,
    default="./output/ml_training_data.parquet",
)
parser.add_argument("--output-validation-parquet", type=str,
    default="./output/ml_validation_data.parquet",
)
parser.add_argument("--output-test-parquet", type=str,
    default="./output/ml_test_data.parquet",
)

args = parser.parse_args()


"""
Read ML dataset
"""
ml_dataset = geopandas.read_parquet(args.ml_dataset_path)


"""
Reading train, validation, test split
"""
train_test_val_split_folder = args.split_folder

training_set = geopandas.read_file(
    os.path.join(train_test_val_split_folder, args.training_file)
)

validation_set = geopandas.read_file(
    os.path.join(train_test_val_split_folder, args.validation_file)
)

test_set = geopandas.read_file(
    os.path.join(train_test_val_split_folder, args.test_file)
)

print(len(ml_dataset))


"""
Splitting ML dataset into training, validation, test
"""
geometry_column = "geometry"

ml_dataset = ml_dataset.to_crs(crs=3857)

# Ensure output directory exists
os.makedirs(os.path.dirname(args.output_training_parquet), exist_ok=True)
os.makedirs(os.path.dirname(args.output_validation_parquet), exist_ok=True)
os.makedirs(os.path.dirname(args.output_test_parquet), exist_ok=True)


training_fields = training_set[[geometry_column]].drop_duplicates(subset=geometry_column)
training_fields = training_fields.explode()
training_fields[geometry_column] = training_fields[geometry_column].to_crs(crs=3857)
ml_training_data = training_fields.sjoin(ml_dataset, how="inner", predicate='contains')
ml_training_data = ml_training_data.to_crs(crs=4326)
ml_training_data.to_parquet(args.output_training_parquet)


validation_fields = validation_set[[geometry_column]].drop_duplicates(subset=geometry_column)
validation_fields = validation_fields.explode()
validation_fields[geometry_column] = validation_fields[geometry_column].to_crs(crs=3857)
ml_validation_data = validation_fields.sjoin(ml_dataset, how="inner", predicate='contains')
ml_validation_data = ml_validation_data.to_crs(crs=4326)
ml_validation_data.to_parquet(args.output_validation_parquet)


test_fields = test_set[[geometry_column]].drop_duplicates(subset=geometry_column)
test_fields = test_fields.explode()
test_fields[geometry_column] = test_fields[geometry_column].to_crs(crs=3857)
ml_test_data = test_fields.sjoin(ml_dataset, how="inner", predicate='contains')
ml_test_data = ml_test_data.to_crs(crs=4326)
ml_test_data.to_parquet(args.output_test_parquet)


print(len(ml_training_data) + len(ml_validation_data) + len(ml_test_data))
