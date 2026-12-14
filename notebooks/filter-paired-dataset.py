import marimo

__generated_with = "0.18.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # Filtering the S1/S2-biomass datasets
    * small fields
    * default measurement 1500kg/ha
    """)
    return


@app.cell
def _():
    import argparse

    from pathlib import Path
    from datetime import date

    import numpy as np
    import geopandas as gpd
    import seaborn as sns
    import matplotlib.pyplot as plt
    return Path, argparse, gpd


@app.cell
def _():
    default_dataset_name = "rothamsted"
    modality = "s1"
    default_figures_output_dir = "/data/outputs-snakemake/figures/"
    default_paired_dataset_input = f"/data/outputs-snakemake/dataset-rothamsted-paired-biomass-{modality}-single-date.parquet"
    default_paired_dataset_output = f"/data/outputs-snakemake/dataset-rothamsted-paired-biomass-{modality}-single-date-filtered.parquet"
    return (
        default_dataset_name,
        default_paired_dataset_input,
        default_paired_dataset_output,
    )


@app.cell
def _(
    Path,
    argparse,
    default_dataset_name,
    default_paired_dataset_input,
    default_paired_dataset_output,
):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-name", default=Path(default_dataset_name), type=Path)
    parser.add_argument("--paired-dataset-input", default=Path(default_paired_dataset_input), type=Path)
    parser.add_argument("--paired-dataset-output", default=Path(default_paired_dataset_output), type=Path)
    parser.add_argument("--crs", default="epsg:27700", help="Which metric crs to use.")
    parser.add_argument("--minimum-field-size-ha", default=0.1, type=float, 
                        help="What is the minimum size of fields to include.")
    args = parser.parse_args()

    assert args.paired_dataset_input.is_file(), ("Not a file!", args.paired_dataset_input)
    assert args.paired_dataset_input.is_file(), ("Not a file!", args.paired_dataset_input)

    print(
    f"""Filtering 
    * {args.paired_dataset_input}
    Saving to
    * {args.paired_dataset_output}
    """
    )
    return (args,)


@app.cell
def _():
    sqm_per_ha = 10_000  # m², this are 
    return (sqm_per_ha,)


@app.cell
def _(sqm_per_ha):
    def filter_dataset(ds, crs, minimum_field_size_ha: float):
        ds = ds[ds["measured_biomass_kg_ha"] != 1500]
        area_ha = ds.geometry.to_crs(crs).area.divide(sqm_per_ha)
        ds = ds[area_ha >= minimum_field_size_ha]

        if "ndvi_pixelcount" in ds:
            minimum_field_size_px = minimum_field_size_ha * 100  # 1ha = 100px at 10m resolution
            ds = ds[ds.ndvi_pixelcount > minimum_field_size_px]
    
        if "vv_db_pixelcount" in ds:
            minimum_field_size_px = minimum_field_size_ha * 100  # 1ha = 100px at 10m resolution
            ds = ds[ds.vv_db_pixelcount > minimum_field_size_px]
        return ds
    return (filter_dataset,)


@app.cell
def _(args, filter_dataset, gpd):
    ds = gpd.read_parquet(args.paired_dataset_input)
    in_sample_count = len(ds)

    ds = filter_dataset(ds=ds, crs=args.crs, minimum_field_size_ha=args.minimum_field_size_ha)

    ds.to_parquet(args.paired_dataset_output)
    print(f"Filtered out {in_sample_count-len(ds)} samples '{args.paired_dataset_input}' and saved it to '{args.paired_dataset_output}'.")
    return


if __name__ == "__main__":
    app.run()
