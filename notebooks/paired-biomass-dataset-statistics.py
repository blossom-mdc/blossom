import marimo

__generated_with = "0.18.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo

    import argparse

    from pathlib import Path
    from datetime import date

    import numpy as np
    import pandas as pd
    import geopandas as gpd
    import seaborn as sns
    import matplotlib.pyplot as plt
    return Path, gpd, mo, np, pd, sns


@app.cell
def _(mo):
    mo.md(r"""
    ## Argument handling
    """)
    return


@app.cell
def _(Path):
    figures_output_dir = Path("/data/outputs-snakemake/figures/")
    paired_s1_all_dataset = Path("/data/outputs-snakemake/dataset-all-buffer10-paired-biomass-s1-single-date-filtered.parquet")
    paired_s2_all_dataset = Path("/data/outputs-snakemake/dataset-all-buffer10-paired-biomass-s2-single-date-filtered.parquet")
    paired_s1_s2_all_dataset = Path("/data/outputs-snakemake/dataset-all-buffer10-paired-biomass-s1-s2-single-date-filtered.parquet")

    paired_s1_rothamsted_dataset = Path("/data/outputs-snakemake/dataset-rothamsted-paired-biomass-s1-single-date-filtered.parquet")
    paired_s2_rothamsted_dataset = Path("/data/outputs-snakemake/dataset-rothamsted-paired-biomass-s2-single-date-filtered.parquet")
    paired_s1_s2_rothamsted_dataset = Path("/data/outputs-snakemake/dataset-rothamsted-paired-biomass-s1-s2-single-date-filtered.parquet")
    return (
        figures_output_dir,
        paired_s1_all_dataset,
        paired_s1_rothamsted_dataset,
        paired_s1_s2_all_dataset,
        paired_s1_s2_rothamsted_dataset,
        paired_s2_all_dataset,
        paired_s2_rothamsted_dataset,
    )


@app.cell
def _(
    figures_output_dir,
    paired_s1_all_dataset,
    paired_s1_rothamsted_dataset,
    paired_s1_s2_all_dataset,
    paired_s1_s2_rothamsted_dataset,
    paired_s2_all_dataset,
    paired_s2_rothamsted_dataset,
):
    assert figures_output_dir.is_dir(), ("Not a dir!", figures_output_dir)
    assert paired_s1_all_dataset.is_file(), ("Not a file!", paired_s1_all_dataset)
    assert paired_s2_all_dataset.is_file(), ("Not a file!", paired_s2_all_dataset)
    assert paired_s1_s2_all_dataset.is_file(), ("Not a file!", paired_s1_s2_all_dataset)

    assert paired_s1_rothamsted_dataset.is_file(), ("Not a file!", paired_s1_rothamsted_dataset)
    assert paired_s2_rothamsted_dataset.is_file(), ("Not a file!", paired_s2_rothamsted_dataset)
    assert paired_s1_s2_rothamsted_dataset.is_file(), ("Not a file!", paired_s1_s2_all_dataset)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Load data
    """)
    return


@app.cell
def _(
    gpd,
    paired_s1_all_dataset,
    paired_s1_rothamsted_dataset,
    paired_s1_s2_all_dataset,
    paired_s1_s2_rothamsted_dataset,
    paired_s2_all_dataset,
    paired_s2_rothamsted_dataset,
):
    ds_all_s1 = gpd.read_parquet(paired_s1_all_dataset)
    ds_all_s2 = gpd.read_parquet(paired_s2_all_dataset)
    ds_all_s1_s2 = gpd.read_parquet(paired_s1_s2_all_dataset)

    ds_rothamsted_s1 = gpd.read_parquet(paired_s1_rothamsted_dataset)
    ds_rothamsted_s2 = gpd.read_parquet(paired_s2_rothamsted_dataset)
    ds_rothamsted_s1_s2 = gpd.read_parquet(paired_s1_s2_rothamsted_dataset)
    return (
        ds_all_s1,
        ds_all_s1_s2,
        ds_all_s2,
        ds_rothamsted_s1,
        ds_rothamsted_s1_s2,
        ds_rothamsted_s2,
    )


@app.cell
def _(mo):
    mo.md(r"""
    ## Table of number of samples
    """)
    return


@app.cell
def _(
    ds_all_s1,
    ds_all_s1_s2,
    ds_all_s2,
    ds_rothamsted_s1,
    ds_rothamsted_s1_s2,
    ds_rothamsted_s2,
    pd,
):
    df_count = pd.DataFrame({
        "rothamsted": [len(ds_rothamsted_s1), len(ds_rothamsted_s2), len(ds_rothamsted_s1_s2)],
        "ruumi": [len(ds_all_s1), len(ds_all_s2), len(ds_all_s1_s2)],
    })
    df_count.index = ["S1", "S2", "S1+S2"]
    df_count.name = "Number of samples"
    df_count
    return (df_count,)


@app.cell
def _(df_count):
    print(df_count.style.to_latex(
        hrules=True,
        caption="Number of paired satellite image and biomass measurement for the two datasets and the different pairings.",
        position="h",
        position_float="centering",
        label="tab:dataset-sample-numbers"
    ))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Dataset statistics
    * number of samples
    * mean value
    * standard deviation
    * min/max or 5/95percentiles
    """)
    return


@app.cell
def _():
    #pd.set_option('display.float_format', lambda x: '%.2f' % x)
    return


@app.cell
def _():
    s1_cols = ["vv_db_median", "vh_db_median"]
    s2_cols = ["ndvi_median", "evi_median", "ndmi_median"]
    bm_cols = ["measured_biomass_kg_ha", "source"]
    return bm_cols, s1_cols, s2_cols


@app.cell
def _(bm_cols, ds_rothamsted_s1, s1_cols):
    ds_rothamsted_s1[s1_cols + bm_cols].describe()
    return


@app.cell
def _(bm_cols, ds_rothamsted_s2, s2_cols):
    ds_rothamsted_s2[s2_cols + bm_cols].describe()
    return


@app.cell
def _(bm_cols, ds_rothamsted_s1_s2, s1_cols, s2_cols):
    ds_rothamsted_s1_s2[s1_cols + s2_cols + bm_cols].describe()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## biomass table
    """)
    return


@app.cell
def _(
    ds_all_s1,
    ds_all_s1_s2,
    ds_all_s2,
    ds_rothamsted_s1,
    ds_rothamsted_s1_s2,
    ds_rothamsted_s2,
    np,
    pd,
):
    biomass_col = "measured_biomass_kg_ha"

    def get_stats(df):
        b = df[biomass_col]
        # std() uses ddof=1 by default. Handle single-sample case gracefully.
        std_val = b.std() if len(df) > 1 else np.nan
        return [len(df), #b.min(), 
                b.mean(), #b.max(), 
                std_val]

    ruumi_dfs = [ds_all_s1, ds_all_s2, ds_all_s1_s2]
    roth_dfs  = [ds_rothamsted_s1, ds_rothamsted_s2, ds_rothamsted_s1_s2]
    row_labels = ["S1", "S2", "S1+S2"]

    data = []
    for i in range(3):
        data.append(get_stats(ruumi_dfs[i]) + get_stats(roth_dfs[i]))

    cols = pd.MultiIndex.from_tuples([
        ('ruumi', 'num samples', ''),
        ('ruumi', 'biomass', 'mean'),
        ('ruumi', 'biomass', 'std'),
        ('rothamsted', 'num samples', ''),
        ('rothamsted', 'biomass', 'mean'),
        ('rothamsted', 'biomass', 'std'),
    ])

    df_stats = pd.DataFrame(data, index=row_labels, columns=cols)

    df_styled = (df_stats
                 .style
                 .format(precision=0)
    )
    print(df_stats.to_latex(float_format="%.2f"))
    df_styled
    return


@app.cell
def _(bm_cols, ds_rothamsted_s1_s2):
    #bm_cols = ["measured_biomass_kg_ha"]
    describe_cols = ["count", "mean", "min", "max", "std"]
    #    "rothamsted": [len(ds_rothamsted_s1), len(ds_rothamsted_s2), len(ds_rothamsted_s1_s2)],
    #    "ruumi": [len(ds_all_s1), len(ds_all_s2), len(ds_all_s1_s2)],
    ds_rothamsted_s1_s2[bm_cols].describe().T[describe_cols]

    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Ascending/Descending orbit
    """)
    return


@app.cell
def _(ds_all_s1, sns):
    _s1_orbit_time = ds_all_s1[["sat:orbit_state", "image_date"]].copy()
    _s1_orbit_time["image_time"] = _s1_orbit_time.image_date.dt.hour
    _s1_orbit_time = _s1_orbit_time.reset_index(drop=True)
    _ax = sns.histplot(_s1_orbit_time, x="image_time", hue="sat:orbit_state")
    _ax.set_title("ruumi")
    return


@app.cell
def _(ds_rothamsted_s1, sns):
    _s1_orbit_time = ds_rothamsted_s1[["sat:orbit_state", "image_date"]].copy()
    _s1_orbit_time["image_time"] = _s1_orbit_time.image_date.dt.hour
    _s1_orbit_time = _s1_orbit_time.reset_index(drop=True)
    _ax = sns.histplot(_s1_orbit_time, x="image_time", hue="sat:orbit_state")
    _ax.set_title("rothamsted")
    return


if __name__ == "__main__":
    app.run()
