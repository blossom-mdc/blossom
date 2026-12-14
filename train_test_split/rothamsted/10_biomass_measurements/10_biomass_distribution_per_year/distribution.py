import geopandas
import pandas as pd

import matplotlib.pyplot as plt

from datetime import datetime, timezone

"""
Plot whole distribution
"""
ml_dataset = geopandas.read_parquet(
    "../../../ml_dataset/22_filter_on_input_delay/output/ml_dataset.parquet"
)

roathamsted = ml_dataset[ml_dataset["source"]=="rothamsted"]
biomass_measurements_date_column = "measurement_date"
biomass_measurements_column = "measured_biomass_kg_ha"

"""
Oroder by date
"""
roathamsted.sort_values(by=[biomass_measurements_date_column], inplace=True)

"""
train/val/test split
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

train_and_test = pd.concat([train, test], ignore_index=True, sort=False)

"""
train/val/test biomass distributions
"""

train_and_test[biomass_measurements_column].hist(histtype="step", bins=25, range=(0, 6000), label="train", density=True)
val[biomass_measurements_column].hist(histtype="step", bins=25, range=(0, 6000), label="val", density=True)
#test[biomass_measurements_column].hist(histtype="step", bins=25, range=(0, 6000), label="test", density=True)
plt.ylabel("Count")
plt.xlabel("Biomass in kg/ha")
plt.legend()
plt.savefig("./output/biomass_histogram_train_val_test.png")
plt.close()
