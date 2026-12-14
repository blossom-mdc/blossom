import sys


import geopandas
import pandas as pd

"""
Read input geojson files
"""

agrinet_geo_df =\
    geopandas.read_file("../10_exploring_geojson_files/00_input_geojson_files/merged_biomass_data_Agrinet.geojson")

ruumi_diligent_geo_df = geopandas.read_file(
    "../10_exploring_geojson_files/00_input_geojson_files/diligent_farmers_2025-05-13T11_54_18_diligent_farmers.geojson",
             on_invalid="fix"
)

ruumi_unknown_diligence_geo_df = (
    geopandas.read_file(
        "../10_exploring_geojson_files/00_input_geojson_files/ruumidiligence_unknown_2025-05-19T15_37_54.7270_ruumidiligence_unknown.geojson",
                on_invalid="fix"
    )
)

"""
Agrinet
"""

agrinet_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                      inplace=True)

agrinet_geo_df = agrinet_geo_df[agrinet_geo_df.measured_biomass_kg_ha <= 5000]

agrinet_geo_df["measurement_date"] = \
    (pd.to_datetime(agrinet_geo_df["measurement_date"], utc=True))

agrinet_geo_df.to_file("./output/agrinet.geojson", driver='GeoJSON')

"""
Ruumi diligent
"""
ruumi_diligent_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                             inplace=True)

ruumi_diligent_geo_df = (
    ruumi_diligent_geo_df)[
    ruumi_diligent_geo_df.measured_biomass_kg_ha >= 500]

ruumi_diligent_geo_df = (
    ruumi_diligent_geo_df)[
    ruumi_diligent_geo_df.measured_biomass_kg_ha <= 5000
]

geometry_column = "geometry"

# getting cnumber of mearumentes per each geometry
counts_per_geometry = (
    ruumi_diligent_geo_df[[geometry_column]].groupby(
        [ruumi_diligent_geo_df[geometry_column].to_wkt()]
    ).count()).reset_index()
counts_per_geometry.rename(columns={geometry_column: "counts"}, inplace=True)
counts_per_geometry.rename(columns={"index": geometry_column}, inplace=True)
counts_per_geometry[geometry_column] = (
    geopandas.GeoSeries.from_wkt(counts_per_geometry[geometry_column]))
# restristing to geometries with more than 10 measurements
counts_per_geometry = (
    counts_per_geometry)[counts_per_geometry.counts >= 10]
ruumi_diligent_geo_df = (
    ruumi_diligent_geo_df.merge(counts_per_geometry[[geometry_column]],
                                how="inner",
                                on=geometry_column))

ruumi_diligent_geo_df["measurement_date"] = \
    (pd.to_datetime(ruumi_diligent_geo_df["measurement_date"], utc=True))

ruumi_diligent_geo_df.to_file("./output/ruumi_diligent.geojson", driver='GeoJSON')

"""
Ruumi unknown diligence
"""
ruumi_unknown_diligence_geo_df.dropna(subset=["measured_biomass_kg_ha"],
                                      inplace=True)

ruumi_unknown_diligence_geo_df = (
    ruumi_unknown_diligence_geo_df)[
    ruumi_unknown_diligence_geo_df.measured_biomass_kg_ha >= 500
]
ruumi_unknown_diligence_geo_df = (
    ruumi_unknown_diligence_geo_df)[
    ruumi_unknown_diligence_geo_df.measured_biomass_kg_ha <= 5000
]

# getting number of mearumentes per each geometry
counts_per_geometry = (
    ruumi_unknown_diligence_geo_df[[geometry_column]].groupby(
        [ruumi_unknown_diligence_geo_df[geometry_column].to_wkt()]
    ).count()).reset_index()
counts_per_geometry.rename(columns={geometry_column: "counts"}, inplace=True)
counts_per_geometry.rename(columns={"index": geometry_column}, inplace=True)
counts_per_geometry[geometry_column] = (
    geopandas.GeoSeries.from_wkt(counts_per_geometry[geometry_column]))
# restristing to geometries with more than 10 measurements
counts_per_geometry = (
    counts_per_geometry)[counts_per_geometry.counts >= 10]


ruumi_unknown_diligence_geo_df = (
    ruumi_unknown_diligence_geo_df.merge(counts_per_geometry[[geometry_column]],
                                         how="inner",
                                         on=geometry_column
                                         )
)


ruumi_unknown_diligence_geo_df.to_file("./output/ruumi_unknown_diligence.geojson", driver='GeoJSON')
