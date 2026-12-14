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
    ## Rothamsted

    * *Orchard Dean* special case: was one field, but split in 2015.



    ### Farmlet description

    * **green**: permanent pasture, N fertilizer at a standard rate
    * **blue**: sown with a mixture of high sugar ryegrass (Lolium perenne cv. AberMagic) and white clover (Trifolium repens cv. AberHerald), no fertilizer
    * **red**: sown with high sugar ryegrass only, N fertilizer at a standard rate
      * Longlands East (a field on the red farmlet), where the grass was Festulolium (cv. Prior)
      * Longlands North (a field on the blue farmlet), where the grass was Festulolium (cv. Prior) and the white clover mixture with which the field was oversown in May 2018 was 40% Aberpearl, 40% Aberherald, and 20% Aberace (a wild white clover)
      * The red farmlet was only included until summer 2019, because after this date it was converted to arable.
    * Fields within a farmlet are cut for silage and grazed by cattle and sheep, with livestock grazing or consuming silage only from one farmlet.

    ### Data Retrieval
    * from TODO, download get: `summary_data.csv`, columns described in TODO (see also below)
    * field outlines from TODO, saved in `Rothamsted_geometry.geojsonl`

    | Column_name | Type    | Description                                                                                                                                                                                                                                   |
    |-------------|---------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
    | Source      | integer | Indicates the source of the AverageDM value for users who wish to explore the provenance of the data.  See the data preparation metadata for a full description.                                                                              |
    | Experiment  | string  | An internal ID used to reference parts of the study.  In this case, the study numbers indicate different grazing years.  The Experiment number is referenced in the header of the csv files containing the individual datapoints.             |
    | Farmlet     | string  | Factor, 3 levels: Green, Blue or Red.  The North Wyke Farm Platform system that is in place in the field studied. The farmlets differ primarily in the pasture species they are sown with, further details can be found in the related items. |
    | Field       | string  | The name of the field in which the platemeter readings were made.                                                                                                                                                                             |
    | Date        | date    | The date on which the platemeter readings were made.                                                                                                                                                                                          |
    | AverageDM   | integer | The average pasture dry matter in the field. See the metadata for how this was measured. kg DM/ha                                                                                                                                             |
    | SnipSample  | string  | The sample ID for a herbage sample taken at the same time at the rising platemeter readings were taken.  If NA, no herbage sample was taken. See the metadata for a description of the snip samples and how to obtain herbage quality data.   |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Imports
    """)
    return


@app.cell
def _():
    import argparse
    from datetime import datetime
    from pathlib import Path
    import geopandas as gpd
    import pandas as pd
    import numpy as np
    #from tqdm.auto import tqdm
    from datetime import timedelta
    import seaborn as sns
    import matplotlib.pyplot as plt
    from shapely import wkt
    return Path, argparse, datetime, gpd, np, pd, plt, sns


@app.cell
def _(sns):
    sns.set_theme(style="ticks")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Set up paths
    """)
    return


@app.cell
def _(datetime):
    today_str = datetime.today().strftime("%Y-%m-%d")
    today_str
    return (today_str,)


@app.cell
def _(today_str):
    default_figures_out_dir = f"/data/{today_str}-figures"
    default_drymatter_csv_path = "/data/2025-11-20 rothamsted data analysis/summary_data.csv"
    default_field_outlines_path = "/data/2025-11-20 rothamsted data analysis/Rothamsted_geometry.geojsonl"
    default_agrinet_raw_file = "/data/test-training-data/converted-to-geojson/agrinet-data/merged_biomass_data.geojson"
    default_ruumi_diligent_raw_file = "/data/test-training-data/converted-to-geojson/ruumi-diligent-farmers/diligent_farmers_2025-05-13T11_54_18_merged_biomass_data_fixed.geojson"
    ruumi_unknown_diligence_raw_file = "/data/test-training-data/converted-to-geojson/ruumi-farmers-unknown-diligence/ruumi___diligence_unknowndata.geojson"
    default_merged_datasets_file = "/data/biomass-measurements/2025-11-28-merged_datasets-and-Rothamsted_renamed-source-added-buffer10.geojson"
    return (
        default_agrinet_raw_file,
        default_drymatter_csv_path,
        default_field_outlines_path,
        default_figures_out_dir,
        default_merged_datasets_file,
        default_ruumi_diligent_raw_file,
        ruumi_unknown_diligence_raw_file,
    )


@app.cell
def _(
    Path,
    argparse,
    default_agrinet_raw_file,
    default_drymatter_csv_path,
    default_field_outlines_path,
    default_figures_out_dir,
    default_merged_datasets_file,
    default_ruumi_diligent_raw_file,
    ruumi_unknown_diligence_raw_file,
):
    parser = argparse.ArgumentParser()
    parser.add_argument("--figures-out-dir", default=Path(default_figures_out_dir), type=Path)
    parser.add_argument("--rothamsted-biomass-csv", default=Path(default_drymatter_csv_path), type=Path)
    parser.add_argument("--rothamsted-field-outlines-file", default=Path(default_field_outlines_path), type=Path)

    parser.add_argument("--agrinet-raw-input", default=Path(default_agrinet_raw_file), type=Path)
    parser.add_argument("--ruumi-diligent-raw-input", default=Path(default_ruumi_diligent_raw_file), type=Path)
    parser.add_argument("--ruumi-unknown-raw-input", default=Path(ruumi_unknown_diligence_raw_file), type=Path)

    parser.add_argument("--merged-datasets-input", default=Path(default_merged_datasets_file), type=Path)


    args = parser.parse_args()

    assert args.figures_out_dir.is_dir(), ("Not a dir!", args.figures_out_dir)
    assert args.rothamsted_biomass_csv.is_file(), ("Not a file!", args.rothamsted_biomass_csv)
    assert args.rothamsted_field_outlines_file.is_file(), ("Not a file!", args.rothamsted_field_outlines_file)
    assert args.agrinet_raw_input.is_file(), ("Not a file!", args.agrinet_raw_input)
    assert args.ruumi_diligent_raw_input.is_file(), ("Not a file!", args.ruumi_diligent_raw_input)
    assert args.ruumi_unknown_raw_input.is_file(), ("Not a file!", args.ruumi_unknown_raw_input)
    assert args.merged_datasets_input.is_file(), ("Not a file!", args.merged_datasets_input)


    print("Creating figures for the paper. Saved in {args.figures_out_dir}.")
    print(f"Using files: {args.rothamsted_biomass_csv}, {args.rothamsted_field_outlines_file}")
    return (args,)


@app.cell
def _(args):
    args.figures_out_dir.mkdir(exist_ok=True)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Rothamsted raw data
    """)
    return


@app.cell
def _(args, pd):
    bm_raw = pd.read_csv(args.rothamsted_biomass_csv)
    bm_raw.Date = pd.to_datetime(bm_raw.Date, dayfirst=True)
    bm_raw.head(3)
    return (bm_raw,)


@app.cell
def _(args, gpd):
    geometries = gpd.read_file(args.rothamsted_field_outlines_file)
    geometries.geometry.plot()
    return (geometries,)


@app.cell
def _(bm_raw, geometries, gpd):
    # merge geometries with biomass measurements
    useful_columns = ['Source', 'Experiment', 'Farmlet_x', 'Field', 'Date', 'AverageDM', 'SnipSample', 'Field_code', 'Flume_ID', 'DB_CatchId', 'geometry']


    bm_raw.Field = bm_raw.Field.replace({})
    bm = bm_raw.merge(geometries, left_on='Field', right_on='Field_Name')
    bm = gpd.GeoDataFrame(bm)
    bm = bm[useful_columns]
    bm["geometry_hash"] = bm.geometry.apply(lambda g: hash(g))
    print(f"samples N={len(bm)}. fields: {bm.geometry_hash.drop_duplicates().count()}")
    return (bm,)


@app.cell
def _(mo):
    mo.md(r"""
    ### biomass distribution
    """)
    return


@app.cell
def _(args, bm, plt, sns):
    _fig, _ax = plt.subplots(1, 1, figsize=(5,3))
    _ax = sns.histplot(bm, x="AverageDM", bins=42, binrange=(800, 6000), ax=_ax)
    _ax.set_xlim(800, 6000)
    _ax.set_ylim(0, 1.3*_ax.get_ylim()[1])
    sns.despine()

    _ax.set_xlabel("dry matter biomass (kg$\\,$ha$^{-1}$)")
    _fig.tight_layout()
    _fig.savefig(args.figures_out_dir / "rothamsted-biomass-distribution.eps")
    _fig.savefig(args.figures_out_dir / "rothamsted-biomass-distribution.png")
    _ax
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Field size distribution
    """)
    return


@app.cell
def _(bm, pd):
    areas_ha = bm.geometry.to_crs("EPSG:32630").area.divide(10_000).unique()
    areas_ha = pd.Series(areas_ha)
    _ax = areas_ha.hist(bins=20)
    _ax.set_xlim(0, 7)
    _ax.set_xlabel("Area [ha]")
    print("min:", areas_ha.min(), "max:", areas_ha.max(), "sum:", areas_ha.sum())
    _ax
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Temporal distribution of measurements
    """)
    return


@app.cell
def _(args, bm, fig, pd, plt, sns):
    fig_temp, ax_temp = plt.subplots(1, 1, figsize=(12,4))
    ax_temp = sns.histplot(bm, x="Date", bins=int(6.5*12))
    ax_temp.set_xlim(pd.to_datetime("2018-01-01"), pd.to_datetime("2024-07-01"))
    fig.savefig(args.figures_out_dir / "rothamsted-temporal-distribtion.eps")
    ax_temp
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Biomass measurement statistics per field
    """)
    return


@app.cell
def _():
    from functools import partial
    from mpl_toolkits.axes_grid1 import make_axes_locatable
    return make_axes_locatable, partial


@app.cell
def _(args, bm, gpd, make_axes_locatable, np, partial, plt):
    bm_grouped = bm.groupby("Field")
    percentile98_func = partial(np.quantile, q=.98)
    aggs = bm_grouped.agg({'AverageDM': ['count', 'mean', 'min', 'max', percentile98_func], 'geometry': 'first'})#.set_index(("geometry", "index"))
    aggs = gpd.GeoDataFrame(aggs, geometry=("geometry", "first"))

    fig, axes = plt.subplots(1, 2, figsize=(8, 4))

    ax = axes[0]
    divider = make_axes_locatable(ax)
    cax = divider.append_axes("bottom", size="5%", pad=0.3)
    aggs.plot(column=("AverageDM", "count"), legend=True, ax=ax, cax=cax, vmax=150, cmap='OrRd', 
              legend_kwds={"label": "measurement count", "orientation": "horizontal"})
    ax.set_title("number of measurements")

    ax = axes[1]
    divider = make_axes_locatable(ax)
    cax = divider.append_axes("bottom", size="5%", pad=0.3)
    aggs.plot(column=("AverageDM", "mean"), legend=True, ax=ax, cax=cax, legend_kwds={"label": "mean DM [kg/ha]", "orientation": "horizontal"})
    ax.set_title("mean biomass")

    fig.tight_layout()
    fig.savefig(args.figures_out_dir / "statistics-per-field.eps")
    fig
    return (fig,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Per field biomass distribution
    """)
    return


@app.cell
def _(bm, plt, sns):
    _f, _ax = plt.subplots(1, figsize=(12, 4))
    sns.violinplot(bm, x="Field", y="AverageDM", ax=_ax)
    _ax.set_xticks(_ax.get_xticks(), _ax.get_xticklabels(), rotation=45, horizontalalignment="right")
    _f
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Number of measurements per day (summer more, winter less)
    """)
    return


@app.cell
def _(bm):
    bm.Date.dt.month.hist(bins=12)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### How big is the measured biomass over the year?
    """)
    return


@app.cell
def _(bm, sns):
    _ax = sns.histplot(bm, x=bm.Date.dt.day_of_year, y="AverageDM", binrange=((0, 366), (500, 6000)), bins=(24, 23))
    _ax.set_xlim(1, 366)
    _ax
    return


@app.cell
def _():
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## ruumi/agrinet dataset statistics
    ### How much raw data was there?
    """)
    return


@app.cell
def _(args, gpd):
    agrinet_raw_ds = gpd.read_file(args.agrinet_raw_input)
    ruumi_diligent_raw_ds = gpd.read_file(args.ruumi_diligent_raw_input)
    ruumi_unknown_diligence_raw_ds = gpd.read_file(args.ruumi_unknown_raw_input)

    field_count_agri_raw =  agrinet_raw_ds.geometry.drop_duplicates().count()
    field_count_ruumi_diligent_raw = ruumi_diligent_raw_ds.geometry.drop_duplicates().count()
    field_count_ruumi_unknown_raw = ruumi_unknown_diligence_raw_ds.geometry.drop_duplicates().count()
    field_count_total_raw = field_count_agri_raw + field_count_ruumi_diligent_raw + field_count_ruumi_unknown_raw
    return (
        agrinet_raw_ds,
        field_count_agri_raw,
        field_count_ruumi_diligent_raw,
        field_count_ruumi_unknown_raw,
        field_count_total_raw,
        ruumi_diligent_raw_ds,
        ruumi_unknown_diligence_raw_ds,
    )


@app.cell
def _(
    agrinet_raw_ds,
    args,
    field_count_agri_raw,
    field_count_ruumi_diligent_raw,
    field_count_ruumi_unknown_raw,
    field_count_total_raw,
    mo,
    ruumi_diligent_raw_ds,
    ruumi_unknown_diligence_raw_ds,
):
    mo.md(rf"""
    | File | Measurement count | Field count |
    |------|-------------------|---|
    | `{args.agrinet_raw_input.name}` | {len(agrinet_raw_ds)}| {field_count_agri_raw} | 
    | `{args.ruumi_diligent_raw_input.name}` | {len(ruumi_diligent_raw_ds)}| {field_count_ruumi_diligent_raw} |
    | `{args.ruumi_unknown_raw_input.name}` | {len(ruumi_unknown_diligence_raw_ds)}| {field_count_ruumi_unknown_raw} |
    |---|---|---|
    | Total | {len(agrinet_raw_ds)+len(ruumi_diligent_raw_ds)+len(ruumi_unknown_diligence_raw_ds)} | {field_count_total_raw} |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### How much filtered data without Rothamsted
    """)
    return


@app.cell
def _(args, gpd):
    merged_ds = gpd.read_file(args.merged_datasets_input)
    return (merged_ds,)


@app.cell
def _(merged_ds):
    merged_ds.source.value_counts()
    return


@app.cell
def _(merged_ds):
    ruumi_ds = merged_ds[merged_ds.source != "rothamsted"]
    field_count_ruumi = ruumi_ds.geometry.drop_duplicates().count()
    print(f"{len(ruumi_ds)} samples of {field_count_ruumi} fields")
    return (ruumi_ds,)


@app.cell
def _(ruumi_ds):
    ruumi_ds.source.hist()
    return


@app.cell
def _(ruumi_ds):
    ruumi_ds.measured_biomass_kg_ha.hist(bins=20)
    return


@app.cell
def _(args, plt, ruumi_ds, sns):

    _fig, _ax = plt.subplots(1, 1, figsize=(5,3))
    _ax = sns.histplot(ruumi_ds[ruumi_ds.measured_biomass_kg_ha != 1500], 
                       x="measured_biomass_kg_ha", bins=43, binrange=(800, 5400))
    _ax.set_xlim(800, 5400)
    sns.despine()

    _ax.set_xlabel("dry matter biomass (kg$\\,$ha$^{-1}$)")
    _fig.tight_layout()
    _fig.savefig(args.figures_out_dir / "ruumi-biomass-distribution.eps")
    _fig.savefig(args.figures_out_dir / "ruumi-biomass-distribution.png")
    _ax
    return


@app.cell
def _(ruumi_ds):
    counts_per_geometry = (ruumi_ds["geometry"].groupby([ruumi_ds["geometry"].to_wkt()]).count()).reset_index()
    _ax = counts_per_geometry.geometry.hist(bins=50)
    _ax.axvline(x=10, color="red")
    _ax.set_xlim(-20, 250)
    _ax
    return


@app.cell
def _(ruumi_ds):
    print(f"First measurement from {ruumi_ds.measurement_date.min().date()}")
    print(f"Last measurement from {ruumi_ds.measurement_date.max().date()}")
    q = 0.20
    print(f"{(1-q)*100}% of the measurements are after {ruumi_ds.measurement_date.dt.date.quantile(q)}.")
    ruumi_ds.measurement_date.dt.year.hist(bins=20)
    return


@app.cell
def _():
    ha_per_pixel = 10*10/10_000
    ha_per_sqm = 10_000
    return ha_per_pixel, ha_per_sqm


@app.cell
def _(ha_per_sqm, ruumi_ds):
    crs_meters = "epsg:27700" # British National Grid (BNG)/Ordnance Survey National Grid reference system (OSGB)
    field_sizes_ruumi_ha = ruumi_ds.geometry.to_crs(crs_meters).drop_duplicates().area.divide(ha_per_sqm)
    _ax = field_sizes_ruumi_ha.hist(bins=20)
    _ax.set_xlabel("field size [ha]")
    _ax.set_xlim(0, 6)
    print(f"Smallest field: {field_sizes_ruumi_ha.min():.3f}ha.")
    print(f"Biggest field: {field_sizes_ruumi_ha.max():.2f}ha.")
    print(f"Total area: {field_sizes_ruumi_ha.sum():.1f}ha.")
    print(f"80% of the fields are smaller than {field_sizes_ruumi_ha.quantile(0.8):.2f}ha")
    _ax
    return (field_sizes_ruumi_ha,)


@app.cell
def _(field_sizes_ruumi_ha, ha_per_pixel):
    for _px in range(0, 50, 10):
        print(f"{len(field_sizes_ruumi_ha[field_sizes_ruumi_ha < ha_per_pixel * _px])}/{len(field_sizes_ruumi_ha)} fields are smaller than {_px}px/{_px*ha_per_pixel}ha")
    return


if __name__ == "__main__":
    app.run()
