import marimo

__generated_with = "0.18.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _(mo):
    mo.md(r"""
    # Check the timeseries extracted from the tiles
    """)
    return


@app.cell
def _():
    import marimo as mo
    import argparse
    from pathlib import Path
    import geopandas as gpd
    import pandas as pd
    import seaborn as sns
    import matplotlib.pyplot as plt
    return Path, argparse, gpd, mo, pd, plt, sns


@app.cell
def _(mo):
    default_ts_dir = default_ts_dir = mo.ui.text(
        label="Timeseries directory path",
        full_width=True,
        value="/data/extracted-satellite-image-features/2025-12-09-timeseries-rothamsted/",
    )
    default_ts_dir
    return (default_ts_dir,)


@app.cell
def _(Path, argparse, default_ts_dir):
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeseries-dir", 
                        default=Path(default_ts_dir.value), 
                        type=Path)
    args = parser.parse_args()

    print(args.timeseries_dir)
    assert args.timeseries_dir
    return (args,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Get files
    """)
    return


@app.cell
def _(args):
    s1_ts_file = list(args.timeseries_dir.glob("*-s1-s2_s1.parquet"))
    print(s1_ts_file)
    assert len(s1_ts_file) == 1
    s1_ts_file = s1_ts_file[0]

    s2_ts_file = list(args.timeseries_dir.glob("*-s1-s2_s2.parquet"))
    assert len(s2_ts_file) == 1
    s2_ts_file = s2_ts_file[0]

    swi_ts_file = list(args.timeseries_dir.glob("*-swi.parquet"))
    assert len(swi_ts_file) == 1
    swi_ts_file = swi_ts_file[0]

    label_ts_file = list(args.timeseries_dir.glob("*-labels-dem.parquet"))
    assert len(label_ts_file) == 1
    label_ts_file = label_ts_file[0]

    era5_ts_file = list(args.timeseries_dir.glob("*-era5.parquet"))
    assert len(era5_ts_file) == 1
    era5_ts_file = era5_ts_file[0]
    return era5_ts_file, label_ts_file, s1_ts_file, s2_ts_file, swi_ts_file


@app.cell
def _(era5_ts_file, gpd, label_ts_file, s1_ts_file, s2_ts_file, swi_ts_file):
    s1_df = gpd.read_parquet(s1_ts_file)
    print(f"{s1_df.shape}")
    s2_df = gpd.read_parquet(s2_ts_file)
    print(f"{s2_df.shape}")
    swi_df = gpd.read_parquet(swi_ts_file)
    print(f"{swi_df.shape}")
    label_df = gpd.read_parquet(label_ts_file)
    print(f"{label_df.shape}")
    era5_df = gpd.read_parquet(era5_ts_file)
    print(f"{era5_df.shape}")
    return era5_df, label_df, s1_df, s2_df, swi_df


@app.cell
def _(mo):
    mo.md(r"""
    ## Labels check
    """)
    return


@app.cell
def _(label_df):
    assert "source" in label_df.columns
    assert "measurement_date" in label_df.columns
    assert "measured_biomass_kg_ha"
    return


@app.cell
def _(label_df):
    label_df.source.hist()
    return


@app.cell
def _(label_df, sns):
    sns.histplot(data=label_df, hue="source", x="measurement_date", multiple="stack")
    return


@app.cell
def _(label_df, sns):
    sns.histplot(data=label_df, x="measured_biomass_kg_ha", hue="source", multiple="stack")
    return


@app.cell
def _(label_df, plt, sns):
    fig_dem, axes_dem = plt.subplots(1, 3, figsize=(10, 4))
    sns.histplot(label_df, x="mean_elevation_m", ax=axes_dem[0])
    sns.histplot(label_df, x="mean_slope_deg", ax=axes_dem[1])
    sns.histplot(label_df, x="mean_aspect_deg", ax=axes_dem[2])
    fig_dem.tight_layout()
    fig_dem
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Check S1+S2+SWI timeseries
    """)
    return


@app.cell
def _(s1_df):
    s1_df.columns
    return


@app.cell
def _(plt, s1_df, s2_df, sns, swi_df):
    fig_sat, axes_sat = plt.subplots(1, 3, figsize=(16, 4))
    sns.histplot(s1_df, x="image_date", ax=axes_sat[0])
    sns.histplot(s2_df, x="image_date", ax=axes_sat[1])
    sns.histplot(swi_df, x="date", ax=axes_sat[2])
    fig_sat.tight_layout()
    fig_sat
    return


@app.cell
def _(label_df, s1_df, s2_df):
    # split for S1/S2
    s1_monthly = s1_df[(~s1_df.vv_db_mean.isna()) & (~s1_df.image_date.isna())].set_index('image_date').resample('ME').size()
    s2_monthly = s2_df[(~s2_df.ndvi_mean.isna()) & (~s2_df.image_date.isna())].set_index('image_date').resample('ME').size()
    biomass_monthly = label_df[(~label_df.measured_biomass_kg_ha.isna()) & (~label_df.measurement_date.isna())].set_index('measurement_date').resample('ME').size()
    biomass_monthly.index = biomass_monthly.index.tz_localize("UTC")
    has_biomass = (biomass_monthly >= 1).astype(int)
    return biomass_monthly, has_biomass, s1_monthly, s2_monthly


@app.cell
def _():
    return


@app.cell
def _(biomass_monthly, has_biomass, pd, plt, s1_monthly, s2_monthly):
    monthly_count = pd.DataFrame([s1_monthly, s2_monthly, biomass_monthly, has_biomass]).T
    monthly_count = monthly_count.rename(columns={0: "S1", 1: "S2", 2: "Biomass", 3: "has biomass"})

    _ax = monthly_count[["S1", "S2"]].plot(kind="bar", stacked=True, figsize=(20, 6), ylabel="images per month")
    _ax2 = _ax.twinx()
    monthly_count[["has biomass"]].plot(kind="bar", width=1, color="green", ylim=(0, 8), alpha=0.4, ax=_ax2)
    _ax.set_xticklabels(monthly_count.index.strftime("%Y-%m-%d"), rotation=90)

    # combine both legends into one
    l1, h1 = _ax.get_legend_handles_labels()
    l2, h2 = _ax2.get_legend_handles_labels()
    _ax.legend(l1+l2, h1+h2)
    _ax2.legend().remove()

    plt.show()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Check ERA5 timeseries
    """)
    return


@app.cell
def _(era5_df):
    era5_df.sort_index()
    return


@app.cell
def _(era5_df, gpd):
    _ax = gpd.GeoSeries(era5_df.geometry.unique()).plot(color="gray")
    _ax = gpd.GeoSeries(era5_df.geometry.unique().centroid).plot(ax=_ax, color="red")
    _ax.set_title("Spatial distribution of fields (gray polygon, red centroid)")
    return


@app.cell
def _(era5_df, sns):
    sns.histplot(era5_df, x="valid_time")
    return


@app.cell
def _(era5_df):
    weather_vars = set(era5_df.columns) - {"number", "latitude", "longitude", "geometry"}
    weather_vars
    return (weather_vars,)


@app.cell
def _(era5_df, plt, sns, weather_vars):
    fig_hist, axes_hist = plt.subplots(1, len(weather_vars), figsize=(25, 4))

    for idx_hist, var_hist in enumerate(weather_vars):
        sns.histplot(era5_df[var_hist], ax=axes_hist[idx_hist])
    fig_hist.suptitle("ERA5 weather timeseries")
    fig_hist.tight_layout()
    fig_hist
    return


@app.cell
def _(era5_df, plt, sns, weather_vars):
    example_geometry = era5_df.geometry.unique()[0]
    example_ts = era5_df[era5_df.geometry == example_geometry]

    fig, axes = plt.subplots(1, len(weather_vars), figsize=(25, 4))

    for i, v in enumerate(weather_vars):
        sns.lineplot(example_ts[v], ax=axes[i])
    fig.suptitle("ERA5 weather timeseries")
    fig.tight_layout()
    fig
    return


if __name__ == "__main__":
    app.run()
