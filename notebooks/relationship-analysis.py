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
    import geopandas as gpd
    import pandas as pd
    import seaborn as sns
    import matplotlib.pyplot as plt
    return Path, argparse, date, gpd, mo, np, pd, plt, sns


@app.cell
def _(mo):
    mo.md(r"""
    ## Argument handling
    """)
    return


@app.cell
def _():
    #default_dataset_name = "all-buffer10"
    default_dataset_name = "rothamsted"
    # default_figures_output_dir = "/data/extracted-satellite-image-features/2025-12-09-timeseries-rothamsted/figures/"
    # #default_dataset_path = "/data/extracted-satellite-image-features/2025-12-04-timeseries-all/"
    # default_paired_s1_dataset = "/data/extracted-satellite-image-features/2025-12-09-timeseries-rothamsted/dataset-paired-biomass-s1-single-date.parquet"
    # default_paired_s2_dataset = "/data/extracted-satellite-image-features/2025-12-09-timeseries-rothamsted/dataset-paired-biomass-s2-single-date.parquet"
    default_figures_output_dir = "/data/outputs-snakemake/figures/"
    default_paired_s1_dataset = f"/data/outputs-snakemake/dataset-{default_dataset_name}-paired-biomass-s1-single-date-filtered.parquet"
    default_paired_s2_dataset = f"/data/outputs-snakemake/dataset-{default_dataset_name}-paired-biomass-s2-single-date-filtered.parquet"
    default_paired_s1_s2_dataset = f"/data/outputs-snakemake/dataset-{default_dataset_name}-paired-biomass-s1-s2-single-date-filtered.parquet"
    return (
        default_dataset_name,
        default_figures_output_dir,
        default_paired_s1_dataset,
        default_paired_s1_s2_dataset,
        default_paired_s2_dataset,
    )


@app.cell
def _(
    Path,
    argparse,
    default_dataset_name,
    default_figures_output_dir,
    default_paired_s1_dataset,
    default_paired_s1_s2_dataset,
    default_paired_s2_dataset,
):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-name", default=default_dataset_name, type=str)
    parser.add_argument("--paired-s1-dataset", default=Path(default_paired_s1_dataset), type=Path)
    parser.add_argument("--paired-s2-dataset", default=Path(default_paired_s2_dataset), type=Path)
    parser.add_argument("--paired-s1-s2-dataset", default=Path(default_paired_s1_s2_dataset), type=Path)
    parser.add_argument("--figures-output-dir", default=Path(default_figures_output_dir), type=Path)
    parser.add_argument("--create-pairplots", action="store_true", default=False,
                        help="pair plots are slow, so don't enable them by default")
    args = parser.parse_args()

    assert args.figures_output_dir.is_dir(), ("Not a dir!", args.figures_output_dir)
    assert args.paired_s1_dataset.is_file(), ("Not a file!", args.paired_s1_dataset)
    assert args.paired_s2_dataset.is_file(), ("Not a file!", args.paired_s2_dataset)
    assert args.paired_s1_s2_dataset.is_file(), ("Not a file!", args.paired_s1_s2_dataset)

    print(
    f"""Plotting relationship plots for '{args.dataset_name}' from
    * {args.paired_s1_dataset}
    * {args.paired_s2_dataset}
    * {args.paired_s1_s2_dataset}
    Saving to '{args.figures_output_dir}'.
    """
    )
    return (args,)


@app.cell
def _(date):
    today_isoformat = date.today().isoformat()
    today_isoformat
    return (today_isoformat,)


@app.cell
def _():
    era5_variables = ['t2m_min', 'swvl1_mean', 'avg_sdswrf_mean', 'src_mean', 
                      'stl1_min', 'stl1_max', 'tp_sum', 't2m_max', 'e_sum']
    return


@app.cell
def _(sns):
    sns.set_theme(style="ticks")
    return


@app.function
def blossom_visual_style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return ax


@app.cell
def _(sns):
    def correlation_plot(corr, mask, _ax, _fig, label=""):
        if not label: label = "Pearson correlation coefficient"

        sns.heatmap(corr, mask=mask, 
                    vmax=1, vmin=-1, center=0, 
                    square=True, 
                    linewidths=.5, 
                    linecolor="white",
                    cbar_kws={
                    "shrink": 0.8,
                    "label": label,
                    },            
                    annot=True, fmt=".2f",
                    #cmap="RdBu_r",
                    cmap="vlag",
                    ax=_ax,
                   )
        _ax.set_xticklabels(_ax.get_xticklabels(), rotation=45, ha="right")
        _ax.tick_params(axis="x", pad=2)
        _ax.tick_params(axis="both")#labelsize=7)
        _ax = blossom_visual_style(_ax)

        _fig.tight_layout()
        return _fig, _ax
    return (correlation_plot,)


@app.cell
def _(mo):
    mo.md(r"""
    ## S1 dataset
    """)
    return


@app.cell
def _(args, gpd):
    s1_ds = gpd.read_parquet(args.paired_s1_dataset)
    if "all" in args.dataset_name:
        print(f"Filtering rothamsted from '{args.dataset_name}' dataset.")
        allowed_sources = {"agrinet", "ruumi_unknown_diligence", "ruumi_diligent"}
        s1_ds = s1_ds[s1_ds.source.isin(allowed_sources)]

    print(f"N={len(s1_ds)} (SAR)")
    return (s1_ds,)


@app.cell
def _(s1_ds):
    s1_ds.source.value_counts()
    return


@app.cell
def _(s1_ds, sns):
    _ax = sns.histplot(s1_ds, x="measured_biomass_kg_ha")
    blossom_visual_style(_ax)
    return


@app.cell
def _(s1_ds, sns):
    _ax = sns.histplot(s1_ds, x="image_date")
    blossom_visual_style(_ax)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Pairplot+correlation plot: Weather -- SAR
    """)
    return


@app.cell
def _(args, s1_ds, sns, today_isoformat):
    _s1_variables = ['vv_db_median', 'vh_db_median', 'local_incidence_angle_median']
    bm_variables = ["measured_biomass_kg_ha",]
    _era5_selection = [
      "swvl1_mean",
      "avg_sdswrf_mean",
      "src_mean",
      "stl1_max",
      "tp_sum",
      "t2m_max",
      "e_sum"
    ]

    vars_for_pairplot =_era5_selection + ["soil_moisture"] + bm_variables + _s1_variables

    if args.create_pairplots:
        _pairplot = sns.pairplot(s1_ds.reset_index()[vars_for_pairplot], kind="hist")
        _pairplot.figure.suptitle(f"N={len(s1_ds)}")

        _fig_out_path = args.figures_output_dir / f"{today_isoformat}-pairplot-{args.dataset_name}-s1-weather.eps"
        _pairplot.savefig(_fig_out_path, bbox_inches='tight')
        _pairplot.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
        _pairplot
    return (vars_for_pairplot,)


@app.cell
def _(
    args,
    correlation_plot,
    np,
    plt,
    s1_ds,
    today_isoformat,
    vars_for_pairplot,
):
    _corr = s1_ds[vars_for_pairplot].corr()
    _mask = np.triu(np.ones_like(_corr, dtype=bool), k=1)  # hide upper triangle, keep diagonal
    _fig, _ax = plt.subplots(figsize=(12, 12))

    correlation_plot(corr=_corr, mask=_mask, _ax=_ax, _fig=_fig)

    _fig_out_path = args.figures_output_dir / f"{today_isoformat}-correlation-heatmap-{args.dataset_name}-s1-weather.pdf"
    _fig.savefig(_fig_out_path, bbox_inches='tight')
    _fig.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 1D-Histograms
    """)
    return


@app.cell
def _(plt, s1_ds, sns):
    vars_to_plot_s1 = [c for c in s1_ds.columns if "median" in c] + [
        "mean_aspect_deg", "mean_elevation_m", "mean_slope_deg", 
         "measured_biomass_kg_ha", 
         "sat:orbit_state", "sat:relative_orbit", "soil_moisture", "soil_state",]

    _ncols = 4
    _nrows = (len(vars_to_plot_s1)  // _ncols) + 1

    _fig, _axes = plt.subplots(nrows=_nrows, ncols=_ncols, figsize=(12, 10))
    _axes = _axes.flatten()

    for _ax, _var in zip(_axes, vars_to_plot_s1):
        sns.histplot(s1_ds[_var], ax=_ax)
        blossom_visual_style(_ax)
    _fig.tight_layout()
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### (Local) incidence angle
    """)
    return


@app.cell
def _(s1_ds):
    s1_ds.columns
    return


@app.cell
def _(s1_ds):
    if "Field" in s1_ds:  # only for Rothamstad, nur ruumi
        s1_ds["Field"].unique()
    return


@app.cell
def _(plt, s1_ds):
    _field_names = ["Longlands North", "Dairy South", "Higher Wyke Moor", "Orchard Dean North"]

    if "Field" in s1_ds:  # only for Rothamstad, not ruumi
        _fig, _axes = plt.subplots(1, len(_field_names), 
                                   figsize=(3*len(_field_names), 3))
        for _ax, _field_name in zip(_axes, _field_names):
            _field_ds = s1_ds[s1_ds["Field"] == _field_name]
            _field_ds["local_incidence_angle_median"].hist(bins=62, ax=_ax)
            _slope = _field_ds["mean_slope_deg"].unique()[0]
            _ax.set_title(f"{_field_name}\nSlope: {_slope:.1f}°")
        _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Correlation plots
    """)
    return


@app.cell
def _():
    label_map_s1 = {
        "vv_db_median": "$\\text{median}(\\gamma^\\circ_\\text{VV})$",
        "vh_db_median": "$\\text{median}(\\gamma^\\circ_\\text{VH})$",
        "vv_db_std": "$\\text{std}(\\gamma^\\circ_\\text{VV})$",
        "vh_db_std": "$\\text{std}(\\gamma^\\circ_\\text{VH})$",
        "rvi_median": "RVI",
        "cr_median": "cross-ratio",
        "local_incidence_angle_median": "LIA",
        "mean_aspect_deg": "aspect",
        "mean_elevation_m": "elevation",
        "mean_slope_deg": "slope",
        "soil_moisture": "soil water index",
        "measured_biomass_kg_ha": "biomass",
    }
    units = {
        "vv_db_median": "dB",
        "vh_db_median": "dB",
        "local_incidence_angle_median": "°",
        "mean_elevation_m": "m",
        "mean_slope_deg": "°",
        "measured_biomass_kg_ha": "kg ha$^{-1}$",

    }
    label_map_s1_with_units = {k: f"{label_map_s1[k]} ({units[k]})" if k in units else f"{label_map_s1[k]}" for k in label_map_s1}
    label_map_s1_with_units
    return label_map_s1, label_map_s1_with_units, units


@app.cell
def _(mo):
    mo.md(r"""
    ### Correlation plots with backscatter std
    """)
    return


@app.cell
def _():
    variables_correlation = ["vv_db_median", "vh_db_median", "rvi_median", "cr_median", 
                             "vv_db_std", "vh_db_std",
                             "local_incidence_angle_median",
                             "mean_slope_deg",
                             "soil_moisture", "measured_biomass_kg_ha"]
    variables_correlation_s1 = variables_correlation
    return variables_correlation, variables_correlation_s1


@app.cell
def _(
    args,
    correlation_plot,
    label_map_s1,
    np,
    plt,
    s1_ds,
    today_isoformat,
    variables_correlation,
):
    corr = s1_ds[variables_correlation].corr(method="pearson")
    corr = corr.rename(index=label_map_s1, columns=label_map_s1)
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)  # hide upper triangle, keep diagonal

    _fig, _ax = plt.subplots(figsize=(9, 7))

    correlation_plot(corr=corr, mask=mask, _ax=_ax, _fig=_fig)

    _fig_out_path = args.figures_output_dir / f"{today_isoformat}-correlation-heatmap-{args.dataset_name}-s1-with-std.eps"
    _fig.savefig(_fig_out_path, bbox_inches='tight')
    _fig.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(
    args,
    correlation_plot,
    label_map_s1,
    np,
    plt,
    s1_ds,
    today_isoformat,
    variables_correlation,
):
    spearman_corr = s1_ds[variables_correlation].corr(method="spearman")
    spearman_corr = spearman_corr.rename(index=label_map_s1, columns=label_map_s1)
    _mask = np.triu(np.ones_like(spearman_corr, dtype=bool), k=1)  # hide upper triangle, keep diagonal

    _fig, _ax = plt.subplots(figsize=(9, 7))

    correlation_plot(corr=spearman_corr, mask=_mask, _ax=_ax, _fig=_fig)

    _fig_out_path = args.figures_output_dir / f"{today_isoformat}-spearman-heatmap-{args.dataset_name}-s1-with-std.eps"
    _fig.savefig(_fig_out_path, bbox_inches='tight')
    _fig.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Correlation plots comparing ascending/descending only
    """)
    return


@app.cell
def _(
    args,
    correlation_plot,
    label_map_s1,
    np,
    plt,
    s1_ds,
    today_isoformat,
    variables_correlation_s1_no_std,
):
    s1_afternoon = s1_ds[s1_ds["sat:orbit_state"] == "ascending"]
    s1_morning = s1_ds[s1_ds["sat:orbit_state"] == "descending"]
    corr_afternoon_raw = s1_afternoon[variables_correlation_s1_no_std].corr()
    corr_afternoon = corr_afternoon_raw.rename(index=label_map_s1, columns=label_map_s1)
    corr_morning_raw = s1_morning[variables_correlation_s1_no_std].corr()
    corr_morning = corr_morning_raw.rename(index=label_map_s1, columns=label_map_s1)

    _mask = np.triu(np.ones_like(corr_afternoon, dtype=bool), k=1)  # hide upper triangle, keep diagonal

    _fig, _axes = plt.subplots(1, 2, figsize=(18, 7))
    correlation_plot(corr=corr_morning, mask=_mask, _ax=_axes[0], _fig=_fig)
    _axes[0].set_title("S1 morning/descending")
    correlation_plot(corr=corr_afternoon, mask=_mask, _ax=_axes[1], _fig=_fig)

    _fig_out_path = args.figures_output_dir / f"{today_isoformat}-correlation-heatmap-{args.dataset_name}-s1-per-orbit.eps"
    _fig.savefig(_fig_out_path, bbox_inches='tight')
    _fig.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return s1_afternoon, s1_morning


@app.cell
def _():
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Correlation plots without std
    """)
    return


@app.cell
def _(args, correlation_plot, label_map_s1, np, plt, s1_ds, today_isoformat):
    variables_correlation_s1_no_std = [
        "vv_db_median", "vh_db_median", "rvi_median", "cr_median", 
                             "local_incidence_angle_median",
                             #"mean_aspect_deg", "mean_elevation_m", 
                             "mean_slope_deg",
                             "soil_moisture", "measured_biomass_kg_ha"]


    corr_s1_no_std = s1_ds[variables_correlation_s1_no_std].corr()
    corr_s1_no_std = corr_s1_no_std.rename(index=label_map_s1, columns=label_map_s1)
    _mask = np.triu(np.ones_like(corr_s1_no_std, dtype=bool), k=1)  # hide upper triangle, keep diagonal

    _fig, _ax = plt.subplots(figsize=(8, 6))

    correlation_plot(corr=corr_s1_no_std, mask=_mask, _ax=_ax, _fig=_fig)
    _fig_out_path = args.figures_output_dir / f"{today_isoformat}-correlation-heatmap-{args.dataset_name}-s1-no-std.eps"
    _fig.savefig(_fig_out_path, bbox_inches='tight')
    _fig.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return (variables_correlation_s1_no_std,)


@app.cell
def _(mo):
    mo.md(r"""
    ### correlation tables
    comparing both orbits as well as asc/descending orbit seperatly. different combinations of features. output
    """)
    return


@app.cell
def _(
    label_map_s1,
    mo,
    pd,
    s1_afternoon,
    s1_ds,
    s1_morning,
    variables_correlation_s1,
):
    def _():
        method = "pearson"
        corr_afternoon_raw = s1_afternoon[variables_correlation_s1].corr(method)
        corr_morning_raw = s1_morning[variables_correlation_s1].corr(method)


        _corr_desc = corr_morning_raw["measured_biomass_kg_ha"].copy()
        _corr_desc.name = "descending"
        _corr_asc = corr_afternoon_raw["measured_biomass_kg_ha"].copy()
        _corr_asc.name = "ascending"

        _corr_all = s1_ds[variables_correlation_s1].corr(method)["measured_biomass_kg_ha"]
        _corr_all.name = "both"

        _corr_orbits = pd.DataFrame([_corr_all, _corr_asc, _corr_desc])
        _corr_orbits = _corr_orbits.drop(columns=["measured_biomass_kg_ha", "soil_moisture"])
        _corr_orbits = _corr_orbits.rename(index=label_map_s1, columns=label_map_s1)
        _corr_orbits = _corr_orbits.T

        return _corr_orbits


    corr_orbits_raw = _()
    print(corr_orbits_raw.to_latex(
        float_format="%.2f",
        caption="""Comparison of Pearson correlation coefficients ($\\rho$) between measured biomass and Sentinel-1 SAR parameters for ascending and descending orbits.
        Bold values show the highest absolute Pearson coefficient.
        For brevity, median and standard deviation features are only noted for the backscatter, for all other features the median of the pixel values of each field is used.""",
        position="htb",
        label="tbl:results-relationship-s1-orbit-comparison"
    ))

    mo.ui.table(corr_orbits_raw, 
                format_mapping={c: "{:.2f}".format for c in corr_orbits_raw.columns}, 
               )
    return


@app.cell
def _():
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 2D relationship plots
    """)
    return


@app.cell
def _(s1_ds, sns):
    _ax = sns.histplot(s1_ds.soil_moisture)
    blossom_visual_style(_ax)
    return


@app.cell
def _():
    ylims_s1 = {
        "vv_db_median": (-21, -8),
        "vh_db_median": (-25, -12),
    }
    xlims_s1 = (800, 5200)
    return xlims_s1, ylims_s1


@app.cell
def _(
    args,
    label_map_s1_with_units,
    plt,
    s1_ds,
    sns,
    today_isoformat,
    xlims_s1,
    ylims_s1,
):
    variables_s1_2d_relationship = ["vv_db_median", "vh_db_median"]
    _ds = s1_ds.reset_index()


    _fig, _axes = plt.subplots(nrows=1, ncols=2, figsize=(8, 3.5), constrained_layout=True)
    cbar_ax = _fig.add_axes([1., 0.23, 0.015, 0.7])   # [left, bottom, width, height]
    _axes = _axes.flatten()


    for _ax, _variable in zip(_axes, variables_s1_2d_relationship):
        sns.histplot(_ds,    
                     x="measured_biomass_kg_ha", y=_variable, 
                     bins=40, thresh=0, cmap="crest", ax=_ax, cbar=True, cbar_ax=cbar_ax)
        _ax.set_ylabel(label_map_s1_with_units[_variable])
        _ax.set_xlabel(label_map_s1_with_units["measured_biomass_kg_ha"])
        if _variable in ylims_s1:
            _ax.set_ylim(ylims_s1[_variable])
        _ax.set_xlim(xlims_s1)

        blossom_visual_style(_ax)
        _ax.tick_params(left=True, axis='y')
        _ax.tick_params(bottom=True, axis='x')
    cbar_ax.set_ylabel("count")

    _figure_out_path = args.figures_output_dir / f"{today_isoformat}-2d-histogramm-{args.dataset_name}-backscatter-biomass.eps"
    _fig.savefig(_figure_out_path, bbox_inches='tight')
    _fig.savefig(_figure_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    #### seperate per polarization
    """)
    return


@app.cell
def _(
    args,
    label_map_s1_with_units,
    np,
    plt,
    s1_ds,
    today_isoformat,
    xlims_s1,
    ylims_s1,
):
    def histogramm_2d_sar(fig, ax, variable):
        x = s1_ds["measured_biomass_kg_ha"]
        y = s1_ds[variable]

        xbins = 20
        ybins = 5

        H, yedges, xedges = np.histogram2d(y, x, bins=20)

        if not ax and not fig:
            fig, ax = plt.subplots(1)
        H[H <= 1] = np.nan
        im = ax.pcolormesh(xedges, yedges, H, cmap='crest')# clim=10)#, vmax=0.25)
        fig.colorbar(im, ax=ax)
        ax.set_xlim(x.min(), x.max())
        ax.set_ylim(y.min(), y.max())
        ax.set_xlabel(label_map_s1_with_units["measured_biomass_kg_ha"])    
        ax.set_ylim(ylims_s1[variable])
        ax.set_xlim(xlims_s1)
        ax.set_ylabel(label_map_s1_with_units[variable])
        blossom_visual_style(ax)
        return ax


    # _fig, _ax = plt.subplots(1, 1, figsize=(4.2, 3), constrained_layout=True)
    # histogramm_2d_sar(_fig, _ax, "vv_db_median")
    # _fig
    figures_density_sar = list()
    for _var in ["vv_db_median", "vh_db_median"]:
        _fig, _ax = plt.subplots(1, 1, figsize=(4.2, 3), constrained_layout=True)
        histogramm_2d_sar(_fig, _ax, _var)
        _figure_out_path = args.figures_output_dir / f"{today_isoformat}-2d-histogramm-{args.dataset_name}-backscatter-{_var}-biomass.eps"
        _fig.savefig(_figure_out_path, bbox_inches='tight')
        _fig.savefig(_figure_out_path.with_suffix(".pdf"), bbox_inches='tight')
        figures_density_sar.append(_fig)
    return (figures_density_sar,)


@app.cell
def _(figures_density_sar):
    figures_density_sar[0]
    return


@app.cell
def _(figures_density_sar):
    figures_density_sar[1]
    return


@app.cell
def _():
    # _ds = s1_ds.reset_index()
    # figures_relationship_backscatter = list()
    # for _variable in variables_s1_2d_relationship:
    #     _fig, _axes = plt.subplots(nrows=1, ncols=1, figsize=(4.2, 3), constrained_layout=True)
    #     _cbar_ax = _fig.add_axes([1., 0.23, 0.025, 0.7])   # [left, bottom, width, height]
    

    #     sns.histplot(_ds,    
    #                  x="measured_biomass_kg_ha", y=_variable, 
    #                  bins=40, thresh=0, cmap="crest", ax=_axes, cbar=True, cbar_ax=_cbar_ax)
    #     _axes.set_ylabel(label_map_s1_with_units[_variable])
    #     _axes.set_xlabel(label_map_s1_with_units["measured_biomass_kg_ha"])
    #     if _variable in ylims_s1:
    #         _axes.set_ylim(ylims_s1[_variable])
    #     _axes.set_xlim(xlims_s1)

    #     blossom_visual_style(_axes)
    #     _axes.tick_params(left=True, axis='y')
    #     _axes.tick_params(bottom=True, axis='x')
    #     _cbar_ax.set_ylabel("count")

    #     _figure_out_path = args.figures_output_dir / f"{today_isoformat}-2d-histogramm-{args.dataset_name}-backscatter-{_variable}-biomass.eps"
    #     _fig.savefig(_figure_out_path, bbox_inches='tight')
    #     _fig.savefig(_figure_out_path.with_suffix(".pdf"), bbox_inches='tight')
    #     figures_relationship_backscatter.append(_fig)
    return


@app.cell
def _():
    # figures_relationship_backscatter[0]
    return


@app.cell
def _():
    # figures_relationship_backscatter[1]
    return


@app.cell
def _(mo):
    mo.md(r"""
    #### seperate per orbit
    """)
    return


@app.cell
def _(s1_ds, sns):
    _ds = s1_ds.reset_index()
    _g = sns.FacetGrid(_ds, col="sat:orbit_state")
    _g.map_dataframe(sns.histplot, x="measured_biomass_kg_ha", y="vv_db_median", cmap="crest")
    return


@app.cell
def _(
    args,
    label_map_s1_with_units,
    np,
    plt,
    s1_afternoon,
    s1_ds,
    s1_morning,
    today_isoformat,
    xlims_s1,
    ylims_s1,
):
    def plot_2d_hist(fig, ax, variable, ds):
        x = ds["measured_biomass_kg_ha"]
        y = ds[variable]

        xbins = 20
        ybins = 5

        # use both xbins/ybins if you want:
        # H, yedges, xedges = np.histogram2d(y, x, bins=[ybins, xbins])
        H, yedges, xedges = np.histogram2d(y, x, bins=20)

        # Normalize each x-bin (column) so it sums to 1
        H[H <= 1] = np.nan
        H = H / (np.nansum(H, axis=0, keepdims=True) + 1e-9)

        im = ax.pcolormesh(xedges, yedges, H, cmap='crest', vmax=0.17)
        fig.colorbar(im, ax=ax)

        ax.set_xlim(x.min(), x.max())
        ax.set_ylim(y.min(), y.max())
        ax.set_xlabel(label_map_s1_with_units["measured_biomass_kg_ha"])
        ax.set_ylabel(label_map_s1_with_units[variable])

        return ax

    _fig, _axes = plt.subplots(3, 2, figsize=(8, 9), constrained_layout=True, sharex="col", sharey="col")

    plot_2d_hist(_fig, _axes[0, 0], "vv_db_median", s1_ds)
    plot_2d_hist(_fig, _axes[0, 1], "vh_db_median", s1_ds)

    plot_2d_hist(_fig, _axes[1, 0], "vv_db_median", s1_afternoon)
    plot_2d_hist(_fig, _axes[1, 1], "vh_db_median", s1_afternoon)

    plot_2d_hist(_fig, _axes[2, 0], "vv_db_median", s1_morning)
    plot_2d_hist(_fig, _axes[2, 1], "vh_db_median", s1_morning)

    # Optional titles for rows/cols
    _axes[0, 0].set_title("VV")
    _axes[0, 1].set_title("VH")
    _axes[0, 0].text(0.02, 0.98, "Both orbits", transform=_axes[0, 0].transAxes, va="top", ha="left")
    _axes[1, 0].text(0.02, 0.98, "Afternoon\nAscending", transform=_axes[1, 0].transAxes, va="top", ha="left")
    _axes[2, 0].text(0.02, 0.98, "Morning\nDescending", transform=_axes[2, 0].transAxes, va="top", ha="left")

    for ax in _axes[:, 0]:
        ax.set_ylim(ylims_s1["vv_db_median"])
        ax.set_xlim(xlims_s1)

    for ax in _axes[:, 1]:
        ax.set_ylim(ylims_s1["vh_db_median"])
        ax.set_xlim(xlims_s1)

    for _ax in _axes.flatten():
        blossom_visual_style(_ax)

    _figure_out_path = args.figures_output_dir / f"{today_isoformat}-2d-histogramm-{args.dataset_name}-backscatter-biomass-biomass-normalized-orbit-comparison.eps"
    _fig.savefig(_figure_out_path, bbox_inches='tight')
    _fig.savefig(_figure_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(label_map_s1_with_units, np, plt, s1_ds, xlims_s1, ylims_s1):
    def histogramm_2d_sar_normalized(fig, ax, variable):
        x = s1_ds["measured_biomass_kg_ha"]
        y = s1_ds[variable]

        xbins = 20
        ybins = 5

        H, yedges, xedges = np.histogram2d(y, x, bins=20)
        # Normalize each x-bin (column) so it sums to 1
        H[H<=1] = np.nan
        H = H / (np.nansum(H, axis=0, keepdims=True) + 1e-9)  # 1e-9 to avoid division by zero

        if not ax and not fig:
            fig, ax = plt.subplots(1)
        im = ax.pcolormesh(xedges, yedges, H, cmap='crest', vmax=0.25)
        fig.colorbar(im, ax=ax)
        #ax.colorbar()
        ax.set_xlim(x.min(), x.max())
        ax.set_ylim(y.min(), y.max())
        ax.set_xlabel(label_map_s1_with_units["measured_biomass_kg_ha"])    
        ax.set_ylim(ylims_s1[variable])
        ax.set_xlim(xlims_s1)
        ax.set_ylabel(label_map_s1_with_units[variable])
        blossom_visual_style(ax)
        return ax
    return (histogramm_2d_sar_normalized,)


@app.cell
def _(args, histogramm_2d_sar_normalized, plt, today_isoformat):
    _fig, _axes = plt.subplots(1, 2, figsize=(9, 3), constrained_layout=True)
    histogramm_2d_sar_normalized(_fig, _axes[0], "vv_db_median")
    histogramm_2d_sar_normalized(_fig, _axes[1], "vh_db_median")

    # more distance between subplots
    _fig.get_layout_engine().set(w_pad=8 / 72,)# h_pad=4 / 72, hspace=0, wspace=0)

    _figure_out_path = args.figures_output_dir / f"{today_isoformat}-2d-histogramm-{args.dataset_name}-backscatter-biomass-biomass-normalized.eps"
    _fig.savefig(_figure_out_path, bbox_inches='tight')
    _fig.savefig(_figure_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(args, histogramm_2d_sar_normalized, plt, today_isoformat):
    figures_density_sar_normalized = list()

    for _var in ["vv_db_median", "vh_db_median"]:
        _fig, _ax = plt.subplots(1, 1, figsize=(4.2, 3), constrained_layout=True)
        histogramm_2d_sar_normalized(_fig, _ax, _var)
        _figure_out_path = args.figures_output_dir / f"{today_isoformat}-2d-histogramm-{args.dataset_name}-backscatter-{_var}-biomass-biomass-normalized.eps"
        _fig.savefig(_figure_out_path, bbox_inches='tight')
        _fig.savefig(_figure_out_path.with_suffix(".pdf"), bbox_inches='tight')
        figures_density_sar_normalized.append(_fig)
    return (figures_density_sar_normalized,)


@app.cell
def _(figures_density_sar_normalized):
    figures_density_sar_normalized[0]
    return


@app.cell
def _(figures_density_sar_normalized):
    figures_density_sar_normalized[1]
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Scatterplot Backscatter -- biomass with angle
    """)
    return


@app.cell
def _(s1_ds, sns):
    _ax = sns.histplot(s1_ds, x="local_incidence_angle_median")
    blossom_visual_style(_ax)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Relationship S2 -- biomass
    """)
    return


@app.cell
def _(args, gpd):
    s2_ds = gpd.read_parquet(args.paired_s2_dataset)
    print(f"N={len(s2_ds)} (optical)")
    return (s2_ds,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Value distributions
    """)
    return


@app.cell
def _(plt, s2_ds, sns):
    _vars_to_plot_s2 = [c for c in s2_ds.columns if "median" in c] + [
        "mean_aspect_deg", "mean_elevation_m", "mean_slope_deg", 
        "measured_biomass_kg_ha"]
    print(_vars_to_plot_s2)

    _ncols = 4
    _nrows = (len(_vars_to_plot_s2)  // _ncols) + 1

    _fig, _axes = plt.subplots(nrows=_nrows, ncols=_ncols, figsize=(12, 10))
    _axes = _axes.flatten()

    for _ax, _var in zip(_axes, _vars_to_plot_s2):
        sns.histplot(s2_ds[_var], ax=_ax)
        blossom_visual_style(_ax)
    _fig.tight_layout()
    _fig
    return


@app.cell
def _(s2_ds, sns):
    _ax = sns.histplot(s2_ds, x="image_date")
    blossom_visual_style(_ax)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Correlation
    """)
    return


@app.cell
def _():
    variables_correlation_s2 = [
        'ndvi_median', 'ndmi_median', 'evi_median', 's2rep_median', 'ireci_median',
        'reflectance_B2_median', 'reflectance_B3_median', 'reflectance_B4_median', 'reflectance_B5_median', 'reflectance_B6_median', 'reflectance_B7_median', 'reflectance_B8_median', 'reflectance_B8A_median', 'reflectance_B11_median', 'reflectance_B12_median', 
        'mean_aspect_deg', 'mean_elevation_m', 'mean_slope_deg', 'measured_biomass_kg_ha', ]
    return (variables_correlation_s2,)


@app.cell
def _(units):
    label_map_s2 = {
        "ndvi_median": "NDVI",
        "ndmi_median": "NDMI",
        "evi_median": "EVI",
        "s2rep_median": "S2REP",
        "ireci_median": "IRECI",
        "reflectance_B2_median": "Blue (B2)",
        "reflectance_B3_median": "Green (B3)",
        "reflectance_B4_median": "Red (B4)",
        "reflectance_B5_median": "Red Edge 1 (B5)",
        "reflectance_B6_median": "Red Edge 2 (B6)",
        "reflectance_B7_median": "Red Edge 3 (B7)",
        "reflectance_B8_median": "NIR (B8)",
        "reflectance_B8A_median": "NIR narrow (B8A)",
        "reflectance_B11_median": "SWIR 1 (B11)",
        "reflectance_B12_median": "SWIR 2 (B12)",
        "mean_aspect_deg": "aspect",
        "mean_elevation_m": "elevation",
        "mean_slope_deg": "slope",
        "measured_biomass_kg_ha": "biomass",
    }

    label_map_s2_with_units = {k: f"{label_map_s2[k]} ({units[k]})" if k in units else f"{label_map_s2[k]}" for k in label_map_s2}
    label_map_s2_with_units
    return label_map_s2, label_map_s2_with_units


@app.cell
def _(label_map_s2, np, plt, s2_ds, sns, variables_correlation_s2):
    _corr = s2_ds[variables_correlation_s2].corr(method="pearson")
    _corr = _corr.rename(index=label_map_s2, columns=label_map_s2)
    _mask = np.triu(np.ones_like(_corr, dtype=bool), k=1)

    _fig, _ax = plt.subplots(figsize=(14, 11))

    sns.heatmap(_corr, mask=_mask, vmax=1, vmin=-1, center=0, 
                square=True, linewidths=.5, cbar_kws={"shrink": .5}, annot=True, fmt=".2f", 
               cmap="RdBu_r")
    return


@app.cell
def _():
    variables_correlation_s2_paper = [
        'ndvi_median', 'ndmi_median', 'evi_median', 'reflectance_B2_median', 'reflectance_B3_median', 'reflectance_B4_median', 'reflectance_B5_median', 'reflectance_B6_median', 'reflectance_B7_median', 'reflectance_B8_median', 'reflectance_B11_median', 'reflectance_B12_median', 'measured_biomass_kg_ha', ]
    return (variables_correlation_s2_paper,)


@app.cell
def _(
    args,
    correlation_plot,
    label_map_s2,
    np,
    plt,
    s2_ds,
    today_isoformat,
    variables_correlation_s2_paper,
):
    _corr = s2_ds[variables_correlation_s2_paper].corr(method="pearson")
    _corr = _corr.rename(index=label_map_s2, columns=label_map_s2)
    _mask = np.triu(np.ones_like(_corr, dtype=bool), k=1)

    _fig, _ax = plt.subplots(figsize=(10, 9))
    correlation_plot(corr=_corr, mask=_mask, _ax=_ax, _fig=_fig)

    _fig_out_path = args.figures_output_dir / f"{today_isoformat}-correlation-heatmap-{args.dataset_name}-s2.eps"
    _fig.savefig(_fig_out_path, bbox_inches='tight')
    _fig.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(
    args,
    correlation_plot,
    label_map_s2,
    np,
    plt,
    s2_ds,
    today_isoformat,
    variables_correlation_s2_paper,
):
    _corr = s2_ds[variables_correlation_s2_paper].corr(method="spearman")
    _corr = _corr.rename(index=label_map_s2, columns=label_map_s2)
    _mask = np.triu(np.ones_like(_corr, dtype=bool), k=1)

    _fig, _ax = plt.subplots(figsize=(10, 9))
    correlation_plot(corr=_corr, mask=_mask, _ax=_ax, _fig=_fig)

    _fig_out_path = args.figures_output_dir / f"{today_isoformat}-spearman-heatmap-{args.dataset_name}-s2.eps"
    _fig.savefig(_fig_out_path, bbox_inches='tight')
    _fig.savefig(_fig_out_path.with_suffix(".pdf"), bbox_inches='tight')
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### correlation table
    """)
    return


@app.cell
def _(label_map_s2, mo, s2_ds, variables_correlation_s2_paper):
    def _():
        method = "pearson"
        corr = s2_ds[variables_correlation_s2_paper].corr(method=method)
        corr = corr[["measured_biomass_kg_ha"]]
        #corr = corr.rename(index=label_map_s2, columns=label_map_s2)
        corr.name = "optical"

        #corr = corr.T
        #corr = corr.drop(columns=["measured_biomass_kg_ha"])
        corr = corr.rename(index=label_map_s2, columns=label_map_s2)

        print(corr.to_latex(
            float_format="%.2f",
            caption="Comparision of the Pearson correlation of the measured biomass and the Sentinel-2 optical parameters.",
            position="htb",
            label="tbl:results-relationship-s2"
        ))

        return mo.ui.table(corr, 
                format_mapping={c: "{:.2f}".format for c in corr.columns}, 
               )
    _()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 2d histogramms
    """)
    return


@app.cell
def _(args, label_map_s2_with_units, plt, s2_ds, sns, today_isoformat):
    variables_s2_2d_relationship = ['ndvi_median', 'ndmi_median', 'evi_median']
    _ds = s2_ds.reset_index()


    _fig, _axes = plt.subplots(nrows=1, ncols=len(variables_s2_2d_relationship), 
                               figsize=(12, 4), constrained_layout=True)
    _cbar_ax = _fig.add_axes([1., 0.23, 0.015, 0.7])   # [left, bottom, width, height]
    _axes = _axes.flatten()


    for _ax, _variable in zip(_axes, variables_s2_2d_relationship):
        sns.histplot(_ds,    x="measured_biomass_kg_ha", y=_variable, 
                     bins=20, thresh=0, cmap="crest", ax=_ax, cbar=True, 
                     cbar_ax=_cbar_ax)
        _ax.set_ylabel(label_map_s2_with_units[_variable])
        _ax.set_xlabel(label_map_s2_with_units["measured_biomass_kg_ha"])

        blossom_visual_style(_ax)
        _ax.tick_params(left=True, axis='y')
        _ax.tick_params(bottom=True, axis='x')
    _cbar_ax.set_ylabel("count")


    _figure_out_path = args.figures_output_dir / f"{today_isoformat}-2d-histogramm-{args.dataset_name}-optical-biomass.eps"
    _fig.savefig(_figure_out_path, bbox_inches='tight')
    _fig.savefig(_figure_out_path.with_suffix(".pdf"), bbox_inches='tight')
    print(_figure_out_path)
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## relationship tables
    """)
    return


@app.cell
def _():
    return


@app.cell
def _(mo):
    mo.md(r"""
    # Pearson correlatoin plot paper
    """)
    return


@app.cell
def _(np, pd, plt, sns):
    def _heatmap_no_cbar(corr, mask, ax, label=""):
        """Draw a seaborn heat‑map on *ax* without a colour‑bar."""
        sns.heatmap(
            corr,
            mask=mask,
            vmax=1,
            vmin=-1,
            center=0,
            square=True,
            linewidths=0.5,
            linecolor="white",
            annot=True,
            fmt=".2f",
            cmap="vlag",          # keep the colormap you like
            cbar=False,           # <‑‑ do NOT draw a colour‑bar here
            ax=ax,
        )
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")
        ax.tick_params(axis="x", pad=2)
        ax.tick_params(axis="both")     # you can tweak labelsize here if you want
        return ax


    def correlation_figure_paper(
        corr_a: pd.DataFrame, mask_a: np.ndarray,
        corr_b: pd.DataFrame, mask_b: np.ndarray,
        label="Pearson correlation coefficient",
        out_path_stem="correlation-heatmap",
    ):
        fig, (ax_a, ax_b) = plt.subplots(
            nrows=1,
            ncols=2,
            figsize=(12, 5),          # <-- total width / height in inches
            gridspec_kw=dict(
                width_ratios=[1, 1],   # both panels get the same width
                wspace=0.3,           # space between the two heat‑maps
            ),
        )

        _heatmap_no_cbar(corr_a, mask_a, ax_a, label=label)
        _heatmap_no_cbar(corr_b, mask_b, ax_b, label=label)

        cbar_ax = fig.add_axes([0.92, 0.15, 0.015, 0.7])  # [left, bottom, width, height]

        # The colour‑bar needs a mappable object.  The easiest is to reuse the
        # last QuadMesh produced by seaborn – it is returned as the
        # *collections* attribute of the Axes.
        mappable = ax_b.collections[0]      # any of the two Axes would work

        fig.colorbar(
            mappable,
            cax=cbar_ax,
            orientation="vertical",
            label=label,
        )
        #cbar_ax.tick_params(labelsize=9)

        fig.tight_layout(rect=[0, 0, 0.90, 1])  # leave room for colour‑bar (right side)
        # Save both EPS and PDF (journals love vector graphics)
        for suffix in (".eps", ".pdf", ".png"):
            out_path = f"{out_path_stem}{suffix}"
            fig.savefig(out_path, transparent=True, bbox_inches="tight")
        return fig
    return (correlation_figure_paper,)


@app.cell
def _(
    args,
    correlation_figure_paper,
    label_map_s1,
    label_map_s2,
    np,
    s1_ds,
    s2_ds,
    today_isoformat,
    variables_correlation,
    variables_correlation_s2_paper,
):
    corr_a = s1_ds[variables_correlation].corr(method="pearson")
    corr_a = corr_a.rename(index=label_map_s1, columns=label_map_s1)
    mask_a = np.triu(np.ones_like(corr_a, dtype=bool), k=1)

    corr_b = s2_ds[variables_correlation_s2_paper].corr(method="pearson")
    corr_b = corr_b.rename(index=label_map_s2, columns=label_map_s2)
    mask_b = np.triu(np.ones_like(corr_b, dtype=bool), k=1)

    out_stem = (
        args.figures_output_dir
        / f"{today_isoformat}-correlation-heatmap-{args.dataset_name}-paper"
    )

    correlation_figure_paper(
        corr_a, mask_a,
        corr_b, mask_b,
        label="Pearson correlation coefficient",
        out_path_stem=out_stem,
    )
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
