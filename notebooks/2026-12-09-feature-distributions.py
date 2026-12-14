# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "marimo>=0.18.1,<0.19",
#   "numpy",
#   "pandas",
#   "geopandas",
#   "pyarrow",
#   "seaborn",
#   "matplotlib",
# ]
# ///

import marimo

__generated_with = "0.18.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo

    import argparse
    import os
    from pathlib import Path

    import numpy as np
    import pandas as pd
    import geopandas as gpd
    import seaborn as sns
    import matplotlib.pyplot as plt
    return Path, argparse, gpd, mo, np, os, pd, plt, sns


@app.cell
def _(mo):
    mo.md(r"""
    # Feature distributions per modality and dataset

    Histograms of the paired biomass / satellite features, Rothamsted vs. ruumi, for the SAR, optical and SAR+optical datasets.
    Colour = dataset, line style = modality. Histograms are density-normalised, so the different dataset sizes are comparable.
    """)
    return


@app.cell
def _(Path, argparse, os):
    # BLOSSOM_OUTPUT_DIR overrides the container path, e.g. for running locally from an IDE
    default_dir = os.environ.get("BLOSSOM_OUTPUT_DIR", "/data/outputs-snakemake")
    parser = argparse.ArgumentParser()
    for _dataset, _name in [("rothamsted", "rothamsted"), ("all-buffer10", "ruumi")]:
        for _modality in ["s1", "s2", "s1-s2"]:
            parser.add_argument(
                f"--{_name}-{_modality}",
                type=Path,
                default=Path(default_dir) / f"dataset-{_dataset}-paired-biomass-{_modality}-single-date-filtered.parquet",
            )
    parser.add_argument("--figures-output-dir", type=Path, default=Path(default_dir) / "figures")
    parser.add_argument("--statistics-output", type=Path, default=Path(default_dir) / "feature-distribution-statistics.csv")
    args = parser.parse_args()

    assert args.figures_output_dir.is_dir(), ("Not a dir!", args.figures_output_dir)
    for _path in [getattr(args, f"{n}_{m.replace('-', '_')}") for n in ["rothamsted", "ruumi"] for m in ["s1", "s2", "s1-s2"]]:
        assert _path.is_file(), ("Not a file!", _path)
    return (args,)


@app.cell
def _(args, gpd):
    MODALITIES = {"s1": "SAR", "s2": "Optical", "s1-s2": "SAR+optical"}
    datasets = {
        name: {modality: gpd.read_parquet(getattr(args, f"{name}_{modality.replace('-', '_')}")) for modality in MODALITIES}
        for name in ["rothamsted", "ruumi"]
    }
    return MODALITIES, datasets


@app.cell
def _():
    biomass_col = "measured_biomass_kg_ha"
    # column, axis label, modalities in which the column exists
    FEATURES = [
        (biomass_col, "biomass (kg/ha)", ["s1", "s2", "s1-s2"]),
        ("soil_moisture", "soil water index", ["s1", "s1-s2"]),
        ("ndvi_median", "median NDVI", ["s2", "s1-s2"]),
        ("evi_median", "median EVI", ["s2", "s1-s2"]),
        ("ndmi_median", "median NDMI", ["s2", "s1-s2"]),
        ("vv_db_median", r"median $\gamma^0_{VV}$ (dB)", ["s1", "s1-s2"]),
        ("vh_db_median", r"median $\gamma^0_{VH}$ (dB)", ["s1", "s1-s2"]),
        ("cr_median", "median cross ratio", ["s1", "s1-s2"]),
        ("rvi_median", "median RVI", ["s1", "s1-s2"]),
        ("local_incidence_angle_median", "median LIA (°)", ["s1", "s1-s2"]),

    ]
    COLORS = {"rothamsted": "#1f77b4", "ruumi": "#e08a00"}
    DATASET_LABELS = {"rothamsted": "Rothamsted", "ruumi": "ruumi"}  # as shown in the figures
    return COLORS, DATASET_LABELS, FEATURES


@app.cell
def _(FEATURES, MODALITIES, datasets):
    for _col, _, _modalities in FEATURES:
        for _modality in _modalities:
            for _name, _per_modality in datasets.items():
                assert _col in _per_modality[_modality], ("Missing column", _col, _name, _modality)
    assert set(MODALITIES) == {"s1", "s2", "s1-s2"}
    return


@app.cell
def _(
    COLORS,
    DATASET_LABELS,
    FEATURES,
    MODALITIES,
    args,
    datasets,
    np,
    plt,
    sns,
):
    from matplotlib.lines import Line2D

    sns.set_theme(style="ticks")

    # colour = dataset, line style = modality
    MODALITY_LINESTYLES = {"s1": "-", "s2": "--", "s1-s2": ":"}

    def plot_feature_histograms():
        fig, axes = plt.subplots(nrows=2, ncols=5, figsize=(11, 4.6), constrained_layout=True)
        assert len(FEATURES) == axes.size, (len(FEATURES), axes.size)
        for ax, (col, label, modalities) in zip(axes.flat, FEATURES):
            pooled = np.concatenate([datasets[n][m][col].dropna().to_numpy() for n in datasets for m in modalities])
            bins = np.linspace(*np.percentile(pooled, [0.0, 99.95]), 31)
            for name in datasets:
                for modality in modalities:
                    values = datasets[name][modality][col].dropna()
                    # outlines only: EPS (used for the paper) does not support transparency
                    ax.hist(
                        values, bins=bins, density=True, histtype="step", linewidth=1.3,
                        color=COLORS[name], linestyle=MODALITY_LINESTYLES[modality],
                    )
            ax.set_xlabel(label)
            ax.set_yticks([])
            ax.spines[["top", "right", "left"]].set_visible(False)

        dataset_handles = [Line2D([], [], color=COLORS[n], label=DATASET_LABELS[n]) for n in datasets]
        modality_handles = [
            Line2D([], [], color="0.3", linestyle=MODALITY_LINESTYLES[m], label=label) for m, label in MODALITIES.items()
        ]
        # two separately centred legend rows (datasets, then dataset types); the top margin is reserved by hand
        fig.get_layout_engine().set(rect=(0, 0, 1, 0.9))
        fig.legend(handles=dataset_handles[::-1], loc="upper center", bbox_to_anchor=(0.5, 1.0), ncols=len(dataset_handles), frameon=False)
        fig.legend(handles=modality_handles, loc="upper center", bbox_to_anchor=(0.5, 0.95), ncols=len(modality_handles), frameon=False)
        return fig

    fig_histograms = plot_feature_histograms()
    for _suffix in [".pdf", ".png", ".eps"]:
        fig_histograms.savefig(args.figures_output_dir / f"feature-distributions{_suffix}", bbox_inches="tight")
    fig_histograms
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Summary statistics
    Median and IQR per dataset, and the Kolmogorov-Smirnov distance D (0 = identical, 1 = disjoint)
    between the Rothamsted and ruumi distribution of each feature.
    """)
    return


@app.cell
def _(FEATURES, MODALITIES, args, datasets, np, pd):
    def ks_distance(a: np.ndarray, b: np.ndarray) -> float:
        grid = np.sort(np.concatenate([a, b]))
        cdf_a = np.searchsorted(np.sort(a), grid, side="right") / len(a)
        cdf_b = np.searchsorted(np.sort(b), grid, side="right") / len(b)
        return float(np.abs(cdf_a - cdf_b).max())

    _rows = []
    for _col, _, _modalities in FEATURES:
        for _modality in _modalities:
            _row = {"feature": _col, "modality": MODALITIES[_modality]}
            for _name in datasets:
                _v = datasets[_name][_modality][_col].dropna()
                _q1, _median, _q3 = _v.quantile([0.25, 0.5, 0.75])
                _row |= {f"{_name} n": len(_v), f"{_name} median": _median, f"{_name} IQR": _q3 - _q1}
            _row["KS D"] = ks_distance(
                datasets["rothamsted"][_modality][_col].dropna().to_numpy(),
                datasets["ruumi"][_modality][_col].dropna().to_numpy(),
            )
            _rows.append(_row)

    df_statistics = pd.DataFrame(_rows)
    df_statistics = df_statistics.round(3)
    df_statistics.to_csv(args.statistics_output, index=False)
    df_statistics
    return


if __name__ == "__main__":
    app.run()
