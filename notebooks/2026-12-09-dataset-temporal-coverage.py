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
    from matplotlib.colors import LogNorm, to_rgb
    return LogNorm, Path, argparse, gpd, mo, np, os, pd, plt, sns, to_rgb


@app.cell
def _(mo):
    mo.md(r"""
    # Temporal and spatial coverage of the paired samples

    How many paired biomass / remote sensing samples exist per month, and (ruumi only) where.
    One sample is one (biomass measurement, satellite image) pair, i.e. a row of the paired datasets.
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
    args = parser.parse_args()

    assert args.figures_output_dir.is_dir(), ("Not a dir!", args.figures_output_dir)
    for _path in [getattr(args, f"{n}_{m.replace('-', '_')}") for n in ["rothamsted", "ruumi"] for m in ["s1", "s2", "s1-s2"]]:
        assert _path.is_file(), ("Not a file!", _path)
    return (args,)


@app.cell
def _(args, gpd):
    MODALITIES = {"s1": "SAR", "s2": "Optical", "s1-s2": "SAR+optical"}
    COLORS = {"s1": "#1b9e77", "s2": "#d95f02", "s1-s2": "#7570b3"}  # per modality
    # per dataset, same as in the feature-distribution figure
    DATASET_COLORS = {"rothamsted": "#1f77b4", "ruumi": "#e08a00"}
    DATASET_LABELS = {"rothamsted": "Rothamsted", "ruumi": "ruumi"}  # as shown in the figures
    datasets = {
        name: {modality: gpd.read_parquet(getattr(args, f"{name}_{modality.replace('-', '_')}")) for modality in MODALITIES}
        for name in ["rothamsted", "ruumi"]
    }
    for _per_modality in datasets.values():
        for _modality, _df in _per_modality.items():
            # the s1-s2 dataset has one quadkey column per sensor; both refer to the same tile grid
            if "quadkey_s1" in _df:
                _df["quadkey"] = _df["quadkey_s1"]
            _df["month"] = _df["measurement_date"].dt.tz_localize(None).dt.to_period("M")
    return COLORS, DATASET_COLORS, DATASET_LABELS, MODALITIES, datasets


@app.cell
def _(mo):
    mo.md(r"""
    ## Samples per month of the year
    """)
    return


@app.cell
def _(COLORS, DATASET_LABELS, MODALITIES, args, datasets, np, plt, sns):
    sns.set_theme(style="ticks")

    def plot_month_of_year():
        fig, axes = plt.subplots(ncols=2, figsize=(9, 3), constrained_layout=True)
        width = 0.27
        for ax, (name, per_modality) in zip(axes, datasets.items()):
            for i, (modality, label) in enumerate(MODALITIES.items()):
                counts = per_modality[modality]["month"].dt.month.value_counts().reindex(range(1, 13), fill_value=0)
                ax.bar(np.arange(12) + (i - 1) * width, counts.values, width, label=label, color=COLORS[modality])
            ax.set_xticks(range(12), ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"])
            ax.set_ylabel("number of samples")
            ax.set_title(DATASET_LABELS[name])
            ax.spines[["top", "right"]].set_visible(False)
        # one legend, floating above both panels
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside upper center", ncols=len(labels), frameon=False)
        return fig

    fig_month_of_year = plot_month_of_year()
    for _suffix in [".pdf", ".png", ".eps"]:
        fig_month_of_year.savefig(args.figures_output_dir / f"sample-count-month-of-year{_suffix}", bbox_inches="tight")
    fig_month_of_year
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Samples over time
    Full time axis from the first to the last sample, one panel per dataset with its own y scale.
    Height = smoothed number of samples per day (Gaussian kernel, 7 days); filled = SAR, dashed = optical, dotted = SAR+optical.
    """)
    return


@app.cell
def _(
    DATASET_COLORS,
    DATASET_LABELS,
    MODALITIES,
    args,
    datasets,
    np,
    pd,
    plt,
    to_rgb,
):
    def smoothed_samples_per_day(dates: pd.Series, days: pd.DatetimeIndex, bandwidth_days: float = 7.0) -> np.ndarray:
        counts = dates.dt.tz_localize(None).dt.normalize().value_counts().reindex(days, fill_value=0).to_numpy(dtype=float)
        kernel_x = np.arange(-4 * int(bandwidth_days), 4 * int(bandwidth_days) + 1)
        kernel = np.exp(-0.5 * (kernel_x / bandwidth_days) ** 2)
        return np.convolve(counts, kernel / kernel.sum(), mode="same")

    def plot_timeline_ridges():
        all_dates = pd.concat([df["measurement_date"] for per_modality in datasets.values() for df in per_modality.values()])
        days = pd.date_range(all_dates.min().tz_localize(None).normalize(), all_dates.max().tz_localize(None).normalize(), freq="D")
        fig, axes = plt.subplots(nrows=2, figsize=(9, 4.4), constrained_layout=True, sharex=True)
        for ax, (name, per_modality) in zip(axes, datasets.items()):
            color = DATASET_COLORS[name]
            dark = tuple(0.4 * c for c in to_rgb(color))
            smoothed = {modality: smoothed_samples_per_day(df["measurement_date"], days) for modality, df in per_modality.items()}
            ax.fill_between(days, 0, smoothed["s1"], facecolor=color, edgecolor="none")
            for modality, linestyle in [("s1", "-"), ("s2", "--"), ("s1-s2", ":")]:
                curve = smoothed[modality]
                # a line only where samples exist; decided on the sample density, not on the drawn height
                ax.plot(days, np.where(curve > 1e-3, curve, np.nan), color=dark, linestyle=linestyle, linewidth=1.0)
            ax.set_xlim(days[0], days[-1])
            ax.set_ylim(bottom=0)
            ax.set_ylabel("samples / day")
            ax.set_title(DATASET_LABELS[name], loc="left", color=color)
            ax.spines[["top", "right"]].set_visible(False)
            # both axes are moved away from the data by the same distance, so the zero line stays visible
            ax.spines["left"].set_position(("outward", 6))
            ax.spines["bottom"].set_position(("outward", 6))
            ax.tick_params(labelbottom=True)
        from matplotlib.lines import Line2D
        fig.legend(
            handles=[Line2D([], [], color="0.3", linestyle=ls, label=MODALITIES[m]) for m, ls in [("s1", "-"), ("s2", "--"), ("s1-s2", ":")]],
            loc="outside upper center", ncols=3, frameon=False,
        )
        return fig

    fig_timeline_ridges = plot_timeline_ridges()
    for _suffix in [".pdf", ".png", ".eps"]:
        fig_timeline_ridges.savefig(args.figures_output_dir / f"sample-count-timeline-ridge{_suffix}", bbox_inches="tight")
    fig_timeline_ridges
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## ruumi: biomass measurements, location
    The spatial plots use the unique ruumi biomass measurements that have at least one satellite pair
    (union of the SAR, optical and SAR+optical datasets), so there is no split by modality.
    """)
    return


@app.cell
def _(datasets, pd):
    _columns = ["geometry_hash", "measurement_date", "measured_biomass_kg_ha", "quadkey", "month", "geometry"]
    measurements = pd.concat([df[_columns] for df in datasets["ruumi"].values()]).drop_duplicates(
        ["geometry_hash", "measurement_date", "measured_biomass_kg_ha"]
    )
    # centroids in a metric CRS (EPSG:3035, LAEA Europe), back to lon/lat for plotting
    _centroids = measurements.geometry.to_crs(3035).centroid.to_crs(4326)
    measurements = measurements.assign(lon=_centroids.x, lat=_centroids.y)
    print(f"{len(measurements)} unique ruumi biomass measurements in {measurements.geometry_hash.nunique()} fields")
    return (measurements,)


@app.cell
def _(mo):
    mo.md(r"""
    ## ruumi: time vs. location (quadkey)
    Quadkeys are the zoom-10 tiles (~20 km) used for the image tiling, so a row is a region.
    Rows are sorted by mean latitude of the tile's measurements (north at the top).
    """)
    return


@app.cell
def _(LogNorm, args, measurements, pd, plt):
    def plot_quadkey_time():
        quadkeys = measurements.groupby("quadkey").lat.mean().sort_values(ascending=False).index
        months = pd.period_range(measurements["month"].min(), measurements["month"].max(), freq="M")
        counts = (
            measurements.groupby(["quadkey", "month"]).size().unstack(fill_value=0)
            .reindex(index=quadkeys, columns=months, fill_value=0)
        )
        fig, ax = plt.subplots(figsize=(9, 0.2 * len(quadkeys) + 1.5), constrained_layout=True)
        image = ax.pcolormesh(
            months.append(months[-1:] + 1).to_timestamp(), range(len(quadkeys) + 1),
            counts.where(counts > 0).to_numpy(), norm=LogNorm(vmin=1), cmap="viridis_r",
        )
        ax.set_yticks([i + 0.5 for i in range(len(quadkeys))], quadkeys, fontsize=6)
        ax.invert_yaxis()
        ax.set_ylabel("quadkey (N → S)")
        fig.colorbar(image, ax=ax, label="measurements per month and quadkey", shrink=0.6)
        return fig

    fig_quadkey_time = plot_quadkey_time()
    for _suffix in [".pdf", ".png", ".eps"]:
        fig_quadkey_time.savefig(args.figures_output_dir / f"ruumi-quadkey-time-heatmap{_suffix}", bbox_inches="tight")
    fig_quadkey_time
    return


if __name__ == "__main__":
    app.run()
