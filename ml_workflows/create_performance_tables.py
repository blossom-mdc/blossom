import marimo

__generated_with = "0.18.1"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _(mo):
    mo.md(r"""
    # Automatically create the tables of the paper
    ## Imports
    """)
    return


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _():
    import argparse
    import pandas as pd
    from pathlib import Path
    return Path, argparse, pd


@app.cell
def _(mo):
    mo.md(r"""
    ## Argument parsing
    """)
    return


@app.cell
def _(Path, argparse):
    parser = argparse.ArgumentParser()
    parser.add_argument("--snakemake-dir", default=Path("/data/outputs-snakemake"), type=Path)
    args = parser.parse_args()
    return (args,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Data loading
    """)
    return


@app.cell
def _(args):
    csv_dir = args.snakemake_dir
    csv_files = list(csv_dir.glob("density_plot_*.csv"))
    return (csv_files,)


@app.cell
def _(csv_files, pd):
    performances = list()
    for csv_path in csv_files:
        df = pd.read_csv(csv_path)
        split_orbit_direction = df["dataset"].str.split("_", expand=True)
        df["dataset_split"] = split_orbit_direction[0]
        df["orbit_direction"] = split_orbit_direction[1]

        # density_plot_rothamsted_training_all_dataset_10_only_sar.csv
        assert csv_path.name.startswith("density_plot_")
        filename_parts = csv_path.stem.split("_")    

        if not filename_parts[3].startswith("train"):
            assert filename_parts[3] == split_orbit_direction.iloc[0, 0], ("error", filename_parts[3], split_orbit_direction)
        assert filename_parts[4] == split_orbit_direction.iloc[0, 1]

        if "_".join(filename_parts[6:9]) == "10_only_sar":
            modality = "only-sar"
        elif "_".join(filename_parts[6:10]) == "20_sar_and_optical":
            modality = "sar-and-optical"
        else:
            raise ValueError(csv_path)
        df["trained_on"] = filename_parts[2]
        df["modality"] = modality
        df["csv_path"] = csv_path

        performances.append(df)
    m = pd.concat(performances)
    # the 90 % prediction interval (5th to 95th percentile) is asymmetric; the paper reports half of its mean width
    m["interval_half_width"] = m["interval_mean_width"] / 2
    m.head(3)
    return df, m


@app.cell
def _(df, mo):
    out_cols = ["dataset_split", "orbit_direction", "num_samples", "rmse", "mae", "r_squared", "correlation",
                "interval_coverage", "interval_half_width"]

    def formatted_table(m: df, out_cols=out_cols):
        col_formats = {
            "rmse": "{:.0f}".format,
            "mae": "{:.0f}".format,
            "r_squared": "{:.2f}".format,
            "correlation": "{:.2f}".format,
            "interval_coverage": "{:.2f}".format,
            "interval_half_width": "{:.0f}".format,
        }

        return mo.ui.table(m[out_cols].reset_index(drop=True),
                           format_mapping=col_formats,selection=None)
    return formatted_table, out_cols


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 3: Rothamsted, all orbits, sar-only and sar+opt
    """)
    return


@app.cell
def _(formatted_table, m):
    _out_cols = ["modality", "dataset_split", "orbit_direction", "num_samples", "rmse", "mae", "r_squared", "correlation",
                 "interval_coverage", "interval_half_width"]
    _tabl_df = m[(m.trained_on == "rothamsted") & (m.dataset_split == "validation")]
    _tabl_df = _tabl_df.sort_values(["modality", "dataset_split", "orbit_direction"])
    _modality_names = {"only-sar": "SAR-only", "sar-and-optical": "SAR+optical"}
    _blocks = []
    for _modality, _group in _tabl_df.groupby("modality", sort=True):
        _rows = [
            f"    {_modality_names[_modality]} & {r.orbit_direction} & {r.rmse:.0f} & {r.mae:.0f} & $\\pm${r.interval_half_width:.0f} & "
            f"{r.r_squared:.2f} & {r.correlation:.2f} \\\\"
            for r in _group.itertuples()
        ]
        _blocks.append("\n".join(_rows))
    print(
        "\\begin{tabular}{p{2cm} p{2.5cm} p{1.5cm} p{1.5cm} p{1.5cm} S S }\n"
        "    \\toprule\n"
        "    inputs & orbit direction & RMSE (\\kgperha) & MAE (\\kgperha) & "
        "\\qty{90}{\\percent} PI (\\kgperha) & R² & $\\rho$ \\\\\n"
        "    \\midrule\n" + "\n    \\midrule\n".join(_blocks) + "\n    \\bottomrule\n    \\end{tabular}"
    )
    formatted_table(_tabl_df, out_cols=_out_cols)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 4: Ruumi - SAR only, ascending, test + Rothamsted
    """)
    return


@app.cell
def _(formatted_table, m, out_cols):
    _tabl_df = m[(m.modality == "only-sar") & (m.trained_on == "ruumi") & (m.orbit_direction == "ascending")]
    _split_names = {"validation": "validation", "test": "test", "rothamsted": "Rothamsted"}
    _rows = [
        f"    {_split_names[r.dataset_split]} & {r.rmse:.0f} & {r.mae:.0f} & $\\pm${r.interval_half_width:.0f} & "
        f"{r.r_squared:.2f} & {r.correlation:.2f} \\\\"
        for r in _tabl_df.set_index("dataset_split").loc[list(_split_names)].reset_index().itertuples()
    ]
    print(
        "\\begin{tabular}{p{2.2cm} p{1.5cm} p{1.5cm} p{1.5cm} S S }\n"
        "    \\toprule\n"
        "    dataset & RMSE (\\kgperha) & MAE (\\kgperha) & \\qty{90}{\\percent} PI (\\kgperha) & R² & $\\rho$ \\\\\n"
        "    \\midrule\n" + "\n".join(_rows) + "\n    \\bottomrule\n    \\end{tabular}"
    )
    formatted_table(_tabl_df)
    return


@app.cell
def _(mo):
    mo.md(r"""
    # Old tables
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 2
    rothamsted, SAR only, validation
    """)
    return


@app.cell
def _(formatted_table, m):
    formatted_table(m[(m.modality == "only-sar") & (m.trained_on == "rothamsted") & (m.dataset_split == "validation")])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 3
    rothamsted, SAR+OPT, validation
    """)
    return


@app.cell
def _(formatted_table, m):
    formatted_table(m[(m.modality == "sar-and-optical") & (m.trained_on == "rothamsted") & (m.dataset_split == "validation")])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 4
    ruumi, SAR only, validation
    """)
    return


@app.cell
def _(formatted_table, m):
    formatted_table(m[(m.modality == "only-sar") & (m.trained_on == "ruumi") & (m.dataset_split == "validation")])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 5
    ruumi, SAR only, descending orbit
    """)
    return


@app.cell
def _(formatted_table, m):
    formatted_table(m[(m.modality == "only-sar") & (m.trained_on == "ruumi") & (m.orbit_direction == "descending")])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 6
    SAR+OPT, validation, ruumi
    """)
    return


@app.cell
def _(formatted_table, m):
    formatted_table(m[(m.modality == "sar-and-optical") & (m.trained_on == "ruumi") & (m.dataset_split == "validation")])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Table 7
    SAR+Opt, descending orbit, ruumi
    """)
    return


@app.cell
def _(formatted_table, m):
    formatted_table(m[(m.modality == "sar-and-optical") & (m.trained_on == "ruumi") & (m.orbit_direction == "descending")])
    return


if __name__ == "__main__":
    app.run()
