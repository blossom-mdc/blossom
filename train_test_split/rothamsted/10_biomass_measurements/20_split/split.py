import os

import geopandas
import pandas as pd
from datetime import datetime, timezone


"""
Read ML dataset
"""

ml_dataset = geopandas.read_parquet(
    "../../../ml_dataset/22_filter_on_input_delay/output/ml_dataset.parquet"
)

roathamsted = ml_dataset[ml_dataset["source"]=="rothamsted"]
biomass_measurements_date_column = "measurement_date"

"""
Train, Val and test split
"""

train = roathamsted[
    (roathamsted[biomass_measurements_date_column] >= datetime(year=2018, month=1, day=1, tzinfo=timezone.utc)) &
    (roathamsted[biomass_measurements_date_column] <= datetime(year=2021, month=12, day=31, tzinfo=timezone.utc))
]
val = roathamsted[
    (roathamsted[biomass_measurements_date_column] >= datetime(year=2022, month=2, day=1, tzinfo=timezone.utc)) &
    (roathamsted[biomass_measurements_date_column] <= datetime(year=2023, month=3, day=1, tzinfo=timezone.utc))
]
test = roathamsted[
    (roathamsted[biomass_measurements_date_column] >= datetime(year=2023, month=4, day=1, tzinfo=timezone.utc)) &
    (roathamsted[biomass_measurements_date_column] <= datetime(year=2024, month=12, day=31, tzinfo=timezone.utc))
]

"""
Save to file
"""

train.to_parquet("./output/train.parquet")
val.to_parquet("./output/val.parquet")
test.to_parquet("./output/test.parquet")
