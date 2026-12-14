import marimo

__generated_with = "0.18.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # Time series temporal matching plot

    * one Rothamsted field
    * time series of SAR (asc/desc?)
    * TS of optical (occulded/cloud-free)
    * TS of BM measures
    * which pairs for training can be formed from this (with a set temporal delay)
    """)
    return


@app.cell
def _():
    import argparse
    import datetime
    from pathlib import Path
    import numpy as np
    import pandas as pd
    import geopandas as gpd
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, FancyBboxPatch, BoxStyle
    import matplotlib.dates as mdates
    from matplotlib.patches import Rectangle
    import seaborn as sns
    return (
        BoxStyle,
        FancyBboxPatch,
        Line2D,
        Path,
        argparse,
        gpd,
        mdates,
        np,
        pd,
        plt,
    )


@app.cell
def _():
    dataset_name = "rothamsted"
    default_s1_timeseries_file = f"/data/2025-12-17-outputs-snakemake-cluster/timeseries-{dataset_name}-s1-s2_s1.parquet"
    default_s2_timeseries_file = f"/data/2025-12-17-outputs-snakemake-cluster/timeseries-{dataset_name}-s1-s2_s2.parquet"
    default_biomass_timeseries_file = f"/data/2025-12-17-outputs-snakemake-cluster/timeseries-{dataset_name}-labels-dem.parquet"
    output_figure_path = f"/data/outputs-snakemake/figures/temporal-matching.pdf"
    return (
        default_biomass_timeseries_file,
        default_s1_timeseries_file,
        default_s2_timeseries_file,
        output_figure_path,
    )


@app.cell
def _(
    Path,
    argparse,
    default_biomass_timeseries_file,
    default_s1_timeseries_file,
    default_s2_timeseries_file,
    output_figure_path,
):
    parser = argparse.ArgumentParser()
    parser.add_argument("--s1-timeseries", default=Path(default_s1_timeseries_file), type=Path)
    parser.add_argument("--s2-timeseries", default=Path(default_s2_timeseries_file), type=Path)
    parser.add_argument("--biomass-timeseries", default=Path(default_biomass_timeseries_file), type=Path)
    parser.add_argument("--output-figure", default=output_figure_path, type=Path)
    args = parser.parse_args()

    assert args.s1_timeseries.is_file(), ("Not a file!", args.s1_timeseries)
    assert args.s2_timeseries.is_file(), ("Not a file!", args.s2_timeseries)
    assert args.biomass_timeseries.is_file(), ("Not a file!", args.biomass_timeseries)
    return (args,)


@app.cell
def _(s1_df):
    s1_df.columns[-10:]
    return


@app.cell
def _(args, gpd):
    s1_df = gpd.read_parquet(args.s1_timeseries)
    s2_df = gpd.read_parquet(args.s2_timeseries)
    bm_df = gpd.read_parquet(args.biomass_timeseries)

    s1_df = s1_df[s1_df.vv_db_mean > -30]

    s1_df.image_date = s1_df.image_date.dt.tz_localize(None)
    s2_df.image_date = s2_df.image_date.dt.tz_localize(None)
    bm_df.measurement_date = bm_df.measurement_date.dt.tz_localize(None)
    return bm_df, s1_df, s2_df


@app.cell
def _(bm_df, s1_df, s2_df):
    # get intersection of s1, s2 and biomass fields
    geometries = set(s1_df.geometry.unique()) & set(s2_df.geometry.unique()) & set(bm_df.geometry.unique())
    geometries
    return (geometries,)


@app.cell
def _(bm_df, geometries):
    #gpd.GeoDataFrame([{"geometry": g} for g in geometries]).plot()
    _cols = ["Field_Name", "Field_code", "Farmlet", "Field", "geometry"]
    bm_df[bm_df.geometry.isin(geometries)][_cols].drop_duplicates().plot("Field", legend=True, 
                                                                         legend_kwds=dict(bbox_to_anchor=(2, 1.05)))
    return


@app.cell
def _(bm_df):
    #selected_geometry = geometries.pop()
    selected_geometry = bm_df[bm_df.Field == "Burrows"]["geometry"].iloc[0]
    print(selected_geometry)
    return (selected_geometry,)


@app.cell
def _():
    start_date_plot = "2023-05-25"
    end_date_plot = "2023-10-07"
    return end_date_plot, start_date_plot


@app.cell
def _(bm_df, s1_df, s2_df, selected_geometry):
    ts_s1 = s1_df[s1_df.geometry == selected_geometry].sort_values("image_date")
    ts_s2 = s2_df[s2_df.geometry == selected_geometry].sort_values("image_date")
    ts_bm = bm_df[bm_df.geometry == selected_geometry]

    ts_s1['image_date'] = ts_s1['image_date'].astype('datetime64[ns]')
    ts_bm['measurement_date'] = ts_bm['measurement_date'].astype('datetime64[ns]')
    #ts_s1 = ts_s1[(ts_s1.image_date >= start_date_plot) & (ts_s1.image_date <= end_date_plot)].sort_values("image_date")
    #ts_s2 = ts_s2[(ts_s2.image_date >= start_date_plot) & (ts_s2.image_date <= end_date_plot)].sort_values("image_date")
    #ts_bm = ts_bm[(ts_bm.measurement_date >= start_date_plot) & (ts_bm.measurement_date <= end_date_plot)]
    return ts_bm, ts_s1, ts_s2


@app.cell
def _(ts_bm, ts_s1, ts_s2):
    len(ts_s1), len(ts_s2), len(ts_bm)
    return


@app.cell
def _(pd, ts_bm, ts_s1, ts_s2):
    acceptable_time_difference = pd.Timedelta("2D") # days


    s1_bm_close = pd.merge_asof(
        ts_bm.sort_values('measurement_date'),
        ts_s1.sort_values('image_date'),
        left_on='measurement_date',
        right_on='image_date',
        direction='nearest',
        tolerance=acceptable_time_difference,
    ).dropna(subset=['image_date'])
    s2_bm_close = pd.merge_asof(
        ts_bm.sort_values('measurement_date'),
        ts_s2.sort_values('image_date'),
        left_on='measurement_date',
        right_on='image_date',
        direction='nearest',
        tolerance=acceptable_time_difference,
    ).dropna(subset=['image_date'])


    s2_bm_close
    return acceptable_time_difference, s1_bm_close, s2_bm_close


@app.cell
def _(pd):
    gap_threshold = pd.Timedelta("7D")
    return (gap_threshold,)


@app.cell
def _(gap_threshold, pd, start_date_plot, ts_s2):
    s2_dates_sorted = ts_s2.image_date.sort_values().reset_index(drop=True)
    s2_gaps = pd.DataFrame({
        "start": s2_dates_sorted[:-1].values,
        "end":   s2_dates_sorted[1:].values,
    })
    s2_gaps["length"] = s2_gaps["end"] - s2_gaps["start"]
    s2_gaps_long = s2_gaps[s2_gaps["length"] > gap_threshold].copy()
    s2_gaps_long["text"] = s2_gaps_long.length.apply(lambda l: f'{l.days}d')

    # also add the gap from outside of the plot
    if True:
        first_s2_date = s2_dates_sorted.iloc[0]
        first_gap_length = first_s2_date - pd.to_datetime(start_date_plot)   
        if first_gap_length > gap_threshold:
            s2_first_gap = pd.DataFrame([
                {"start": pd.to_datetime(start_date_plot),
                 "end": first_s2_date,
                 "length": first_gap_length,
                 "text":  f'>{first_gap_length.days}d'}
            ])
            s2_gaps_long = pd.concat([s2_gaps_long, s2_first_gap])

    s2_gaps_long
    return (s2_gaps_long,)


@app.cell
def _(
    BoxStyle,
    FancyBboxPatch,
    Line2D,
    acceptable_time_difference,
    end_date_plot,
    mdates,
    np,
    plt,
    s1_bm_close,
    s2_bm_close,
    s2_gaps_long,
    start_date_plot,
    ts_bm,
    ts_s1,
    ts_s2,
):
    def _():
        fig, axes = plt.subplots(
            2, 1,
            figsize=(11, 5.5),
            sharex=True,
            gridspec_kw=dict(hspace=0.15)   # tighter vertical spacing
        )
        def box(box_center_date, y_bottom, box_height, rounding_size=0.2):
            start_date = box_center_date - acceptable_time_difference
            end_date = box_center_date + acceptable_time_difference
            x_start = mdates.date2num(start_date)
            x_end   = mdates.date2num(end_date)
            width   = x_end - x_start
            bbox = FancyBboxPatch(
                (x_start, y_bottom),
                width, box_height,
                boxstyle=BoxStyle("Round", pad=0.02, rounding_size=rounding_size),
                edgecolor='darkgray', 
                facecolor='lightgray', 
                linestyle="--",
                alpha=0.3, 
                lw=2
            )  
            return bbox

        line_kwargs = dict(markeredgecolor="k")
        xlim = (np.datetime64(start_date_plot), np.datetime64(end_date_plot))

        ax_top, twin_top = axes[0], axes[0].twinx()
        ax_top.plot(ts_s1.image_date, ts_s1.vv_db_mean, "C0--x", **line_kwargs)
        ax_top.set_ylabel("VV (dB)")
        ax_top.set_ylim(-21, -10)

        twin_top.plot(ts_bm.measurement_date, ts_bm.measured_biomass_kg_ha, "C3--s", **line_kwargs)
        twin_top.set_ylabel("Biomass (kg ha$^{-1}$)")
        twin_top.set_ylim(1000, 6000)

        for d in s1_bm_close.measurement_date:
            ax_top.add_patch(box(d, y_bottom=-19, box_height=8.5, rounding_size=0.5))

        ax_bot, twin_bot = axes[1], axes[1].twinx()
        ax_bot.plot(ts_s2.image_date, ts_s2.ndvi_mean, "C2--o", **line_kwargs)
        ax_bot.set_ylabel("NDVI")
        ax_bot.set_ylim(0.5, 0.95)

        twin_bot.plot(ts_bm.measurement_date, ts_bm.measured_biomass_kg_ha, "C3--s", **line_kwargs)
        twin_bot.set_ylabel("Biomass (kg$\,$ha$^{-1}$)")
        twin_bot.set_ylim(1000, 6000)

        for d in s2_bm_close.measurement_date:
            ax_bot.add_patch(box(d, y_bottom=0.55, box_height=0.3))

        for ax in [ax_bot, ax_top, twin_bot, twin_top]:
            ax.spines[['top',]].set_visible(False)

        for ax in axes:
            ax.set_xlim(*xlim)
            ax.spines[['top', 'right']].set_visible(False)
            ax.grid(axis='y', linestyle='--', alpha=0.5)

        df_s2_sorted = ts_s2.set_index('image_date').sort_index()
        for _, row in s2_gaps_long.iterrows():
            if not (xlim[0] <= row["start"] <= xlim[1]):
                continue
            if not (xlim[0] <= row["end"] <= xlim[1]):
                continue
            mask_before = df_s2_sorted.index <= row["start"]
            mask_after = df_s2_sorted.index >= row["end"]       
            if mask_before.any() and mask_after.any():
                p1 = df_s2_sorted[mask_before].iloc[-1]
                p2 = df_s2_sorted[mask_after].iloc[0]

                # Calculate midpoint for text
                mid_t = row["start"] + row["length"] / 2
                mid_y = (p1['ndvi_mean'] + p2['ndvi_mean']) / 2
                ax_bot.text(mid_t, mid_y, row["text"], ha="center", va="center", fontsize=10,
                            bbox=dict(facecolor='white', edgecolor='none', alpha=0.8, pad=1))


        ax_bot.xaxis.set_major_locator(mdates.MonthLocator())
        ax_bot.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y')) # e.g., "Jan", "Feb"

        ax_bot.xaxis.set_minor_locator(mdates.DayLocator(bymonthday=[0, 15]))
        ax_bot.xaxis.set_minor_formatter(mdates.DateFormatter('%d'))

        ax_bot.tick_params(which='both', labelbottom=True)
        ax_bot.tick_params(which='minor', length=4, labelsize=8)



        legend_handles = [
            Line2D([0], [0], marker="x", color="C0", lw=0, markersize=7, markeredgecolor="k", label="Sentinel-1 SAR VV"),
            Line2D([0], [0], marker="o", color="C2", lw=0, markersize=7, markeredgecolor="k", label="Sentinel-2 optical NDVI"),
            Line2D([0], [0], marker="s", color="C3", lw=0, markersize=7, markeredgecolor="k", label="Biomass"),
        ]
        fig.legend(handles=legend_handles, loc="upper center", framealpha=0.7, ncols=3, 
                   bbox_to_anchor=(0.5, .95))

        fig.show()
        return fig
    _().savefig("/data/2026-04-24-temporal-matching.eps")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
