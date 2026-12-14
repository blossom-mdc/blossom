import csv
from pathlib import Path
import seaborn as sns
import numpy as np
import matplotlib.pyplot as plt

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score
from sklearn.metrics import mean_pinball_loss
from sklearn import preprocessing
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.compose import TransformedTargetRegressor
from scipy.stats import pearsonr

import matplotlib.dates as mdates

from pathlib import Path

sns.set_theme(style="ticks")

xlim = (800, 5200)
ylim = (800, 6000)

# Quantiles predicted by the quantile regression models: the outer two give a
# 90% prediction interval, 0.5 is the median.
QUANTILES = (0.05, 0.5, 0.95)


def build_model(hyperparameters, loss="squared_error", alpha=0.9):
    """
    Gradient boosting regressor with the target min-max scaled.

    With loss="quantile", alpha is the quantile the model predicts
    (see https://scikit-learn.org/stable/auto_examples/ensemble/plot_gradient_boosting_quantile.html).
    The target scaling is monotone, so the predicted quantiles map back
    to quantiles of the biomass.
    """
    pipeline = Pipeline(
        steps=[('model',
                GradientBoostingRegressor(
                    loss=loss,
                    alpha=alpha,
                    max_depth=hyperparameters["max_depth"],
                    n_estimators=hyperparameters["n_estimators"],
                    random_state=42,
                    min_samples_split=hyperparameters["min_samples_split"])
                )
               ]
    )
    return TransformedTargetRegressor(regressor=pipeline,
                                      transformer=preprocessing.MinMaxScaler())


def fit_quantile_models(hyperparameters, X, y, quantiles=QUANTILES):
    """Fit one quantile gradient boosting model per quantile."""
    return {alpha: build_model(hyperparameters, loss="quantile", alpha=alpha).fit(X, y)
            for alpha in quantiles}


def predict_quantiles(quantile_models, X):
    """
    Predict every quantile. Independently fitted quantile models can cross,
    so the predictions are sorted along the quantile axis.
    """
    alphas = sorted(quantile_models)
    predictions = np.sort(
        np.stack([quantile_models[a].predict(X).flatten() for a in alphas]),
        axis=0)
    return dict(zip(alphas, predictions))


def evaluation(y_true, y_pred, dataset, title, output_path,
               quantile_predictions=None):
    """
    Dataset is a stirng with vaulues either training,
    validation, test

    quantile_predictions is an optional dict {alpha: predictions} from
    quantile regression models. If given, the pinball loss of each quantile,
    and the error interval between the lowest and highest quantile are
    added to the metrics: its nominal and actual coverage, its mean width,
    and how far on average it extends below and above y_pred
    (interval_mean_below_pred, interval_mean_above_pred).
    """
    # density plot
    fig, ax = plt.subplots()

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    h = ax.hist2d(y_true, y_pred,
                  range=(xlim, ylim), bins=25, cmin=1,
                 cmap="crest")
    ax.axline((0, 0), (1, 1), color="black")
    fig.colorbar(h[3], ax=ax)

    ax.set(xlim=xlim)
    ax.set(ylim=ylim)

    # for the text box
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)
    r_squared = r2_score(y_true, y_pred)
    correlation, _ = pearsonr(y_true, y_pred)
    num_samples = y_true.flatten().shape[0]

    metrics_text = '\n'.join((f"RMSE={rmse:.0f}" + r" kg$\,$ha$^{-1}$",
                         f"MAE={mae:.0f}" + r" kg$\,$ha$^{-1}$",
                         f"R²={r_squared:.2f}",
                         f"correlation={correlation:.2f}"
                         )
                        )
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
    # place a text box in upper left in axes coords
    ax.text(0.05, 0.95, metrics_text, transform=ax.transAxes, fontsize=14,
            verticalalignment='top', bbox=props)

    ax.set_xlabel("measured biomass ($\\text{kg}\\,\\text{ha}^{-1}$)")
    ax.set_ylabel("predicted biomass ($\\text{kg}\\,\\text{ha}^{-1}$)")
    ax.set_title(title)

    ax.set_box_aspect(1)
    plt.savefig(output_path)
    plt.clf()
    plt.close()

    # write metrics to csv
    output_csv_path = Path(output_path).with_suffix(".csv")
    metrics = {"dataset": dataset, "rmse": rmse, "mae": mae, "r_squared": r_squared, "correlation": correlation, "num_samples": num_samples}

    if quantile_predictions:
        alphas = sorted(quantile_predictions)
        for alpha in alphas:
            metrics[f"pinball_loss_q{alpha:g}"] = mean_pinball_loss(
                y_true, quantile_predictions[alpha], alpha=alpha)
        if len(alphas) >= 2:
            lower = quantile_predictions[alphas[0]]
            upper = quantile_predictions[alphas[-1]]
            metrics["interval_nominal_coverage"] = round(alphas[-1] - alphas[0], 6)
            metrics["interval_coverage"] = np.mean((y_true >= lower) & (y_true <= upper))
            metrics["interval_mean_width"] = np.mean(upper - lower)
            metrics["interval_mean_below_pred"] = np.mean(y_pred - lower)
            metrics["interval_mean_above_pred"] = np.mean(upper - y_pred)

    with open(output_csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=metrics.keys())
        writer.writeheader()
        writer.writerow(metrics)

    return metrics

def time_series_plots(df,
                      prediction_column,
                      measurements_column,
                      date_column,
                      geometry_column,
                      output_folder,
                      ):

    for field in df[geometry_column].unique().tolist():

        prediction_and_measurements_per_field = df[df[geometry_column]==field]

        fig, ax = plt.subplots(figsize=(16, 6), layout='constrained')
        locator = mdates.AutoDateLocator(minticks=3, maxticks=7)
        formatter = mdates.ConciseDateFormatter(locator)
        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(formatter)

        ax.set_ylim(ylim)

        ax.set_xlabel("Time")
        ax.set_ylabel("Biomass")

        ax.plot(prediction_and_measurements_per_field[date_column].values,
                prediction_and_measurements_per_field[measurements_column].values,
                color="red", label="Measured biomass", marker='o',
                linestyle='dashed')

        ax.plot(prediction_and_measurements_per_field[date_column].values,
                prediction_and_measurements_per_field[prediction_column].values,
                color="blue", label="Predicted", marker='o',
                linestyle='dashed')

        title = "field_{}".format(hash(field))
        plt.title(title)

        output_folder = Path(output_folder)
        plt.savefig(output_folder / (title + ".png"))
        plt.close()


