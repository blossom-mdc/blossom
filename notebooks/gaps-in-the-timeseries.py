import marimo

__generated_with = "0.18.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import argparse
    from pathlib import Path
    import geopandas as gpd
    import pandas as pd
    import numpy as np
    import seaborn as sns
    import matplotlib.pyplot as plt
    from numpy.ma.extras import row_stack
    from shapely import wkt
    from datetime import datetime
    return Path, argparse, gpd, mo, np, pd, plt, sns


@app.cell
def _():
    #dataset_name = "rothamsted"
    dataset_name = "all-buffer10"

    default_s1_timeseries_file = f"/data/outputs-snakemake/timeseries-{dataset_name}-s1-s2_s1.parquet"
    default_s2_timeseries_file = f"/data/outputs-snakemake/timeseries-{dataset_name}-s1-s2_s2.parquet"
    default_gap_distribution_output = f"/data/outputs-snakemake/gap-distribution-{dataset_name}.eps"
    return (
        dataset_name,
        default_gap_distribution_output,
        default_s1_timeseries_file,
        default_s2_timeseries_file,
    )


@app.cell
def _(
    Path,
    argparse,
    dataset_name,
    default_gap_distribution_output,
    default_s1_timeseries_file,
    default_s2_timeseries_file,
):
    parser = argparse.ArgumentParser()
    parser.add_argument("--s1-timeseries", default=Path(default_s1_timeseries_file), type=Path)
    parser.add_argument("--s2-timeseries", default=Path(default_s2_timeseries_file), type=Path)
    parser.add_argument("--dataset-name", default=dataset_name)
    parser.add_argument("--gap-distribution-output", default=default_gap_distribution_output, type=Path)
    args = parser.parse_args()

    assert args.s1_timeseries.is_file(), ("Not a file!", args.s1_timeseries)
    assert args.s2_timeseries.is_file(), ("Not a file!", args.s2_timeseries)
    return (args,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Gap distribution due to clouds

    for each day: how long was the last S1/S2 acquisition away?
    """)
    return


@app.cell
def _(args, gpd):
    s1_ts = gpd.read_parquet(args.s1_timeseries)
    s2_ts = gpd.read_parquet(args.s2_timeseries)
    s1_ts["geometry_hash"] = s1_ts.geometry.apply(lambda g: hash(g))
    s2_ts["geometry_hash"] = s2_ts.geometry.apply(lambda g: hash(g))
    return s1_ts, s2_ts


@app.cell
def _(s1_ts, s2_ts):
    _min_date = min(s1_ts.image_date.min(), s2_ts.image_date.min())
    _max_date = max(s1_ts.image_date.max(), s2_ts.image_date.max())
    _min_date, _max_date
    return


@app.cell
def _(np, pd):
    def days_since_last_acquisition(df, sensor: str):
        df = df.copy()

        acq_dates = df.image_date.dt.normalize().drop_duplicates().sort_values()
        print(acq_dates.min(), acq_dates.max())
        #min_date = acq_dates.min()
        #max_date = acq_dates.max()
        min_date = pd.Timestamp(2017, 3, 1, tz="utc")
        max_date = pd.Timestamp(2024, 10, 1, tz="utc")
        all_days = pd.date_range(min_date, max_date, freq="D")

        # For each day, find the most recent acquisition date <= that day
        # and compute the difference in days
        last_acq_idx = 0
        last_acq_date = None
        days_since = []

        for current_day in all_days:
            # advance pointer while we have acquisitions up to current_day
            while last_acq_idx < len(acq_dates) and acq_dates.iloc[last_acq_idx] <= current_day:
                last_acq_date = acq_dates.iloc[last_acq_idx]
                last_acq_idx += 1

            if last_acq_date is None:
                # no acquisition yet
                days_since.append(np.nan)
            else:
                days_since.append((current_day - last_acq_date).days)

        out = pd.DataFrame({
            "date": all_days,
            "days_since_last": days_since,
        })
        out["Sensor"] = sensor
        return out
    return (days_since_last_acquisition,)


@app.cell
def _(days_since_last_acquisition, pd, s1_ts, s2_ts):
    geom_hash = s2_ts.geometry_hash.drop_duplicates().iloc[0]

    s1_ts_geom = s1_ts[s1_ts.geometry_hash == geom_hash]
    # s1_ts_geom_asc = s1_ts_geom[s1_ts_geom["sat:orbit_state"] == "ascending"]
    # s1_ts_geom_desc = s1_ts_geom[s1_ts_geom["sat:orbit_state"] == "descending"]
    s2_ts_geom = s2_ts[s2_ts.geometry_hash == geom_hash]


    s1_gap = days_since_last_acquisition(s1_ts_geom, sensor="Sentinel-1")
    # s1_gap_asc = days_since_last_acquisition(s1_ts_geom_asc, sensor="Sentinel-1 ascending")
    # s1_gap_desc = days_since_last_acquisition(s1_ts_geom_desc, sensor="Sentinel-1 descending")
    s2_gap = days_since_last_acquisition(s2_ts_geom, sensor="Sentinel-2")


    gaps = pd.concat([s1_gap, s2_gap], ignore_index=True)
    # gaps = pd.concat([s1_gap, s2_gap, s1_gap_asc, s1_gap_desc], ignore_index=True)


    # exclude two gaps, where no data was downloaded
    gaps = gaps[gaps.date < "2024-01-01"]
    gaps = gaps[(gaps.date < "2018-10-01") | (gaps.date > "2019-03-01")]
    return gaps, s1_ts_geom


@app.cell
def _(s1_ts_geom):
    print(s1_ts_geom.geometry.drop_duplicates().iloc[0].centroid)
    return


@app.cell
def _(args, gaps, np, plt, sns):
    _max = 15
    _bins = np.arange(0, _max + 1)  # edges 0..15 → produces bins [0–1], [1–2], ..., [14–15]
    _fig, _ax = plt.subplots(1, figsize=(5, 2.5), constrained_layout=True)

    _ax = sns.histplot(gaps, x="days_since_last", hue="Sensor", bins=_bins, stat="percent", ax=_ax)
    _ax.set_xlim(-0.5, _max+0.5)

    _ticks = np.arange(0.5, _max + 0.5, 2)  # centers: 0.5, 1.5, ..., 14.5
    _labels = [str(i) for i in np.arange(0, _max, 2)]  # default labels 0..14
    _labels[-1] = f"$\\geq${_max-1}"
    _ax.set_xticks(_ticks, _labels)
    _ax.spines['right'].set_visible(False)
    _ax.spines['top'].set_visible(False)

    _ax.set_xlabel("Days between biomass measurement and satellite acquisition")

    _fig.savefig(args.gap_distribution_output)
    _fig
    return


@app.cell
def _(gaps, plt):
    fig, ax = plt.subplots(figsize=(10, 4))

    for sensor, df_sensor in gaps.groupby("Sensor"):
        ax.plot(df_sensor["date"], df_sensor["days_since_last"], marker=".", linestyle="-", label=sensor)

    ax.set_xlabel("Date")
    ax.set_ylabel("Days since last acquisition")
    ax.set_title("Daily gap (days since last acquisition) for S1 and S2")
    ax.legend()
    ax.grid(True, linestyle="--", linewidth=0.5)
    fig.autofmt_xdate()
    plt.tight_layout()
    plt.show()
    return


if __name__ == "__main__":
    app.run()
