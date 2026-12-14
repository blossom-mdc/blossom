import json
import geopandas
import matplotlib.pyplot as plt
import seaborn as sns


"""
Read ML training dataset
"""

train = geopandas.read_parquet(
    "../../../train_test_split/rothamstead/30_rothamsted_sar_and_optical/output/train.parquet"
)

val =\
    geopandas.read_parquet(
        "../../../train_test_split/rothamstead/30_rothamsted_sar_and_optical/output/val.parquet"
    )

"""
columns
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
    bins = 41
    kind = "bar"
    fig, axes = plt.subplots(3, figsize=(8, 6))
    val_median = val[column].median()
    val_std = val[column].std()
    train_median = train[column].median()
    train_std = train[column].std()

    sns.histplot(val[column], ax=axes[0], bins=bins)
    sns.histplot(train[column], ax=axes[1], bins=bins, color="C1")

    axes[0].set_title(f"val    (median={val_median:.2f} std={val_std:.2f})")
    axes[1].set_title(f"train  (median={train_median:.2f} std={train_std:.2f})")
    axes[0].vlines([val_median], ymin=-100, ymax=axes[0].get_ylim()[1], colors=["C0"])
    axes[1].vlines([train_median], ymin=-100, ymax=axes[1].get_ylim()[1], colors=["C1"])

    axes[2].hist(val[column], label="val", density=True, bins=50, histtype="step")
    axes[2].hist(train[column], label="train", density=True, bins=50, histtype="step")
    axes[2].legend()

    fig.suptitle(column, fontweight="bold")
    fig.tight_layout()
    fig.savefig("./output/plot_{}.png".format(column))