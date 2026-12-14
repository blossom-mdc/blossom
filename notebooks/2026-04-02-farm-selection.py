import marimo

__generated_with = "0.22.0"
app = marimo.App(width="medium", auto_download=["html"])


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    import geopandas as gpd

    return (gpd,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Load all ruumi fields
    """)
    return


@app.cell
def _(gpd):
    ruumi_filepath = "/home/thomas/scratch/blossom/outputs-snakemake/dataset-all-buffer10-paired-biomass-s1-single-date-filtered.parquet"
    ruumi_df = gpd.read_parquet(ruumi_filepath)
    ruumi_df["center"] = ruumi_df.geometry.centroid
    ruumi_df
    return (ruumi_df,)


@app.cell
def _(ruumi_df):
    ruumi_df.set_geometry("center").plot()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Get clusters of the fields
    """)
    return


@app.cell
def _(gpd, ruumi_df):
    ruumi_fields = ruumi_df.geometry.explode().unique()
    ruumi_fields = ruumi_fields.to_crs("EPSG:27700")
    ruumi_fields = ruumi_fields.buffer(1000)
    ruumi_fields = gpd.GeoDataFrame(geometry=ruumi_fields).set_geometry("geometry")
    ruumi_fields = ruumi_fields.reindex()
    ruumi_fields["id"] = ruumi_fields.index
    return (ruumi_fields,)


@app.cell
def _(ruumi_fields):
    # from: https://stackoverflow.com/questions/73566774/group-by-and-combine-intersecting-overlapping-geometries-in-geopandas
    intersects = ruumi_fields.sjoin(ruumi_fields, how="left", predicate="intersects")
    # dissolve intersections on right index indices using the minimum value
    ruumi_clusters = intersects.dissolve("id_right", aggfunc="min")
    # dissolve again on left index using minimum
    ruumi_clusters = ruumi_clusters.reset_index().dissolve("id_left", aggfunc="min")
    ruumi_clusters = ruumi_clusters.reset_index().drop(columns=["id_right", "index_right", "id_left"])
    ruumi_clusters = ruumi_clusters.reset_index(drop=True)
    ruumi_clusters["cluster_index"] = ruumi_clusters.index
    ruumi_clusters = ruumi_clusters.to_crs("EPSG:4326")
    ruumi_clusters
    return (ruumi_clusters,)


@app.cell
def _(ruumi_clusters):
    _ruumi_clusters = ruumi_clusters.copy()
    _ruumi_clusters["center"] = ruumi_clusters.geometry.centroid
    _ruumi_clusters = _ruumi_clusters.set_geometry("center")
    _ruumi_clusters.plot(column="cluster_index")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Set cluster id for each field
    """)
    return


@app.cell
def _(ruumi_clusters, ruumi_df):
    ruumi_df_with_cluster = ruumi_df.set_geometry("center").sjoin(ruumi_clusters, how="left", predicate="within")
    ruumi_df_with_cluster
    return (ruumi_df_with_cluster,)


@app.cell
def _(ruumi_df_with_cluster):
    ruumi_df_with_cluster.groupby("cluster_index")["vv_db_mean"].count().plot(kind="bar")
    return


@app.cell
def _(ruumi_df_with_cluster):
    ruumi_df_with_cluster.set_geometry("center").plot(column="cluster_index", legend=True, cmap="tab20", 
                                                      figsize=(12, 12))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Select some clusters
    """)
    return


@app.cell
def _(ruumi_df_with_cluster):
    selected_clusters = {1, 10, 20, 30}
    selected_ruumi_fields = ruumi_df_with_cluster[ruumi_df_with_cluster.cluster_index.isin(selected_clusters)]
    selected_ruumi_fields.set_geometry("center").plot(column="vh_db_mean", legend=True)
    return (selected_ruumi_fields,)


@app.cell
def _(selected_ruumi_fields):
    # save to file
    selected_ruumi_fields.drop(columns="center").to_file("/tmp/selected_ruumi_fields.geojson")
    return


@app.cell
def _(selected_ruumi_fields):
    # plot number of fields per cluster
    selected_ruumi_fields.groupby("cluster_index")["vv_db_mean"].count().plot(kind="bar")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
