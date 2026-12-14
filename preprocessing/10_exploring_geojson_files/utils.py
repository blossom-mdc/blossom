import pandas as pd


def add_statistics(input_geo_df, column, source_name, output_df):

    df = pd.DataFrame({"nonnull_values_count": input_geo_df[column].count(),
                       "min": input_geo_df[column].min(),
                       "0.05_quantile": input_geo_df[column].quantile(0.05),
                       "0.25_quantile": input_geo_df[column].quantile(0.25),
                       "0.5_quantile": input_geo_df[column].quantile(0.5),
                       "0.75_quantile": input_geo_df[column].quantile(0.75),
                       "0.95_quantile": input_geo_df[column].quantile(0.95),
                       "max": input_geo_df[column].max()
                       }, index=[source_name]
                      )

    return pd.concat([output_df, df])