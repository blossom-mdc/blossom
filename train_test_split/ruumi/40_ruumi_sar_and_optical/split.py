#!/usr/bin/env python3
import os
import sys
import argparse

import geopandas
import pandas as pd
import datetime


"""
Arguments
"""
parser = argparse.ArgumentParser(
    description="Load ML dataset and train/validation/test splits."
)
parser.add_argument(
    "--ml-dataset-path",
    type=str,
    default="../../../ml_dataset/output/ruumi/dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet",
    help="Path to the ML dataset parquet file.",
)
parser.add_argument(
    "--split-folder",
    type=str,
    default="../20_biomass_measurements_split/",
    help="Base folder containing train/validation/test split files.",
)
parser.add_argument(
    "--training-file",
    type=str,
    default="10_training_set/output/training.geojson",
    help="Relative path (inside split folder) to training file.",
)
parser.add_argument(
    "--validation-file",
    type=str,
    default="20_validation_set/output/validation.geojson",
    help="Relative path (inside split folder) to validation file.",
)
parser.add_argument(
    "--test-file",
    type=str,
    default="30_test_set/output/test.geojson",
    help="Relative path (inside split folder) to test file.",
)
parser.add_argument(
    "--output-training-parquet",
    type=str,
    default="./output/ml_training_data.parquet",
    help="Output parquet path for ML training data.",
)
parser.add_argument(
    "--output-validation-parquet",
    type=str,
    default="./output/ml_validation_data.parquet",
    help="Output parquet path for ML validation data.",
)
parser.add_argument(
    "--output-test-parquet",
    type=str,
    default="./output/ml_test_data.parquet",
    help="Output parquet path for ML test data.",
)
args = parser.parse_args()

"""
Read ML dataset
"""
ml_dataset = geopandas.read_parquet(args.ml_dataset_path)


"""
Reading train, validation, test split
"""
training_path = os.path.join(args.split_folder, args.training_file)
validation_path = os.path.join(args.split_folder, args.validation_file)
test_path = os.path.join(args.split_folder, args.test_file)

training_set = geopandas.read_file(training_path)
validation_set = geopandas.read_file(validation_path)
test_set = geopandas.read_file(test_path)

print(len(ml_dataset))
"""
Splitting ML dataset into training, validation, test
"""
geometry_column = "geometry"

ml_dataset = ml_dataset.to_crs(crs=3857)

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
