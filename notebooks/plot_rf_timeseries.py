import marimo

__generated_with = "0.22.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return


@app.cell
def _():
    """
    Script to produce time series plots of random forest predictions for pasture biomass.
    Uses Rothamsted dataset, trains on earlier years and tests on most recent year.
    """
    return


@app.cell
def _():
    import argparse
    import sys
    import json
    from typing import List
    import datetime
    from pathlib import Path

    import pandas as pd
    import geopandas as gpd
    import numpy as np
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    from sklearn.preprocessing import MinMaxScaler
    from sklearn.pipeline import Pipeline
    from sklearn.compose import TransformedTargetRegressor

    return (
        List,
        MinMaxScaler,
        Path,
        Pipeline,
        RandomForestRegressor,
        TransformedTargetRegressor,
        argparse,
        datetime,
        gpd,
        mdates,
        np,
        pd,
        plt,
    )


@app.cell
def _(Path, argparse):
    def get_arguments():
        data_dir = Path("/home/thomas/scratch/blossom")
        code_dir = Path("/home/thomas/dev-multirepo/blossom")
        output_dir = data_dir / "outputs-snakemake"


        default_s1_dataset = output_dir / "dataset-rothamsted-paired-biomass-s1-single-date-filtered.parquet"
        default_s1_s2_dataset = output_dir / "dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet"
        default_output_figure = output_dir / "rf_timeseries_plots_rothamsted.png"

        parser = argparse.ArgumentParser(description='Plot Random Forest time series predictions for pasture biomass')
        parser.add_argument('--s1-file', type=Path, 
                            help='Path to S1-only dataset parquet file',
                           default=default_s1_dataset)
        parser.add_argument('--s1-s2-file', type=Path,
                            help='Path to S1+S2 dataset parquet file',
                           default=default_s1_s2_dataset)
        parser.add_argument('--output-figure', type=Path, 
                            default=default_output_figure,
                            help='Output file path for the plot')

        args = parser.parse_args()
        return args

    return (get_arguments,)


@app.cell
def _(get_arguments):
    args = get_arguments()
    print(f"""Plotting RF-predicted biomass time series for Rothamsted using data in \n
    * '{args.s1_file}' and 
    * '{args.s1_s2_file}'
    """)
    return (args,)


@app.function
def drop_nans_dataset(ds, features):
    """Drop rows with NaN values in specified features"""
    non_ml_columns = ["geometry", "measurement_date", "measured_biomass_kg_ha", "Field"]
    image_date_cols = [c for c in ds.columns if "image_date" in c]
    ds_nanfree = ds[features + non_ml_columns + image_date_cols].dropna()
    print(f"Dropped {len(ds) - len(ds_nanfree)} NaN samples. ({len(ds)} -> {len(ds_nanfree)})")
    return ds_nanfree


@app.cell
def _(
    List,
    MinMaxScaler,
    Pipeline,
    RandomForestRegressor,
    TransformedTargetRegressor,
):
    def train_random_forest(train_ds, val_ds, features: List[str]):
        """Train Random Forest model"""
        rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)

        pipeline = Pipeline(steps=[
            ("scaling", MinMaxScaler()),
            ('model', rf)
        ])

        model = TransformedTargetRegressor(
            regressor=pipeline,
            transformer=MinMaxScaler()
        )

        model.fit(train_ds[features], train_ds["measured_biomass_kg_ha"])
        return model

    return (train_random_forest,)


@app.cell
def _():
    s1_features = ["vv_db_median", "vh_db_median", "rvi_median", "cr_median",
                  "vv_db_std", "vh_db_std", "rvi_std", "cr_std",
                  'local_incidence_angle_median', 'local_incidence_angle_std',
                  "soil_moisture", "sat:relative_orbit"]

    s2_features = ["ndvi_median", "evi_median", "reflectance_B7_median", 
                  "ndvi_std", "evi_std", "reflectance_B7_std"]

    s1_s2_features = s1_features + s2_features
    return s1_features, s1_s2_features


@app.cell
def _(args, gpd):
    s1_ds = gpd.read_parquet(args.s1_file)
    s1_s2_ds = gpd.read_parquet(args.s1_s2_file)
    return s1_ds, s1_s2_ds


@app.cell
def _(s1_ds):
    s1_ds.head().plot()
    return


@app.cell
def _(s1_ds):
    s1_ds.Field.unique()
    return


@app.cell
def _(s1_s2_ds):
    list(filter(lambda c: "date" in c, s1_s2_ds.columns))
    return


@app.cell
def _(np, pd, s1_ds):
    print(min(s1_ds["measurement_date"]), max(s1_ds["measurement_date"]))
    bins = [pd.Timestamp(f"{year}-01-01") for year in np.arange(2018, 2026)]
    ax = s1_ds["measurement_date"].hist(alpha=0.7, bins=bins, width=300)
    ax
    return


@app.cell
def _(s1_ds):
    s1_ds.set_index("measurement_date")["measured_biomass_kg_ha"].plot(marker="x", linestyle="")
    return


@app.cell
def _(datetime):
    def temporal_split_dataset(ds, split_year: int, split_month: int = 1, split_day: int = 1):
        """Split dataset into training (earlier years) and validation (most recent year)"""
        split_date = datetime.datetime(year=split_year, month=split_month, day=split_day, tzinfo=datetime.timezone.utc)
        date_filter = ds.measurement_date < split_date
        train_ds = ds[date_filter]
        val_ds = ds[~date_filter]
    
        print(f"Split: {len(ds)} samples -> {len(train_ds)} train, {len(val_ds)} validation")
        return train_ds, val_ds

    return (temporal_split_dataset,)


@app.cell
def _(s1_ds, s1_features, s1_s2_ds, s1_s2_features, temporal_split_dataset):
    split_year, split_month = 2022, 8
    train_ds_s1, val_ds_s1 = temporal_split_dataset(s1_ds, split_year=split_year, split_month=split_month)
    train_ds_s1_s2, val_ds_s1_s2 = temporal_split_dataset(s1_s2_ds, split_year=split_year, split_month=split_month)

    train_ds_s1 = drop_nans_dataset(train_ds_s1, s1_features)
    val_ds_s1 = drop_nans_dataset(val_ds_s1, s1_features)
    train_ds_s1_s2 = drop_nans_dataset(train_ds_s1_s2, s1_s2_features)
    val_ds_s1_s2 = drop_nans_dataset(val_ds_s1_s2, s1_s2_features)
    return train_ds_s1, train_ds_s1_s2, val_ds_s1, val_ds_s1_s2


@app.cell
def _(
    s1_features,
    s1_s2_features,
    train_ds_s1,
    train_ds_s1_s2,
    train_random_forest,
    val_ds_s1,
    val_ds_s1_s2,
):
    model_s1 = train_random_forest(train_ds_s1, val_ds_s1, s1_features)
    model_s1_s2 = train_random_forest(train_ds_s1_s2, val_ds_s1_s2, s1_s2_features)
    return model_s1, model_s1_s2


@app.cell
def _(
    model_s1,
    model_s1_s2,
    s1_features,
    s1_s2_features,
    val_ds_s1,
    val_ds_s1_s2,
):
    val_ds_s1["predicted_biomass_s1"] = model_s1.predict(val_ds_s1[s1_features])
    val_ds_s1_s2["predicted_biomass_s1_s2"] = model_s1_s2.predict(val_ds_s1_s2[s1_s2_features])
    return


@app.cell
def _(mdates, plt):
    def plot_time_series(df_s1, 
                         df_s1_s2, 
                         output_file,
                         prediction_s1_column="predicted_biomass_s1",
                         prediction_s1_s2_column="predicted_biomass_s1_s2", 
                         measurements_column="measured_biomass_kg_ha", 
                         geometry_column="geometry", 
                         bm_date_column="measurement_date",
                         ):
        """Create time series plots for each field"""
        fields = df_s1[geometry_column].unique()
        fig, axes = plt.subplots(len(fields), 1, 
                                figsize=(12, 4*len(fields)), 
                                sharex=True)

        if len(fields) == 1:
            axes = [axes]

        for idx, (field, field_data) in enumerate(df_s1.groupby(geometry_column)):
            ax = axes[idx]
        
            ax.scatter(field_data["image_date"].values,
                      field_data[measurements_column].values,
                      color="C2", label="Measured biomass", marker='o', s=50)

            ax.scatter(field_data[bm_date_column].values,
                      field_data[prediction_s1_column].values,
                      color="C1", label="SAR-only prediction", marker='^', s=30, alpha=0.7)

    
    
        for idx, (field, field_data) in enumerate(df_s1_s2.groupby(geometry_column)):
            ax = axes[idx]
            ax.scatter(field_data["image_date_s1"].values,
                      field_data[prediction_s1_s2_column].values,
                      color="C4", label="SAR+optical prediction", marker='s', s=30)

            ax.set_ylim(800, 6000)
            ax.set_ylabel("Biomass (kg$\,$ha$^{-1}$)")
            ax.set_title(f"Field {idx+1} ({field_data.Field.values[0]})")
            ax.legend()
            ax.grid(True, alpha=0.3)

        # Format x-axis for the last subplot
        locator = mdates.AutoDateLocator(minticks=3, maxticks=7)
        formatter = mdates.ConciseDateFormatter(locator)
        axes[-1].xaxis.set_major_locator(locator)
        axes[-1].xaxis.set_major_formatter(formatter)
        axes[-1].set_xlabel("Time")

        plt.tight_layout()
        plt.savefig(output_file.with_suffix(".pdf"), dpi=100, bbox_inches='tight')

        plt.savefig(output_file, dpi=100, bbox_inches='tight')
        print(f"Saved plot to {output_file}")
        plt.close()

    return


@app.cell
def _(args, lot_time_series, val_ds_s1, val_ds_s1_s2):
    plot_time_series(
        df_s1=val_ds_s1,
        df_s1_s2=val_ds_s1_s2,
        output_file=args.output_figure
    )
    return


if __name__ == "__main__":
    app.run()
